"""Vectorized envs for training and evaluation: ``num_envs`` high-level envs in lockstep.

A ``VecEnv`` works only on high-level data. Its single spaces are the spaces of
one high-level env (for the S1: ``vuer_env.highlevel.JointTargetEnv`` over the
250 Hz base env); ``observation_space`` and ``action_space`` add a leading
``num_envs`` axis (``Batched``). It has no executor, no lease, no timeouts, no
raw sensor streams and no per-tick limit checks; low-level safety stays in the
single env. Thus, a policy trained on a ``VecEnv`` runs without changes on
"high-level env + single ``Env``". ::

    envs = vuer_env.make_vec("s1-lab-warp", num_envs=1024, device="cuda:0")
    obs, info = envs.reset(seed=0)                 # env i uses the seed 0 + i
    obs, reward, terminated, truncated, info = envs.step(actions)
    studio_env = envs.view(0)                      # one high-level Env for the viewer

Semantics:

* ``reset(seed=s)``: env ``i`` behaves as a single high-level env after
  ``reset(seed=s + i)``. ``reset(env_ids=ids)`` resets only those envs.
  ``reset()`` continues the random stream of each env.
* Autoreset, per env, in the same step: an env that terminates or truncates is
  reset before ``step`` returns; ``obs`` holds its first observation of the new
  episode, ``info["final_obs"]`` the last one of the old episode and
  ``info["_final_obs"]`` (bool, ``(N,)``) the rows that are valid.
* ``reward_fn(obs, actions)`` and ``terminated_fn(obs)`` add the task: they get
  batched values (unperturbed observations) and return ``(N,)`` arrays.
* ``perturb``: ``vuer_env.perturb`` items (a list, a preset name or a config),
  applied with per-env seeds: env ``i`` uses the seed ``s + i``.

Implementations here: ``SyncVecEnv`` (one process, a list of envs) and
``SubprocVecEnv`` (one process per env). Native GPU envs (for example
``rigs.sim.warp_vec``) subclass ``VecEnv``. ``make_vec`` builds either kind by id;
``register_vec`` and the entry-point group ``vuer_env.vec_envs`` add native ids.
"""

from __future__ import annotations

import importlib
import importlib.metadata
import inspect
import multiprocessing as mp
import traceback
import warnings
from abc import ABC, abstractmethod
from collections.abc import Callable, Mapping, Sequence
from typing import Any

import numpy as np

from .interface import Env, EnvSpec
from .perturb import Perturb
from .spaces import Box, Dict, Space
from .vector_perturb import episode_seed, perturb_items, random_seed

__all__ = [
    "VEC_ENTRY_POINT_GROUP",
    "Batched",
    "SubprocVecEnv",
    "SyncVecEnv",
    "VecEnv",
    "VecEnvView",
    "as_warp",
    "list_vec",
    "make_vec",
    "register_vec",
    "tree_map",
]

VEC_ENTRY_POINT_GROUP = "vuer_env.vec_envs"


# ------------------------------------------------------------------------ tree helpers


def tree_map(fn: Callable[..., Any], tree, *rest):
    """Apply ``fn`` to the leaves of nested dicts (the same keys in each tree)."""
    if isinstance(tree, Mapping):
        return {
            key: tree_map(fn, value, *(other[key] for other in rest)) for key, value in tree.items()
        }
    return fn(tree, *rest)


def _stack(trees: Sequence[Any]):
    first = trees[0]
    if isinstance(first, Mapping):
        return {key: _stack([tree[key] for tree in trees]) for key in first}
    return np.stack([np.asarray(tree) for tree in trees])


def _row(tree, i: int):
    return tree_map(lambda leaf: leaf[i], tree)


def _to_numpy(value):
    if hasattr(value, "detach"):  # torch
        return value.detach().cpu().numpy()
    return np.asarray(value)


# ---------------------------------------------------------------------------- spaces


