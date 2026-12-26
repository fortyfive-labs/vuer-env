# Flexiv Rizon 4s

The Rizon 4s illustrates how a registered environment defines its own joint groups and tools. The arm has a fixed base. Its arm group is named `arm`. The S1 has separate `arm_left` and `arm_right` groups.

| Registry ID | Use it to |
| --- | --- |
| `fortyfive/rizon4s-claw-desk-mujoco-v0` | Control the arm with a claw at a desk. |
| `fortyfive/rizon4s-wuji-right-mujoco-v0` | Inspect the arm with a Wuji hand on a tabletop. |

Get the available IDs from `vuer_env.registry.list(kind="sim")`. Inspect `env.spec.groups` and `env.action_space` after construction. Use the group names and limits in the selected environment when building actions.

## Inspect a registered arm

```python
from vuer_env import make

with make("fortyfive/rizon4s-claw-desk-mujoco-v0") as env:
    print(env.spec.groups["arm"])
    print(env.action_space)
```

The output lists seven arm joints and two action groups, `arm` and `gripper`.

## Use the shared control patterns

- [Save finger targets and measured positions by name](composition-robots-and-policies.md#name-signals-in-a-recording) with the V2 hand.
- Adapt the [joint control tutorial](examples-joint-control.md) to the `arm` group.
- Add [rate and delta wrappers](guide-wrap-an-environment.md) when the policy needs a different rate or action space.
- Inspect the [robot library evidence](evidence-robots.md) and [composition reference](api-compose.md) for the model and tool mounts.

Model assets are fetched from DreamLake on first use. The robot integrations package must be installed so the registry can find these environments.

[Compare with the Astribot S1 case](guide-case-astribot-s1.md)
