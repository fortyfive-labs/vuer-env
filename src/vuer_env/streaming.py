"""Bounded latest-sample delivery over one WebSocket.

Bulk topics (camera previews, LiDAR clouds) go one per binary message. Small
state topics (joints, poses, IMUs, status) go one per message too, unless the
client asks for state frames (``stream`` arg ``state_frames``; servers advertise
``sensor_state_frames`` in auth). Then all state topics that changed since the
last frame go together in one ``{"event": "state", "samples": {topic: sample}}``
message, at most ``state_max_hz`` (60 Hz) frames per second. The per-browser
message rate is then fixed (state rate plus bulk rates), whatever the number
and the rates of the state topics: 20 topics at 250 Hz are 60 messages/s, not
5,000.

Acknowledged mode (``stream`` arg ``acknowledged``): the client acks the frames it
has handled with ``stream_ack``, a notification: the server sends no reply. ``{}``
acks one frame; ``{"frames": n}`` acks n frames at once (servers advertise
``sensor_stream_ack_batch``). Bulk frames are limited by a window and a byte budget,
state frames by the age of the oldest unacked one (``STATE_QUEUE_S`` beyond the round
trip), so a slow client never has more than a few frames queued ahead of a control
reply, and a long round trip keeps the full state rate.
"""

import asyncio
import contextlib
import logging
import math
import time
from collections import OrderedDict, deque

from websockets.exceptions import ConnectionClosed

from .protocol import encode

logger = logging.getLogger(__name__)


# Acknowledged-mode window for bulk frames. A round trip over a public tunnel is
# 100-300 ms; one frame per round trip starved every topic to about 1 Hz.
BULK_WINDOW_FRAMES = 8  # the byte budget (BULK_QUEUE_S) keeps the queue short
# A backend may report ``state_max_hz`` in observe info: its small state topics
# (poses, joints, status) then go at up to that rate, not at the viewer's
# max_hz, which paces the bulk camera and LiDAR frames. Capped here.
STATE_MAX_HZ = 60.0
BULK_WINDOW_BYTES = 2 * 1024 * 1024  # a 200 ms tunnel round trip at ~80 Mbit/s
# Bulk byte budget (acknowledged mode): a new bulk frame goes only when the bulk
# bytes in flight plus one more frame drain within this time at the delivery
# capacity of the link (measured from the acks). A slow link or a busy browser
# then gets fewer camera/LiDAR frames instead of a queue: state frames (poses,
# joints, the navigation status) behind the 512 KB window waited ~0.7 s on a
# 6 Mbit/s link and ~0.2 s on 20 Mbit/s (tests/test_stream_rates.py).
BULK_QUEUE_S = 0.1
ACK_HISTORY = 64  # send -> ack delays kept for the base delay (the round trip)
RATE_HISTORY = 16  # delivery-rate samples of bulk frames; the capacity is their maximum
RATE_MIN_BYTES = 16 * 1024  # smaller frames do not measure the link
MAX_UNACKED = 256  # all frames, state included; a client that stops acking stalls
# Acknowledged mode: state frames (poses, joints, status) in flight. A state frame is
# small, so socket backpressure never holds it: without a window a slow client (a
# busy browser tab) had up to MAX_UNACKED frames queued ahead of every control reply
# (> 5 s at 20 ms per message; the 0.5 s control lease expired). A new state frame
# goes only while the oldest unacked one is younger than the base delay (the
# fastest ack of the stream: the round trip), plus the time the link needs for the
# bulk bytes in flight, plus STATE_QUEUE_S, so a long round trip or a slow link
# (a tunnel) keeps the full state rate and a slow client gets fewer, coalesced frames
# (the next frame carries every topic that changed meanwhile: no newest value drops).
STATE_QUEUE_S = 0.05
STATE_WINDOW_FRAMES = 32  # hard cap of state frames in flight
# Largest cumulative ack (``stream_ack {"frames": n}``).
MAX_ACK_FRAMES = MAX_UNACKED
# Pacing clock and sleep of new streams (see SensorStream); tests may replace them.
DEFAULT_CLOCK = time.monotonic
DEFAULT_SLEEP = asyncio.sleep
STATE_FRAME = "\x00state-frame"  # rate_gate key of the coalesced state frame


