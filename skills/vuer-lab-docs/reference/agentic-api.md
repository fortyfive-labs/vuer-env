# Agentic API

Use the Agentic API to observe a scene, invoke a skill, and track execution.
`vuer_env` defines the policy loop and spaces. `rigs` provides robot and simulator
backends. The agent works at the skill level while a local controller runs the
environment loop.

## Run the two loops

1. [Run a first simulation](examples-first-simulation.md) to open an environment with `vuer_env`, reset it, and step it. [Build hierarchical control](guide-build-hierarchical-control.md) shows where a low-level policy fits.
2. In the [Agentic Robotics prototype checkout](https://github.com/fortyfive-ai/agentic-robotics-api/tree/105b9c3f521ec2e76d7d22f285840d447d9ad740), run the mock event loop with Python 3.10 or later.

```sh
python examples/event_demo.py
```

The mock emits progress and completion for a single execution ID. It runs in
memory without a simulator, robot, or VLM. The separate
[skill flow examples](https://github.com/fortyfive-ai/agentic-robotics-api/blob/105b9c3f521ec2e76d7d22f285840d447d9ad740/examples/skill_flows.py)
show how to call real tool interfaces after binding application handlers.

## Observe, act, and recover

Call `Observe` for a snapshot reference and subscribe to execution events.
`RunSkill` returns an execution ID. Read events using a cursor, then use
`GetExecution` to retrieve the final outcome or recover after a missed event.
The application provides handlers for the simulator or robot.

[Tool and event contracts](agentic-api-design.md) ·
[Tool runtime status](agentic-api-implementation-status.md) ·
[Agentic Robotics Master Plan](agentic-api-master-plan.md)
