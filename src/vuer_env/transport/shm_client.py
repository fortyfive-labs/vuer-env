"""Envs whose simulation runs in another process or container on this machine.

``vuer_env.make("shm:///run/vuer-env/sim.sock")`` returns :class:`SharedMemoryEnv`
(blocking); ``await vuer_env.aio.make(...)`` returns :class:`AsyncSharedMemoryEnv`.
Both behave like the WebSocket clients: the same spec, spaces, reset, step and
errors, and a failed or timed-out request closes the env without a retry.

By default each reply returns new, writable arrays that you can keep, as the
WebSocket clients do. With ``copy=False`` the arrays are borrowed read-only views
of the server's buffer. Finish reading them before the next ``reset``, ``step``
or ``close``.
"""

import asyncio
import os
import socket

from .. import spaces
from ..interface import AsyncEnv, Env, EnvSpec
from ..protocol import VERSION, ProtocolError, RemoteError, plain
from .shared_memory import (
    LAYOUT_VERSION,
    Layout,
    map_read_only,
    recv,
    recv_async,
    require_linux,
    send,
    send_async,
    socket_path,
)

STARTUP_TIMEOUT_S = 60.0


def _space(description):
    return None if description is None else spaces.from_description(description)


def _result(reply, request_id):
    if reply.get("id") != request_id or type(reply.get("ok")) is not bool:
        raise ProtocolError("Response does not match request")
    if not reply["ok"]:
        error = RemoteError(reply.get("error", "Remote request failed"))
        error.recoverable = reply.get("recoverable") is True
        raise error
    return reply.get("result")


def _handshake(path, token, timeout):
    """Blocking: connect, authenticate, describe, and receive the buffer."""
    require_linux()
    sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    try:
        sock.settimeout(timeout)
        sock.connect(path)
        send(sock, {"v": VERSION, "id": 0, "op": "auth", "args": {"token": token or ""}})
        auth = _result(recv(sock)[0], 0)
        sock.settimeout(max(timeout, STARTUP_TIMEOUT_S))  # the simulator starts here
        send(sock, {"v": VERSION, "id": 1, "op": "describe", "args": {}})
        reply, fds = recv(sock, max_fds=1)
        try:
            description = _result(reply, 1)
            shm = reply.get("shm")
            if (
                not isinstance(shm, dict)
                or shm.get("layout") != LAYOUT_VERSION
                or type(shm.get("size")) is not int
                or len(fds) != 1
            ):
                raise ProtocolError("The server sent no usable observation buffer")
        except BaseException:
            for fd in fds:
                os.close(fd)
            raise
        observation_space = _space(description.get("observation_space"))
        layout = Layout(observation_space)
        if layout.size > shm["size"]:
            os.close(fds[0])
            raise ProtocolError("The observation buffer is smaller than its layout")
        buffer, _ = map_read_only(fds[0], shm["size"])
        sock.settimeout(timeout)
        return sock, auth or {}, description, layout, buffer, shm
    except BaseException:
        sock.close()
        raise


class _Base:
    def _setup(self, sock, auth, description, layout, buffer, shm, timeout, copy):
        self._sock, self._layout, self._buffer = sock, layout, buffer
        self._timeout, self._copy = timeout, copy
        self.backend_kind = auth.get("backend_kind")
        self.write_sealed = shm.get("write_sealed") is True
        self.description = description
        self._spec = EnvSpec.from_dict(description.get("spec") or {})
        self._spec.connection = "remote"
        self._action_space = _space(description.get("action_space"))
        self._observation_space = _space(description.get("observation_space"))
        self._sequence = 1
        self._closed = False

    @property
    def borrows_observations(self):
        """Whether subsequent calls reuse observation arrays."""
        return not self._copy

    @property
    def spec(self):
        return self._spec

    @property
    def action_space(self):
        return self._action_space

    @property
    def observation_space(self):
        return self._observation_space

    def _frame(self, op, args):
        if self._closed:
            raise RuntimeError("Environment is closed")
        self._sequence += 1
        return {"v": VERSION, "id": self._sequence, "op": op, "args": args}

    def _observation(self, value):
        value = spaces.from_wire(value, self._observation_space)
        return self._layout.read(self._buffer, value, copy=self._copy)

    @staticmethod
    def _step_args(action, modes, dt):
        args = {"action": plain(action)}
        if modes is not None:
            args["modes"] = dict(modes)
        if dt is not None:
            args["dt"] = float(dt)
        return args

    def _release(self):
        if self._closed:
            return
        self._closed = True
        self._sock.close()
        buffer, self._buffer = self._buffer, None
        try:
            buffer.close()
        except BufferError:
            pass  # The last outstanding view will release the mapping.


