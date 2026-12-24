"""Async remote env: an ``AsyncEnv`` over the MessagePack WebSocket protocol.

Failed or cancelled requests are never retried.
"""

import asyncio
import warnings
from collections import OrderedDict

from websockets.asyncio.client import connect
from websockets.uri import parse_uri

from . import spaces
from .interface import AsyncEnv, EnvSpec
from .protocol import (
    ARRAYS,
    MAX_ARRAY_MESSAGE_BYTES,
    VERSION,
    ProtocolError,
    RemoteError,
    decode,
    encode,
    plain,
)
from .sample_buffer import SampleBuffer

# Longest wait for a joint_goal step when the client cannot know its duration (s).
GOAL_WAIT_S = 60.0


def _space(description):
    return None if description is None else spaces.from_description(description)


class AsyncRobotEnv(AsyncEnv):
    """Remote env. ``spec`` and the spaces come from the server's ``describe`` op.

    A space the server does not know (for example on a read-only ROS server) is
    ``None``; ``description["unknown"]`` lists those names.
    """

    def __init__(self, connection, *, timeout=2.0, auth=None, description=None):
        auth = auth or {}
        self._set_description(description)
        self.role = auth.get("role")
        # Studio backend kind (robot | sim | replay) from the server; None on older servers.
        self.backend_kind = auth.get("backend_kind")
        self.session_token = auth.get("session_token")
        self.session_expires_in_s = auth.get("session_expires_in_s")
        self.session_absolute_expires_in_s = auth.get("session_absolute_expires_in_s")
        self._connection = connection
        self._timeout = timeout
        self._lock = asyncio.Lock()
        self._sequence = 0
        self._closed = False
        self.sensor_stream = bool(auth.get("sensor_stream"))
        # The server can coalesce state topics into one frame per tick (see streaming).
        self.sensor_state_frames = bool(auth.get("sensor_state_frames"))
        # Observation arrays arrive as binary when the server offers it (camera images).
        self._arrays = auth.get("arrays") == ARRAYS
        self.buffer = SampleBuffer()
        self._pending = {}
        self._updates = OrderedDict()
        self._updated = asyncio.Event()
        self._reader_error = None
        self._heartbeat = None
        self._heartbeat_stop = asyncio.Event()
        self._reader = asyncio.create_task(self._read())

    def _set_description(self, description):
        if not isinstance(description, dict):
            description = {
                "spec": {},
                "action_space": None,
                "observation_space": None,
                "unknown": ["spec", "action_space", "observation_space"],
            }
        self.description = description
        self._spec = EnvSpec.from_dict(description.get("spec") or {})
        self._spec.connection = "remote"
        self._action_space = _space(description.get("action_space"))
        self._observation_space = _space(description.get("observation_space"))

    @property
    def spec(self):
        return self._spec

    @property
    def action_space(self):
        return self._action_space

    @property
    def observation_space(self):
        return self._observation_space

    async def __aenter__(self):
        if self._closed:
            raise RuntimeError("Environment is closed")
        return self

    async def __aexit__(self, *_):
        await self.close()

    async def _read(self):
        try:
            async for frame in self._connection:
                response = decode(frame, arrays=self._arrays)
                if response.get("event") == "state":
                    frame = response.get("samples")
                    if not isinstance(frame, dict):
                        raise ProtocolError("Invalid state frame")
                    for topic, sample in frame.items():
                        if not isinstance(topic, str) or not isinstance(sample, dict):
                            raise ProtocolError("Invalid state frame")
                        event = {"v": 1, "event": "sensor", "topic": topic, "sample": sample}
                        if "simulation" in response:
                            event["simulation"] = response["simulation"]
                        if self.buffer.append(event):
                            self._updates.pop(topic, None)
                            self._updates[topic] = None
                    while len(self._updates) > self.buffer.max_topics:
                        self._updates.popitem(last=False)
                    self._updated.set()
                    continue
                if response.get("event") == "sensor":
                    topic, sample = response.get("topic"), response.get("sample")
                    if not isinstance(topic, str) or not isinstance(sample, dict):
                        raise ProtocolError("Invalid sensor event")
                    if self.buffer.append(response):
                        self._updates.pop(topic, None)
                        self._updates[topic] = None
                        while len(self._updates) > self.buffer.max_topics:
                            self._updates.popitem(last=False)
                        self._updated.set()
                    continue
                future = self._pending.get(response.get("id"))
                if future is None or type(response.get("ok")) is not bool:
                    raise ProtocolError("Response does not match request")
                if not future.done():
                    if response["ok"]:
                        future.set_result(response.get("result"))
                    else:
                        error = RemoteError(response.get("error", "Remote request failed"))
                        error.recoverable = response.get("recoverable") is True
                        future.set_exception(error)
        except Exception as exc:
            self._reader_error = exc
        finally:
            self._reader_error = self._reader_error or ConnectionError("Connection closed")
            for future in self._pending.values():
                if not future.done():
                    future.set_exception(self._reader_error)
            self._updated.set()
            await self._connection.close()

    def _step_timeout(self, action, modes, dt):
        """Reply deadline of a step: the base timeout plus the time the step may wait."""
        wait = float(dt or 0.0)
        for part, mode in (modes or {}).items():
            value = action.get(part) if isinstance(action, dict) else None
            if mode == "joint_trajectory" and isinstance(value, dict) and len(value.get("t", [])):
                wait = max(wait, float(value["t"][-1]))
            elif mode == "joint_goal":
                wait = max(wait, GOAL_WAIT_S)
        return self._timeout + wait

    async def stream_ack(self, frames: int = 1):
        """Ack ``frames`` received sensor frames (acknowledged streams): a notification.

        The server sends no reply (``sensor_stream_ack_batch``), so an ack never waits
        and never queues ahead of a control reply.
        """
        if self._closed or self._reader_error:
            raise self._reader_error or RuntimeError("Environment is closed")
        async with self._lock:
            self._sequence += 1
            args = {} if frames == 1 else {"frames": int(frames)}
            await self._connection.send(
                encode({"v": VERSION, "id": self._sequence, "op": "stream_ack", "args": args})
            )

    async def _request(self, op, args=None, *, timeout=None):
        # The lock covers only the send: a keepalive or stop does not wait for the
        # reply of a slow step or read. Replies match their requests by ID.
        if self._closed or self._reader_error:
            raise self._reader_error or RuntimeError("Environment is closed")
        future = asyncio.get_running_loop().create_future()
        request_id = None

        async def exchange():
            nonlocal request_id
            async with self._lock:
                if self._closed or self._reader_error:
                    raise self._reader_error or RuntimeError("Environment is closed")
                # Assign the ID under the lock: the server needs increasing IDs.
                self._sequence += 1
                request_id = self._sequence
                self._pending[request_id] = future
                await self._connection.send(
                    encode({"v": VERSION, "id": request_id, "op": op, "args": args or {}})
                )
            return await future

        try:
            timeout = (
                max(4.5, self._timeout)
                if op == "control_release"
                # Acquire starts the SDK worker on the robot (about 3 s).
                else max(20.0, self._timeout)
                if op == "control_acquire"
                else timeout or self._timeout
            )
            return await asyncio.wait_for(exchange(), timeout)
        except RemoteError as exc:
            # Only explicitly recoverable replies preserve observation.
            # Authorization/protocol rejection still closes; never retry.
            if not exc.recoverable:
                self._closed = True
                await self._connection.close()
            raise
        except BaseException:
            self._closed = True
            await self._connection.close()
            raise
        finally:
            self._pending.pop(request_id, None)

    def control(self, *, keepalive_s: float | None = None, yielding: bool = False):
        """Exclusive robot control as a context: acquire on entry, release on exit.

        Inside the context, send commands with ``env.step(action, modes=..., dt=...)``
        (or ``session.step``). A background keepalive renews the server lease
        (``--idle-timeout-s``) between steps. With
        ``yielding=True`` the next viewer that acquires takes control from this
        session; ``command`` then raises and ``session.preempted`` is true.
        """
        from .control_client import ControlSession

        return ControlSession(self, keepalive_s=keepalive_s, yielding=yielding)

    async def control_status(self):
        return await self._request("control_status")

    async def control_acquire(self, *, yielding=False):
        return await self._request("control_acquire", {"yielding": True} if yielding else {})

    async def control_command(self, *, targets=None, chassis=None):
        """Deprecated: use ``step(action, modes=..., dt=...)`` inside ``env.control()``."""
        warnings.warn(
            "control_command is deprecated; use step(action, modes=..., dt=...)",
            DeprecationWarning,
            stacklevel=2,
        )
        args = {}
        if targets is not None:
            args["targets"] = {part: [float(v) for v in values] for part, values in targets.items()}
        if chassis is not None:
            args["chassis"] = [float(v) for v in chassis]
        return await self._request("control_command", args)

    async def control_keepalive(self):
        return await self._request("control_keepalive")

    async def control_stop(self):
        return await self._request("control_stop")

    async def control_release(self):
        return await self._request("control_release")

    async def call(self, name, *args, **kwargs):
        """Call a method that a stack wrapper declares (``describe()["stack"]``).

        ``call("map_tiles", 0)``, ``call("map_status")``, ``call("trajectory", None)``,
        ``call("occupancy_tiles", since=0)``, ``call("save_map")`` (bytes). The return
        value comes back as it is; a ``tiles`` reply too large for one message has
        ``more: true`` and continues with ``after=reply["cursor"]``. Navigation goes
        through ``step``: ``step({"goal": {...}})``, ``step({"route": [...], "frame":
        "odom"})``, ``step({"cancel": 1})``; ``obs["nav"]`` has the route and its plan.
        """
        request = {"name": name, "args": list(args), "kwargs": kwargs}
        return await self._request("call", request, timeout=max(self._timeout, 20.0))

    async def _stop_heartbeat(self):
        if self._heartbeat:
            self._heartbeat_stop.set()
            # Never cancel an in-flight ping: _request cancellation deliberately
            # closes transport, which would skip explicit sign-out/revocation.
            await self._heartbeat
            self._heartbeat = None

    async def _keepalive(self):
        try:
            while not self._heartbeat_stop.is_set():
                try:
                    await asyncio.wait_for(self._heartbeat_stop.wait(), 1.0)
                except asyncio.TimeoutError:
                    await self.ping()
        except Exception:
            return

    async def stream(self, *, enabled=True, max_hz=60.0):
        """Opt into fresh per-topic events and automatic read-only heartbeats."""
        await self._stop_heartbeat()
        args = {"enabled": enabled, "max_hz": max_hz}
        if self.sensor_state_frames:
            args["state_frames"] = True
        result = await self._request("stream", args)
        if enabled:
            self._heartbeat_stop.clear()
            self._heartbeat = asyncio.create_task(self._keepalive())
        return result

    async def ping(self):
        return await self._request("ping")

    async def next_sample(self, timeout=None):
        """Return the latest unread topic event, coalescing slow consumers per topic.

        ``timeout`` (seconds) bounds the wait; ``None`` waits indefinitely.
        """
        if timeout is not None:
            return await asyncio.wait_for(self.next_sample(), timeout)
        while True:
            if self._reader_error or self._closed:
                raise self._reader_error or ConnectionError("Environment is closed")
            while self._updates:
                topic, _ = self._updates.popitem(last=False)
                event = self.buffer.latest(topic)
                if event is not None:
                    return event
            if self._reader_error or self._closed:
                raise self._reader_error or ConnectionError("Environment is closed")
            self._updated.clear()
            await self._updated.wait()

    async def describe(self):
        """Fetch ``{spec, action_space, observation_space}`` again and update the cache."""
        description = await self._request("describe", self._describe_args())
        self._set_description(description)
        return description

    def _describe_args(self):
        """Opt in to binary arrays; only sent to a server that offered them."""
        return {"arrays": ARRAYS} if self._arrays else None

    async def reset(self, *, seed=None, options=None):
        result = await self._request("reset", {"seed": seed, "options": plain(options)})
        return spaces.from_wire(result["observation"], self._observation_space), result["info"]

    async def step(self, action, *, modes=None, dt=None):
        """Gym step. ``modes`` sets the mode per part; ``dt`` is env time to advance (s).

        ``dt=None`` advances one base tick, or until every trajectory and goal in
        the action ends. On a robot or live-sim server, acquire control first
        (``env.control()``); the server sends the action to its worker.
        ``info["control"]`` gives the per-part state, reason and progress.
        """
        args = {"action": plain(action)}
        if modes is not None:
            args["modes"] = dict(modes)
        if dt is not None:
            args["dt"] = float(dt)
        result = await self._request("step", args, timeout=self._step_timeout(action, modes, dt))
        return (
            spaces.from_wire(result["observation"], self._observation_space),
            result["reward"],
            result["terminated"],
            result["truncated"],
            result["info"],
        )

    async def topics(self):
        return await self._request("topics")

    async def configure(self, *, topics, max_hz=10.0, cloud_points=2048):
        """Select observations and a cloud preview cap (2,048, 8,192, or 30,000 points)."""
        result = await self._request(
            "configure",
            {
                "topics": topics,
                "max_hz": max_hz,
                "cloud_points": cloud_points,
            },
        )
        self.buffer.retain(topics)
        self._updates = OrderedDict((t, None) for t in self._updates if t in topics)
        return result

    async def observe(self):
        result = await self._request("observe")
        return result["observation"], result["info"]

    async def sim_status(self, **settings):
        """Simulator only: set mode, battery or error-code faults to test viewer alarms.

        Keys: ``mode``, ``pmu_other_status``, ``soc_pct``, ``discharge_pct_per_h``,
        ``faults`` ({component: [codes]}) and ``clear_faults``. Returns the settings.
        """
        return await self._request("sim_status", settings)

    async def sim_errors(self, **settings):
        """Simulator only: read (no arguments) or set the persistent sensor errors.

        Keys: ``preset`` (``rigs.sim.errors.SIM_ERROR_PRESETS``: ``off``, ``s1-measured``,
        ``lidar-rear-2deg``, ``odom-drift``, ``imu-bias``, ``combined``) or ``items``
        (``vuer_env.perturb`` configs), and ``seed``. Returns the status. A viewer must
        own control to change them.
        """
        return await self._request("sim_errors", settings)

    async def renew_session(self):
        """Rotate the reconnect credential; retain the returned token before disconnecting."""
        result = await self._request("renew_session")
        self.session_token = result["session_token"]
        self.session_expires_in_s = result["session_expires_in_s"]
        self.session_absolute_expires_in_s = result["session_absolute_expires_in_s"]
        return result

    async def list_views(self):
        """Admin-only: list registered 3D canvases by opaque IDs."""
        return await self._request("list_views")

    async def capture_view(self, view_id):
        """Admin-only: request a bounded JPEG from a registered client canvas.

        Create the admin client with timeout>=6 seconds for screenshot requests.
        """
        return await self._request("capture_view", {"view_id": view_id})

    async def issue_access_token(self, ttl_s=None, *, uses=1, reusable=False):
        """Admin-only: issue a pending access credential.

        By default the credential is single-use. ``uses`` (1 to 50) lets that many
        viewers redeem it; ``reusable=True`` allows unlimited redemptions until it
        expires. Each redemption gets its own session with the viewer role.
        """
        args = {} if ttl_s is None else {"ttl_s": ttl_s}
        if reusable:
            args["uses"] = None
        elif uses != 1:
            args["uses"] = uses
        return await self._request("issue_access_token", args or None)

    async def stop(self):
        """Stop the environment backend; this is not the scoped SDK physical-control stop."""
        await self._request("stop")

    async def close(self):
        await self._stop_heartbeat()
        try:
            if not self._closed and not self._reader_error:
                await self._request("close")
        finally:
            self._closed = True
            self.session_token = None
            self.session_expires_in_s = None
            await self._connection.close()
            await self._reader
            self.buffer.clear()
            self._updates.clear()


