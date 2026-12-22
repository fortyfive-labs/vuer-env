"""Building blocks of the shared-memory transport (Linux only).

Requests and replies are the MessagePack frames of the WebSocket protocol,
each preceded by its length on a Unix stream socket. The arrays of an
observation do not travel in the frame. The server writes them into a memfd,
maps it read-write, then seals it against shrinking, growing and new writable
mappings. It passes the memfd to the client once, with the ``describe`` reply.
The client can only map it read-only. Each ``Box`` in the observation space
has a fixed place in that buffer, computed by both sides from the described
space (:class:`Layout`). In the frame its value is ``None``.
"""

import array
import ctypes
import ctypes.util
import errno
import fcntl
import math
import mmap
import os
import socket
import struct
import sys

import numpy as np

from ..protocol import MAX_MESSAGE_BYTES, ProtocolError, decode, encode
from ..spaces import Box, Dict

SCHEME = "shm://"
LAYOUT_VERSION = 1
ALIGN = 64

_HEADER = struct.Struct("!I")
_MFD_CLOEXEC, _MFD_ALLOW_SEALING = 0x0001, 0x0002
_F_ADD_SEALS, _F_GET_SEALS = 1033, 1034
F_SEAL_SHRINK, F_SEAL_GROW, F_SEAL_FUTURE_WRITE = 0x02, 0x04, 0x10


def socket_path(target):
    """The absolute socket path in ``shm:///path/to/socket``."""
    if not isinstance(target, str) or not target.startswith(SCHEME):
        raise ValueError(f"{target!r} is not a {SCHEME} target")
    path = target[len(SCHEME) :]
    if not path.startswith("/") or "\0" in path:
        raise ValueError(
            f"A {SCHEME} target names an absolute socket path, such as shm:///run/vuer-env/sim.sock"
        )
    return path


def require_linux():
    if not sys.platform.startswith("linux"):
        raise OSError("The shared-memory transport needs Linux (memfd and SCM_RIGHTS)")


def _memfd_create(name):
    create = getattr(os, "memfd_create", None)
    if create is not None:
        return create(name, _MFD_CLOEXEC | _MFD_ALLOW_SEALING)
    # Some Python builds lack os.memfd_create; glibc >= 2.27 has the call.
    libc = ctypes.CDLL(ctypes.util.find_library("c"), use_errno=True)
    fd = libc.memfd_create(name.encode(), _MFD_CLOEXEC | _MFD_ALLOW_SEALING)
    if fd < 0:
        code = ctypes.get_errno()
        raise OSError(code, os.strerror(code))
    return fd


class SealedBuffer:
    """Server side: a memfd mapped read-write here and sealed for everyone else.

    ``write_sealed`` is False on kernels older than 5.1, which lack
    ``F_SEAL_FUTURE_WRITE``. The client could then map the buffer writable.
    """

    def __init__(self, size):
        self.size = max(int(size), 1)
        self.fd = _memfd_create("vuer-env-observation")
        try:
            os.ftruncate(self.fd, self.size)
            self.map = mmap.mmap(
                self.fd, self.size, mmap.MAP_SHARED, mmap.PROT_READ | mmap.PROT_WRITE
            )
            try:
                fcntl.fcntl(
                    self.fd, _F_ADD_SEALS, F_SEAL_SHRINK | F_SEAL_GROW | F_SEAL_FUTURE_WRITE
                )
                self.write_sealed = True
            except OSError as error:
                if error.errno != errno.EINVAL:
                    raise
                fcntl.fcntl(self.fd, _F_ADD_SEALS, F_SEAL_SHRINK | F_SEAL_GROW)
                self.write_sealed = False
        except BaseException:
            os.close(self.fd)
            raise

    def close(self):
        if self.fd < 0:
            return
        self.map.close()
        os.close(self.fd)
        self.fd = -1


def map_read_only(fd, size):
    """Client side: map the server's buffer read-only after checking its seals."""
    try:
        seals = fcntl.fcntl(fd, _F_GET_SEALS)
        if not seals & F_SEAL_SHRINK:
            raise ProtocolError("The observation buffer is not sealed against shrinking")
        if os.fstat(fd).st_size < size:
            raise ProtocolError("The observation buffer is smaller than its layout")
        return mmap.mmap(fd, max(size, 1), mmap.MAP_SHARED, mmap.PROT_READ), seals
    finally:
        os.close(fd)


