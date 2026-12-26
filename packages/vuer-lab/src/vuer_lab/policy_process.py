"""Run a policy apart from the simulation and the verifier, in its own process.

Only data crosses between the two: numbers, strings, arrays, lists and dicts, in
the format that ``vuer_env`` uses for remote environments. Nothing the policy
sends can run code in the scorer.

When the scorer is root on Linux, the policy runs as a user without rights.
Otherwise it is only kept out of the scorer's memory.
"""

import math
import os
import shutil
import signal
import socket
import struct
import subprocess
import sys
import tempfile
import time
import traceback
import warnings
from functools import cache
from pathlib import Path

from vuer_env.protocol import MAX_MESSAGE_BYTES, VERSION, decode, encode, plain

_SIZE = struct.Struct("<I")
_TEXT = 2000  # how much of the policy's own words an error repeats
# Everything else in the environment, such as a token, stays with the scorer.
_ENV = (
    "PATH", "LD_LIBRARY_PATH", "LANG", "LC_ALL", "PYTHONWARNINGS",
    "CUDA_VISIBLE_DEVICES", "MUJOCO_GL", "OMP_NUM_THREADS",
)  # fmt: skip


class PolicyError(RuntimeError):
    """The policy failed: it raised, ended, was too slow or sent something invalid."""


