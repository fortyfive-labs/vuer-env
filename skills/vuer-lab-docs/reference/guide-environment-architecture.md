# Environment architecture

Vuer Sim describes what to build. The environment factory selects a runtime and builds an environment. Vuer Env defines what policies and tools can call on the running environment.

<figure className="doc-figure themed-svg">
  <img src="/environment-architecture.svg" width="480" height="284" alt="Vuer Sim assembles a scene for a simulator. The environment factory opens plain or managed environments through the Vuer Env contract. Policies and trainers use that contract. Recorded state can be opened in a separate playback path." />
</figure>

## Build an environment

Vuer Sim is the scene-authoring layer. It describes scenes, parts, robot assemblies, and pinned assets. An engine adapter turns the authored scene into an engine model, such as a MuJoCo `MjSpec`. The current Rigs composition path builds MuJoCo models from MJCF parts, welds, placements, and layer overrides. [Scene composition](api-compose.md) · [USD interoperability](simulation-scene-interop.md)

The current [environment registry](api-registry.md) selects factories by ID. The proposed factory extensions would also accept a legacy Gym or Gymnasium environment through an adapter, or build a task from a manager configuration. These inputs should produce a Vuer `Env`, `AsyncEnv`, or `VecEnv` with explicit spaces and reset and step behavior.

## Add task behavior with manager hooks

A manager runs named **terms** at a defined point in a task. An action term maps policy output to targets. A reward term scores the resulting state. A reset term can sample a new goal for the slots that ended. A wrapper works across the public environment boundary. A manager term can use task state inside that boundary.

The proposed managed environment starts with three hooks:

| When | What terms do |
| --- | --- |
| Reset selected slots | Initialize task state, sample goals, and apply supported scene randomization. |
| Before step | Interpret actions and compute commands or controller targets. |
| After physics, before auto-reset | Compute observations, rewards, and termination. Capture terminal state before reset replaces it. |

Terms declare what state they need, such as named joints or contacts. This is an optional managed implementation above the runtime. Plain environments can expose the same Vuer interface. An mjlab adapter can expose a finished task through Vuer while mjlab retains its existing managers. [Manager API primer and runnable example](guide-manager-api.md) · [mjlab training and Rigs composition](composition-mjlab.md)

## Train or play back

**Training** uses the batched `VecEnv` contract. It already defines selective reset, per-slot seeds, and how to retrieve final observations after auto-reset. A training adapter connects it to a runner and maps task-specific observation groups, such as actor and critic inputs. [Vector environment API](api-vector.md)

**Playback** reads timestamped state from a recording. Rigs already imports Lucid-XR recordings and can apply frames through its keyed state loader. A new simulation rollout can start from a compatible recorded frame, then advance its own physics. The recording should retain the scene identity and the names, frames, and units needed to interpret its state. [Recording and playback API](api-record.md)

Find the corresponding packages and entry points in [Codebase structure](guide-codebase.md).
