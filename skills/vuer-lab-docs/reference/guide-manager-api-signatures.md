# Classes and signatures

The [Manager API primer](guide-manager-api.md) uses a small Python example. Its manager classes are local to that example. The Vuer Env and Rigs classes below are implemented today. The mjlab names refer to mjlab's own API.

## Manager example

| Symbol | Signature | Purpose |
| --- | --- | --- |
| `Transition` | `Transition(position: float, next_position: float, action: float, goal: float)` | State and action for one completed step. |
| `RewardTerm` | `RewardTerm(measure: Callable[[Transition], float], weight: float)` | One measurement and its weight. The manager configuration supplies the term's name. |
| `RewardManager` | `RewardManager(terms: dict[str, RewardTerm])` | Holds the named terms. |
| `RewardManager.compute` | `compute(transition: Transition) -> tuple[float, dict[str, float]]` | Returns the total reward and the weighted contribution of each term. |
| `progress`, `action_cost` | `(t: Transition) -> float` | Measure progress toward the goal and the squared applied action. |
| `step` | `step(position: float, policy_action: float, goal: float)` | Applies one action and returns observation, reward, termination, truncation, and info. |

## Environment and factory

| Symbol | Main calls | Purpose |
| --- | --- | --- |
| [`Env`](api-interface.md#vuer_env.interface--env) | `reset(*, seed=None, options=None)`, `step(action, *, modes=None, dt=None)`, `close()` | Blocking environment. Exposes `spec`, `action_space`, and `observation_space`. |
| [`AsyncEnv`](api-interface.md#vuer_env.interface--asyncenv) | `await reset(*, seed=None, options=None)`, `await step(action, *, modes=None, dt=None)`, `await close()` | Async version of the same contract. |
| [`VecEnv`](api-vector.md#vuer_env.vector--vecenv) | `reset(*, seed=None, env_ids=None, options=None)`, `step(actions)`, `view(index)`, `close()` | Steps a batch together. `view(index)` exposes one slot for inspection or reset. |
| [`Wrapper`](api-wrappers.md#vuer_env.wrappers--wrapper), [`AsyncWrapper`](api-wrappers.md#vuer_env.wrappers--asyncwrapper) | `Wrapper(env)`, `AsyncWrapper(env)` | Hold the wrapped environment in `.env` and forward the environment methods. |
| [`make`](api-sync.md), [`aio.make`](api-aio.md) | `make(target="ws://127.0.0.1:8767", *, token=None, timeout=None, **overrides)` | Open a local environment by ID or connect to a remote environment by URL. Use `await` for `aio.make`. |
| [`make_vec`](api-vector.md) | `make_vec(env_id, num_envs, *, processes=False, high_level=None, array_api=None, device=None, perturb=None, reward_fn=None, terminated_fn=None, **overrides)` | Construct a training or evaluation batch. |

`reset` returns `(observation, info)`. `step` returns `(observation, reward, terminated, truncated, info)`. In `VecEnv`, actions, observations, rewards, and completion flags are batched. See [Environment architecture](guide-environment-architecture.md) for the proposed Gym and managed-task factory extensions.

## Scene build and playback

The scene classes in this table are implemented in this repository, in `rigs.compose`. Rigs resolves the layer stack, chooses the active parts and mounts, and applies named overrides. For example, an arm and hand can come from separate MJCF files. A `Weld` fixes the hand root to the arm flange, and a `Placement` puts the assembled robot in the scene.

MuJoCo provides `MjSpec`, the attachment API, and the model compiler. `Stage.compile()` uses them to attach the resolved parts and build an `MjModel`. Rigs then maps named state keys such as `/robot/hand_left/fingers` to the compiled model. The recording and playback classes use those keys to read or apply frames. An mjlab task can consume a robot's `MjSpec` through its own entity API. [Rigs composition walkthrough](composition-mjlab.md#assemble-a-robot-and-scene-in-rigs) · [MuJoCo model editing](https://mujoco.readthedocs.io/en/stable/programming/modeledit.html)

| Symbol | Main calls | Purpose |
| --- | --- | --- |
| [`Part`](api-compose.md#rigs.compose.part--part) | `Part.from_file(path, **kwargs) -> Part` | Load one MJCF linkage and declare its root and state groups. |
| [`Weld`](api-compose.md#rigs.compose.part--weld) | `Weld(parent, child, pose=IDENTITY)` | Mount a part root to a parent body at a fixed transform. |
| [`Assembly`](api-compose.md#rigs.compose.part--assembly) | `compose(*parts, name, weld=None, welds=()) -> Assembly` | Group parts and mounts into a robot or other reusable assembly. |
| [`Placement`](api-compose.md#rigs.compose.stage--placement), [`Layer`](api-compose.md#rigs.compose.stage--layer) | `Placement(linkage, pose=IDENTITY, free=None)`, `Layer(name, parts=..., welds=(), overrides=(), active=..., state=...)` | Locate a linkage in the scene and group authored opinions. Ellipses indicate arguments with empty mapping defaults. |
| [`Stage`](api-compose.md#rigs.compose.stage--stage) | `Stage(layers, *, name="stage")`, `stage.resolve()`, `stage.compile()` | Resolve the layer stack and build a [`CompiledStage`](api-compose.md#rigs.compose.mjcf--compiledstage). |
| [`StateMap`](api-compose.md#rigs.compose.state--statemap) | `read(data, *, velocities=True, ctrl=True)`, `write(data, frame, *, strict=True)` | Read and write MuJoCo state by named keys. |
| [`Recording`](api-record.md) | `Recording.open(directory) -> Recording` | Open a saved episode and its composition metadata. |
| [`Playback`](api-record.md#rigs.record.playback--playback) | `Playback(recording, target=None)`, `apply(index, *, ctrl=True)`, `resimulate(*, start=0, stop=None)` | Apply a saved frame or advance simulation from recorded state. |
| [`StateLoader`](api-compose.md#rigs.compose.loader--stateloader) | `StateLoader(source=None)`, `apply(target, frame, *, velocities=True, ctrl=True) -> LoadReport` | Apply keyed state to a compatible compiled model. |

## mjlab manager classes

| Manager | Term configuration | Job |
| --- | --- | --- |
| `ActionManager` | `ActionTermCfg` | Process policy output and apply targets during physics substeps. |
| `ObservationManager` | `ObservationGroupCfg`, `ObservationTermCfg` | Build named observation groups, such as actor and critic inputs. |
| `RewardManager` | `RewardTermCfg` | Evaluate and combine weighted terms. |
| `TerminationManager` | `TerminationTermCfg` | Evaluate episode completion and time limits. |
| `CommandManager` | `CommandTermCfg` | Generate and update targets used by the task. |
| `EventManager` | `EventTermCfg` | Run terms at configured times such as reset. |
| `CurriculumManager` | `CurriculumTermCfg` | Update task difficulty or settings as training progresses. |
| `MetricsManager` | `MetricsTermCfg` | Collect metrics for logging and evaluation. |
| `RecorderManager` | `RecorderTermCfg` | Record data through environment lifecycle hooks. |

`SceneEntityCfg` lets a term refer to a named entity and select joints or bodies on it. The full upstream signatures and concrete term classes are in the [mjlab manager reference](https://mujocolab.github.io/mjlab/main/source/api/managers.html).

## Where replacement works

The runner boundary is **above** `ManagerBasedRlEnv`. The runner collects experience through its environment interface. The adapter translates calls and results.

```text
RSL-RL runner
    ↓
RslRlVecEnvWrapper     ← runner boundary
    ↓
ManagerBasedRlEnv
    ↓
mjlab managers and simulation
```

To carry an assembled robot into mjlab, return its `MjSpec` from [`EntityCfg.spec_fn`](https://github.com/mujocolab/mjlab/blob/main/docs/source/tutorials/cartpole.rst). mjlab still builds and steps the task. Verify the prefixed names, actuator order, and initialization before reusing existing terms.

To carry a whole Vuer environment into training, adapt its `VecEnv` at the runner boundary. mjlab's stock training command constructs its own `ManagerBasedRlEnv` and its adapter reads mjlab-specific state. A custom runner entry point can supply a different batch implementation. It must preserve observation groups, episode bookkeeping, and time-limit handling expected by the runner. [mjlab training entry point](https://github.com/mujocolab/mjlab/blob/main/src/mjlab/scripts/train.py) · [mjlab runner adapter](https://github.com/mujocolab/mjlab/blob/main/src/mjlab/rl/vecenv_wrapper.py)