def rate_gate(due, now, period, slack=0.5):
    """Admit samples at a mean rate of at most ``1 / period``, without aliasing.

    ``due`` is the next nominal admission time (``-inf`` at first). A sample is
    admitted from ``slack * period`` before ``due``, so source jitter does not
    drop every second frame of a source a little slower than the cap (a 28 Hz
    camera under a 30 Hz cap gave 19 Hz with a plain minimum gap). ``due``
    advances one period per admission, so the mean rate stays capped. After
    an admission the next ``due`` is at least ``0.75 * period`` later, so two
    admissions are at least ``(0.75 - slack) * period`` apart (a quarter period
    at the default) and a long gap gives no burst. Return ``(admitted, new_due)``.
    """
    if now < due - slack * period:
        return False, due
    return True, max(due + period, now + 0.75 * period)


def is_bulk(topic, sample):
    """Camera previews and LiDAR clouds; everything else is small state."""
    return bool(sample.get("preview")) or is_lidar(topic, sample)


def is_lidar(topic, sample):
    return (
        sample.get("type") == "sensor_msgs/msg/PointCloud2"
        or (sample.get("preview") or {}).get("kind") == "pointcloud"
        or "lidar" in topic.lower()
    )


class SensorStream:
    """No delivery queue: slow sends drop intermediate source samples."""

    def __init__(
        self,
        connection,
        observe,
        *,
        timeout=1.0,
        send_timeout=10.0,
        clock=None,
        sleep=None,
    ):
        self.connection, self.observe, self.timeout = connection, observe, timeout
        # Pacing time: rate gates, send stamps and the tick sleep. Tests pass a
        # virtual clock and sleep, so rate assertions do not depend on scheduling.
        # The module defaults let a test drive the streams that servers create.
        self._clock, self._sleep = clock or DEFAULT_CLOCK, sleep or DEFAULT_SLEEP
        # Sensor frames can take longer to drain than a backend operation. Keep
        # that network deadline separate from the robot operation deadline.
        self.send_timeout = send_timeout
        self.enabled = False
        self.max_hz = 60.0
        self.task = None
        self._paused = True
        self.sent = {}
        self.sent_at = OrderedDict()
        self.due = {}  # topic -> next nominal send time (rate_gate)
        self.acknowledged = False
        self.state_frames = False  # client opted in: one message for all state topics
        self.credit = asyncio.Event()
        self.credit.set()
        # Acknowledged mode: one entry per sent frame, (is_bulk, bytes, sent_at), in
        # send order. The client acks the frames in arrival order (one per ack, or a
        # count: ``stream_ack {"frames": n}``), so each ack retires the oldest
        # entries. Bulk frames (camera previews, LiDAR) are limited by the bulk window
        # and byte budget; state frames by STATE_WINDOW_FRAMES (they coalesce).
        self.unacked = deque()
        self.delays = deque(maxlen=ACK_HISTORY)  # recent send -> ack times (s)
        self.rates = deque(maxlen=RATE_HISTORY)  # delivery rates of bulk frames (bytes/s)
        self.last_ack = -math.inf
        self.last_bulk = 0  # bytes of the last bulk frame (the size of the next one)
        self.base_delay = math.inf  # the fastest send -> ack of this stream (the round trip)

    def ack(self, frames: int = 1):
        """The client received ``frames`` more frames (in send order): retire them."""
        for _ in range(max(1, int(frames)) - 1):
            self._retire()
        self._retire()

    def _retire(self):
        now = self._clock()
        if self.unacked:
            bulk, size, sent_at = self.unacked.popleft()
            self.delays.append(now - sent_at)
            self.base_delay = min(self.base_delay, now - sent_at)
            if bulk and size >= RATE_MIN_BYTES:
                # Its delivery started at the later of: its send plus the base delay,
                # and the previous delivery (frames queue one after another).
                start = max(sent_at + min(self.delays), self.last_ack)
                if now - start > 1e-4:
                    self.rates.append(size / (now - start))
        self.last_ack = now
        self.credit.set()

    def _state_window_full(self):
        sent = [at for bulk, _, at in self.unacked if not bulk]
        if not sent:
            return False
        if len(sent) >= STATE_WINDOW_FRAMES:
            return True
        base = self.base_delay if math.isfinite(self.base_delay) else 0.0
        # A state frame behind bulk bytes waits for the link to carry them: that is
        # transmit time, not a queue at the client (a slow link keeps its state rate).
        bulk = sum(n for is_bulk, n, _ in self.unacked if is_bulk)
        drain = bulk / max(self.rates) if bulk and self.rates else 0.0
        return self._clock() - sent[0] > base + drain + STATE_QUEUE_S

    def _bulk_window_full(self):
        frames = sum(1 for bulk, _, _ in self.unacked if bulk)
        size = sum(n for bulk, n, _ in self.unacked if bulk)
        if frames >= BULK_WINDOW_FRAMES or size >= BULK_WINDOW_BYTES:
            return True
        if not frames or not self.rates:
            return False  # one bulk frame may always be in flight
        # The capacity is the fastest recent delivery (an idle link delivers slower
        # than its capacity only because less was sent, never faster).
        return (size + self.last_bulk) / max(self.rates) > BULK_QUEUE_S

    def retain(self, topics):
        # Resubscription must deliver an initial sample, while short-lived rate
        # timestamps survive toggles so they cannot burst the same LiDAR topic.
        self.sent = {k: v for k, v in self.sent.items() if k in topics}
        now = self._clock()
        self.sent_at = OrderedDict(
            (k, v) for k, v in self.sent_at.items() if k in topics or now - v < 0.05
        )

    async def configure(self, args):
        if (
            set(args) - {"enabled", "max_hz", "acknowledged", "state_frames"}
            or type(args.get("enabled")) is not bool
            or type(args.get("acknowledged", False)) is not bool
            or type(args.get("state_frames", False)) is not bool
        ):
            raise ValueError("stream requires enabled boolean and optional max_hz")
        hz = args.get("max_hz", self.max_hz)
        if type(hz) not in (float, int) or not math.isfinite(hz) or not 0 < hz <= 60:
            raise ValueError("stream max_hz must be greater than zero, up to 60")
        await self.pause()
        self.enabled, self.max_hz = args["enabled"], float(hz)
        self.acknowledged = args.get("acknowledged", False)
        self.state_frames = args.get("state_frames", False)
        self.unacked.clear()
        self.delays.clear()
        self.rates.clear()
        self.last_ack, self.last_bulk = -math.inf, 0
        self.base_delay = math.inf
        self.credit.set()
        return {
            "enabled": self.enabled,
            "max_hz": self.max_hz,
            "lidar_max_hz": 20.0,
            "state_frames": self.state_frames,
        }

    async def _send(self, payload, bulk):
        if self.acknowledged:
            self.unacked.append((bulk, len(payload), self._clock()))
            if bulk:
                self.last_bulk = len(payload)
        await asyncio.wait_for(self.connection.send(payload), self.send_timeout)

    async def _send_state_frame(self, samples, observation, state_hz):
        """One message with every state topic that changed since the last frame."""
        changed = {
            topic: sample
            for topic, sample in samples.items()
            if not is_bulk(topic, sample)
            and self.sent.get(topic) != (sample.get("sequence"), sample.get("error"))
        }
        if not changed:
            return 0
        if self.acknowledged and self._state_window_full():
            return 0  # the client is behind: the next frame carries these changes
        admitted, due = rate_gate(self.due.get(STATE_FRAME, -math.inf), self._clock(), 1 / state_hz)
        if not admitted:
            return 0
        self.due[STATE_FRAME] = due
        # "sent": server wall time (s), for the send -> receive latency of a client on this host.
        frame = {"v": 1, "event": "state", "samples": changed, "sent": time.time()}
        if "simulation" in observation:
            frame["simulation"] = observation["simulation"]
        payload = encode(frame)
        now = self._clock()
        for topic in changed:
            self.sent_at.pop(topic, None)
            self.sent_at[topic] = now
        while len(self.sent_at) > 64:
            self.sent_at.popitem(last=False)
        await self._send(payload, False)
        for topic, sample in changed.items():
            self.sent[topic] = (sample.get("sequence"), sample.get("error"))
        return len(payload)

    async def pause(self):
        self._paused = True
        if self.task:
            self.task.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await self.task
            self.task = None

    def resume(self):
        if self.enabled and self.task is None:
            self._paused = False
            self.task = asyncio.create_task(self._run())

    def _backpressured(self):
        transport = getattr(self.connection, "transport", None)
        return transport is not None and transport.get_write_buffer_size() > 0

    async def _run(self):
        stage, topic, payload_bytes = "start", None, 0
        stage_started = self._clock()
        try:
            # Python 3.10 wait_for can lose cancellation when its inner future
            # completes concurrently. The flag also stops the loop in that race.
            while not self._paused:
                if self.acknowledged and len(self.unacked) >= MAX_UNACKED:
                    # The client stopped acking: wait instead of flooding it.
                    self.credit.clear()
                    await self.credit.wait()
                    continue
                # Do not enqueue fresh frames behind an already congested
                # transport. The next observation will read the latest samples.
                if self._backpressured():
                    await self._sleep(0.01)
                    continue
                started = self._clock()
                stage, topic, payload_bytes = "observe", None, 0
                stage_started = self._clock()
                result = await asyncio.wait_for(self.observe(self.sent), self.timeout)
                observation = result["observation"]
                samples = observation.get("topics", {})
                info = result.get("info", {})
                hz = min(self.max_hz, info.get("max_hz", self.max_hz))
                state_hz = min(STATE_MAX_HZ, max(hz, info.get("state_max_hz", hz)))
                # Small state updates are sent before large camera/cloud frames.
                ordered = sorted(samples, key=lambda name: bool(samples[name].get("preview")))
                if self.acknowledged:
                    # State first, then bulk topics in least-recently-sent order
                    # (fair delivery inside the bulk window).
                    ordered.sort(
                        key=lambda name: (
                            is_bulk(name, samples[name]),
                            self.sent_at.get(name, -math.inf),
                        )
                    )
                if self.state_frames:
                    stage, topic = "state", None
                    stage_started = self._clock()
                    payload_bytes = await self._send_state_frame(samples, observation, state_hz)
                    await asyncio.sleep(0)
                for topic in ordered:
                    if self._paused:
                        return
                    if self._backpressured():
                        break
                    sample = samples[topic]
                    bulk = is_bulk(topic, sample)
                    if self.state_frames and not bulk:
                        continue  # sent in the state frame above
                    if self.acknowledged and bulk and self._bulk_window_full():
                        continue
                    if self.acknowledged and not bulk and self._state_window_full():
                        continue
                    identity = (sample.get("sequence"), sample.get("error"))
                    now = self._clock()
                    if is_lidar(topic, sample):
                        rate = min(hz, 20.0)
                    elif bulk:
                        rate = hz
                    else:
                        rate = state_hz
                    if self.sent.get(topic) == identity:
                        continue
                    admitted, due = rate_gate(self.due.get(topic, -math.inf), now, 1 / rate)
                    if not admitted:
                        continue
                    self.due[topic] = due
                    while len(self.due) > 64:
                        self.due.pop(next(iter(self.due)))
                    event = {"v": 1, "event": "sensor", "topic": topic, "sample": sample}
                    if "simulation" in observation:
                        event["simulation"] = observation["simulation"]
                    stage = "encode"
                    stage_started = self._clock()
                    payload = encode(event)
                    payload_bytes = len(payload)
                    # Record send admission before awaiting backpressure. A
                    # reconfigure cancelling drain cannot bypass the rate cap.
                    self.sent_at.pop(topic, None)
                    self.sent_at[topic] = self._clock()
                    while len(self.sent_at) > 64:
                        self.sent_at.popitem(last=False)
                    stage = "send"
                    stage_started = self._clock()
                    await self._send(payload, bulk)
                    self.sent[topic] = identity
                    await asyncio.sleep(0)  # Let pending RPC responses run between sensor frames.
                await self._sleep(
                    max(
                        0.001,
                        1 / (2 * max(self.max_hz, STATE_MAX_HZ)) - (self._clock() - started),
                    )
                )
        except asyncio.CancelledError:
            raise
        except ConnectionClosed:
            # Browser reloads and disconnects are normal stream termination.
            return
        except Exception:
            logger.exception(
                "sensor_stream_failed stage=%s topic=%s bytes=%d elapsed_ms=%.1f deadline_s=%.3f",
                stage,
                topic,
                payload_bytes,
                (self._clock() - stage_started) * 1000,
                self.send_timeout if stage == "send" else self.timeout,
            )
            # A failed stream must not silently leave an apparently healthy client.
            await self.connection.close(code=1011, reason="Sensor stream failed")


def parse_ack(args) -> int:
    """The frame count of a ``stream_ack`` (``{}``: one frame; ``{"frames": n}``)."""
    if not args:
        return 1
    frames = args.get("frames") if isinstance(args, dict) and set(args) == {"frames"} else None
    if type(frames) is not int or not 1 <= frames <= MAX_ACK_FRAMES:
        raise ValueError(f"stream_ack takes {{}} or {{'frames': 1..{MAX_ACK_FRAMES}}}")
    return frames