class Batched(Space):
    """A space with a leading ``num_envs`` axis on each leaf of ``space``."""

    kind = "batched"

    def __init__(self, space: Space, num_envs: int):
        self.space, self.num_envs = space, int(num_envs)

    def contains(self, value) -> bool:
        return _batched_contains(self.space, value, self.num_envs)

    def sample(self, rng=None):
        rng = rng if rng is not None else np.random.default_rng()
        return _stack([self.space.sample(rng) for _ in range(self.num_envs)])

    def describe(self):
        return {"kind": self.kind, "num_envs": self.num_envs, "space": self.space.describe()}

    @classmethod
    def from_description(cls, data):
        from .spaces import from_description

        return cls(from_description(data["space"]), data["num_envs"])

    def to_gymnasium(self):
        from gymnasium.vector.utils import batch_space

        return batch_space(self.space.to_gymnasium(), self.num_envs)

    def __getitem__(self, key):
        return Batched(self.space[key], self.num_envs)


def _batched_contains(space, value, n) -> bool:
    if isinstance(space, Dict):
        if not isinstance(value, Mapping) or not set(value) <= set(space.spaces):
            return False
        if space.required and set(value) != set(space.spaces):
            return False
        return all(_batched_contains(space[key], item, n) for key, item in value.items())
    if isinstance(space, Box):
        shape = tuple(getattr(value, "shape", ()))
        return shape == (n, *space.shape)
    return isinstance(value, Sequence) and len(value) == n


# ---------------------------------------------------------------------------- VecEnv


class VecEnv(ABC):
    """``num_envs`` high-level envs stepped together; see the module docstring.

    Subclasses implement ``reset``, ``step``, ``view`` and ``close`` and set
    ``num_envs``, ``device``, ``single_action_space``, ``single_observation_space``
    and ``_single_spec``. The seed and episode bookkeeping is shared
    (``_begin_episodes``); ``_on_seed`` tells a subclass the seed of an env.
    """

    num_envs: int
    device: str = "cpu"
    single_action_space: Space
    single_observation_space: Space
    _single_spec: EnvSpec | None = None
    perturb: list | None = None  # vuer_env.perturb items
    reward_fn: Callable | None = None
    terminated_fn: Callable | None = None

    # ------------------------------------------------------------------ spaces

    @property
    def action_space(self) -> Batched:
        return Batched(self.single_action_space, self.num_envs)

    @property
    def observation_space(self) -> Batched:
        return Batched(self.single_observation_space, self.num_envs)

    @property
    def spec(self) -> EnvSpec | None:
        """The spec of the high-level env; ``registry`` adds ``num_envs`` and ``vector``."""
        single = self._single_spec
        if single is None:
            return None
        fields = {name: getattr(single, name, None) for name in EnvSpec.__proto_annotations__}
        fields["registry"] = {
            **(fields.get("registry") or {}),
            "num_envs": self.num_envs,
            "vector": type(self).__name__,
        }
        return EnvSpec(**fields)

    # ------------------------------------------------------------------ API

    @abstractmethod
    def reset(self, *, seed: int | None = None, env_ids=None, options: dict | None = None):
        """Reset all envs (or ``env_ids``); return ``(obs, info)`` for all envs."""

    @abstractmethod
    def step(self, actions):
        """Step all envs once; return ``(obs, reward, terminated, truncated, info)``."""

    @abstractmethod
    def view(self, index: int) -> VecEnvView:
        """A single high-level ``Env`` that shows env ``index``."""

    @abstractmethod
    def close(self) -> None: ...

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()

    # ------------------------------------------------------------- shared helpers

    def _init_episodes(self) -> None:
        n = self.num_envs
        self._base_seed = np.full(n, -1, dtype=np.int64)  # -1: no seed yet
        self._episode = np.full(n, -1, dtype=np.int64)
        self.episode_seeds = np.zeros(n, dtype=np.int64)
        self.episode_steps = np.zeros(n, dtype=np.int64)

    def _begin_episodes(self, ids: Sequence[int], seed: int | None) -> list[int | None]:
        """Start new episodes for ``ids``; return the inner seed of each (``seed + i`` or None)."""
        inner = []
        for i in ids:
            if seed is not None:
                self._base_seed[i], self._episode[i] = seed + i, 0
                self._on_seed(i, seed + i)
                inner.append(seed + i)
            else:
                if self._base_seed[i] < 0:
                    self._base_seed[i], self._episode[i] = random_seed(), -1
                    self._on_seed(i, int(self._base_seed[i]))
                self._episode[i] += 1
                inner.append(None)
            self.episode_seeds[i] = episode_seed(int(self._base_seed[i]), int(self._episode[i]))
            self.episode_steps[i] = 0
        return inner

    def _on_seed(self, index: int, seed: int) -> None:
        """Env ``index`` starts the random stream of ``seed`` (subclasses reseed here)."""
        return None

    def _env_ids(self, env_ids) -> list[int]:
        if env_ids is None:
            return list(range(self.num_envs))
        ids = [int(i) for i in _to_numpy(env_ids).reshape(-1)]
        for i in ids:
            if not 0 <= i < self.num_envs:
                raise IndexError(f"env id {i} is not in [0, {self.num_envs})")
        return ids