class SharedMemoryEnv(_Base, Env):
    """Blocking client of a :mod:`vuer_env.transport.shm_server` simulation."""

    def __init__(self, handshake, *, timeout, copy):
        self._setup(*handshake, timeout, copy)

    def _request(self, op, args=None, *, timeout=None):
        frame = self._frame(op, args or {})
        try:
            self._sock.settimeout(timeout or self._timeout)
            send(self._sock, frame)
            return _result(recv(self._sock)[0], frame["id"])
        except RemoteError as error:
            if not error.recoverable:
                self._release()
            raise
        except BaseException:
            self._release()
            raise

    def ping(self):
        return self._request("ping")

    def describe(self):
        return self.description

    def reset(self, *, seed=None, options=None):
        args = {}
        if seed is not None:
            args["seed"] = seed
        if options is not None:
            args["options"] = options
        result = self._request("reset", args)
        return self._observation(result["observation"]), result["info"]

    def step(self, action, *, modes=None, dt=None):
        result = self._request(
            "step", self._step_args(action, modes, dt), timeout=self._timeout + float(dt or 0.0)
        )
        return (
            self._observation(result["observation"]),
            result["reward"],
            result["terminated"],
            result["truncated"],
            result["info"],
        )

    def close(self):
        if self._closed:
            return
        try:
            self._request("close")
        except (OSError, RemoteError, ProtocolError, RuntimeError):
            pass
        finally:
            self._release()


class AsyncSharedMemoryEnv(_Base, AsyncEnv):
    """Async client of a :mod:`vuer_env.transport.shm_server` simulation."""

    def __init__(self, handshake, *, timeout, copy):
        self._setup(*handshake, timeout, copy)
        self._sock.setblocking(False)
        self._lock = asyncio.Lock()

    async def _request(self, op, args=None, *, timeout=None):
        loop = asyncio.get_running_loop()

        async def exchange():
            async with self._lock:
                frame = self._frame(op, args or {})
                await send_async(loop, self._sock, frame)
                return _result(await recv_async(loop, self._sock), frame["id"])

        try:
            return await asyncio.wait_for(exchange(), timeout or self._timeout)
        except RemoteError as error:
            if not error.recoverable:
                self._release()
            raise
        except RuntimeError:
            raise
        except BaseException:
            self._release()
            raise

    async def ping(self):
        return await self._request("ping")

    async def describe(self):
        return self.description

    async def reset(self, *, seed=None, options=None):
        args = {}
        if seed is not None:
            args["seed"] = seed
        if options is not None:
            args["options"] = options
        result = await self._request("reset", args)
        return self._observation(result["observation"]), result["info"]

    async def step(self, action, *, modes=None, dt=None):
        result = await self._request(
            "step", self._step_args(action, modes, dt), timeout=self._timeout + float(dt or 0.0)
        )
        return (
            self._observation(result["observation"]),
            result["reward"],
            result["terminated"],
            result["truncated"],
            result["info"],
        )

    async def close(self):
        if self._closed:
            return
        try:
            await self._request("close")
        except (OSError, RemoteError, ProtocolError, RuntimeError, asyncio.TimeoutError):
            pass
        finally:
            self._release()

    async def __aenter__(self):
        if self._closed:
            raise RuntimeError("Environment is closed")
        return self


def connect(target, *, token=None, timeout=2.0, copy=True):
    """Blocking client for ``shm:///path/to/socket``."""
    if timeout <= 0:
        raise ValueError("timeout must be positive")
    handshake = _handshake(socket_path(target), token, timeout)
    return SharedMemoryEnv(handshake, timeout=timeout, copy=copy)


async def connect_async(target, *, token=None, timeout=2.0, copy=True):
    """Async client for ``shm:///path/to/socket``."""
    if timeout <= 0:
        raise ValueError("timeout must be positive")
    handshake = await asyncio.to_thread(_handshake, socket_path(target), token, timeout)
    return AsyncSharedMemoryEnv(handshake, timeout=timeout, copy=copy)
