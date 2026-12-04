"""Environment contracts and entry points for simulators and real robots.

See ``vuer_env.core``, ``vuer_env.transport``, and ``vuer_env.execution``
for imports grouped by use case.
"""

from typing import TYPE_CHECKING as _TYPE_CHECKING

from ._exports import resolve as _resolve

if _TYPE_CHECKING:
    from . import registry, spaces
    from .adapters import AsyncFromSync, SyncFromAsync
    from .client import AsyncRobotEnv
    from .core._factory import make
    from .interface import (
        Actions,
        AsyncEnv,
        Camera,
        Env,
        EnvConfig,
        EnvSpec,
        Imu,
        Lidar,
        Observations,
        Reset,
        describe_env,
    )
    from .rate import AsyncFixedRate, FixedRate
    from .registry import register
    from .sync import ControlSession, RobotEnv
    from .vector import SyncVecEnv, VecEnv, make_vec


_EXPORTS = {
    "Actions": ".interface:Actions",
    "AsyncEnv": ".interface:AsyncEnv",
    "AsyncFixedRate": ".rate:AsyncFixedRate",
    "AsyncFromSync": ".adapters:AsyncFromSync",
    "AsyncRobotEnv": ".client:AsyncRobotEnv",
    "Camera": ".interface:Camera",
    "ControlSession": ".sync:ControlSession",
    "Env": ".interface:Env",
    "EnvConfig": ".interface:EnvConfig",
    "EnvSpec": ".interface:EnvSpec",
    "FixedRate": ".rate:FixedRate",
    "Imu": ".interface:Imu",
    "Lidar": ".interface:Lidar",
    "Observations": ".interface:Observations",
    "Reset": ".interface:Reset",
    "RobotEnv": ".sync:RobotEnv",
    "SyncFromAsync": ".adapters:SyncFromAsync",
    "SyncVecEnv": ".vector:SyncVecEnv",
    "VecEnv": ".vector:VecEnv",
    "describe_env": ".interface:describe_env",
    "make": ".core._factory:make",
    "make_vec": ".vector:make_vec",
    "register": ".registry:register",
    "registry": ".registry",
    "spaces": ".spaces",
}

__all__ = list(_EXPORTS)


def __getattr__(name):
    return _resolve(globals(), _EXPORTS, name)


def __dir__():
    return sorted(set(globals()) | _EXPORTS.keys())
