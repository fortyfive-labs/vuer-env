"""Discover a navigation implementation when requested."""

from importlib import import_module

from .base import Slam, SlamConfig

SLAMS = {
    "dummy": ("vuer_env.slam.dummy", "DummySlam", "DummySlamConfig"),
    "lidar": ("vuer_env.slam.lidar", "LidarSlam", "LidarSlamConfig"),
}


def slam_class(kind: str) -> type[Slam]:
    """The ``Slam`` class of a registry key."""
    if kind not in SLAMS:
        raise ValueError(f"slam must be one of {sorted(SLAMS)}, not {kind!r}")
    module, name, _ = SLAMS[kind]
    return getattr(import_module(module), name)


def slam_config(kind: str, **fields) -> SlamConfig:
    """The config dataclass of a registry key, with ``fields`` set."""
    if kind not in SLAMS:
        raise ValueError(f"slam must be one of {sorted(SLAMS)}, not {kind!r}")
    module, _, name = SLAMS[kind]
    return getattr(import_module(module), name)(**fields)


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
