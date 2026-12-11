"""The only module that imports Isaac Lab (written for Isaac Lab 3.0).

``IsaacLabRuntime`` starts the simulation runtime and builds Isaac Lab
objects. ``IsaacLabScene`` calls it through these few methods, so tests can
pass a fake runtime on machines without Isaac Sim or a GPU.
"""

import atexit
from contextlib import ExitStack
from pathlib import Path
from types import SimpleNamespace
from typing import Any

USD_SUFFIXES = (".usd", ".usda", ".usdc", ".usdz")


class IsaacLabRuntime:
    """Build Isaac Lab objects. A started runtime (such as Kit) lives until the process exits."""

    _runtimes: ExitStack | None = None

    def simulation(
        self, *, physics_dt: float, device: str, physics: str | None, launcher: dict[str, Any]
    ):
        from isaaclab.app import launch_simulation
        from isaaclab.sim import SimulationCfg, SimulationContext

        cfg = SimulationCfg(dt=physics_dt, device=device)
        args = {"visualizer": "none", **launcher, "device": device}
        if physics is not None:
            args["physics"] = physics
        if IsaacLabRuntime._runtimes is None:
            IsaacLabRuntime._runtimes = ExitStack()
            atexit.register(IsaacLabRuntime._runtimes.close)
        # Kit cannot restart in one process, so keep every launch open until exit.
        IsaacLabRuntime._runtimes.enter_context(launch_simulation(cfg, args))
        return SimulationContext(cfg)

    def usd_scene_cfg(self, model: Path):
        """Spawn one USD file as a static asset named ``model`` in a one-environment scene."""
        import isaaclab.sim as sim_utils
        from isaaclab.assets import AssetBaseCfg
        from isaaclab.scene import InteractiveSceneCfg
        from isaaclab.utils import configclass

        @configclass
        class UsdSceneCfg(InteractiveSceneCfg):
            model: AssetBaseCfg = AssetBaseCfg(
                prim_path="{ENV_REGEX_NS}/Model",
                spawn=sim_utils.UsdFileCfg(usd_path=str(model)),
            )

        return UsdSceneCfg(num_envs=1, env_spacing=0.0)

    def interactive_scene(self, cfg):
        from isaaclab.utils import instantiate

        return instantiate(cfg)

    def seed(self, seed: int) -> None:
        from isaaclab.utils.seed import configure_seed

        configure_seed(seed)

    def reset_scene(self, sim, scene) -> None:
        """Reset like Isaac Lab's ManagerBasedEnv with a ``reset_scene_to_default`` event."""
        import torch
        from isaaclab.envs.mdp.events import reset_scene_to_default

        env_ids = torch.arange(scene.num_envs, device=scene.device)
        scene.reset(env_ids)
        reset_scene_to_default(SimpleNamespace(scene=scene), env_ids)
        scene.write_data_to_sim()
        sim.forward()

    def close(self, sim) -> None:
        type(sim).clear_instance()
