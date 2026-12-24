"""A Vuer Lab ``Scene`` whose physics runs in Isaac Lab.

Pass the class as the scene factory of a Vuer Lab task::

    env = ManagerBasedRLEnv(task_cfg, IsaacLabScene)

The task terms read engine state through ``env.scene``, for example
``env.scene["robot"].data.joint_pos``. Isaac Lab keeps that state in arrays on
``device``; use ``env.scene.numpy(...)`` to return a term value as
an array for environment 0, and pass ``env_ids=env.scene.env_ids`` when a term
writes to the simulation.

With ``num_envs`` above 1, the scene holds that many copies of the environment,
stepped together; ``IsaacLabVecEnv`` runs a task over them.
"""

import importlib
import threading
from collections.abc import Callable, Mapping
from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import Any

import numpy as np
from vuer_lab.scene import SceneCfg

from .runtime import USD_SUFFIXES, IsaacLabRuntime

__all__ = ["IsaacLabOptions", "IsaacLabScene"]

# Isaac Lab 3.0 physics backends, as its launcher's ``physics`` argument names them.
PHYSICS = ("physx", "isaacsim_physx", "ovphysx", "newton_mjwarp", "newton_vbd")

# Arrays that cached() keeps. The scene's own arrays are read again for every copy, so
# they stay; the oldest results that terms computed are dropped, to bound memory.
CACHED_ARRAYS = 128


@dataclass(frozen=True)
class IsaacLabOptions:
    """Isaac Lab settings read from ``SceneCfg.backend_options``.

    ``scene`` names a ``module:function`` that receives the ``SceneCfg`` and
    returns an Isaac Lab ``InteractiveSceneCfg`` with ``num_envs=1``; the
    adapter sets the number of copies. Without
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
    """``num_envs`` copies of one Isaac Lab environment, stepped one physics tick at a time."""

    _open: "IsaacLabScene | None" = None

    def __init__(self, cfg: SceneCfg, *, num_envs: int = 1, runtime=None):
        options = IsaacLabOptions.from_mapping(cfg.backend_options)
        if type(num_envs) is not int or num_envs < 1:
            raise ValueError("num_envs must be a positive integer")
        if IsaacLabScene._open is not None:
            raise RuntimeError(
                "Isaac Lab allows one simulation per process; close the open scene first"
            )
        if options.scene is None and cfg.model.suffix.lower() not in USD_SUFFIXES:
            raise ValueError(
                f"Isaac Lab needs a USD model or a 'scene' backend option: {cfg.model}"
            )
        if options.render and threading.current_thread() is not threading.main_thread():
            # Isaac Sim's renderer hangs off the main thread, for example in a server session.
            raise RuntimeError(
                "A rendering Isaac Lab scene must be built on the main thread; "
                "it cannot run in a vuer-env server session"
            )
        self.cfg = cfg
        self.options = options
        self.num_envs = num_envs
        self.ticks = 0
        self._rows: dict | None = None  # read cache, see cached()
        self._ids: dict[int, Any] = {}
        self._thread = threading.current_thread()
        self._runtime = runtime or IsaacLabRuntime()
        self._closed = False
        self._runtime.require()
        # Build the scene config first: it is checked before Isaac Sim starts, and
        # launch_simulation reads it to start what the scene needs, such as cameras.
        scene_cfg = (
            _load(options.scene)(cfg)
            if options.scene is not None
            else self._runtime.usd_scene_cfg(cfg.model)
        )
        if getattr(scene_cfg, "num_envs", 1) != 1:
            raise ValueError(
                "Return a scene with num_envs=1; the adapter sets the number of copies"
            )
        if num_envs != 1:
            scene_cfg.num_envs = num_envs
        self.sim = self._runtime.simulation(
            physics_dt=cfg.physics_dt,
            device=options.device,
            physics=options.physics,
            launcher=dict(options.launcher),
            scene_cfg=scene_cfg,
        )
        IsaacLabScene._open = self
        try:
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

    @property
    def env_ids(self):
        """Environment 0, as the ``env_ids`` of Isaac Lab's write methods take it."""
        return self.ids_of(0)

    def ids_of(self, index: int):
        """Copy ``index`` as ``env_ids``, built once on ``device``."""
        if index not in self._ids:
            self._ids[index] = self._runtime.env_ids([index], self.device)
        return self._ids[index]

    def numpy(self, value) -> np.ndarray:
        """Return environment 0 of a batched tensor or Isaac Lab data array as a NumPy array."""
        return self.rows(value)[0]

    def rows(self, value) -> np.ndarray:
        """Return every environment of a batched tensor or Isaac Lab data array as NumPy.

        Inside ``cached()``, each array is copied from ``device`` once.
        """
        if hasattr(value, "torch"):
            value = value.torch
        if not hasattr(value, "detach"):
            return np.asarray(value)
        key = None
        if self._rows is not None:
            key = (value.data_ptr(), tuple(value.shape), tuple(value.stride()), str(value.dtype))
            if key in self._rows:
                self._rows[key] = entry = self._rows.pop(key)  # now the most recent
                return entry[1]
        array = value.detach().cpu().numpy()
        if key is not None:
            # Keep the tensor too: once freed, its address can go to another tensor.
            self._rows[key] = (value, array)
            if len(self._rows) > CACHED_ARRAYS:
                del self._rows[next(iter(self._rows))]
        return array

    @contextmanager
    def cached(self):
        """Copy each array once while task terms only read the simulation.

        Terms that write, such as actions and reset events, must run outside.
        """
        self._rows = {}
        try:
            yield
        finally:
            self._rows = None

    def tensor(self, value, *, dtype=None):
        """Return an action array as a batch of one tensor on ``device``."""
        import torch

        return torch.as_tensor(np.asarray(value), dtype=dtype, device=self.device)[None]

    def _check_thread(self):
        if threading.current_thread() is not self._thread:
            raise RuntimeError(
                f"This Isaac Lab scene belongs to thread {self._thread.name!r}; "
                "use it through vuer_lab_isaaclab.make_task_env or on_isaac_thread"
            )

    def reset(self, *, seed: int | None, options: dict | None, env_ids=None) -> None:
        """Return ``env_ids`` (all when None) to their default state."""
        self._check_thread()
        if self._closed:
            raise RuntimeError("Scene is closed")
        if seed is not None:
            self._runtime.seed(seed)
        self._runtime.reset_scene(self.sim, self.scene, env_ids)
        if env_ids is None:
            self.ticks = 0

    def step(self) -> None:
        self._check_thread()
        if self._closed:
            raise RuntimeError("Scene is closed")
        self.scene.write_data_to_sim()
        self.sim.step(render=self.options.render)
        self.scene.update(dt=self.cfg.physics_dt)
        self.ticks += 1

    def close(self) -> None:
        if self._closed:
            return
        self._check_thread()
        self._closed = True
        try:
            self._runtime.close(self.sim)
        finally:
            if IsaacLabScene._open is self:
                IsaacLabScene._open = None
