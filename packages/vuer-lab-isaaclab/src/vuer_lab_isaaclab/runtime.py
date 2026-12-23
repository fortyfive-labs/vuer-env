"""The only module that imports Isaac Lab (written for Isaac Lab 3.0).

``IsaacLabRuntime`` starts the simulation runtime and builds Isaac Lab
objects. ``IsaacLabScene`` calls it through these few methods, so tests can
pass a fake runtime on machines without Isaac Sim or a GPU.
"""

import atexit
import importlib.util
import signal
import threading
from contextlib import ExitStack, contextmanager
from pathlib import Path
from types import SimpleNamespace
from typing import Any

USD_SUFFIXES = (".usd", ".usda", ".usdc", ".usdz")


@contextmanager
def _main_thread_signals_only():
    """Let Isaac Sim start on a worker thread, as the Vuer Env servers build envs.

    Isaac Sim installs a SIGINT handler when it starts, and Python allows that
    only on the main thread. Off the main thread, skip the install and keep the
    process's current handler.
    """
    if threading.current_thread() is threading.main_thread():
        yield
        return
    install = signal.signal
    signal.signal = lambda signum, handler: signal.getsignal(signum)
    try:
        yield
    finally:
        signal.signal = install


INSTALL_HELP = (
    "Isaac Lab is not installed in this Python environment. vuer-lab-isaaclab runs "
    "tasks on Isaac Lab 3.0 but does not install it: install Isaac Lab with Isaac Sim "
    "(in an Isaac Lab checkout: uv sync --extra isaacsim), then install "
    "vuer-lab-isaaclab into that environment."
)


class IsaacLabRuntime:
    """Build Isaac Lab objects. A started runtime (such as Kit) lives until the process exits."""

    _runtimes: ExitStack | None = None
    _thread: threading.Thread | None = None  # Kit stays on the thread that started it

    @staticmethod
    def require() -> None:
        """Raise a clear error before any scene work if Isaac Lab is not installed."""
        if importlib.util.find_spec("isaaclab") is None:
            raise ModuleNotFoundError(INSTALL_HELP, name="isaaclab")

    @staticmethod
    def _shutdown():
        """At exit, stop the runtimes on the thread that started them."""
        from .thread import _THREAD

        owner, runtimes = IsaacLabRuntime._thread, IsaacLabRuntime._runtimes
        if _THREAD is not None and owner is _THREAD.thread and owner.is_alive():
            _THREAD.call(runtimes.close)
        else:
            runtimes.close()

    @staticmethod
    def owner() -> threading.Thread | None:
        return IsaacLabRuntime._thread

    def simulation(
        self,
        *,
        physics_dt: float,
        device: str,
        physics: str | None,
        launcher: dict[str, Any],
        scene_cfg: Any,
    ):
        from isaaclab.app import launch_simulation
        from isaaclab.sim import SimulationCfg, SimulationContext

        cfg = SimulationCfg(dt=physics_dt, device=device)
        args = {"visualizer": "none", **launcher, "device": device}
        if physics is not None:
            args["physics"] = physics
        here = threading.current_thread()
        owner = IsaacLabRuntime._thread
        if owner is not None and owner is not here:
            raise RuntimeError(
                f"Isaac Lab runs on thread {owner.name!r} and cannot be used from {here.name!r}; "
                "use Isaac Lab only from that thread, through vuer_lab_isaaclab.make_task_env"
            )
        if IsaacLabRuntime._runtimes is None:
            IsaacLabRuntime._runtimes = ExitStack()
            IsaacLabRuntime._thread = here
            atexit.register(IsaacLabRuntime._shutdown)
        # The launcher reads both configs, so a scene with a camera starts a renderer.
        # Kit cannot restart in one process, so keep every launch open until exit.
        configs = SimpleNamespace(sim=cfg, scene=scene_cfg)
        with _main_thread_signals_only():
            IsaacLabRuntime._runtimes.enter_context(launch_simulation(configs, args))
        return SimulationContext(cfg)

    def usd_scene_cfg(self, model: Path):
        """Spawn one USD file as a static asset named ``model`` in a one-environment scene."""
        import isaaclab.sim as sim_utils
        from isaaclab.assets import AssetBaseCfg
        from isaaclab.scene import InteractiveSceneCfg
        from isaaclab.utils import configclass

        # A class body cannot see the enclosing ``model`` argument when it also
        # defines ``model``, so build the asset outside the class.
        asset = AssetBaseCfg(
            prim_path="{ENV_REGEX_NS}/Model",
            spawn=sim_utils.UsdFileCfg(usd_path=str(model)),
        )

        @configclass
        class UsdSceneCfg(InteractiveSceneCfg):
            model: AssetBaseCfg = asset

        return UsdSceneCfg(num_envs=1, env_spacing=0.0)

    def interactive_scene(self, cfg):
        from isaaclab.utils import instantiate

        return instantiate(cfg)

    def seed(self, seed: int) -> None:
        from isaaclab.utils.seed import configure_seed

        configure_seed(seed)

    def env_ids(self, ids, device):
        """Environment indices for Isaac Lab's write methods, which take int32 on ``device``."""
        import torch

        return torch.tensor(list(ids), dtype=torch.int32, device=device)

    def reset_scene(self, sim, scene, env_ids=None) -> None:
        """Reset like Isaac Lab's ManagerBasedEnv with a ``reset_scene_to_default`` event."""
        import torch
        from isaaclab.envs.mdp.events import reset_scene_to_default

        if env_ids is None:
            env_ids = torch.arange(scene.num_envs, device=scene.device)
        else:
            env_ids = torch.as_tensor(list(env_ids), dtype=torch.long, device=scene.device)
        scene.reset(env_ids)
        reset_scene_to_default(SimpleNamespace(scene=scene), env_ids)
        scene.write_data_to_sim()
        sim.forward()

    def close(self, sim) -> None:
        type(sim).clear_instance()
