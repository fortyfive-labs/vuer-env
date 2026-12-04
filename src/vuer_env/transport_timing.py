"""Opt-in, bounded request timing diagnostics. Never record credentials or payloads."""

import asyncio
import json
import time
from collections import OrderedDict

from websockets.asyncio.server import ServerConnection
from websockets.frames import Frame, Opcode

from .protocol import decode


def _append(log_path, record):
    with open(log_path, "a") as output:
        output.write(json.dumps(record) + "\n")


def timed_connection(log_path):
    class TimedConnection(ServerConnection):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.timings = OrderedDict()

        def process_event(self, event):
            if isinstance(event, Frame) and event.opcode == Opcode.BINARY and event.fin:
                try:
                    request = decode(bytes(event.data))
                    if request.get("op") in ("ping", "head_status", "head_keepalive", "head_stop"):
                        self.timings[request["id"]] = {
                            "id": request["id"],
                            "op": request["op"],
                            "arrival_ns": time.monotonic_ns(),
                        }
                        while len(self.timings) > 32:
                            self.timings.popitem(last=False)
                except Exception:
                    pass  # Diagnostics never change protocol validation.
            super().process_event(event)

        async def recv(self, *args, **kwargs):
            message = await super().recv(*args, **kwargs)
            try:
                record = self.timings.get(decode(message).get("id"))
                if record is not None:
                    record["receive_ns"] = time.monotonic_ns()
            except Exception:
                pass
            return message

        async def send(self, message, *args, **kwargs):
            record = None
            try:
                response = decode(message)
                record = self.timings.pop(response.get("id"), None)
            except Exception:
                pass
            started = time.monotonic_ns()
            await super().send(message, *args, **kwargs)
            if record is not None:
                record.update(send_start_ns=started, send_end_ns=time.monotonic_ns())
                record["connection"] = str(self.id)
                try:
                    await asyncio.to_thread(_append, log_path, record)
                except OSError:
                    pass

    return TimedConnection
