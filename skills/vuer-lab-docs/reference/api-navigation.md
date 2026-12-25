import "../autodoc.css"

# Navigation

Navigation through the stack's Slam wrapper on the sim and the real robot: the SLAM session (either Slam implementation: rigs.navigation.slam.lidar, rigs.navigation.slam.dummy), the real-robot inputs, the base limits, the thin server route runner and the call op.

## API index

| Name | Kind | Defined in |
| --- | --- | --- |
| [`wrap`](api-navigation.md#rigs.navigation.protocol--wrap) | function | `rigs.navigation.protocol` |
| [`NAV_FRAMES`](api-navigation.md#rigs.navigation.protocol--nav_frames) | attribute | `rigs.navigation.protocol` |
| [`NAV_MODES`](api-navigation.md#rigs.navigation.protocol--nav_modes) | attribute | `rigs.navigation.protocol` |
| [`NAV_STATUSES`](api-navigation.md#rigs.navigation.protocol--nav_statuses) | attribute | `rigs.navigation.protocol` |

<a id="rigs.navigation" />

## rigs.navigation

Navigation: the stack's ``Slam`` wrapper on the sim and the real robot, a thin server side.

<a id="rigs.navigation--public-imports" />

### Public imports

These symbols are available from this module. Their definitions are documented in the linked modules.

- [`NAV_FRAMES`](api-navigation.md#rigs.navigation.protocol--nav_frames) — `rigs.navigation.protocol.NAV_FRAMES`
- [`NAV_MODES`](api-navigation.md#rigs.navigation.protocol--nav_modes) — `rigs.navigation.protocol.NAV_MODES`
- [`NAV_STATUSES`](api-navigation.md#rigs.navigation.protocol--nav_statuses) — `rigs.navigation.protocol.NAV_STATUSES`
<a id="rigs.navigation.go_to_pose" />

## rigs.navigation.go_to_pose

The go-to-pose controller (``vuer_env.base_route``), at its old import path.

Studio navigation no longer has a fallback controller: the sim runs ``DummySlam``
(sim ground truth, the scene grid) when lidar-slam is not available, and every
route goes through the stack's ``Slam`` wrapper. The base options of
``vuer_env.option.OptionEnv`` (``base_goto``, ``base_waypoints``) use this controller.
<a id="rigs.navigation.protocol" />

## rigs.navigation.protocol

Navigation on the wire: the env API of the stack, passed through by the server.

There are no navigation ops. A client (the studio, ``vuer_env.make("ws://…")``)
uses the generic ops of the env host:

* ``step`` (the control owner): ``&#123;"action": &#123;"goal": &#123;"x", "y", "yaw", "mode",
  "frame"&#125;&#125;&#125;``, ``&#123;"action": &#123;"route": [&#123;"x", "y", "yaw", "mode", "stop"&#125;, ...],
  "frame": "map" | "odom"&#125;&#125;`` or ``&#123;"action": &#123;"cancel": 1&#125;&#125;`` (every viewer may
  cancel). The ``Slam`` wrapper owns the route (``vuer_env.slam``); ``frame: "odom"``
  is moved to the map frame by the wrapper. The server runs the route to its end
  without the client (``rigs.navigation.routes``).
* ``observe`` and the sensor stream: the observation carries ``nav`` and
  ``occupancy`` (and ``ground_truth`` in the sim) as the stack observes them; the
  stream sends them as the state samples ``nav`` and ``occupancy``;
  ``info["nav"]`` has the wrapper's ``status``, ``reason``, ``goal_error`` and the
  server route (``route_state``, ``route_id``, ``running``, ``owned``, ``message``).
* ``call``: ``{"name": method, "args": [...], "kwargs": {...}}``, a method that a
  stack wrapper declares (``rigs.navigation.calls``); the auth result has ``call: true``.
* ``describe``: ``describe()["stack"]`` lists the stack wrappers with their
  capabilities and methods; ``describe()["navigation"]`` has the gate, the frames,
  the modes, the base limits and the real-robot banner.

<a id="rigs.navigation.protocol--wrap" />

### `wrap`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">rigs.navigation.protocol.wrap</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/navigation/protocol.py#L33">Source ↗</a>
</div>
<pre className="py-api-signature"><code>wrap(<span className="py-api-param">angle</span>: <span className="py-api-type">float</span>) → <span className="py-api-type">float</span></code></pre>
<div className="py-api-description">

Angle in (-pi, pi].

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>angle</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">float</span></code></p>

</div>
</section>

<a id="rigs.navigation.protocol--nav_frames" />

### `NAV_FRAMES`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">rigs.navigation.protocol.NAV&#95;FRAMES</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/navigation/protocol.py#L28">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NAV&#95;FRAMES = (&#x27;map&#x27;, &#x27;odom&#x27;)</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="rigs.navigation.protocol--nav_modes" />

### `NAV_MODES`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">rigs.navigation.protocol.NAV&#95;MODES</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/navigation/protocol.py#L29">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NAV&#95;MODES = (&#x27;holonomic&#x27;, &#x27;heading&#x27;)</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="rigs.navigation.protocol--nav_statuses" />

### `NAV_STATUSES`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">rigs.navigation.protocol.NAV&#95;STATUSES</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/navigation/protocol.py#L30">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NAV&#95;STATUSES = (&#x27;idle&#x27;, &#x27;planning&#x27;, &#x27;moving&#x27;, &#x27;arrived&#x27;, &#x27;blocked&#x27;, &#x27;lost&#x27;)</code></pre>
<div className="py-api-description">

</div>
</section>
