"""The only module that imports Isaac Lab.

``IsaacLabRuntime`` launches the Isaac Sim app and builds Isaac Lab objects.
``IsaacLabScene`` calls it through these few methods, so tests can pass a
fake runtime on machines without Isaac Sim or a GPU.
"""

import random
from pathlib import Path
from typing import Any

import numpy as np

USD_SUFFIXES = (".usd", ".usda", ".usdc", ".usdz")


class IsaacLabRuntime:
    """Build Isaac Lab objects. Isaac Sim allows one app per process."""

    _app = None

    def launch(self, *, headless: bool, launcher: dict[str, Any]) -> None:
        # AppLauncher must start Omniverse before any other isaaclab import.
        if IsaacLabRuntime._app is not None:
            return
        from isaaclab.app import AppLauncher

        IsaacLabRuntime._app = AppLauncher(headless=headless, **launcher).app

    def simulation(self, *, physics_dt: float, device: str):
        from isaaclab.sim import SimulationCfg, SimulationContext

        return SimulationContext(SimulationCfg(dt=physics_dt, device=device))

    def usd_scene_cfg(self, model: Path):
        """Spawn one USD file as a static asset in a one-environment scene."""
        import isaaclab.sim as sim_utils
        from isaaclab.assets import AssetBaseCfg
        from isaaclab.scene import InteractiveSceneCfg

        cfg = InteractiveSceneCfg(num_envs=1, env_spacing=0.0)
        cfg.model = AssetBaseCfg(
            prim_path="{ENV_REGEX_NS}/Model",
            spawn=sim_utils.UsdFileCfg(usd_path=str(model)),
        )
        return cfg

    def interactive_scene(self, cfg):
        from isaaclab.scene import InteractiveScene

        return InteractiveScene(cfg)

    def seed(self, seed: int) -> None:
        import torch

        random.seed(seed)
        np.random.seed(seed)
        torch.manual_seed(seed)

    def reset_scene(self, sim, scene) -> None:
        """Write every articulation and rigid object back to its default state.

        This follows Isaac Lab's ManagerBasedEnv reset: write the state, reset
        the scene buffers, then push the data and update kinematics.
        """
        origins = scene.env_origins
        for assets in (scene.articulations, scene.rigid_objects):
            for asset in assets.values():
                root = asset.data.default_root_state.clone()
                root[:, :3] += origins
                asset.write_root_pose_to_sim(root[:, :7])
                asset.write_root_velocity_to_sim(root[:, 7:])
        for articulation in scene.articulations.values():
            articulation.write_joint_state_to_sim(
                articulation.data.default_joint_pos.clone(),
                articulation.data.default_joint_vel.clone(),
            )
        scene.reset()
        scene.write_data_to_sim()
        sim.forward()

    def close(self, sim) -> None:
        sim.clear_all_callbacks()
        sim.clear_instance()
