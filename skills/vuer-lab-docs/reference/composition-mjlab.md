# mjlab training and Rigs composition

Use mjlab to define a batched reinforcement learning task. Use Rigs to assemble and run a robot in a scene. The S1 servo uses both. It trains in mjlab and runs the exported policy in a Rigs controller.

## Run a training step in mjlab

`ManagerBasedRlEnvCfg` holds two kinds of configuration. `SceneCfg` describes which entities, terrain, and sensors to build and how many environments to run in parallel. Named manager terms define what the policy controls, what it observes, and how the task scores, ends, or resets an episode. A term can use `SceneEntityCfg` to select named joints or bodies on an entity.

This excerpt shortens `train/s1_servo/check_env.py`. The check registers the S1 task before loading its configuration. Run the full script from the mjlab environment described in the training guide.

```python
cfg = load_env_cfg("Rigs-S1-Servo")
cfg.scene.num_envs = 16

env = ManagerBasedRlEnv(cfg=cfg, device=device)
term = env.action_manager.get_term("joint_pos")
obs, _ = env.reset()
print("action joints:", term.target_names)
print("actor obs dim:", obs["actor"].shape)

action = torch.zeros(16, term.action_dim, device=device)
for _ in range(250):
    obs, *_ = env.step(action)
print("finite:", torch.isfinite(obs["actor"]).all().item())
env.close()
```

The action term identifies the target joints and determines the number of action values per environment. The observation manager builds the `actor` input. A call to `step` advances each environment by five 4 ms physics ticks in this task, so 250 policy steps represent five simulated seconds. Reward and termination terms run on the policy step. [mjlab environment configuration](https://github.com/mujocolab/mjlab/blob/main/docs/source/environment_config.rst) · [mjlab step implementation](https://github.com/mujocolab/mjlab/blob/main/src/mjlab/envs/manager_based_rl_env.py) · [S1 training guide](guide-training.md)

## Resolve the asset files

A DreamLake bundle reference selects asset files by bundle, version, and entry. In `tests/test_bundle_pin.py`, a stubbed CLI records the requested entry and returns fixture files. The test checks the exact pin sent to the CLI and the directory returned to the caller.

```python
calls = []
monkeypatch.setattr(
    assets.subprocess, "run", _fake_pull("arm", {"m.xml": b"x"}, calls)
)
source = bundle_entry("fortyfive/flexiv", "rizon4s", 1, "arm", "Apache-2.0")
target = source.fetch(source)
assert calls == ["fortyfive/flexiv@1#rizon4s"]
assert target == cache / "bundles" / "fortyfive--flexiv@1--rizon4s" / "arm"
```

The production Rizon configuration has separate source pins for the arm and claw. Both parts can carry their own expected tree SHA-256. A separate test verifies that a mismatched tree is rejected. Mounting the claw on the arm happens in the robot configuration after the files are resolved.

## Assemble a robot and scene in Rigs

The composition fixture uses small local MJCF files. It welds a hand to an arm, places that assembly at `/robot`, and adds a floor and box from a scene layer. The test then checks a body name and the keyed finger state exposed by the compiled scene.

<figure className="doc-figure themed-svg">
  <img src="/mjlab-composition-layers.svg" width="480" height="232" alt="Arm and hand parts are welded under /robot. The scene layer places a floor and box. The stage compiles them into one MuJoCo model and exposes keyed state." />
</figure>

This excerpt combines the fixture setup in `tests/compose_fixtures.py` with assertions from `test_keys_follow_part_paths` in `tests/test_compose.py`.

```python
robot = compose(arm(), hand(), weld=WELD, name="robot")
stage = Stage([
    scene_layer(),
    Layer("model", parts={"/robot": Placement(robot, ROBOT_BASE)}),
])
compiled = stage.compile()

assert compiled.model.body("/robot/hand_left/base").id > 0
assert compiled.keys["/robot/hand_left/fingers"].kind == "joints"
assert compiled.keys["/objects/box/pose"].kind == "free"
```

A stronger layer can override a mount pose or actuator gain without editing the model files. `test_layer_strength_order` verifies that a calibration layer sets an actuator gain to 80 and a stronger session layer changes it to 5. For state transfer, use the compiled stage's keys or `StateLoader`. [Rigs Composition API](api-compose.md) · [USD scene interoperability](simulation-scene-interop.md)

## Export the policy and run it in Rigs

`train/s1_servo/export_policy.py` exports the trained checkpoint for the Rigs S1 controller. The rollout environment is built separately. The controller runs behind the `vuer_env` interface, where the caller uses `reset` and `step`. Joint order, observation fields and normalization, target frames, action scaling, and control rates must agree across training and rollout.

<figure className="doc-figure themed-svg">
  <img src="/mjlab-s1-handoff.svg" width="480" height="140" alt="The S1 servo trains in mjlab, exports a policy from a checkpoint, and runs in Rigs. Both environments must agree on joint order, observations, coordinate frames, action scales, and rates." />
</figure>

[Read the S1 training and evaluation guide](guide-training.md) · [Wrap a rollout environment](guide-wrap-an-environment.md)
