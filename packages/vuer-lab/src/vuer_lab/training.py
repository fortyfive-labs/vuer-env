"""On-policy collection and evaluation through the environment contracts."""

import json
import os
from collections import deque
from contextlib import ExitStack, nullcontext
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory
from time import perf_counter
from typing import Protocol

import numpy as np
import torch

from vuer_env import make, registry
from vuer_env.vector import SyncVecEnv, VecEnv, list_vec, make_vec, tree_map

from .algorithms import PPO
from .config import Training, configured, is_remote, is_shared_memory
from .dash import open_run, start_run
from .policy import ActorCritic, action_to_env, observation_groups, space_signature
from .rollout import Rollout


class OnPolicyAlgorithm(Protocol):
    """Optimize one complete rollout and return scalar training diagnostics."""

    def update(self, rollout: Rollout) -> dict[str, float]: ...


def open_env(target):
    """Open ``target``: a registered id (this process), a ``ws://``/``wss://`` URL
    (another machine) or a ``shm:///path`` socket (another container on this machine)."""
    remote, shared = is_remote(target), is_shared_memory(target)
    token = os.environ.get("VUER_ENV_TOKEN") if remote or shared else None
    if remote and not token:
        raise ValueError("Set VUER_ENV_TOKEN when connecting to a remote simulator")
    if not (remote or shared) and registry.get(target).kind == "robot":
        raise ValueError("vuer-lab requires a simulation environment")
    provider = make(target, token=token or None)
    kind = getattr(provider.spec, "backend", None)
    service_kind = getattr(provider, "backend_kind", None)
    if kind == "robot" or ((remote or shared) and (service_kind or kind) != "sim"):
        provider.close()
        raise ValueError("vuer-lab requires a simulation environment")
    return provider


def open_envs(target, num_envs: int, stack: ExitStack) -> VecEnv:
    """Open ``num_envs`` environments of ``target`` as one ``VecEnv``.

    A target registered as a native ``VecEnv`` (``vuer_env.register_vec``), such
    as a GPU simulator that batches its environments, steps them all in one
    call. Any other target opens one environment per index, stepped in turn.
    ``stack`` closes them.
    """
    if not (is_remote(target) or is_shared_memory(target)) and target in list_vec():
        envs = make_vec(target, num_envs, array_api="numpy")
        stack.callback(envs.close)
        if getattr(envs.spec, "backend", None) != "sim":
            raise ValueError("vuer-lab requires a simulation environment")
        return envs
    singles = []
    for _ in range(num_envs):
        env = open_env(target)
        stack.callback(env.close)
        singles.append(env)
    first = singles[0]
    if any(
        env.action_space != first.action_space
        or env.observation_space != first.observation_space
        for env in singles[1:]
    ):
        raise ValueError("All training environments must use the same spaces")
    # The stack closes the environments; the VecEnv only steps them.
    return SyncVecEnv([lambda env=env: env for env in singles], array_api="numpy")


def _rows(tree, count):
    return [tree_map(lambda leaf, i=i: leaf[i], tree) for i in range(count)]


def _stack(rows):
    return tree_map(lambda *leaves: np.stack([np.asarray(leaf) for leaf in leaves]), *rows)


