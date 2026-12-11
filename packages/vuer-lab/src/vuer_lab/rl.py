"""Policy playback with the same call pattern as mjlab."""

import torch

from .training import load_policy


class VecEnv:
    """Adapt the native simulator for the checkpoint runner."""

    def __init__(self, env, *, clip_actions=None):
        self.env = env
        self.clip_actions = clip_actions

    def reset(self, **kwargs):
        return self.env.reset(**kwargs)

    def step(self, actions):
        if self.clip_actions is not None:
            actions = actions.clamp(-self.clip_actions, self.clip_actions)
        return self.env.step(actions)

    def close(self):
        self.env.close()

    @property
    def observation_space(self):
        return self.env.observation_space

    @property
    def action_space(self):
        return self.env.action_space


class PolicyRunner:
    """Load a Vuer Lab checkpoint and expose its deterministic inference callable."""

    def __init__(self, env, _train_cfg, *, device="cpu"):
        self.env = env
        self.device = torch.device(device)
        self.policy = None

    def load(self, path, *, load_cfg=None, strict=True, map_location=None):
        if load_cfg is not None and load_cfg != {"actor": True}:
            raise ValueError("Only actor inference is supported by the rollout runner")
        self.policy = load_policy(
            self.env,
            path,
            self.env.env.cfg.task_id,
            strict=strict,
            map_location=map_location or self.device,
        ).to(self.device).eval()

    def get_inference_policy(self, *, device=None):
        if self.policy is None:
            raise RuntimeError("Load a Vuer Lab checkpoint before requesting inference")
        policy = self.policy.to(device or self.device)

        @torch.inference_mode()
        def inference(observations):
            actor, _ = policy.observations(observations["actor"], observations["critic"])
            return policy.distribution(actor).mode

        return inference
