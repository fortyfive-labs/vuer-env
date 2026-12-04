"""vuer_env: a gym-like env core shared by simulators and real robots.

* ``Env`` / ``AsyncEnv``: the interface (``reset``, ``step``, ``close``,
  ``spec``, ``action_space``, ``observation_space``).
* ``spaces``: action and observation spaces that describe themselves as data.
* ``registry``: env ids. Packages add ids through the ``vuer_env.envs``
  entry-point group.
* ``adapters``: ``AsyncFromSync`` and ``SyncFromAsync``.
* ``make`` (sync) and ``vuer_env.aio.make`` (async): build an env by id, or
  connect to a remote env server over MessagePack WebSockets.
* ``wrappers`` and ``controller``: layers over any env.
* ``highlevel``: ``JointTargetEnv``, the high-level env that policies use.
* ``vector``: ``VecEnv`` and ``make_vec``: ``num_envs`` high-level envs in
  lockstep for training (``SyncVecEnv``, ``SubprocVecEnv``, native GPU envs).
* ``perturb``: ``Perturb``, seeded noise on high-level data (domain randomization).

The core imports no robot SDK and no simulator; backends live in other packages.
"""

from . import registry, spaces
from .adapters import AsyncFromSync, SyncFromAsync
from .client import AsyncRobotEnv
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
from .sync import ControlSession, RobotEnv, make
from .vector import SyncVecEnv, VecEnv, make_vec

__all__ = [
    "Actions",
    "AsyncEnv",
    "AsyncFixedRate",
    "AsyncFromSync",
    "AsyncRobotEnv",
    "Camera",
    "ControlSession",
    "Env",
    "EnvConfig",
    "EnvSpec",
    "FixedRate",
    "Imu",
    "Lidar",
    "Observations",
    "Reset",
    "RobotEnv",
    "SyncFromAsync",
    "SyncVecEnv",
    "VecEnv",
    "describe_env",
    "make",
    "make_vec",
    "register",
    "registry",
    "spaces",
]