class OnPolicyRunner:
    def __init__(
        self, config: Training, environments: VecEnv, policy, algorithm: OnPolicyAlgorithm
    ):
        if not isinstance(environments, VecEnv):  # a list of single environments
            environments = SyncVecEnv(
                [lambda env=env: env for env in environments], array_api="numpy"
            )
        self.cfg = config
        self.envs = environments
        self.num_envs = environments.num_envs
        self.policy = policy
        self.algorithm = algorithm
        self.env_steps = 0
        # Environment i starts from seed + i.
        self.observations, _ = environments.reset(seed=config.seed)
        self.returns = np.zeros(self.num_envs, dtype=np.float64)
        self.lengths = np.zeros(self.num_envs, dtype=np.int64)
        self.episodes = deque(maxlen=100)
        self.observation_space = environments.single_observation_space
        self.action_space = environments.single_action_space

    def _tensor(self, values, dtype=None):
        return torch.as_tensor(values, dtype=dtype, device=self.cfg.device)

    def _observations(self, observations):
        actor, critic = zip(
            *(
                observation_groups(self.observation_space, item)
                for item in _rows(observations, self.num_envs)
            ),
            strict=True,
        )
        return self._tensor(np.stack(actor)), self._tensor(np.stack(critic))

    @torch.no_grad()
    def collect(self):
        batches = []
        raw_actor, raw_critic = [], []
        for _ in range(self.cfg.rollout_steps):
            raw_actor_obs, raw_critic_obs = self._observations(self.observations)
            raw_actor.append(raw_actor_obs)
            raw_critic.append(raw_critic_obs)
            actor_obs, critic_obs = self.policy.observations(
                raw_actor_obs, raw_critic_obs
            )
            parameters = self.policy.distribution_parameters(actor_obs)
            distribution = self.policy.distribution_from_parameters(parameters)
            actions = distribution.sample()
            values = self.policy.value(critic_obs)
            env_actions = _stack(
                [
                    action_to_env(self.action_space, action)
                    for action in actions.cpu().numpy()
                ]
            )
            observations, rewards, terminated, truncated, info = self.envs.step(
                env_actions
            )
            # The VecEnv resets finished environments in the same step; the value
            # target uses the last observation of the finished episode.
            next_actor, next_critic = self._observations(
                info.get("final_obs", observations)
            )
            rewards = np.asarray(rewards, dtype=np.float32)
            terminated = np.asarray(terminated, dtype=bool)
            truncated = np.asarray(truncated, dtype=bool)
            self.returns += rewards
            self.lengths += 1
            for i in np.flatnonzero(terminated | truncated):
                self.episodes.append((self.returns[i], self.lengths[i]))
                self.returns[i] = 0
                self.lengths[i] = 0
            self.observations = observations
            _, normal_next_critic = self.policy.observations(next_actor, next_critic)
            batches.append(
                (
                    actor_obs,
                    critic_obs,
                    actions,
                    parameters,
                    distribution.log_prob(actions),
                    values,
                    self._tensor(rewards, torch.float32),
                    self.policy.value(normal_next_critic),
                    self._tensor(terminated, torch.bool),
                    self._tensor(truncated, torch.bool),
                )
            )
        self.env_steps += self.num_envs * self.cfg.rollout_steps
        rollout = Rollout(*(torch.stack(field) for field in zip(*batches, strict=True)))
        return rollout, torch.cat(raw_actor), torch.cat(raw_critic)

    def learn(self, run=None, save=None):
        started = perf_counter()
        update = 0
        while self.env_steps < self.cfg.total_steps:
            batch_start = perf_counter()
            rollout, actor, critic = self.collect()
            diagnostics = self.algorithm.update(rollout)
            self.policy.observations(actor, critic, update=True)
            update += 1
            if save is not None:
                save(update, self.env_steps)
            if run is not None:
                self.log_update(run, diagnostics, started, batch_start)
        return self.env_steps

    def log_update(self, run, diagnostics, started, batch_start):
        step = self.env_steps
        run.metrics("train").log(global_step=step, **diagnostics)
        if self.episodes:
            returns, lengths = zip(*self.episodes, strict=True)
            run.metrics("rollout").log(
                global_step=step,
                episode_return_mean=float(np.mean(returns)),
                episode_length_mean=float(np.mean(lengths)),
            )
        now = perf_counter()
        iteration_seconds = now - batch_start
        run.metrics("system").log(
            global_step=step,
            elapsed_seconds=now - started,
            iteration_seconds=iteration_seconds,
            env_steps_per_second=self.cfg.rollout_steps
            * self.num_envs
            / iteration_seconds,
        )


def save_policy(path, policy, cfg, action_space, observation_space, global_step):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    torch.save(
        {
            "format": 2,
            "global_step": global_step,
            "policy": policy.state_dict(),
            "action_space": space_signature(action_space),
            "observation_space": space_signature(observation_space),
            "hidden_dims": list(cfg.hidden_dims),
            "normalize_observations": cfg.normalize_observations,
        },
        temporary,
    )
    temporary.replace(path)


