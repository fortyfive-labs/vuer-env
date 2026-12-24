"""On-policy collection and evaluation through the environment contracts."""

import json
from collections import deque
from contextlib import ExitStack, nullcontext
from copy import copy
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory
from time import perf_counter
from typing import Protocol

import numpy as np
import torch
from vuer_env import make, registry
from vuer_env.core._factory import _connection_defaults, _env_setting

from .algorithms import PPO
from .config import (
    Training,
    configured,
    episode_seeds,
    first_eval_seed,
    is_remote,
    is_shared_memory,
)
from .dash import log_episodes, open_run, start_run
from .policy import ActorCritic, action_to_env, observation_groups, space_signature
from .resume import (
    check_settings,
    load_checkpoint,
    reset_seed,
    restore,
    training_state,
)
from .rollout import Rollout


class OnPolicyAlgorithm(Protocol):
    """Optimize one complete rollout and return scalar training diagnostics.

    An algorithm that also has ``state_dict`` and ``load_state_dict`` can be resumed.
    Its state must load with ``torch.load(weights_only=True)``."""

    def update(self, rollout: Rollout) -> dict[str, float]: ...


def open_env(target):
    """Open ``target``: a registered id (this process), a ``ws://``/``wss://`` URL
    (another machine) or a ``shm:///path`` socket (another container on this machine)."""
    remote, shared = is_remote(target), is_shared_memory(target)
    token = None
    if remote or shared:
        uri, token = _env_setting("URI"), _env_setting("TOKEN")
        if token and uri:
            if uri != target:
                raise ValueError(
                    "The configured token belongs to a different environment URI"
                )
            # Each prefix's token goes only to its own URI, as in vuer_env.make().
            token = _connection_defaults(target, None)[1]
    if remote and not token:
        raise ValueError(
            "Set VUER_ENV_TOKEN or DL_ENV_TOKEN when connecting to a remote simulator"
        )
    if not (remote or shared) and registry.get(target).kind == "robot":
        raise ValueError("vuer-lab requires a simulation environment")
    provider = make(target, token=token or None)
    kind = getattr(provider.spec, "backend", None)
    service_kind = getattr(provider, "backend_kind", None)
    if kind == "robot" or ((remote or shared) and (service_kind or kind) != "sim"):
        provider.close()
        raise ValueError("vuer-lab requires a simulation environment")
    return provider


class OnPolicyRunner:
    def __init__(
        self, config: Training, environments, policy, algorithm: OnPolicyAlgorithm
    ):
        self.cfg = config
        self.envs = environments
        self.policy = policy
        self.algorithm = algorithm
        self.env_steps = 0
        self.observations = [
            env.reset(seed=config.seed + i)[0] for i, env in enumerate(environments)
        ]
        self.returns = np.zeros(len(environments), dtype=np.float64)
        self.lengths = np.zeros(len(environments), dtype=np.int64)
        self.episodes = deque(maxlen=100)
        self.observation_space = environments[0].observation_space
        self.action_space = environments[0].action_space

    def _tensor(self, values, dtype=None):
        return torch.as_tensor(values, dtype=dtype, device=self.cfg.device)

    def _observations(self, observations):
        actor, critic = zip(
            *(
                observation_groups(self.observation_space, item)
                for item in observations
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
            next_actor, next_critic, rewards, terminated, truncated = [], [], [], [], []
            for i, (env, action) in enumerate(
                zip(self.envs, actions.cpu().numpy(), strict=True)
            ):
                observation, reward, done, timeout, _ = env.step(
                    action_to_env(self.action_space, action)
                )
                actor_obs_next, critic_obs_next = observation_groups(
                    self.observation_space, observation
                )
                next_actor.append(actor_obs_next)
                next_critic.append(critic_obs_next)
                rewards.append(reward)
                terminated.append(done)
                truncated.append(timeout)
                self.returns[i] += reward
                self.lengths[i] += 1
                if done or timeout:
                    self.episodes.append((self.returns[i], self.lengths[i]))
                    self.returns[i] = 0
                    self.lengths[i] = 0
                    observation, _ = env.reset()
                self.observations[i] = observation
            _, normal_next_critic = self.policy.observations(
                self._tensor(np.stack(next_actor)), self._tensor(np.stack(next_critic))
            )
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
        self.env_steps += len(self.envs) * self.cfg.rollout_steps
        rollout = Rollout(*(torch.stack(field) for field in zip(*batches, strict=True)))
        return rollout, torch.cat(raw_actor), torch.cat(raw_critic)

    def learn(self, run=None, save=None, *, update=0):
        started = perf_counter()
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
            * len(self.envs)
            / iteration_seconds,
        )


def save_policy(
    path, policy, cfg, action_space, observation_space, global_step, training=None
):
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
            **({} if training is None else {"training": training}),
        },
        temporary,
    )
    temporary.replace(path)


