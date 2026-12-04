"""Synchronous and asynchronous clients for remote environments."""

from .._exports import resolve as _resolve

_EXPORTS = {
    "AsyncRobotEnv": ".client:AsyncRobotEnv",
    "ControlSession": ".sync:ControlSession",
    "RobotEnv": ".sync:RobotEnv",
    "aio": ".aio",
    "make": ".core._factory:make",
    "protocol": ".protocol",
}

__all__ = list(_EXPORTS)


def __getattr__(name):
    return _resolve(globals(), _EXPORTS, name)


def __dir__():
    return sorted(set(globals()) | _EXPORTS.keys())
