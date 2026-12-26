# Simulation and robot environments

Vuer Lab brings robots, scenes and policies together around the `vuer-env` Python interface. [Load a robot and run a policy](composition-robots-and-policies.md) or replay a demonstration with the simulation that recorded it.

## Start here

| Step | Result |
| --- | --- |
| [Install vuer-env](guide-install.md) | Run a first CPU simulation or install the remote client. |
| [Run a first simulation](examples-first-simulation.md) | Run the Astribot S1 in MuJoCo. Reset it and advance one second. |
| [Wrap an environment](guide-wrap-an-environment.md) | Change the action or the step rate. Inspect the wrapped environment and the base environment. |
| [Build hierarchical control](guide-build-hierarchical-control.md) | Run task commands, a controller, and simulation at three rates. See where an RL policy fits. |

<figure className="doc-figure control-stack-figure">
  <a href="/guide/build-hierarchical-control" aria-label="Build hierarchical control guide">
    <img src="/hierarchical-control.svg" width="460" height="264" alt="Task policy at 10 Hz, low-level controller at 50 Hz, and simulation at 250 Hz." />
  </a>
</figure>

[Codebase structure](guide-codebase.md) shows where the interface, backends, reference designs, and tests live.

## The policy loop

`make` opens an environment. `reset` starts an episode and returns an observation. `step` applies an action and returns the next observation, reward, and episode status. `close` releases the environment.

The action and observation spaces describe the values at each layer. A wrapper can change what a policy sends or receives while keeping the same loop.

## See how the same API applies to two robots

- [Astribot S1](guide-case-astribot-s1.md) shows a mobile robot, structured sensors, and the [dashboard example](guide-reference-designs.md#dashboard-example).
- [Flexiv Rizon 4s](guide-case-rizon-4s.md) shows a tabletop arm and interchangeable hands.

[Examples](examples.md) · [Python reference](api.md)
