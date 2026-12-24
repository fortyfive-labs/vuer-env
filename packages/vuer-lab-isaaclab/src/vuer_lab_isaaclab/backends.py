"""Install Isaac Lab as the simulation engine of existing Vuer Lab task ids.

Vuer Env lets an installed package replace the simulator behind a registered
task id (the ``vuer_env.sim_backends`` entry-point group): applications keep
the id and its settings, and ``vuer_env.make(id)`` builds the replacement. A
package that implements Vuer Lab tasks on Isaac Lab declares one
``TaskBackend`` per task id::

    # my_tasks/isaaclab.py
    from vuer_lab_isaaclab import TaskBackend, vec_registrar

    from .cartpole import isaaclab_task_cfg  # the task, written for Isaac Lab

    cartpole = TaskBackend("example/cartpole-v0", isaaclab_task_cfg)
    SIMULATION_FACTORIES = {"example/cartpole-v0": "my_tasks.isaaclab:cartpole"}
    register_vec_envs = vec_registrar(cartpole)

.. code-block:: toml

    [project.entry-points."vuer_env.sim_backends"]
    my-tasks-isaaclab = "my_tasks.isaaclab:SIMULATION_FACTORIES"

    [project.entry-points."vuer_env.vec_envs"]
    my-tasks-isaaclab = "my_tasks.isaaclab:register_vec_envs"

``vuer_env.make(id)`` then builds one Isaac Lab environment, and
``vuer_env.make_vec(id, N)``, which ``vuer-lab`` uses to train, N copies in one
scene. The stock registration still defines the id: ``task_cfg`` receives its
defaults, or its typed config, so both engines build the task from the same
settings.
"""

from collections.abc import Callable
from typing import Any

from vuer_lab.envs import ManagerBasedRLEnvCfg

from vuer_env import registry
from vuer_env.vector import register_vec

__all__ = ["TaskBackend", "vec_registrar"]

# Keyword arguments that Vuer Env clients pass to every factory; not task settings.
_CLIENT_ARGUMENTS = ("token",)
# Keyword arguments of make_vec that configure the VecEnv; the others are task settings.
_VEC_ARGUMENTS = ("array_api", "processes", "device", "perturb", "reward_fn", "terminated_fn")


class TaskBackend:
    """The Isaac Lab factory of one Vuer Lab task id, for ``sim_backends`` and ``vec_envs``.

    ``task_cfg`` returns the task's ``ManagerBasedRLEnvCfg`` for Isaac Lab. It is
    called with what the stock registration passes its own factory: its
    defaults as keyword arguments, or its typed config.
    """

    def __init__(self, env_id: str, task_cfg: Callable[..., ManagerBasedRLEnvCfg]):
        self.env_id = env_id
        self.task_cfg = task_cfg

    def __repr__(self):
        return f"TaskBackend({self.env_id!r})"

    def _cfg(self, args, kwargs) -> ManagerBasedRLEnvCfg:
        kwargs = {k: v for k, v in kwargs.items() if k not in _CLIENT_ARGUMENTS and k != "entry"}
        return self.task_cfg(*args, **kwargs)

    def __call__(self, *args: Any, **kwargs: Any):
        """Build one environment, as ``vuer_env.make(env_id)`` does through ``sim_backends``."""
        from . import make_task_env

        return make_task_env(self._cfg(args, kwargs))

    def make_vec(self, *, num_envs: int, **options):
        """Build ``num_envs`` copies in one scene, as ``vuer_env.make_vec(env_id, N)`` does."""
        from .vec_env import make_task_vec_env

        vec_options = {name: options.pop(name) for name in _VEC_ARGUMENTS if name in options}
        # The stock registration's settings, as make() would pass them, with make_vec's overrides.
        entry = registry.get(self.env_id)
        settings = {**entry.defaults, **options}
        if entry.config is not None:
            cfg = self._cfg((entry.config(**settings),), {})
        else:
            cfg = self._cfg((), settings)
        return make_task_vec_env(cfg, num_envs, **vec_options)

    def register_vec(self) -> None:
        register_vec(self.env_id, self.make_vec)


def vec_registrar(*backends: TaskBackend) -> Callable[[], None]:
    """A ``vuer_env.vec_envs`` entry point that registers the batched form of ``backends``."""

    def register_vec_envs() -> None:
        for backend in backends:
            backend.register_vec()

    return register_vec_envs
