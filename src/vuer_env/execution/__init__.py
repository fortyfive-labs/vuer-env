"""Env adapters, control wrappers, and vector execution."""

from .._exports import resolve as _resolve

_EXPORTS = {
    "AsyncFixedRate": ".rate:AsyncFixedRate",
    "AsyncFromSync": ".adapters:AsyncFromSync",
    "FixedRate": ".rate:FixedRate",
    "SubprocVecEnv": ".vector:SubprocVecEnv",
    "SyncFromAsync": ".adapters:SyncFromAsync",
    "SyncVecEnv": ".vector:SyncVecEnv",
    "VecEnv": ".vector:VecEnv",
    "make_vec": ".vector:make_vec",
    "perturb": ".perturb",
    "wrappers": ".wrappers",
}

__all__ = list(_EXPORTS)


def __getattr__(name):
    return _resolve(globals(), _EXPORTS, name)


def __dir__():
    return sorted(set(globals()) | _EXPORTS.keys())
