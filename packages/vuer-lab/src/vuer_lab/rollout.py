"""Collected transitions shared by the runner and on-policy algorithms."""

from dataclasses import dataclass

from torch import Tensor


@dataclass
class Rollout:
    actor_obs: Tensor
    critic_obs: Tensor
    actions: Tensor
    old_parameters: Tensor
    log_prob: Tensor
    value: Tensor
    reward: Tensor
    next_value: Tensor
    terminated: Tensor
    truncated: Tensor