def train(cfg: Training, *, algorithm_factory=PPO) -> Path:
    cfg = configured(vars(cfg))
    run_dir = Path(cfg.output)
    run_dir.mkdir(parents=True, exist_ok=False)
    (run_dir / "params.json").write_text(json.dumps(vars(cfg), indent=2) + "\n")

    staging = (
        TemporaryDirectory(prefix="vuer-lab-") if cfg.dash_prefix else nullcontext()
    )
    with staging as upload_dir, open_run(cfg) as run:
        if run is not None:
            start_run(run, cfg, algorithm_factory.__name__)
        with ExitStack() as stack:
            envs = open_envs(cfg.target, cfg.num_envs, stack)
            action_space = envs.single_action_space
            observation_space = envs.single_observation_space
            torch.manual_seed(cfg.seed)
            policy = ActorCritic(observation_space, action_space, cfg).to(cfg.device)
            if run is not None:
                run.params.set(
                    actor_features=policy.actor[0].in_features,
                    critic_features=policy.critic[0].in_features,
                    action_features=policy.action_dim,
                    policy_rate_hz=envs.spec.rate_hz
                    if envs.spec is not None
                    else None,
                )
            runner = OnPolicyRunner(cfg, envs, policy, algorithm_factory(policy, cfg))

            def save_periodic(update, step):
                if cfg.checkpoint_interval and update % cfg.checkpoint_interval == 0:
                    path = run_dir / "checkpoints" / f"step-{step}.pt"
                    save_policy(
                        path, policy, cfg, action_space, observation_space, step
                    )

            global_step = runner.learn(run, save=save_periodic)
            checkpoint = run_dir / "policy.pt"
            save_policy(
                checkpoint, policy, cfg, action_space, observation_space, global_step
            )
        if run is not None:
            # The SDK takes ownership of the upload file. Keep the local policy.
            upload = Path(upload_dir) / checkpoint.name
            copyfile(checkpoint, upload)
            run.files("checkpoints").upload(
                str(upload), to=checkpoint.name, tags=["policy"]
            )
        if cfg.eval_steps:
            seed = (
                cfg.eval_seed
                if cfg.eval_seed is not None
                else (cfg.seed + cfg.num_envs) % 2**32
            )
            summary = evaluate(cfg.target, checkpoint, seed=seed, steps=cfg.eval_steps)
            summary["seed"] = seed
            (run_dir / "evaluation.json").write_text(
                json.dumps(summary, indent=2) + "\n"
            )
            if run is not None:
                run.metrics("eval").log(
                    global_step=global_step,
                    return_sum=summary["reward"],
                    episodes=summary["episodes"],
                    steps=summary["steps"],
                )
                run.files("reports").save_json(summary, to="evaluation.json")
        if run is not None:
            run.logs.info("Vuer Lab training completed")
    return checkpoint


def load_policy(env, checkpoint, target, *, strict=True, map_location="cpu"):
    state = torch.load(checkpoint, map_location=map_location, weights_only=True)
    if state.get("format") != 2:
        raise ValueError("Unsupported Vuer Lab checkpoint format")
    if (
        space_signature(env.action_space) != state["action_space"]
        or space_signature(env.observation_space) != state["observation_space"]
    ):
        raise ValueError("Checkpoint spaces must match the evaluation environment")
    cfg = configured(
        {
            "target": target,
            "hidden_dims": state["hidden_dims"],
            "normalize_observations": state["normalize_observations"],
        }
    )
    policy = ActorCritic(env.observation_space, env.action_space, cfg)
    policy.load_state_dict(state["policy"], strict=strict)
    return policy


@torch.inference_mode()
def evaluate(target: str, checkpoint: Path, *, seed: int, steps: int) -> dict:
    if steps < 1:
        raise ValueError("steps must be positive")
    with open_env(target) as env:
        policy = load_policy(env, checkpoint, target)
        observation, _ = env.reset(seed=seed)
        total_reward, episodes = 0.0, 0
        for _ in range(steps):
            actor, critic = observation_groups(env.observation_space, observation)
            actor, _ = policy.observations(
                torch.from_numpy(actor), torch.from_numpy(critic)
            )
            distribution = policy.distribution(actor)
            action = distribution.mode.cpu().numpy()
            observation, reward, terminated, truncated, _ = env.step(
                action_to_env(env.action_space, action)
            )
            total_reward += float(reward)
            if terminated or truncated:
                episodes += 1
                observation, _ = env.reset()
        return {"steps": steps, "episodes": episodes, "reward": total_reward}
