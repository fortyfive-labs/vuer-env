"""Build-time parameters resolved from a bundle's physics entry."""

from collections.abc import Mapping
from dataclasses import dataclass, field
from math import isfinite
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class SceneCfg:
    model: Path
    physics_dt: float
    decimation: int
    episode_steps: int
    backend_options: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        if not isfinite(self.physics_dt) or self.physics_dt <= 0:
            raise ValueError("physics_dt must be positive and finite")
        for name in ("decimation", "episode_steps"):
            value = getattr(self, name)
            if type(value) is not int or value < 1:
                raise ValueError(f"{name} must be a positive integer")

    @property
    def step_dt(self):
        return self.physics_dt * self.decimation

    @property
    def episode_length_s(self):
        return self.step_dt * self.episode_steps

    @classmethod
    def from_bundle(
        cls,
        root: Path,
        model: str,
        *,
        physics_dt,
        decimation,
        episode_steps,
        backend_options=None,
    ):
        """Bind a model inside the materialized bundle to explicit build settings."""
        root = Path(root).resolve(strict=True)
        path = (root / model).resolve(strict=True)
        if not path.is_relative_to(root) or not path.is_file():
            raise ValueError(f"Scene model must be a file inside the bundle: {model}")
        return cls(path, physics_dt, decimation, episode_steps, backend_options or {})