def _origin(url):
    parsed = parse_uri(url)
    return parsed.secure, parsed.host, parsed.port


class _SameOriginConnect(connect):
    """Follow redirects within one origin only: the first message carries the token."""

    def process_redirect(self, exc):
        redirect = super().process_redirect(exc)
        if isinstance(redirect, str) and _origin(redirect) != _origin(self.uri):
            return RemoteError("Refused a redirect to a different server")
        return redirect


async def make(url="ws://127.0.0.1:8767", *, token, timeout=2.0):
    """Connect to a remote env server; the factory behind ``vuer_env.aio.make(url)``.

    Authenticates with ``token`` and fetches the env description once. No robot
    SDK or motion is initialized.
    """
    if timeout <= 0:
        raise ValueError("timeout must be positive")
    connection = await _SameOriginConnect(
        url,
        open_timeout=timeout,
        close_timeout=1,
        # Replies may carry camera images; decode() still holds a server that did not
        # offer binary arrays to MAX_MESSAGE_BYTES.
        max_size=MAX_ARRAY_MESSAGE_BYTES,
        max_queue=4,
        compression=None,
        proxy=None,
    )
    try:
        await connection.send(
            encode(
                {
                    "v": VERSION,
                    "id": 0,
                    "op": "auth",
                    "args": {"token": token},
                }
            )
        )
        response = decode(await asyncio.wait_for(connection.recv(), timeout))
        if response.get("id") != 0 or response.get("ok") is not True:
            raise RemoteError("Authentication rejected")
        auth = response.get("result") or {}
    except BaseException:
        await connection.close()
        raise
    env = AsyncRobotEnv(connection, timeout=timeout, auth=auth)
    if auth.get("describe"):
        try:
            startup_timeout = max(timeout, 60.0) if auth.get("simulation_startup") is True else timeout
            description = await env._request(
                "describe", env._describe_args(), timeout=startup_timeout
            )
        except BaseException:
            await env._connection.close()
            await env._reader
            raise
        env._set_description(description)
    return env
