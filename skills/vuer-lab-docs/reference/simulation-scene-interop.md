# Scene definitions and USD

Start with a scene definition that names parts, frames, and attachments. Keep the engine selection and environment registration visible in the runtime configuration.

1. Use the [Scene Composition API](composition-scene-api.md) to define edits and state.
2. Use the [six USD examples](simulation-usd-six-examples.md) to compare scene assembly patterns.
3. Follow the [USD-to-MuJoCo adapter](simulation-usd-to-mujoco.md) for conversion and validation. Check frame transforms, joints, and collision geometry in the target engine.

See the [cross-engine composition review](simulation-composition-design.md) for replication and reset behavior.

See [scene interoperability status](simulation-interop-status.md) for tested versions, commands, and engine limits.
