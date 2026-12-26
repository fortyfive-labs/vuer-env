# Tool runtime status

The [pinned Agentic Robotics prototype](https://github.com/fortyfive-ai/agentic-robotics-api/tree/105b9c3f521ec2e76d7d22f285840d447d9ad740)
provides standalone async Python tools with context-local handler registration.
The Node TypeScript counterpart dispatches to supplied handlers. See the
[TypeScript API](https://github.com/fortyfive-ai/agentic-robotics-api/blob/105b9c3f521ec2e76d7d22f285840d447d9ad740/typescript/README.md)
and [implementation notes](composition-async-tools.md).

| Component | Status |
| --- | --- |
| Python and Node tool dispatch | Implemented with application-supplied handlers. |
| In-memory event flow | Runnable mock for progress and completion. |
| Physical control, simulator event adapter, and Astra connection | Backend integrations remain open. |
| Event broker and actuator arbitration | Production queue policy, durable execution state, cancellation, and arbitration remain design work. |

The Nov 15, 2026 source snapshot records 45 Python and 9 TypeScript tests
across the prototype. The [scene interoperability status](simulation-interop-status.md)
lists the full reproduction commands, engine versions, and validation boundaries.

## Historical GymDMC example

The prototype's [native environment example](https://github.com/fortyfive-ai/agentic-robotics-api/blob/105b9c3f521ec2e76d7d22f285840d447d9ad740/examples/native_environment.py)
uses GymDMC. It expects the separately prepared 0.4.0 migration wheel with the
five-result step API. Earlier GymDMC versions return four values. The adapter
keeps native `dm_env.TimeStep` data and observation/action specifications at
the backend boundary. For new `vuer_env` integrations, use the
[environment interface](api-interface.md) and [first simulation](examples-first-simulation.md).