def train(cfg: Training, *, algorithm_factory=PPO) -> Path:
    cfg = configured(vars(cfg))
    cfg.parent, resumed = None, None
    if cfg.resume:
        resumed, cfg.parent = load_checkpoint(cfg.resume)
        check_settings(resumed, cfg)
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
            envs = []
            for _ in range(cfg.num_envs):
                env = open_env(cfg.target)
                stack.callback(env.close)
                envs.append(env)
            action_space, observation_space = (
                envs[0].action_space,
                envs[0].observation_space,
            )
            if any(
                env.action_space != action_space
                or env.observation_space != observation_space
                for env in envs[1:]
            ):
                raise ValueError("All training environments must use the same spaces")
            torch.manual_seed(cfg.seed)
            policy = ActorCritic(observation_space, action_space, cfg).to(cfg.device)
            if run is not None:
                run.params.set(
                    actor_features=policy.actor[0].in_features,
                    critic_features=policy.critic[0].in_features,
                    action_features=policy.action_dim,
                    policy_rate_hz=envs[0].spec.rate_hz
                    if envs[0].spec is not None
                    else None,
                )
            runner_cfg = copy(cfg)  # Its seed only picks the first resets.
            if resumed is not None:
                runner_cfg.seed = reset_seed(cfg, resumed["global_step"])
            runner = OnPolicyRunner(
                runner_cfg, envs, policy, algorithm_factory(policy, cfg)
            )
            updates = 0 if resumed is None else restore(resumed, runner)

            def save_periodic(update, step):
                if not cfg.checkpoint_interval:
                    return
                periodic = update % cfg.checkpoint_interval == 0
                values = (policy, cfg, action_space, observation_space, step)
                path = run_dir / "checkpoints" / f"step-{step}.pt"
                if periodic:
                    save_policy(path, *values)
                if periodic or step >= cfg.total_steps:
                    save_policy(
                        path.with_suffix(".train.pt"),
                        *values,
                        training=training_state(runner, cfg, update),
                    )

            global_step = runner.learn(run, save=save_periodic, update=updates)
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
        report = {}
        if cfg.eval_steps:
            seed = first_eval_seed(cfg)
            summary = evaluate(cfg.target, checkpoint, seed=seed, steps=cfg.eval_steps)
            summary["seed"] = seed
            report.update(summary)
            if run is not None:
                run.metrics("eval").log(
                    global_step=global_step,
                    return_sum=summary["reward"],
                    episodes=summary["episodes"],
                    steps=summary["steps"],
                )
        if seeds := episode_seeds(cfg):
            from .episodes import evaluate_checkpoint

            episodes = evaluate_checkpoint(
                cfg.target, checkpoint, seeds, max_steps=cfg.eval_max_episode_steps
            )
            report.update(episodes)
            if run is not None:
                log_episodes(run, cfg, episodes["summary"], global_step)
        if report:
            (run_dir / "evaluation.json").write_text(
                json.dumps(report, indent=2) + "\n"
            )
            if run is not None:
                run.files("reports").save_json(report, to="evaluation.json")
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