class VecEnvView(Env):
    """Env ``index`` of a ``VecEnv`` as a single high-level ``Env`` (viewer, studio).

    ``observe()`` returns the current observation of the env (NumPy copies);
    ``reset()`` resets only this env. ``step()`` raises: the owner of the
    ``VecEnv`` steps all envs together.
    """

    def __init__(self, vec_env: VecEnv, index: int):
        if not 0 <= index < vec_env.num_envs:
            raise IndexError(f"env {index} is not in [0, {vec_env.num_envs})")
        self.vec_env, self.index = vec_env, index

    @property
    def spec(self):
        return self.vec_env._single_spec

    @property
    def action_space(self):
        return self.vec_env.single_action_space

    @property
    def observation_space(self):
        return self.vec_env.single_observation_space

    def observe(self) -> dict[str, Any]:
        return tree_map(
            lambda leaf: _to_numpy(leaf).copy(), _row(self.vec_env.last_obs, self.index)
        )

    def reset(self, *, seed=None, options=None):
        """Reset this env only; with ``seed``, this env uses ``seed + index`` (the VecEnv rule)."""
        _, info = self.vec_env.reset(seed=seed, env_ids=[self.index], options=options)
        return self.observe(), {"vector_info": info}

    def step(self, action, *, modes=None, dt=None):
        raise RuntimeError(
            "a VecEnv view does not step: the owner of the VecEnv steps all envs together"
        )

    def body_poses(self):
        """World pose of each body of this env (when the ``VecEnv`` gives it)."""
        poses = getattr(self.vec_env, "body_poses", None)
        if poses is None:
            raise NotImplementedError(f"{type(self.vec_env).__name__} gives no body poses")
        return poses(self.index)

    def close(self) -> None:
        pass  # the VecEnv owns the simulator


# ------------------------------------------------------------------------- SyncVecEnv


class _SpaceEnv(Env):
    """An env that only has spaces: the inner env of the per-env ``Perturb`` wrappers.

    ``SyncVecEnv`` calls the wrapper hooks (``on_reset``, ``on_step``,
    ``observation``) itself, so the wrapper never steps this env.
    """

    def __init__(self, spec, action_space, observation_space):
        self._spec, self._action, self._observation = spec, action_space, observation_space

    @property
    def spec(self):
        return self._spec

    @property
    def action_space(self):
        return self._action

    @property
    def observation_space(self):
        return self._observation

    def reset(self, *, seed=None, options=None):
        raise RuntimeError("_SpaceEnv does not run")

    def step(self, action, *, modes=None, dt=None):
        raise RuntimeError("_SpaceEnv does not run")

    def close(self):
        pass


