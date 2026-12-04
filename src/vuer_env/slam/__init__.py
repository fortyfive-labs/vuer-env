"""SLAM as a wrapper: one ``Slam`` interface, two implementations.

=========  ==============================  ==========================================
key        class                           pose / map
=========  ==============================  ==========================================
``dummy``  ``vuer_env.slam.DummySlam``     a pose source (ground truth, odometry) /
                                           a static grid or scans at that pose
``lidar``  ``vuer_env.slam.LidarSlam``     live LiDAR SLAM (lidar-slam) / its grid
=========  ==============================  ==========================================

``make_slam(kind, env, **options)`` builds either one; ``unavailable_reason(kind)``
says why one cannot run here. ``vuer_env.slam.batched`` is the batched
``DummySlam`` core for GPU training (torch; imports nothing else of vuer_env), and
``VecDummySlam`` (``vuer_env.slam.vec``) wraps a ``VecEnv`` with it.
"""

from __future__ import annotations

import importlib

from .base import (
    DRIVE_MODES,
    NAV_KEYS,
    NAV_STATUSES,
    POSITION_TOLERANCE_M,
    SLAM_METHODS,
    SLAM_MUTATING,
    TERMINAL,
    YAW_TOLERANCE_RAD,
    Slam,
    SlamCapabilities,
    SlamConfig,
    nav_space,
    parse_goal,
)
from .dummy import DummySlam, DummySlamConfig, StaticGrid

SLAMS = {
    "dummy": ("vuer_env.slam.dummy", "DummySlam", "DummySlamConfig"),
    "lidar": ("vuer_env.slam.lidar", "LidarSlam", "LidarSlamConfig"),
}


def slam_class(kind: str) -> type[Slam]:
    """The ``Slam`` class of a registry key."""
    if kind not in SLAMS:
        raise ValueError(f"slam must be one of {sorted(SLAMS)}, not {kind!r}")
    module, name, _ = SLAMS[kind]
    return getattr(importlib.import_module(module), name)


def slam_config(kind: str, **fields) -> SlamConfig:
    """The config dataclass of a registry key, with ``fields`` set."""
    if kind not in SLAMS:
        raise ValueError(f"slam must be one of {sorted(SLAMS)}, not {kind!r}")
    module, _, name = SLAMS[kind]
    return getattr(importlib.import_module(module), name)(**fields)


def unavailable_reason(kind: str) -> str | None:
    """None when ``kind`` can run in this process, else the reason."""
    if kind not in SLAMS:
        return f"unknown slam {kind!r}"
    if kind == "lidar":
        from .lidar import unavailable_reason as reason

        return reason()
    return None


def make_slam(kind: str, env, config: SlamConfig | None = None, **options) -> Slam:
    """``slam_class(kind)(env, config, **options)``."""
    return slam_class(kind)(env, config, **options)


def __getattr__(name):
    if name in ("LidarSlam", "LidarSlamConfig"):
        from . import lidar

        return getattr(lidar, name)
    raise AttributeError(name)


__all__ = [
    "DRIVE_MODES",
    "NAV_KEYS",
    "NAV_STATUSES",
    "SLAM_METHODS",
    "SLAM_MUTATING",
    "POSITION_TOLERANCE_M",
    "SLAMS",
    "TERMINAL",
    "YAW_TOLERANCE_RAD",
    "DummySlam",
    "DummySlamConfig",
    "LidarSlam",
    "LidarSlamConfig",
    "Slam",
    "SlamCapabilities",
    "SlamConfig",
    "StaticGrid",
    "make_slam",
    "nav_space",
    "parse_goal",
    "slam_class",
    "slam_config",
    "unavailable_reason",
]
