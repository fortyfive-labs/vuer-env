"""Bounded, binary-only MessagePack protocol. Never deserialize Python objects."""

import math

import msgpack

VERSION = 1
MAX_MESSAGE_BYTES = 1_048_576


class ProtocolError(ValueError):
    """Peer sent an invalid or unsupported message."""


class RemoteError(RuntimeError):
    """Server rejected a request without retrying it."""

    recoverable = False


class Rejected(RuntimeError):
    """Server-side: refuse one request but keep the session open.

    The server replies with ``recoverable: true``; the client raises
    ``RemoteError`` and stays connected.
    """


def plain(value):
    """Convert arrays, numpy scalars and tuples to MessagePack-safe plain data."""
    if isinstance(value, dict):
        return {str(key): plain(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [plain(item) for item in value]
    if value is None or type(value) in (bool, int, float, str, bytes):
        return value
    if hasattr(value, "tolist"):  # numpy arrays and scalars, without importing numpy
        return plain(value.tolist())
    return value


def _validate(value, depth=0):
    if depth > 24:
        raise ProtocolError("Message nesting exceeds limit")
    if value is None or type(value) in (bool, int, str, bytes):
        return
    if isinstance(value, float) and math.isfinite(value):
        return
    if isinstance(value, list):
        for item in value:
            _validate(item, depth + 1)
        return
    if isinstance(value, dict) and all(isinstance(key, str) for key in value):
        for item in value.values():
            _validate(item, depth + 1)
        return
    raise ProtocolError("Only finite MessagePack values and string map keys are supported")


def encode(value):
    _validate(value)
    try:
        data = msgpack.packb(value, use_bin_type=True)
    except (OverflowError, ValueError, TypeError) as exc:
        raise ProtocolError("Cannot encode message") from exc
    if len(data) > MAX_MESSAGE_BYTES:
        raise ProtocolError("Message exceeds size limit")
    return data


def decode(data):
    if not isinstance(data, bytes) or len(data) > MAX_MESSAGE_BYTES:
        raise ProtocolError("Expected a bounded binary MessagePack frame")
    try:
        value = msgpack.unpackb(data, raw=False, strict_map_key=True)
    except (ValueError, TypeError, msgpack.UnpackException) as exc:
        raise ProtocolError("Invalid MessagePack") from exc
    _validate(value)
    if not isinstance(value, dict) or type(value.get("v")) is not int or value["v"] != VERSION:
        raise ProtocolError("Unsupported protocol version")
    return value
