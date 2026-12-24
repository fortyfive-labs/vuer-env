"""Run a Vuer Lab task on many copies of one Isaac Lab scene, stepped together.

``IsaacLabVecEnv`` is a Vuer Env ``VecEnv``: one ``step`` call advances every
copy, so the GPU simulates them in one batch. The task terms stay the same as
for one environment. Each copy gets its own term ``env``, whose ``scene``
returns that copy's row from ``numpy`` and names it in ``env_ids``::

    def push_cart(env, effort):
        env.scene["robot"].actuators.target_command.set_effort_index(
            value=env.scene.tensor([[effort]]), joint_ids=[0], env_ids=env.scene.env_ids
        )

Register a task with ``register_task``; ``vuer-lab`` then trains ``num_envs``
copies in one scene.
"""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

import numpy as np
from vuer_lab.envs import ManagerBasedRLEnvCfg

from vuer_env import EnvSpec, registry
from vuer_env.spaces import Dict
from vuer_env.vector import VecEnv, VecEnvView, register_vec, tree_map

from .backends import _CLIENT_ARGUMENTS, _VEC_ARGUMENTS
from .scene import IsaacLabScene
from .thread import on_isaac_thread

__all__ = ["IsaacLabVecEnv", "make_task_vec_env", "register_task"]


class SceneRow:
    """One copy of a batched ``IsaacLabScene``, as the task terms of that copy see it."""

    def __init__(self, scene: IsaacLabScene, index: int):
        self.batch = scene
        self.index = index
        self.env_ids = scene.ids_of(index)

    @property
    def device(self) -> str:
        return self.batch.device

    def __getitem__(self, name: str):
        return self.batch[name]

    def numpy(self, value) -> np.ndarray:
        """Return this copy of a batched tensor or Isaac Lab data array as a NumPy array."""
        return np.array(self.batch.rows(value)[self.index])

    def tensor(self, value, *, dtype=None):
        return self.batch.tensor(value, dtype=dtype)


class TaskRow:
    """The ``env`` that the task terms of one copy receive."""

    def __init__(self, cfg: ManagerBasedRLEnvCfg, scene: SceneRow):
        self.cfg = cfg
        self.scene = scene
        self.step_count = 0
        self.commands: dict[str, Any] = {}

    @property
    def action_space(self):
        return self.cfg.action_space


def _stack(rows):
    return tree_map(lambda *leaves: np.stack([np.asarray(leaf) for leaf in leaves]), *rows)


class IsaacLabVecEnv(VecEnv):
    """``num_envs`` copies of a Vuer Lab task in one Isaac Lab scene.

    Each copy computes its terms as ``ManagerBasedRLEnv`` does, in the same
    order; with one copy, the results equal those of ``make_task_env``.

    The copies share one random stream: ``reset(seed=s)`` seeds it once with
    ``s``, not each copy with ``s + i``. Results are arrays in NumPy. All calls
    run on the Isaac Lab thread (see ``on_isaac_thread``).
    """

    device = "cpu"  # of the results; the simulation runs on the task's device

    def __init__(self, cfg: ManagerBasedRLEnvCfg, num_envs: int, *, runtime=None):
        self.cfg = cfg
        self.num_envs = num_envs
        self.single_action_space = cfg.action_space
        self.single_observation_space = Dict(
            {
                group: Dict({name: term.space for name, term in terms.items()})
                for group, terms in cfg.observations.items()
            }
        )
        self._single_spec = EnvSpec(
            backend="sim", connection="direct", rate_hz=1 / cfg.scene.step_dt
        )
        self._init_episodes()
        self.last_obs = None
        self._closed = False
        on_isaac_thread(lambda: self._build(runtime))

    def _build(self, runtime):
        self.scene = IsaacLabScene(self.cfg.scene, num_envs=self.num_envs, runtime=runtime)
        try:
            self.rows = [TaskRow(self.cfg, SceneRow(self.scene, i)) for i in range(self.num_envs)]
        except BaseException:
            self.scene.close()  # an open scene would block every later one
            raise

    # ------------------------------------------------------------------ terms

    def _observation(self, row: TaskRow):
        return {
            group: {name: term.call(row) for name, term in terms.items()}
            for group, terms in self.cfg.observations.items()
        }

    def _commands(self, rows):
        for row in rows:
            for name, term in self.cfg.commands.items():
                row.commands[name] = term.call(row)

    def _start_episodes(self, ids, seed, options):
        """Reset copies ``ids`` as ``ManagerBasedRLEnv.reset`` does; return their observations."""
        rows = [self.rows[i] for i in ids]
        everything = len(ids) == self.num_envs
        self.scene.reset(seed=seed, options=options, env_ids=None if everything else ids)
        for row in rows:
            row.step_count = 0
            row.commands.clear()
            for event in self.cfg.reset_events.values():
                event.call(row)
        self._commands(rows)
        with self.scene.cached():
            return [self._observation(row) for row in rows]

    # -------------------------------------------------------------------- API

    def reset(self, *, seed=None, env_ids=None, options=None):
        return on_isaac_thread(lambda: self._reset(seed, env_ids, options))

    def _reset(self, seed, env_ids, options):
        if self._closed:
            raise RuntimeError("Environment is closed")
        ids = sorted(set(self._env_ids(env_ids)))  # each copy once, in row order
        if self.last_obs is None and len(ids) != self.num_envs:
            raise RuntimeError("reset() all envs before a partial reset")
        # Mark every copy for reset if a term fails part way through this one.
        self.last_obs = None
        self._begin_episodes(ids, seed)
        observations = self._start_episodes(ids, seed, options)
        if len(ids) == self.num_envs:
            self._obs_rows = observations
        else:
            for i, observation in zip(ids, observations, strict=True):
                self._obs_rows[i] = observation
        self.last_obs = _stack(self._obs_rows)
        return self.last_obs, {"episode_seeds": self.episode_seeds.copy()}

    def step(self, actions):
        return on_isaac_thread(lambda: self._step(actions))

    def _step(self, actions):
        if self._closed or self.last_obs is None:
            raise RuntimeError("Reset an open environment before stepping")
        cfg = self.cfg
        actions = [tree_map(lambda leaf, i=i: np.asarray(leaf)[i], actions) for i in range(self.num_envs)]
        for action in actions:
            if not self.single_action_space.contains(action):
                raise ValueError("Action does not match the task space")
        # Mark every copy for reset if a term fails part way through the step.
        self.last_obs = None
        processed = [cfg.actions.prepare(row, a) for row, a in zip(self.rows, actions, strict=True)]
        for _ in range(cfg.scene.decimation):
            for row, value in zip(self.rows, processed, strict=True):
                cfg.actions.call(row, value)
            self.scene.step()
        self.episode_steps += 1
        terminated = np.zeros(self.num_envs, dtype=bool)
        truncated = np.zeros(self.num_envs, dtype=bool)
        rewards = np.zeros(self.num_envs, dtype=np.float32)
        infos = []
        with self.scene.cached():
            for i, row in enumerate(self.rows):
                row.step_count += 1
                active = {name: bool(term.call(row)) for name, term in cfg.terminations.items()}
                terminated[i] = any(
                    active[name] and not term.time_out for name, term in cfg.terminations.items()
                )
                truncated[i] = row.step_count >= cfg.scene.episode_steps or any(
                    active[name] and term.time_out for name, term in cfg.terminations.items()
                )
                terms = {
                    name: float(term.call(row)) * term.weight * cfg.scene.step_dt
                    for name, term in cfg.rewards.items()
                }
                rewards[i] = sum(terms.values())
                infos.append(
                    {
                        "reward_terms": terms,
                        "termination_terms": active,
                        "ticks": 1,
                        "physics_ticks": cfg.scene.decimation,
                    }
                )
        self._commands(self.rows)
        with self.scene.cached():
            self._obs_rows = [self._observation(row) for row in self.rows]
        final = _stack(self._obs_rows)
        done = np.flatnonzero(terminated | truncated)
        if len(done):
            self._begin_episodes(done, None)
            for i, observation in zip(done, self._start_episodes(list(done), None, None), strict=True):
                self._obs_rows[i] = observation
            observations = _stack(self._obs_rows)
        else:
            observations = final
        mask = np.zeros(self.num_envs, dtype=bool)
        mask[done] = True
        self.last_obs = observations
        info = {
            "final_obs": final,
            "_final_obs": mask,
            "episode_steps": self.episode_steps.copy(),
            "env_infos": infos,
        }
        return observations, rewards, terminated, truncated, info

    def view(self, index: int) -> VecEnvView:
        return VecEnvView(self, index)

    def close(self) -> None:
        if not self._closed:
            self._closed = True
            on_isaac_thread(self.scene.close)


