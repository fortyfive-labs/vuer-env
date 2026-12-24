"""Proximal Policy Optimization over an on-policy batch."""

import torch
from torch.distributions import kl_divergence
from torch.nn.utils import clip_grad_norm_

from ..rollout import Rollout


def generalized_advantage(rollout: Rollout, gamma: float, gae_lambda: float):
    """Bootstrap a time limit from its final value and stop traces at every reset."""
    bootstrap = ~rollout.terminated
    continuation = ~(rollout.terminated | rollout.truncated)
    delta = rollout.reward + gamma * rollout.next_value * bootstrap - rollout.value
    advantages = torch.empty_like(delta)
    advantage = torch.zeros_like(delta[0])
    for index in range(len(delta) - 1, -1, -1):
        advantage = delta[index] + gamma * gae_lambda * continuation[index] * advantage
        advantages[index] = advantage
    return advantages, advantages + rollout.value


class PPO:
    def __init__(self, policy, config):
        self.policy = policy
        self.cfg = config
        self.optimizer = torch.optim.Adam(policy.parameters(), lr=config.learning_rate)

    def state_dict(self) -> dict:
        return {"optimizer": self.optimizer.state_dict()}

    def load_state_dict(self, state: dict) -> None:
        if "optimizer" not in state:
            raise ValueError("missing PPO optimizer state")
        self.optimizer.load_state_dict(state["optimizer"])
        if any(p not in self.optimizer.state for p in self.policy.parameters()):
            raise ValueError("PPO optimizer state does not cover every parameter")

    def update(self, rollout: Rollout) -> dict[str, float]:
        cfg = self.cfg
        advantages, returns = generalized_advantage(rollout, cfg.gamma, cfg.gae_lambda)
        advantages = advantages.flatten()
        advantages = (advantages - advantages.mean()) / (
            advantages.std(unbiased=False) + 1e-8
        )
        returns = returns.flatten()
        observations = rollout.actor_obs.flatten(0, 1)
        critic_observations = rollout.critic_obs.flatten(0, 1)
        actions = rollout.actions.flatten(0, 1)
        old_parameters = rollout.old_parameters.flatten(0, 1)
        old_log_prob = rollout.log_prob.flatten()
        old_values = rollout.value.flatten()
        batch_size = cfg.batch_size or len(returns) // cfg.num_mini_batches
        if cfg.epochs < 1 or batch_size <= 0 or len(returns) % batch_size:
            raise ValueError(
                "PPO needs at least one epoch with evenly sized, nonempty minibatches"
            )
        diagnostics = []
        for _ in range(cfg.epochs):
            batch_order = torch.randperm(len(returns), device=returns.device)
            for indices in batch_order.split(batch_size):
                distribution = self.policy.distribution(observations[indices])
                value = self.policy.value(critic_observations[indices])
                new_log_prob = distribution.log_prob(actions[indices])
                ratio = (new_log_prob - old_log_prob[indices]).exp()
                advantage = advantages[indices]
                clipped_ratio = ratio.clamp(1 - cfg.clip_ratio, 1 + cfg.clip_ratio)
                policy_loss = -torch.minimum(
                    ratio * advantage, clipped_ratio * advantage
                ).mean()
                clipped_value = old_values[indices] + (
                    value - old_values[indices]
                ).clamp(-cfg.clip_ratio, cfg.clip_ratio)
                value_error = (value - returns[indices]).square()
                if cfg.clip_value_loss:
                    value_error = torch.maximum(
                        value_error, (clipped_value - returns[indices]).square()
                    )
                value_loss = value_error.mean()
                entropy = distribution.entropy().mean()
                with torch.no_grad():
                    previous = self.policy.distribution_from_parameters(
                        old_parameters[indices]
                    )
                    kl = kl_divergence(previous, distribution).mean()
                    clipped = ((ratio - 1).abs() > cfg.clip_ratio).float().mean()
                    self._adjust_learning_rate(float(kl))

                loss = (
                    policy_loss
                    + cfg.value_loss_coef * value_loss
                    - cfg.entropy_coef * entropy
                )
                self.optimizer.zero_grad(set_to_none=True)
                loss.backward()
                grad_norm = clip_grad_norm_(
                    self.policy.parameters(), cfg.max_grad_norm, error_if_nonfinite=True
                )
                self.optimizer.step()
                self.policy.constrain_std()
                diagnostics.append(
                    torch.stack(
                        (
                            policy_loss.detach(),
                            value_loss.detach(),
                            entropy.detach(),
                            kl,
                            clipped,
                            grad_norm,
                        )
                    )
                )
        metrics = torch.stack(diagnostics).mean(dim=0).cpu().tolist()
        result = dict(
            zip(
                (
                    "policy_loss",
                    "value_loss",
                    "entropy",
                    "kl",
                    "clip_fraction",
                    "gradient_norm",
                ),
                metrics,
                strict=True,
            ),
            learning_rate=self.optimizer.param_groups[0]["lr"],
        )
        if not self.policy.discrete:
            result["action_std_mean"] = float(self.policy.std.detach().mean())
        return result

    def _adjust_learning_rate(self, kl: float):
        if self.cfg.schedule != "adaptive":
            return
        for group in self.optimizer.param_groups:
            if kl > 2 * self.cfg.desired_kl:
                group["lr"] = max(1e-5, group["lr"] / 1.5)
            elif 0 < kl < self.cfg.desired_kl / 2:
                group["lr"] = min(1e-2, group["lr"] * 1.5)
