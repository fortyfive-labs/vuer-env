"""Host a registered simulation for a policy in another process or container on this machine.

``python -m vuer_env.transport.shm_server ENV_ID --socket /run/vuer-env/sim.sock``

The operations, arguments, replies and errors are those of the WebSocket
service (:mod:`vuer_env.transport.server`). Only the transport differs: a Unix
socket that only its owner can open, and a sealed shared-memory buffer for the
observation arrays (:mod:`vuer_env.transport.shared_memory`). Share only the
socket's directory with the policy's container. ``VUER_ENV_TOKEN`` is optional
here; when set, clients must present it.
"""

import argparse
import asyncio
import contextlib
import hmac
import logging
import os
import socket
import stat

from .. import registry
from ..protocol import VERSION, ProtocolError, plain
from ._ops import arguments, dispatch
from .shared_memory import (
    LAYOUT_VERSION,
    Layout,
    SealedBuffer,
    recv_async,
    require_linux,
    send_async,
)

log = logging.getLogger(__name__)
AUTH_TIMEOUT_S = 2.0


@contextlib.asynccontextmanager
async def serve_shared_memory(env_id, path, *, token=None, max_clients=1):
    """Serve ``env_id`` on the Unix socket ``path``. Each client owns an environment."""
    require_linux()
    if registry.get(env_id).kind != "sim":
        raise ValueError(f"{env_id!r} is not registered as a simulator")
    if max_clients < 1:
        raise ValueError("A positive client limit is required")
    listener = _listen(path)
    loop = asyncio.get_running_loop()
    sessions = set()
    admitted = [0]

    async def accept():
        while True:
            connection, _ = await loop.sock_accept(listener)
            connection.setblocking(False)
            task = asyncio.ensure_future(
                _session(connection, env_id, token, max_clients, admitted)
            )
            sessions.add(task)
            task.add_done_callback(sessions.discard)

    acceptor = asyncio.ensure_future(accept())
    try:
        yield listener
    finally:
        acceptor.cancel()
        for task in list(sessions):
            task.cancel()
        await asyncio.gather(acceptor, *sessions, return_exceptions=True)
        listener.close()
        with contextlib.suppress(FileNotFoundError):
            os.unlink(path)


def _listen(path):
    if not os.path.isabs(path):
        raise ValueError("The socket path must be absolute")
    try:
        mode = os.lstat(path).st_mode
    except FileNotFoundError:
        pass
    else:
        if not stat.S_ISSOCK(mode):
            raise ValueError(f"{path} exists and is not a socket")
        probe = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        try:
            probe.connect(path)
        except (ConnectionRefusedError, FileNotFoundError):
            os.unlink(path)  # left behind by a server that has exited
        else:
            raise ValueError(f"Another server is listening on {path}")
        finally:
            probe.close()
    listener = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    previous = os.umask(0o177)  # the socket is created with mode 0600
    try:
        listener.bind(path)
    finally:
        os.umask(previous)
    listener.listen(8)
    listener.setblocking(False)
    return listener


async def _session(connection, env_id, token, max_clients, admitted):
    loop = asyncio.get_running_loop()
    env = buffer = layout = None
    sequence = 0
    counted = False

    async def reply(ok, fds=(), **data):
        await send_async(loop, connection, {"v": VERSION, "id": sequence, "ok": ok, **data}, fds)

    try:
        frame = await asyncio.wait_for(recv_async(loop, connection), AUTH_TIMEOUT_S)
        args = arguments(frame, sequence)
        supplied = args.get("token")
        if (
            frame["op"] != "auth"
            or set(args) != {"token"}
            or not isinstance(supplied, str)
            or (token and not hmac.compare_digest(supplied.encode(), token.encode()))
        ):
            await reply(False, error="Authentication rejected")
            return
        if admitted[0] >= max_clients:
            await reply(False, error="Simulation server is at capacity")
            return
        admitted[0] += 1
        counted = True
        await reply(
            True,
            result={"backend_kind": "sim", "describe": True, "simulation_startup": True},
        )
        while True:
            frame = await recv_async(loop, connection)
            request = frame.get("id")
            if type(request) is not int or not sequence < request < 2**53:
                raise ProtocolError("Request ids must increase")
            args = arguments(frame, request)
            sequence = request
            op = frame["op"]
            if op == "close" and not args:
                closing, env = env, None
                if closing is not None:
                    await closing.close()
                # Free the slot before replying so the client can reconnect at once.
                admitted[0] -= 1
                counted = False
                await reply(True, result={})
                return
            fds, extra = (), {}
            try:
                if env is None:
                    if op != "describe" or args:
                        raise ProtocolError("Describe the simulation before using it")
                    env = await registry.make_async(env_id)
                    if env.spec is None or env.spec.backend != "sim":
                        raise ValueError(f"{env_id!r} did not construct a simulator")
                    layout = Layout(env.observation_space)
                    buffer = SealedBuffer(layout.size)
                    fds = (buffer.fd,)
                    extra = {
                        "shm": {
                            "layout": LAYOUT_VERSION,
                            "size": buffer.size,
                            "write_sealed": buffer.write_sealed,
                        }
                    }
                result = await dispatch(env, op, args)
            except (ValueError, TypeError):
                log.debug("Simulation operation rejected", exc_info=True)
                await reply(False, error="Simulation operation rejected")
                return
            try:
                if "observation" in result:
                    observation = layout.write(buffer.map, result["observation"])
                    result = {**result, "observation": observation}
                await reply(True, fds=fds, result=plain(result), **extra)
            except ProtocolError:
                log.debug("Simulation response not representable", exc_info=True)
                await reply(
                    False,
                    error="Simulation response cannot be represented by the wire protocol",
                )
                return
    except (ConnectionError, asyncio.TimeoutError):
        pass
    except (ProtocolError, ValueError, TypeError):
        log.debug("Invalid simulation request", exc_info=True)
    except Exception:
        log.exception("Simulation operation failed")
        if sequence > 0:
            with contextlib.suppress(OSError):
                await reply(False, error="Simulation operation failed")
    finally:
        try:
            if env is not None:
                await env.close()
        finally:
            if buffer is not None:
                buffer.close()
            connection.close()
            if counted:
                admitted[0] -= 1


def run_service(env_id, socket_path, *, max_clients=1):
    """Serve ``env_id`` on ``socket_path`` until interrupted; ``VUER_ENV_TOKEN`` is optional."""

    async def run():
        async with serve_shared_memory(
            env_id,
            socket_path,
            token=os.environ.get("VUER_ENV_TOKEN") or None,
            max_clients=max_clients,
        ):
            await asyncio.Future()

    try:
        asyncio.run(run())
    except KeyboardInterrupt:
        pass


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("env_id")
    parser.add_argument("--socket", required=True, help="absolute path of the Unix socket")
    parser.add_argument("--max-clients", type=int, default=1)
    args = parser.parse_args()
    try:
        run_service(args.env_id, args.socket, max_clients=args.max_clients)
    except (KeyError, ValueError, OSError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