class PolicyProcess:
    """Use as ``with PolicyProcess("policy.py") as policy: action = policy(observation)``.

    The file defines ``Policy``. It is built as ``Policy(**inputs)`` and then called
    with one observation at a time. A ``Path`` in ``inputs`` is a file: the policy
    gets a copy and receives the path of that copy. A ``mujoco.MjModel`` arrives as a
    copy of the model. Other inputs arrive as data.

    ``load_s`` limits the time to import and build the policy, ``answer_s`` the time
    for each action. ``user`` is the numeric ID that the policy gets when the scorer
    is root. All programs of that user are ended with the policy, so give policies
    that run at the same time different ones.

    Each ``with`` starts a new process, so one object can serve many episodes.
    """

    def __init__(self, file, *, inputs=None, load_s=60.0, answer_s=20.0, user=10001):
        if os.name != "posix":
            raise RuntimeError(
                "PolicyProcess needs Linux or macOS. On Windows, use WSL or a container"
            )
        inputs = dict(inputs or {})
        if not all(isinstance(key, str) and key.isidentifier() for key in inputs):
            raise ValueError("inputs must be named like the arguments of Policy")
        for name, seconds in (("load_s", load_s), ("answer_s", answer_s)):
            if not math.isfinite(seconds) or seconds <= 0:
                raise ValueError(f"{name} must be positive and finite")
        if type(user) is not int or user < 1:
            raise ValueError("user must be a numeric user ID other than root's")
        self.file = Path(file)
        self.inputs = inputs
        self.load_s, self.answer_s, self.user = load_s, answer_s, user
        self._folder = self._process = self._socket = self._output = None

    def __enter__(self):
        if self._folder is not None:
            raise RuntimeError("This policy is already running")
        if str(self.file).split(":")[0] in ("nop", "oracle") and not self.file.exists():
            raise ValueError(
                f"Use policy_for(env, {str(self.file)!r}) to run this agent"
            )
        self._root = _separate_user()
        if self._root and _programs(self.user):
            raise RuntimeError(
                f"User {self.user} already runs programs. Pass another ID as user="
            )
        self._folder = Path(tempfile.mkdtemp(prefix="policy-"))
        try:
            self._start()
            try:
                self._ask(None, self.load_s)
            except PolicyError as error:  # the policy's code has not run yet
                raise RuntimeError(self._cannot_start(error)) from error
            self._ask(self._given, self.load_s)
        except BaseException:
            self.close()
            raise
        return self

    def __call__(self, observation):
        if self._socket is None:
            raise RuntimeError("The policy is not running. Use it in a with block")
        try:
            return self._ask({"observation": observation}, self.answer_s).get("action")
        except PolicyError:
            self.close()  # a late answer must not be taken for the next one
            raise

    def __exit__(self, *_):
        self.close()

    def _start(self):
        folder, home = self._folder, self._folder / "home"
        home.mkdir()
        _copy(self.file, folder / "policy.py")
        self._given = {"inputs": {}, "files": {}, "models": {}}
        for key, value in self.inputs.items():
            kind = "models" if _is_mujoco_model(value) else "files"
            if kind == "files" and not isinstance(value, Path):
                self._given["inputs"][key] = value
                continue
            name = value.name if kind == "files" else "model.mjb"
            copy = folder / "inputs" / key / name
            copy.parent.mkdir(parents=True)
            if kind == "files":
                _copy(value, copy)
            else:
                import mujoco

                mujoco.mj_saveModel(value, str(copy), None)
            self._given[kind][key] = str(copy)
        who, limited = {}, ""
        if self._root:
            for path in (folder, *folder.rglob("*")):
                path.chmod(0o755 if path.is_dir() else 0o644)
            os.chown(home, self.user, self.user)
            who = {"user": self.user, "group": self.user, "extra_groups": []}
            limited = "limited"
        env = {key: os.environ[key] for key in _ENV if key in os.environ}
        env |= {"HOME": str(home), "TMPDIR": str(home), "PYTHONDONTWRITEBYTECODE": "1"}
        if paths := os.environ.get("PYTHONPATH"):
            env["PYTHONPATH"] = os.pathsep.join(
                map(os.path.abspath, paths.split(os.pathsep))
            )
        self._output = tempfile.TemporaryFile()
        self._socket, theirs = socket.socketpair()
        with theirs:
            try:
                self._process = subprocess.Popen(
                    [sys.executable, "-P", __file__, str(theirs.fileno()), limited],
                    cwd=folder, env=env, pass_fds=[theirs.fileno()], start_new_session=True,
                    stdin=subprocess.DEVNULL, stdout=self._output, stderr=self._output, **who,
                )  # fmt: skip
            except OSError as error:
                raise RuntimeError(self._cannot_start(error)) from error

    def _cannot_start(self, error):
        text = f"Cannot start a process for the policy: {error}"
        if self._root:
            text += (
                f"\nUser {self.user} must be able to open Python, its packages "
                f"and {tempfile.gettempdir()}"
            )
        return text

    def _ask(self, message, seconds):
        # Encoded before anything is sent: data that cannot cross is the caller's mistake.
        frame = b"" if message is None else _frame(message)
        deadline = time.monotonic() + seconds
        try:
            self._socket.settimeout(seconds)
            self._socket.sendall(frame)
            (size,) = _SIZE.unpack(self._receive(_SIZE.size, deadline))
            if size > MAX_MESSAGE_BYTES:
                raise PolicyError("The policy sent too much")
            data = self._receive(size, deadline)
        except TimeoutError:
            raise PolicyError(f"The policy took longer than {seconds:g} s") from None
        except (EOFError, ConnectionError):
            raise PolicyError(self._ending()) from None
        try:
            answer = decode(data, arrays=True)
        except Exception as error:  # whatever it sent, it is the policy's fault
            raise PolicyError(f"The policy sent something invalid: {error}") from error
        if "error" in answer:
            raise PolicyError(
                f"The policy raised an error\n{str(answer['error'])[-_TEXT:]}"
            )
        return answer

    def _receive(self, size, deadline):
        data = bytearray()
        while len(data) < size:
            # One deadline for the whole answer, also when it arrives byte by byte.
            left = deadline - time.monotonic()
            if left <= 0:
                raise TimeoutError
            self._socket.settimeout(left)
            part = self._socket.recv(min(size - len(data), 1 << 20))
            if not part:
                raise EOFError
            data += part
        return bytes(data)

    def _ending(self):
        try:
            code = self._process.wait(1)
        except subprocess.TimeoutExpired:
            return "The policy closed its connection"
        self._output.seek(max(0, self._output.seek(0, os.SEEK_END) - _TEXT))
        said = self._output.read().decode(errors="replace").strip()
        how = f"signal {-code}" if code < 0 else f"exit code {code}"
        return f"The policy's process ended with {how}" + (f"\n{said}" if said else "")

    def close(self):
        """End the policy, and everything its user still runs when the scorer is root."""
        folder, self._folder = self._folder, None
        if folder is None:
            return
        try:
            if self._process is not None:
                try:
                    os.killpg(self._process.pid, signal.SIGKILL)
                except (ProcessLookupError, PermissionError):
                    pass  # nothing is left of its process group
                if self._root:
                    _end_all(self.user)
                self._process.wait()
        finally:
            for item in (self._socket, self._output):
                if item is not None:
                    item.close()
            self._process = self._socket = self._output = None
            shutil.rmtree(folder, ignore_errors=True)


def _separate_user():
    if sys.platform == "linux" and os.geteuid() == 0:
        return True
    _warn_same_user()
    return False


@cache
def _warn_same_user():
    warnings.warn(
        "The policy runs as your own user. It is only kept out of the scorer's memory: "
        "it can read and change your files and leave programs running. "
        "To score a policy you do not trust, run the scorer as root in a Linux container.",
        stacklevel=4,
    )


