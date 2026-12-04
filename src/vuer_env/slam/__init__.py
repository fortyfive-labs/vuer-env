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

from typing import TYPE_CHECKING as _TYPE_CHECKING

from .._exports import resolve as _resolve

if _TYPE_CHECKING:
    from ._registry import SLAMS, make_slam, slam_class, slam_config, unavailable_reason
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
    from .lidar import LidarSlam, LidarSlamConfig


_EXPORTS = {
    "DRIVE_MODES": ".slam.base:DRIVE_MODES",
    "DummySlam": ".slam.dummy:DummySlam",
    "DummySlamConfig": ".slam.dummy:DummySlamConfig",
    "LidarSlam": ".slam.lidar:LidarSlam",
    "LidarSlamConfig": ".slam.lidar:LidarSlamConfig",
    "NAV_KEYS": ".slam.base:NAV_KEYS",
    "NAV_STATUSES": ".slam.base:NAV_STATUSES",
    "POSITION_TOLERANCE_M": ".slam.base:POSITION_TOLERANCE_M",
    "SLAMS": ".slam._registry:SLAMS",
    "SLAM_METHODS": ".slam.base:SLAM_METHODS",
    "SLAM_MUTATING": ".slam.base:SLAM_MUTATING",
    "Slam": ".slam.base:Slam",
    "SlamCapabilities": ".slam.base:SlamCapabilities",
    "SlamConfig": ".slam.base:SlamConfig",
    "StaticGrid": ".slam.dummy:StaticGrid",
    "TERMINAL": ".slam.base:TERMINAL",
    "YAW_TOLERANCE_RAD": ".slam.base:YAW_TOLERANCE_RAD",
    "make_slam": ".slam._registry:make_slam",
    "nav_space": ".slam.base:nav_space",
    "parse_goal": ".slam.base:parse_goal",
    "slam_class": ".slam._registry:slam_class",
    "slam_config": ".slam._registry:slam_config",
    "unavailable_reason": ".slam._registry:unavailable_reason",
}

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


def __getattr__(name):
    return _resolve(globals(), _EXPORTS, name)


def __dir__():
    return sorted(set(globals()) | _EXPORTS.keys())
