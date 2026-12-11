"""A Vuer Lab ``Scene`` whose physics runs in Isaac Lab.

Pass the class as the scene factory of a Vuer Lab task::

    env = ManagerBasedRLEnv(task_cfg, IsaacLabScene)

The task terms read engine state through ``env.scene``, for example
``env.scene["robot"].data.joint_pos``. Isaac Lab keeps that state in arrays on
``device``; use ``env.scene.numpy(...)`` to return a term value as
an array for environment 0.
"""

import importlib
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from typing import Any

import numpy as np
from vuer_lab.scene import SceneCfg

from .runtime import USD_SUFFIXES, IsaacLabRuntime

__all__ = ["IsaacLabOptions", "IsaacLabScene"]

# Isaac Lab 3.0 physics backends, as its launcher's ``physics`` argument names them.
PHYSICS = ("physx", "isaacsim_physx", "ovphysx", "newton_mjwarp", "newton_vbd")


@dataclass(frozen=True)
class IsaacLabOptions:
    """Isaac Lab settings read from ``SceneCfg.backend_options``.

    ``scene`` names a ``module:function`` that receives the ``SceneCfg`` and
    returns an Isaac Lab ``InteractiveSceneCfg`` with ``num_envs=1``. Without
    it, ``SceneCfg.model`` must be a USD file, which is spawned as a static
    asset named ``model``.
    """

    device: str = "cuda:0"
    physics: str | None = None
    render: bool = False
    scene: str | None = None
    launcher: Mapping[str, Any] = field(default_factory=dict)

    @classmethod
    def from_mapping(cls, options: Mapping[str, Any]) -> "IsaacLabOptions":
        unknown = set(options) - set(cls.__dataclass_fields__)
        if unknown:
            raise ValueError(f"Unknown Isaac Lab backend options: {sorted(unknown)}")
        result = cls(**options)
        if not isinstance(result.device, str):
            raise TypeError("device must be a string such as 'cuda:0'")
        if type(result.render) is not bool:
            raise TypeError("render must be true or false")
        if result.physics is not None and result.physics not in PHYSICS:
            raise ValueError(f"physics must be one of {PHYSICS}")
        if result.scene is not None and (
            not isinstance(result.scene, str) or ":" not in result.scene
        ):
            raise ValueError("scene must be a 'module:function' string")
        if not isinstance(result.launcher, Mapping):
            raise TypeError("launcher must be a mapping of AppLauncher arguments")
        return result


def _load(reference: str) -> Callable[[SceneCfg], Any]:
    module, _, attribute = reference.partition(":")
    target = importlib.import_module(module)
    for name in attribute.split("."):
        target = getattr(target, name)
    if not callable(target):
        raise TypeError(f"{reference} is not callable")
    return target


class IsaacLabScene:
    """One Isaac Lab environment, stepped one physics tick at a time."""

    _open: "IsaacLabScene | None" = None

    def __init__(self, cfg: SceneCfg, *, runtime=None):
        options = IsaacLabOptions.from_mapping(cfg.backend_options)
        if IsaacLabScene._open is not None:
            raise RuntimeError(
                "Isaac Lab allows one simulation per process; close the open scene first"
            )
        if options.scene is None and cfg.model.suffix.lower() not in USD_SUFFIXES:
            raise ValueError(
                f"Isaac Lab needs a USD model or a 'scene' backend option: {cfg.model}"
            )
        self.cfg = cfg
        self.options = options
        self.ticks = 0
        self._runtime = runtime or IsaacLabRuntime()
        self._closed = False
        self.sim = self._runtime.simulation(
            physics_dt=cfg.physics_dt,
            device=options.device,
            physics=options.physics,
            launcher=dict(options.launcher),
        )
        IsaacLabScene._open = self
        try:
            scene_cfg = (
                _load(options.scene)(cfg)
                if options.scene is not None
                else self._runtime.usd_scene_cfg(cfg.model)
            )
            if getattr(scene_cfg, "num_envs", 1) != 1:
                raise ValueError(
                    "A Vuer Lab task runs one environment; set num_envs=1 in the scene"
                )
            self.scene = self._runtime.interactive_scene(scene_cfg)
            # Isaac Lab creates physics handles on the first reset of the simulation.
            self.sim.reset()
        except BaseException:
            self.close()
            raise

    @property
    def device(self) -> str:
        return self.options.device

    def __getitem__(self, name: str):
        """Return a scene entity, such as an articulation or a sensor."""
        return self.scene[name]

    def numpy(self, value) -> np.ndarray:
        """Return environment 0 of a batched tensor or Isaac Lab data array as a NumPy array."""
        if hasattr(value, "torch"):
            value = value.torch
        if hasattr(value, "detach"):
            value = value.detach().cpu().numpy()
        return np.asarray(value)[0]

    def tensor(self, value, *, dtype=None):
        """Return an action array as a batch of one tensor on ``device``."""
        import torch

        return torch.as_tensor(np.asarray(value), dtype=dtype, device=self.device)[None]

    def reset(self, *, seed: int | None, options: dict | None) -> None:
        if self._closed:
            raise RuntimeError("Scene is closed")
        if seed is not None:
            self._runtime.seed(seed)
        self._runtime.reset_scene(self.sim, self.scene)
        self.ticks = 0

    def step(self) -> None:
        if self._closed:
            raise RuntimeError("Scene is closed")
        self.scene.write_data_to_sim()
        self.sim.step(render=self.options.render)
        self.scene.update(dt=self.cfg.physics_dt)
        self.ticks += 1

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        try:
            self._runtime.close(self.sim)
        finally:
            if IsaacLabScene._open is self:
                IsaacLabScene._open = None