def make_task_vec_env(
    cfg: ManagerBasedRLEnvCfg,
    num_envs: int,
    *,
    array_api: str | None = None,
    processes: bool = False,
    device: str | None = None,
    perturb=None,
    reward_fn: Callable | None = None,
    terminated_fn: Callable | None = None,
) -> IsaacLabVecEnv:
    """Build ``num_envs`` copies of a Vuer Lab task in one Isaac Lab scene.

    The keyword arguments are those of ``vuer_env.make_vec``; this ``VecEnv``
    supports their defaults only.
    """
    if array_api not in (None, "numpy"):
        raise ValueError("IsaacLabVecEnv returns NumPy arrays; use array_api='numpy'")
    if device is not None:
        raise ValueError("Set the Isaac Lab device in the task's backend_options")
    if processes:
        raise ValueError("Isaac Lab batches its copies in one process; use processes=False")
    if perturb or reward_fn is not None or terminated_fn is not None:
        raise ValueError("Put perturbations, rewards and terminations in the task config")
    return IsaacLabVecEnv(cfg, num_envs)


_TASKS: dict[str, Callable[..., ManagerBasedRLEnvCfg]] = {}


@dataclass(frozen=True)
class _TaskFactory:
    """Build a registered task; equal for one id, so registering it again is allowed."""

    env_id: str
    batched: bool

    def __post_init__(self):
        # The registry lists an entry point by its __qualname__, which instances lack.
        object.__setattr__(self, "__qualname__", type(self).__qualname__)

    def __call__(self, **options):
        from . import make_task_env

        options = {k: v for k, v in options.items() if k not in _CLIENT_ARGUMENTS}
        if not self.batched:
            return make_task_env(_TASKS[self.env_id](**options))
        num_envs = options.pop("num_envs")
        vec_options = {name: options.pop(name) for name in _VEC_ARGUMENTS if name in options}
        return make_task_vec_env(_TASKS[self.env_id](**options), num_envs, **vec_options)


def register_task(env_id: str, task_cfg: Callable[..., ManagerBasedRLEnvCfg]) -> str:
    """Register a Vuer Lab task on Isaac Lab, as one environment and as a batch.

    ``vuer_env.make(env_id)`` builds one environment (``make_task_env``), and
    ``vuer_env.make_vec(env_id, num_envs=N)`` builds N copies in one scene,
    which ``vuer-lab`` uses for training. Other keyword arguments of either call go
    to ``task_cfg``, which raises ``TypeError`` for one it does not take.
    Registering an id again replaces its ``task_cfg``.
    """
    _TASKS[env_id] = task_cfg
    registry.register(env_id, _TaskFactory(env_id, batched=False))
    register_vec(env_id, _TaskFactory(env_id, batched=True))
    return env_id
