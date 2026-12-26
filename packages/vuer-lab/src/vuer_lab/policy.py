"""Actor and critic networks independent of the optimization algorithm."""

from math import prod

import numpy as np
import torch
from torch import nn
from torch.distributions import Categorical, Independent, Normal

from vuer_env.spaces import Box, Dict, Discrete


def flatten(space, value):
    if isinstance(space, Box):
        array = np.asarray(value, dtype=np.float32)
        if array.shape != space.shape:
            raise ValueError(
                f"Observation shape {array.shape} does not match {space.shape}"
            )
        return array.reshape(-1).copy()
    if isinstance(space, Discrete):
        if not space.contains(value):
            raise ValueError(f"Discrete observation {value!r} is outside its space")
        result = np.zeros(space.n, dtype=np.float32)
        result[int(value) - space.start] = 1
        return result
    if isinstance(space, Dict):
        return np.concatenate(
            [
                flatten(child, value[name])
                if name in value or space.required
                else np.zeros(width(child), dtype=np.float32)
                for name, child in space.items()
            ]
        )
    raise TypeError(f"Unsupported observation space {type(space).__name__}")


def width(space):
    if isinstance(space, Box):
        return prod(space.shape)
    if isinstance(space, Discrete):
        return space.n
    if isinstance(space, Dict):
        return sum(width(child) for child in space.values())
    raise TypeError(f"Unsupported space {type(space).__name__}")


def observation_spaces(space):
    if isinstance(space, Dict):
        actor_key = policy_observation_key(space)
        if actor_key is not None:
            return space[actor_key], space.spaces.get("critic", space[actor_key])
    return space, space


def policy_observation_key(space):
    if "actor" in space.spaces and "policy" in space.spaces:
        raise ValueError("Choose one policy observation group: actor or policy")
    if "actor" in space.spaces:
        return "actor"
    if "policy" in space.spaces:
        return "policy"
    if "critic" in space.spaces:
        raise ValueError(
            "A critic observation group requires a separate actor or policy group"
        )
    return None


def policy_observation(space, value):
    """The part of an observation that the policy may see: its actor or policy group.

    An environment without groups shows the policy its whole observation.
    """
    key = policy_observation_key(space) if isinstance(space, Dict) else None
    return value if key is None else value[key]


def observation_groups(space, value):
    actor_key = policy_observation_key(space) if isinstance(space, Dict) else None
    if actor_key is not None:
        critic_key = "critic" if "critic" in space.spaces else actor_key
        return flatten(space[actor_key], value[actor_key]), flatten(
            space[critic_key], value[critic_key]
        )
    vector = flatten(space, value)
    return vector, vector


def space_signature(space):
    if isinstance(space, Dict):
        return {
            "kind": "dict",
            "required": space.required,
            "items": [[key, space_signature(child)] for key, child in space.items()],
        }
    return space.describe()


def action_to_env(space, value):
    if isinstance(space, Discrete):
        return int(np.asarray(value).reshape(-1)[0]) + space.start
    if isinstance(space, Box):
        reshaped = np.asarray(value).reshape(space.shape)
        return np.clip(reshaped, space.low, space.high).astype(space.dtype)
    items, position = {}, 0
    for name, child in space.items():
        length = width(child)
        items[name] = action_to_env(child, value[position : position + length])
        position += length
    return items


def action_width(space):
    if isinstance(space, Discrete):
        return space.n
    if isinstance(space, Box):
        return width(space)
    if isinstance(space, Dict):
        if any(isinstance(child, Discrete) for child in space.values()):
            raise TypeError("Dictionary actions require continuous Box spaces")
        return sum(action_width(child) for child in space.values())
    raise TypeError(f"Unsupported action space {type(space).__name__}")


class RunningMoments(nn.Module):
    def __init__(self, size, epsilon=0.01, clip=10.0):
        super().__init__()
        self.register_buffer("count", torch.zeros(()))
        self.register_buffer("mean", torch.zeros(size))
        self.register_buffer("variance", torch.ones(size))
        self.epsilon = epsilon
        self.clip = clip

    @torch.no_grad()
    def update(self, data):
        count = len(data)
        delta = data.mean(dim=0) - self.mean
        total = self.count + count
        self.variance.copy_(
            (
                self.variance * self.count
                + data.var(dim=0, unbiased=False) * count
                + delta.square() * self.count * count / total
            )
            / total
        )
        self.mean.add_(delta * count / total)
        self.count.copy_(total)

    def forward(self, data):
        scale = self.variance.clamp_min(0).sqrt() + self.epsilon
        normalized = ((data - self.mean) / scale).clamp(-self.clip, self.clip)
        return torch.where(self.count > 0, normalized, data)


def mlp(input_width, output_width, hidden_dims):
    modules = []
    for size in hidden_dims:
        modules.extend((nn.Linear(input_width, size), nn.ELU()))
        input_width = size
    modules.append(nn.Linear(input_width, output_width))
    return nn.Sequential(*modules)


class ActorCritic(nn.Module):
    def __init__(self, observation_space, action_space, config):
        super().__init__()
        actor_obs, critic_obs = observation_spaces(observation_space)
        actor_dim, critic_dim = width(actor_obs), width(critic_obs)
        self.action_dim = action_width(action_space)
        self.discrete = isinstance(action_space, Discrete)
        self.actor = mlp(actor_dim, self.action_dim, config.hidden_dims)
        self.critic = mlp(critic_dim, 1, config.hidden_dims)
        if not self.discrete:
            self.std = nn.Parameter(
                torch.full((self.action_dim,), config.init_noise_std)
            )
        self.actor_moments = (
            RunningMoments(actor_dim)
            if config.normalize_observations
            else nn.Identity()
        )
        self.critic_moments = (
            RunningMoments(critic_dim)
            if config.normalize_observations
            else nn.Identity()
        )

    def observations(self, actor, critic, *, update=False):
        if update and isinstance(self.actor_moments, RunningMoments):
            self.actor_moments.update(actor)
            self.critic_moments.update(critic)
        return self.actor_moments(actor), self.critic_moments(critic)

    def distribution_parameters(self, observation):
        output = self.actor(observation)
        if self.discrete:
            return output
        return torch.cat((output, self.std.clamp_min(1e-6).expand_as(output)), dim=-1)

    def distribution_from_parameters(self, parameters):
        if self.discrete:
            return Categorical(logits=parameters)
        location, scale = parameters.chunk(2, dim=-1)
        return Independent(Normal(location, scale), 1)

    def distribution(self, observation):
        return self.distribution_from_parameters(
            self.distribution_parameters(observation)
        )

    def value(self, observation):
        return self.critic(observation).squeeze(-1)

    @torch.no_grad()
    def constrain_std(self):
        if not self.discrete:
            self.std.clamp_(min=0.001)