class SyncVecEnv(VecEnv):
    """A ``VecEnv`` over a list of single high-level envs, stepped one after the other.

    ``env_fns`` make the envs (one call each). ``array_api`` is ``"numpy"`` or
    ``"torch"`` (tensors on ``device``). This is the CPU fallback for any env id.

    ``perturb`` (items, a preset name or a config of ``vuer_env.perturb``) gives
    each env its own ``Perturb`` wrapper: env ``i`` gives exactly the values of
    ``Perturb(env, items, seed=s + i)`` after ``reset(seed=s)``.
    """

    def __init__(
        self,
        env_fns: Sequence[Callable[[], Env]],
        *,
        array_api: str = "numpy",
        device: str = "cpu",
        perturb=None,
        reward_fn: Callable | None = None,
        terminated_fn: Callable | None = None,
    ):
        if not env_fns:
            raise ValueError("SyncVecEnv needs at least one env")
        if array_api not in ("numpy", "torch"):
            raise ValueError("array_api is 'numpy' or 'torch'")
        self.num_envs = len(env_fns)
        self.array_api, self.device = array_api, device
        self.reward_fn, self.terminated_fn = reward_fn, terminated_fn
        self._make_envs(env_fns)
        self.perturb = perturb_items(perturb) or None
        self._perturbers = None
        if self.perturb:
            inner = _SpaceEnv(
                self._single_spec, self.single_action_space, self.single_observation_space
            )
            self._perturbers = [Perturb(inner, self.perturb, seed=0) for _ in range(self.num_envs)]
            self.single_observation_space = self._perturbers[0].observation_space
        self._init_episodes()
        self.last_obs = None
        self._obs_rows: list[Any] = [None] * self.num_envs

    def _make_envs(self, env_fns) -> None:
        self.envs = [fn() for fn in env_fns]
        first = self.envs[0]
        self.single_action_space = first.action_space
        self.single_observation_space = first.observation_space
        self._single_spec = first.spec

    def _on_seed(self, index: int, seed: int) -> None:
        if self._perturbers is not None:
            wrapper = self._perturbers[index]
            wrapper._setup(wrapper.items, seed, wrapper.index)

    # -------------------------------------------------------- per-env calls

    def _reset_envs(self, ids, seeds, options) -> list[tuple[Any, dict]]:
        return [
            self.envs[i].reset(seed=s, options=options) for i, s in zip(ids, seeds, strict=True)
        ]

    def _step_envs(self, actions: list[Any]) -> list[tuple]:
        return [env.step(action) for env, action in zip(self.envs, actions, strict=True)]

    def _perturbed_reset(self, i: int, observation, info):
        if self._perturbers is None:
            return observation
        wrapper = self._perturbers[i]
        wrapper.on_reset(observation, info)
        return wrapper.observation(observation)

    def _perturbed_step(self, i: int, observation, info):
        if self._perturbers is None:
            return observation
        wrapper = self._perturbers[i]
        wrapper.on_step(observation, info)
        return wrapper.observation(observation)

    # -------------------------------------------------------------- API

    def reset(self, *, seed=None, env_ids=None, options=None):
        ids = self._env_ids(env_ids)
        if any(row is None for j, row in enumerate(self._obs_rows) if j not in ids):
            raise RuntimeError("reset() all envs before a partial reset")
        seeds = self._begin_episodes(ids, seed)
        infos = {}
        results = self._reset_envs(ids, seeds, options)
        for i, (observation, info) in zip(ids, results, strict=True):
            self._obs_rows[i] = self._perturbed_reset(i, observation, info)
            infos[i] = info
        self.last_obs = self._out(_stack(self._obs_rows))
        return self.last_obs, {"env_infos": infos, "episode_seeds": self.episode_seeds.copy()}

    def step(self, actions):
        if self.last_obs is None:
            raise RuntimeError("Call reset() before step()")
        actions = tree_map(_to_numpy, actions)
        rows = [_row(actions, i) for i in range(self.num_envs)]
        results = self._step_envs(rows)
        self.episode_steps += 1
        rewards = np.array([float(r[1]) for r in results], dtype=np.float32)
        terminated = np.array([bool(r[2]) for r in results])
        truncated = np.array([bool(r[3]) for r in results])
        infos = [r[4] for r in results]
        clean = _stack([r[0] for r in results])
        if self.reward_fn is not None:
            rewards = rewards + np.asarray(self.reward_fn(clean, actions), dtype=np.float32)
        if self.terminated_fn is not None:
            terminated = terminated | np.asarray(self.terminated_fn(clean), dtype=bool)
        for i, r in enumerate(results):
            self._obs_rows[i] = self._perturbed_step(i, r[0], r[4])
        final = _stack(self._obs_rows)
        done = np.flatnonzero(terminated | truncated)
        if len(done):
            seeds = self._begin_episodes(done, None)
            results = self._reset_envs(done, seeds, None)
            for i, (observation, info) in zip(done, results, strict=True):
                self._obs_rows[i] = self._perturbed_reset(i, observation, info)
            obs = _stack(self._obs_rows)
        else:
            obs = final
        mask = np.zeros(self.num_envs, dtype=bool)
        mask[done] = True
        info = {
            "final_obs": self._out(final),
            "_final_obs": self._out(mask),
            "episode_steps": self._out(self.episode_steps.copy()),
            "env_infos": infos,
        }
        if all("ready" in item for item in infos):  # option envs (vuer_env.option)
            info["ready"] = self._out(np.array([bool(i["ready"]) for i in infos]) | mask)
        self.last_obs = self._out(obs)
        return (
            self.last_obs,
            self._out(rewards),
            self._out(terminated),
            self._out(truncated),
            info,
        )

    def view(self, index: int) -> VecEnvView:
        return VecEnvView(self, index)

    def close(self) -> None:
        for env in getattr(self, "envs", []):
            env.close()

    # -------------------------------------------------------------- helpers

    def _out(self, tree):
        if self.array_api == "numpy":
            return tree
        import torch

        return tree_map(lambda leaf: torch.as_tensor(np.asarray(leaf), device=self.device), tree)


