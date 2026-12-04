"""``VecDummySlam``: a ``VecEnv`` with ``DummySlam`` in every env (``BatchedDummySlam``).

The batched form of ``DummySlam`` for training: the pose is the inner chassis pose
(``obs["chassis"]["pose"]``, the sim ground truth of a sim ``VecEnv``) moved into
the map frame by ``origin`` (the map pose of the chassis-pose frame: the spawn pose
for joint qpos), plus optional ``BatchedDrift``; the map is one static grid shared
by all envs; no LiDAR is needed. Goals go straight to the goal (a goal whose cell
or straight path is occupied is ``blocked``): the batched form has no path planner.

Action (batched): the inner action plus

* ``goal``: ``(N, 3)`` map-frame goals; a row of NaN sets no goal for that env;
* ``goal_mode``: ``(N,)`` 0 holonomic, 1 heading (default: holonomic);
* ``cancel``: ``(N,)`` bool.

In an env with an active goal (``status`` moving, or braking after one) the wrapper
drives the base: its command replaces ``chassis``. In the other envs ``chassis``
passes through, so a policy can drive the base itself and read ``obs["nav"]``.

Observation: the inner observation plus ``obs["nav"]`` with the keys of the
single env (``vuer_env.slam.base``), batched: ``pose`` (N, 3), ``goal`` (N, 3),
``status`` (N,) int8 index into ``NAV_STATUSES``, ``ready`` (N,), ``frame_id``
(N,), ``path`` (N, K, 2) (NaN rows without a goal). Autoreset envs start ``idle``.
On a CUDA device the per-step work is three fused calls (``torch.compile``) and no
device-to-host sync.
"""

from __future__ import annotations

import numpy as np

from ..spaces import Dict, Discrete, TensorSpace
from ..vector import VecEnv
from .base import NAV_STATUSES, nav_space
from .batched import HOLONOMIC, BatchedDrift, BatchedDummySlam, StaticGridTensor


def _torch():
    import torch

    return torch


class VecDummySlam(VecEnv):
    """``DummySlam`` over every env of a ``VecEnv`` (see the module docs)."""

    def __init__(
        self,
        env: VecEnv,
        *,
        grid=None,
        origin=(0.0, 0.0, 0.0),
        config=None,
        robot_radius_m: float = 0.3,
        drift: dict | None = None,
        seed: int | None = 0,
        path_points: int = 16,
        compile: bool | None = None,
    ):
        torch = _torch()
        from ..base_route import GoToPoseConfig
        from .base import POSITION_TOLERANCE_M, YAW_TOLERANCE_RAD

        self.env = env
        self.num_envs = env.num_envs
        self.device = str(getattr(env, "device", "cpu"))
        self._torch_device = torch.device(self.device)
        self.perturb, self.reward_fn, self.terminated_fn = (
            env.perturb,
            env.reward_fn,
            env.terminated_fn,
        )
        self._single_spec = getattr(env, "_single_spec", None)
        config = config or GoToPoseConfig(
            position_tolerance_m=POSITION_TOLERANCE_M, yaw_tolerance_rad=YAW_TOLERANCE_RAD
        )
        dense = None
        if grid is not None:
            dense = (
                grid
                if isinstance(grid, StaticGridTensor)
                else StaticGridTensor.from_static_grid(grid, self._torch_device)
            )
        self.grid = grid
        drifter = (
            BatchedDrift(self.num_envs, self._torch_device, seed=seed, **drift) if drift else None
        )
        self.slam = BatchedDummySlam(
            self.num_envs,
            self._torch_device,
            config=config,
            grid=dense,
            robot_radius_m=robot_radius_m,
            path_points=path_points,
            drift=drifter,
            compile=compile,
            origin=origin,
        )
        rate = float(getattr(self._single_spec, "rate_hz", 0.0) or 50.0)
        self._dt = 1.0 / rate
        inner_action = env.single_action_space
        self.single_action_space = Dict(
            {
                **inner_action.spaces,
                "goal": TensorSpace((3,), names=("x", "y", "yaw"), unit="m, m, rad"),
                "goal_mode": Discrete(2),
                "cancel": Discrete(2),
            },
            required=False,
        )
        inner_obs = env.single_observation_space
        self.single_observation_space = Dict(
            {**inner_obs.spaces, "nav": nav_space(False, batched=True)}, required=inner_obs.required
        )
        self._numpy = False

    @property
    def origin(self) -> tuple[float, float, float]:
        return self.slam.origin

    # ---------------------------------------------------------------- conversion

    def _tensor(self, value):
        torch = _torch()
        if isinstance(value, torch.Tensor):
            return value.to(self._torch_device)
        self._numpy = True
        return torch.as_tensor(np.asarray(value), device=self._torch_device)

    def _out(self, value):
        return value.cpu().numpy() if self._numpy else value

    def _with_nav(self, observation, done=None):
        raw = self._tensor(observation["chassis"]["pose"])
        nav = self.slam.observe(raw, done)
        return {**observation, "nav": {k: self._out(v) for k, v in nav.items()}}

    # ---------------------------------------------------------------- API

    def reset(self, *, seed=None, env_ids=None, options=None):
        torch = _torch()
        observation, info = self.env.reset(seed=seed, env_ids=env_ids, options=options)
        done = torch.ones(self.num_envs, dtype=torch.bool, device=self._torch_device)
        if env_ids is not None:
            done = torch.zeros_like(done)
            done[self._tensor(np.asarray(self._env_ids(env_ids))).long()] = True
        return self._with_nav(observation, done), info

    def step(self, actions):
        torch = _torch()
        actions = dict(actions)
        goal = actions.pop("goal", None)
        mode = actions.pop("goal_mode", None)
        cancel = actions.pop("cancel", None)
        if cancel is not None:
            self.slam.cancel(self._tensor(cancel).bool())
        if goal is not None:
            goal = self._tensor(goal).to(self.slam.dtype)
            modes = (
                self._tensor(mode).long()
                if mode is not None
                else torch.full((self.num_envs,), HOLONOMIC, device=self._torch_device)
            )
            self.slam.set_goals(torch.isfinite(goal).all(1), goal, modes, self.slam.poses)
        self.slam.step(self.slam.poses, self._dt)
        chassis = actions.get("chassis")
        actions["chassis"] = self._out(
            self.slam.merge(None if chassis is None else self._tensor(chassis))
        )
        observation, reward, terminated, truncated, info = self.env.step(actions)
        done = self._tensor(terminated).bool() | self._tensor(truncated).bool()
        return self._with_nav(observation, done), reward, terminated, truncated, info

    def view(self, index: int):
        return self.env.view(index)

    def close(self) -> None:
        self.env.close()

    def __getattr__(self, name):
        if name == "env":
            raise AttributeError(name)
        return getattr(self.env, name)

    @staticmethod
    def status_names(status) -> list[str]:
        """``NAV_STATUSES`` names of a batched ``status`` array."""
        return [NAV_STATUSES[int(s)] for s in np.asarray(status).reshape(-1)]


__all__ = ["VecDummySlam"]
