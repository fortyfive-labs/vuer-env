"""Bounded, binary-only MessagePack protocol. Never deserialize Python objects.

A peer that advertises ``"arrays": ARRAYS`` can also carry numeric numpy arrays as
MessagePack extension type ``ARRAY_EXT``: a little-endian dtype string, the
shape and the raw C-order bytes. Both sides opt in per connection; without that,
frames are plain data, at most ``MAX_MESSAGE_BYTES``.
"""

import math
import struct

import msgpack

VERSION = 1
MAX_MESSAGE_BYTES = 1_048_576
# Frames that may carry binary arrays (camera images), after both sides opt in.
MAX_ARRAY_MESSAGE_BYTES = 64 * 1_048_576
ARRAYS = 1  # version of the binary array encoding
ARRAY_EXT = 1  # MessagePack extension type code of one array
MAX_ARRAY_DIMS = 32

_DTYPES = frozenset(
    ("|b1", "|i1", "|u1", "<i2", "<u2", "<i4", "<u4", "<i8", "<u8", "<f2", "<f4", "<f8")
)
_HEAD = struct.Struct("<B")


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


def _is_array(value):
    kind = type(value)
    return kind.__name__ == "ndarray" and kind.__module__ == "numpy"


def plain(value, *, arrays=False):
    """Convert arrays, numpy scalars and tuples to MessagePack-safe plain data.

    With ``arrays=True``, numeric arrays with at least one dimension stay arrays,
    for ``encode(..., arrays=True)``.
    """
    if isinstance(value, dict):
        return {str(key): plain(item, arrays=arrays) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [plain(item, arrays=arrays) for item in value]
    if value is None or type(value) in (bool, int, float, str, bytes):
        return value
    if arrays and _is_array(value) and value.ndim and value.dtype.kind in "biuf":
        return value
    if hasattr(value, "tolist"):  # numpy arrays and scalars, without importing numpy
        return plain(value.tolist(), arrays=arrays)
    return value


def _check_array(value):
    import numpy as np  # already loaded: value is a numpy array

    if value.dtype.newbyteorder("<").str not in _DTYPES or value.ndim > MAX_ARRAY_DIMS:
        raise ProtocolError("Unsupported array dtype or rank")
    if value.dtype.kind == "f" and not np.isfinite(value).all():
        raise ProtocolError("Only finite MessagePack values and string map keys are supported")


def _validate(value, depth=0, arrays=False):
    if depth > 24:
        raise ProtocolError("Message nesting exceeds limit")
    if value is None or type(value) in (bool, int, str, bytes):
        return
    if isinstance(value, float) and math.isfinite(value):
        return
    if isinstance(value, list):
        for item in value:
            _validate(item, depth + 1, arrays)
        return
    if isinstance(value, dict) and all(isinstance(key, str) for key in value):
        for item in value.values():
            _validate(item, depth + 1, arrays)
        return
    if arrays and _is_array(value):
        _check_array(value)
        return
    raise ProtocolError("Only finite MessagePack values and string map keys are supported")


def _pack_array(value):
    if not _is_array(value):
        raise TypeError(f"Cannot encode {type(value).__name__}")
    import numpy as np

    dtype = value.dtype.newbyteorder("<")
    data = np.ascontiguousarray(value, dtype=dtype)
    name = dtype.str.encode("ascii")
    head = (
        _HEAD.pack(len(name))
        + name
        + _HEAD.pack(data.ndim)
        + struct.pack(f"<{data.ndim}Q", *data.shape)
    )
    return msgpack.ExtType(ARRAY_EXT, head + data.tobytes())


def _unpack_array(code, payload):
    if code != ARRAY_EXT:
        raise ProtocolError("Unknown MessagePack extension")
    import numpy as np

    try:
        size = payload[0]
        name = payload[1 : 1 + size].decode("ascii")
        ndim = payload[1 + size]
    except (IndexError, UnicodeDecodeError) as exc:
        raise ProtocolError("Invalid array") from exc
    start = 2 + size + 8 * ndim
    if name not in _DTYPES or ndim > MAX_ARRAY_DIMS or len(payload) < start:
        raise ProtocolError("Invalid array")
    shape = struct.unpack_from(f"<{ndim}Q", payload, 2 + size)
    dtype = np.dtype(name)
    if len(payload) - start != math.prod(shape) * dtype.itemsize:
        raise ProtocolError("Array data does not match its shape")
    # A writable copy, like the arrays that the other transports return.
    return np.frombuffer(payload, dtype=dtype, offset=start).reshape(shape).copy()


def encode(value, *, arrays=False):
    """Pack one frame. ``arrays=True`` packs numpy arrays as binary extensions."""
    _validate(value, arrays=arrays)
    try:
        data = msgpack.packb(
            value, use_bin_type=True, default=_pack_array if arrays else None
        )
    except (OverflowError, ValueError, TypeError) as exc:
        raise ProtocolError("Cannot encode message") from exc
    if len(data) > (MAX_ARRAY_MESSAGE_BYTES if arrays else MAX_MESSAGE_BYTES):
        raise ProtocolError("Message exceeds size limit")
    return data


def decode(data, *, arrays=False):
    """Unpack one frame. ``arrays=True`` accepts binary arrays and larger frames."""
    limit = MAX_ARRAY_MESSAGE_BYTES if arrays else MAX_MESSAGE_BYTES
    if not isinstance(data, bytes) or len(data) > limit:
        raise ProtocolError("Expected a bounded binary MessagePack frame")
    try:
        if arrays:
            value = msgpack.unpackb(
                data, raw=False, strict_map_key=True, ext_hook=_unpack_array
            )
        else:
            value = msgpack.unpackb(data, raw=False, strict_map_key=True)
    except (ValueError, TypeError, msgpack.UnpackException) as exc:
        raise ProtocolError("Invalid MessagePack") from exc
    _validate(value, arrays=arrays)
    if not isinstance(value, dict) or type(value.get("v")) is not int or value["v"] != VERSION:
        raise ProtocolError("Unsupported protocol version")
    return value