# ----------------------------------------------------------------------- SubprocVecEnv


def _worker(remote, parent, env_fn) -> None:
    parent.close()
    env = None
    try:
        env = env_fn()
        while True:
            command, payload = remote.recv()
            if command == "step":
                remote.send(("ok", env.step(payload)))
            elif command == "reset":
                seed, options = payload
                remote.send(("ok", env.reset(seed=seed, options=options)))
            elif command == "describe":
                spec = env.spec
                remote.send(
                    (
                        "ok",
                        (
                            None if spec is None else spec.to_dict(),
                            env.action_space.describe(),
                            env.observation_space.describe(),
                        ),
                    )
                )
            elif command == "close":
                remote.send(("ok", None))
                break
    except (EOFError, KeyboardInterrupt):
        pass
    except Exception:  # noqa: BLE001 - report every worker error to the parent
        remote.send(("error", traceback.format_exc()))
    finally:
        if env is not None:
            env.close()
        remote.close()


class SubprocVecEnv(SyncVecEnv):
    """``SyncVecEnv`` with one worker process per env; the envs step in parallel.

    ``env_fns`` must be picklable for the ``spawn`` start method (module-level
    functions or ``functools.partial`` of them).
    """

    def __init__(self, env_fns, *, context: str = "spawn", **options):
        self._context = mp.get_context(context)
        super().__init__(env_fns, **options)

    def _make_envs(self, env_fns) -> None:
        from .spaces import from_description

        self._remotes, self._processes = [], []
        for fn in env_fns:
            parent, child = self._context.Pipe()
            process = self._context.Process(target=_worker, args=(child, parent, fn), daemon=True)
            process.start()
            child.close()
            self._remotes.append(parent)
            self._processes.append(process)
        self._remotes[0].send(("describe", None))
        spec, action, observation = self._receive(self._remotes[0])
        self.single_action_space = from_description(action)
        self.single_observation_space = from_description(observation)
        self._single_spec = None if spec is None else EnvSpec.from_dict(spec)

    @staticmethod
    def _receive(remote):
        status, value = remote.recv()
        if status == "error":
            raise RuntimeError(f"SubprocVecEnv worker failed:\n{value}")
        return value

    def _reset_envs(self, ids, seeds, options):
        for i, seed in zip(ids, seeds, strict=False):
            self._remotes[i].send(("reset", (seed, options)))
        return [self._receive(self._remotes[i]) for i in ids]

    def _step_envs(self, actions):
        for remote, action in zip(self._remotes, actions, strict=False):
            remote.send(("step", action))
        return [self._receive(remote) for remote in self._remotes]

    def close(self) -> None:
        for remote in getattr(self, "_remotes", []):
            try:
                remote.send(("close", None))
                remote.recv()
            except (BrokenPipeError, EOFError, OSError):
                pass
        for process in getattr(self, "_processes", []):
            process.join(timeout=5)
            if process.is_alive():
                process.terminate()