class Layout:
    """Where each ``Box`` of an observation space lives in the shared buffer.

    Leaves are placed in space order, each at a 64-byte boundary. Server and
    client compute the same layout from the same space description.
    """

    def __init__(self, space):
        self.fields = {}
        self._branches = set()
        offset = 0

        def place(node, path):
            nonlocal offset
            if isinstance(node, Box):
                nbytes = int(np.prod(node.shape, dtype=np.int64)) * node.dtype.itemsize
                self.fields[path] = (offset, node.shape, node.dtype)
                offset = -(-(offset + nbytes) // ALIGN) * ALIGN
            elif isinstance(node, Dict):
                self._branches.add(path)
                for key, child in node.items():
                    place(child, path + (key,))

        if space is not None:
            place(space, ())
        self.size = offset

    def write(self, buffer, observation, path=()):
        """Copy the arrays of ``observation`` into ``buffer``; return the rest for the frame."""
        field = self.fields.get(path)
        if field is not None:
            offset, shape, dtype = field
            name = "/".join(path) or "observation"
            try:
                value = np.asarray(observation, dtype=dtype)
            except (TypeError, ValueError) as error:
                raise ProtocolError(f"{name} is not an array of {dtype}") from error
            if value.shape != shape:
                raise ProtocolError(f"{name} has shape {value.shape}; its space says {shape}")
            if value.dtype.kind in "fc" and not np.isfinite(value).all():
                raise ProtocolError(f"{name} holds values that are not finite")
            np.copyto(np.ndarray(shape, dtype, buffer, offset), value)
            return None
        if path in self._branches and isinstance(observation, dict):
            return {
                key: self.write(buffer, item, path + (str(key),))
                for key, item in observation.items()
            }
        return observation

    def read(self, buffer, observation, *, copy, path=()):
        """Rebuild an observation from its frame part and the shared buffer."""
        field = self.fields.get(path)
        if field is not None and observation is None:
            offset, shape, dtype = field
            # frombuffer keeps an exported buffer alive. A raw ndarray can
            # outlive a closed mmap and leave a dangling data pointer.
            view = np.frombuffer(
                buffer, dtype=dtype, count=math.prod(shape), offset=offset
            ).reshape(shape)
            return view.copy() if copy else view
        if path in self._branches and isinstance(observation, dict):
            return {
                key: self.read(buffer, item, copy=copy, path=path + (key,))
                for key, item in observation.items()
            }
        return observation


def _pack(value):
    data = encode(value)
    return _HEADER.pack(len(data)) + data


def _length(header):
    (length,) = _HEADER.unpack(header)
    if length > MAX_MESSAGE_BYTES:
        raise ProtocolError("Message exceeds size limit")
    return length


def _take_fds(ancillary, limit):
    fds = []
    for level, kind, data in ancillary:
        if level == socket.SOL_SOCKET and kind == socket.SCM_RIGHTS:
            received = array.array("i")
            received.frombytes(data[: len(data) - len(data) % received.itemsize])
            fds.extend(received)
    if len(fds) > limit:
        for fd in fds:
            os.close(fd)
        raise ProtocolError("Unexpected file descriptors")
    return fds


def send(sock, value, fds=()):
    """Blocking: send one frame, passing ``fds`` with its first byte."""
    data = _pack(value)
    if fds:
        sent = sock.sendmsg(
            [data], [(socket.SOL_SOCKET, socket.SCM_RIGHTS, array.array("i", fds))]
        )
        data = data[sent:]
    if data:
        sock.sendall(data)


def _recv_exact(sock, size):
    chunks, remaining = [], size
    while remaining:
        chunk = sock.recv(remaining)
        if not chunk:
            raise ConnectionError("Connection closed")
        chunks.append(chunk)
        remaining -= len(chunk)
    return b"".join(chunks)


def recv(sock, *, max_fds=0):
    """Blocking: one frame and the file descriptors sent with it."""
    header, ancillary, _, _ = sock.recvmsg(
        _HEADER.size, socket.CMSG_SPACE(max(max_fds, 1) * array.array("i").itemsize)
    )
    fds = _take_fds(ancillary, max_fds)
    try:
        if not header:
            raise ConnectionError("Connection closed")
        header += _recv_exact(sock, _HEADER.size - len(header))
        return decode(_recv_exact(sock, _length(header))), fds
    except BaseException:
        for fd in fds:
            os.close(fd)
        raise


async def _writable(loop, sock):
    ready = loop.create_future()
    loop.add_writer(sock.fileno(), lambda: ready.done() or ready.set_result(None))
    try:
        await ready
    finally:
        loop.remove_writer(sock.fileno())


async def send_async(loop, sock, value, fds=()):
    """Non-blocking socket: send one frame, passing ``fds`` with its first byte."""
    data = _pack(value)
    if fds:
        while True:
            try:
                sent = sock.sendmsg(
                    [data], [(socket.SOL_SOCKET, socket.SCM_RIGHTS, array.array("i", fds))]
                )
                break
            except BlockingIOError:
                await _writable(loop, sock)
        data = data[sent:]
    if data:
        await loop.sock_sendall(sock, data)


async def _recv_exact_async(loop, sock, size):
    chunks, remaining = [], size
    while remaining:
        chunk = await loop.sock_recv(sock, remaining)
        if not chunk:
            raise ConnectionError("Connection closed")
        chunks.append(chunk)
        remaining -= len(chunk)
    return b"".join(chunks)


async def recv_async(loop, sock):
    """Non-blocking socket: one frame. File descriptors are not accepted here."""
    header = await _recv_exact_async(loop, sock, _HEADER.size)
    return decode(await _recv_exact_async(loop, sock, _length(header)))