def _is_mujoco_model(value):
    kind = type(value)  # looked up by name, because mujoco is optional
    return kind.__name__ == "MjModel" and kind.__module__.startswith("mujoco")


def _copy(source, target):
    # The scorer may read more than the policy. A link could name a file of the scorer.
    if source.is_symlink():
        raise ValueError(f"{source} is a link. Pass the file it points to")
    if not source.is_file():
        raise FileNotFoundError(f"Expected a file at {source}")
    shutil.copyfile(source, target)


def _programs(user):
    """The process IDs of everything this user runs."""
    found = []
    for folder in Path("/proc").iterdir():
        if folder.name.isdigit():
            try:
                lines = (folder / "status").read_text(errors="replace").splitlines()
            except OSError:
                continue  # it has just ended
            status = dict(line.split(":\t", 1) for line in lines if ":\t" in line)
            ended = status.get("State", "X").startswith(("Z", "X"))
            if not ended and str(user) in status["Uid"].split():
                found.append(int(folder.name))
    return found


# One kill(-1) reaches everything the user runs at once. Going through a list would miss
# a program that keeps starting itself again. This process takes the user's rights to
# send signals and nothing more, and a real ID of its own, so the user cannot stop it.
_KILL = """
import os, sys
user, spare = map(int, sys.argv[1:])
os.setresuid(spare, user, 0)
try:
    os.kill(-1, 9)
except ProcessLookupError:
    pass  # nothing is left, as when the scorer is the first process of a container
"""


def _end_all(user, seconds=10.0):
    """End everything the user runs, also what left the policy's process group."""
    spare = next(i for i in range(64999, 1, -1) if i != user and not _programs(i))
    subprocess.run(
        [sys.executable, "-I", "-S", "-c", _KILL, str(user), str(spare)],
        cwd="/",
        stdin=subprocess.DEVNULL,
        check=True,
    )
    deadline = time.monotonic() + seconds
    while _programs(user):  # they have the signal, and end as soon as they can
        if time.monotonic() > deadline:
            raise RuntimeError(f"User {user} still runs programs that cannot be ended")
        time.sleep(0.001)


def _frame(message):
    data = encode({"v": VERSION, **plain(message, arrays=True)}, arrays=True)
    return _SIZE.pack(len(data)) + data


# The policy's side. Everything below runs in the policy's process.


def _give_up_rights():
    import resource

    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    if sys.platform != "linux":
        return
    import ctypes

    prctl = ctypes.CDLL(None).prctl
    no_new_privileges = 38  # programs such as sudo cannot give rights back
    if prctl(no_new_privileges, 1, 0, 0, 0) != 0:
        raise OSError("Cannot give up the right to gain privileges")
    parent_death_signal = 1  # a scorer that is killed cannot end its policy
    if prctl(parent_death_signal, signal.SIGKILL, 0, 0, 0) != 0:
        raise OSError("Cannot end together with the scorer")


def _limit(kind, most):
    import resource

    _, hard = resource.getrlimit(kind)
    most = most if hard == resource.RLIM_INFINITY else min(most, hard)
    resource.setrlimit(kind, (most, most))


def _serve(link):
    import numpy  # noqa: F401  fails here if this user cannot open the packages

    link.sendall(_frame({"ready": True}))
    source = link.makefile("rb")

    def receive():
        head = source.read(_SIZE.size)
        if len(head) < _SIZE.size:
            raise SystemExit  # the scorer is done
        return decode(source.read(*_SIZE.unpack(head)), arrays=True)

    try:
        start = receive()
        sys.path.insert(0, os.getcwd())
        from policy import Policy

        given = start["inputs"]
        given |= {key: Path(path) for key, path in start["files"].items()}
        if start["models"]:
            from mujoco import MjModel

            for key, path in start["models"].items():
                given[key] = MjModel.from_binary_path(path)
        policy = Policy(**given)
        link.sendall(_frame({"ready": True}))
        while True:
            link.sendall(_frame({"action": policy(receive()["observation"])}))
    except Exception:
        link.sendall(_frame({"error": traceback.format_exc()[-_TEXT:]}))


def _main():
    import resource

    link = socket.socket(fileno=int(sys.argv[1]))
    link.set_inheritable(False)
    _give_up_rights()
    if sys.argv[2] == "limited":
        _limit(resource.RLIMIT_NPROC, 1024)  # threads count too
        _limit(resource.RLIMIT_FSIZE, 1 << 28)
    _serve(link)


if __name__ == "__main__":
    _main()