# --------------------------------------------------------------------------- registry

_VEC_REGISTRY: dict[str, Callable[..., VecEnv]] = {}
_VEC_PLUGINS_LOADED = False


def register_vec(vec_id: str, entry_point: str | Callable[..., VecEnv]) -> None:
    """Register a native ``VecEnv`` id. ``entry_point(num_envs=N, **kw)`` builds it.

    ``entry_point`` is a callable or an import string ``"module:attr"`` (lazy).
    """
    current = _VEC_REGISTRY.get(vec_id)
    if current is not None and current != entry_point:
        raise ValueError(f"vec env id already registered: {vec_id}")
    _VEC_REGISTRY[vec_id] = entry_point


def _load_vec_plugins() -> None:
    global _VEC_PLUGINS_LOADED
    if _VEC_PLUGINS_LOADED:
        return
    _VEC_PLUGINS_LOADED = True
    for plugin in importlib.metadata.entry_points(group=VEC_ENTRY_POINT_GROUP):
        try:
            loaded = plugin.load()
            if callable(loaded) and not inspect.ismodule(loaded):
                loaded()
        except Exception as error:  # one broken package must not hide the others
            warnings.warn(
                f"vuer_env: vec env plugin {plugin.name!r} failed: {error!r}",
                RuntimeWarning,
                stacklevel=2,
            )


def list_vec() -> list[str]:
    """The registered native ``VecEnv`` ids."""
    _load_vec_plugins()
    return sorted(_VEC_REGISTRY)


def _load(entry_point):
    if not isinstance(entry_point, str):
        return entry_point
    module, _, attribute = entry_point.partition(":")
    target = importlib.import_module(module)
    for name in attribute.split("."):
        target = getattr(target, name)
    return target


def make_vec(
    env_id: str,
    num_envs: int,
    *,
    processes: bool = False,
    high_level: Callable[[Env], Env] | None = None,
    array_api: str | None = None,
    device: str | None = None,
    perturb=None,
    reward_fn: Callable | None = None,
    terminated_fn: Callable | None = None,
    **overrides,
) -> VecEnv:
    """Build a ``VecEnv`` of ``num_envs`` envs by id.

    A native id (``register_vec``) builds its own ``VecEnv``. Any other id is an id
    of ``vuer_env.make``: ``make_vec`` builds a ``SyncVecEnv`` (``SubprocVecEnv``
    with ``processes=True``) of ``high_level(vuer_env.make(env_id, **overrides))``.
    ``high_level`` wraps the single env in its high-level env; ``None`` uses the
    env as it is. ``functools.partial`` keeps the factory picklable for processes.
    ``array_api=None`` is the default of the kind: ``"torch"`` for native GPU envs,
    ``"numpy"`` for ``SyncVecEnv``. ``device=None`` is the default of the kind
    (``"cuda:0"`` for native GPU envs, ``"cpu"`` for ``SyncVecEnv``).
    """
    _load_vec_plugins()
    options = {
        "perturb": perturb,
        "reward_fn": reward_fn,
        "terminated_fn": terminated_fn,
    }
    if env_id in _VEC_REGISTRY:
        factory = _load(_VEC_REGISTRY[env_id])
        if device is not None:
            options["device"] = device
        return factory(
            num_envs=num_envs,
            array_api=array_api,
            processes=processes,
            **options,
            **overrides,
        )
    import functools

    env_fn = functools.partial(_make_single, env_id, high_level, overrides)
    kind = SubprocVecEnv if processes else SyncVecEnv
    return kind(
        [env_fn] * num_envs, array_api=array_api or "numpy", device=device or "cpu", **options
    )


def _make_single(env_id: str, high_level, overrides: dict) -> Env:
    from .registry import make

    env = make(env_id, **overrides)
    return high_level(env) if high_level is not None else env


def as_warp(tensor):
    """A Warp array that shares the memory of a torch tensor (no copy); needs ``warp``."""
    import warp as wp

    return wp.from_torch(tensor)
