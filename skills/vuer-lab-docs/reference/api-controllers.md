import "../autodoc.css"

# Controllers

Controller envs over an env: ControllerEnv and the S1 servo policy (gaze point and hand poses to joint targets).

## API index

| Name | Kind | Defined in |
| --- | --- | --- |
| [`S1ServoController`](api-controllers.md#rigs.controllers.s1_servo--s1servocontroller) | class | `rigs.controllers.s1_servo` |
| [`S1TrajectoryServoController`](api-controllers.md#rigs.controllers.s1_servo--s1trajectoryservocontroller) | class | `rigs.controllers.s1_servo` |
| [`SmoothSetpoints`](api-controllers.md#rigs.controllers.smooth--smoothsetpoints) | class | `rigs.controllers.smooth` |
| [`SmoothJointController`](api-controllers.md#rigs.controllers.smooth--smoothjointcontroller) | class | `rigs.controllers.smooth` |
| [`stream_move`](api-controllers.md#rigs.controllers.smooth--stream_move) | function | `rigs.controllers.smooth` |
| [`ControlWindow`](api-controllers.md#vuer_env.controller--controlwindow) | class | `vuer_env.controller` |
| [`InnerTick`](api-controllers.md#vuer_env.controller--innertick) | class | `vuer_env.controller` |
| [`ControllerEnv`](api-controllers.md#vuer_env.controller--controllerenv) | class | `vuer_env.controller` |
| [`AsyncControllerEnv`](api-controllers.md#vuer_env.controller--asynccontrollerenv) | class | `vuer_env.controller` |
| [`Execution`](api-controllers.md#vuer_env.controller--execution) | type alias | `vuer_env.controller` |
| [`_ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic) | class | `vuer_env.controller` |

<a id="rigs.controllers" />

## rigs.controllers

Robot controller levels over an inner env.

``ControllerEnv`` (from ``vuer_env.controller``) is the base class.
``rigs.controllers.smooth`` turns joint goals
into smooth streamed setpoints. ``rigs.controllers.s1_servo`` holds the S1
gaze + hand-pose servo (needs the optional ``controllers`` extra).

<a id="rigs.controllers--public-imports" />

### Public imports

These symbols are available from this module. Their definitions are documented in the linked modules.

- [`ControllerEnv`](api-controllers.md#vuer_env.controller--controllerenv) — `vuer_env.controller.ControllerEnv`
- [`ControlWindow`](api-controllers.md#vuer_env.controller--controlwindow) — `vuer_env.controller.ControlWindow`
- [`SmoothJointController`](api-controllers.md#rigs.controllers.smooth--smoothjointcontroller) — `rigs.controllers.smooth.SmoothJointController`
- [`SmoothSetpoints`](api-controllers.md#rigs.controllers.smooth--smoothsetpoints) — `rigs.controllers.smooth.SmoothSetpoints`
- [`stream_move`](api-controllers.md#rigs.controllers.smooth--stream_move) — `rigs.controllers.smooth.stream_move`
<a id="rigs.controllers.s1_servo" />

## rigs.controllers.s1_servo

S1 servo controller: gaze point + hand poses -&gt; 250 Hz joint targets.

``S1ServoController`` is a ``ControllerEnv`` over an S1 joint env (for
example ``rigs.sim.S1MujocoJointEnv``). Its command space is::

```python
{"head": gaze point [x, y, z] (TensorSpace (3,), m, base_link),
 "arm_left": PoseSpace("base_link"), "arm_right": PoseSpace("base_link")}
```

``base_link`` here is the S1 ``chassis_base`` body (0.095 m above the floor; the
SDK chassis frame is 0.097 m below it). Omitted parts keep their last command;
after ``reset`` the command is the current hand poses and a point 1 m along the
head camera axis, so an empty command holds the pose.

The policy (an RL policy trained in mjlab, task ``Rigs-S1-Servo``) runs once
per outer step at 50 Hz on an observation built from forward kinematics of the
measured joints. Its action is turned into joint targets exactly as in
training: ``default + scale * action``, an exponential low-pass, a clamp to
the joint limits, then a per-tick velocity limit at the inner rate (250 Hz).

The exported policy is an ONNX file with the observation normalization inside,
plus ``metadata.json`` describing the observation and action layout. See
``POLICY_REF`` for where the trained policy is stored.

<a id="rigs.controllers.s1_servo--s1servocontroller" />

### `S1ServoController`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">rigs.controllers.s1&#95;servo.S1ServoController</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/controllers/s1_servo.py#L316">Source ↗</a>
</div>
<pre className="py-api-signature"><code>S1ServoController(<span className="py-api-param">env</span> = <span className="py-api-default">None</span>, *, <span className="py-api-param">policy&#95;dir</span>: <span className="py-api-type">str</span> | <span className="py-api-type">Path</span> = <span className="py-api-default">DEFAULT&#95;POLICY&#95;DIR</span>, <span className="py-api-param">policy</span> = <span className="py-api-default">None</span>, <span className="py-api-param">model&#95;path</span>: <span className="py-api-type">str</span> | <span className="py-api-type">Path</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">rate&#95;hz</span>: <span className="py-api-type">float</span> = <span className="py-api-default">50.0</span>, <span className="py-api-param">command&#95;timeout&#95;s</span>: <span className="py-api-type">float</span> | <span className="py-api-type">None</span> = <span className="py-api-default">0.2</span>, <span className="py-api-param">inner</span> = <span className="py-api-default">None</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/controllers#vuer_env.controller--controllerenv">ControllerEnv</a></p>
<div className="py-api-description">

Gaze + hand-pose servo for the S1, running a learned policy over a joint env.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>policy&#95;dir</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">Path</span></code><br /><span className="py-api-default"> = DEFAULT&#95;POLICY&#95;DIR</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>policy</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>model&#95;path</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">Path</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>rate&#95;hz</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = 50.0</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>command&#95;timeout&#95;s</code></td><td><code><span className="py-api-type">float</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = 0.2</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>inner</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `reset` — from [`vuer_env.controller.ControllerEnv`](api-controllers.md#vuer_env.controller--controllerenv)
- `tick` — from [`vuer_env.controller.ControllerEnv`](api-controllers.md#vuer_env.controller--controllerenv)
- `step` — from [`vuer_env.controller.ControllerEnv`](api-controllers.md#vuer_env.controller--controllerenv)
- `close` — from [`vuer_env.controller.ControllerEnv`](api-controllers.md#vuer_env.controller--controllerenv)
- `safe_command` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `observation_space` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `inner` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `spec` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `level` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `command` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `ticks_since_command` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `env` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `unwrapped` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `layers` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `levels` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)

</div>
</section>

<a id="rigs.controllers.s1_servo--s1servocontroller.__init__" />

#### `S1ServoController.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.controllers.s1&#95;servo.S1ServoController.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/controllers/s1_servo.py#L319">Source ↗</a>
</div>
<pre className="py-api-signature"><code>S1ServoController.&#95;&#95;init&#95;&#95;(<span className="py-api-param">env</span> = <span className="py-api-default">None</span>, *, <span className="py-api-param">policy&#95;dir</span>: <span className="py-api-type">str</span> | <span className="py-api-type">Path</span> = <span className="py-api-default">DEFAULT&#95;POLICY&#95;DIR</span>, <span className="py-api-param">policy</span> = <span className="py-api-default">None</span>, <span className="py-api-param">model&#95;path</span>: <span className="py-api-type">str</span> | <span className="py-api-type">Path</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">rate&#95;hz</span>: <span className="py-api-type">float</span> = <span className="py-api-default">50.0</span>, <span className="py-api-param">command&#95;timeout&#95;s</span>: <span className="py-api-type">float</span> | <span className="py-api-type">None</span> = <span className="py-api-default">0.2</span>, <span className="py-api-param">inner</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>policy&#95;dir</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">Path</span></code><br /><span className="py-api-default"> = DEFAULT&#95;POLICY&#95;DIR</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>policy</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>model&#95;path</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">Path</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>rate&#95;hz</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = 50.0</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>command&#95;timeout&#95;s</code></td><td><code><span className="py-api-type">float</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = 0.2</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>inner</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="rigs.controllers.s1_servo--s1servocontroller.action_space" />

#### `S1ServoController.action_space`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">rigs.controllers.s1&#95;servo.S1ServoController.action&#95;space</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/controllers/s1_servo.py#L377">Source ↗</a>
</div>
<pre className="py-api-signature"><code>S1ServoController.action&#95;space: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--dict">Dict</a></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><a className="py-api-type" href="/api/spaces#vuer_env.spaces--dict">Dict</a></code></p>

</div>
</section>

<a id="rigs.controllers.s1_servo--s1servocontroller.joints" />

#### `S1ServoController.joints`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.controllers.s1&#95;servo.S1ServoController.joints</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/controllers/s1_servo.py#L382">Source ↗</a>
</div>
<pre className="py-api-signature"><code>S1ServoController.joints(<span className="py-api-param">inner&#95;obs</span>) → <span className="py-api-type">tuple</span>[<span className="py-api-type">np.ndarray</span>, <span className="py-api-type">np.ndarray</span>]</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>inner&#95;obs</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">tuple</span>[<span className="py-api-type">np.ndarray</span>, <span className="py-api-type">np.ndarray</span>]</code></p>

</div>
</section>

<a id="rigs.controllers.s1_servo--s1servocontroller.poses" />

#### `S1ServoController.poses`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.controllers.s1&#95;servo.S1ServoController.poses</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/controllers/s1_servo.py#L388">Source ↗</a>
</div>
<pre className="py-api-signature"><code>S1ServoController.poses(<span className="py-api-param">inner&#95;obs</span>) → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></pre>
<div className="py-api-description">

Measured hand poses (xyzw) and head camera ray from FK, in base_link.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>inner&#95;obs</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></p>

</div>
</section>

<a id="rigs.controllers.s1_servo--s1servocontroller.initial_command" />

#### `S1ServoController.initial_command`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.controllers.s1&#95;servo.S1ServoController.initial&#95;command</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/controllers/s1_servo.py#L402">Source ↗</a>
</div>
<pre className="py-api-signature"><code>S1ServoController.initial&#95;command(<span className="py-api-param">inner&#95;obs</span>) → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>inner&#95;obs</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></p>

</div>
</section>

<a id="rigs.controllers.s1_servo--s1servocontroller.on_reset" />

#### `S1ServoController.on_reset`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.controllers.s1&#95;servo.S1ServoController.on&#95;reset</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/controllers/s1_servo.py#L411">Source ↗</a>
</div>
<pre className="py-api-signature"><code>S1ServoController.on&#95;reset(<span className="py-api-param">inner&#95;obs</span>, <span className="py-api-param">info</span>) → <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>inner&#95;obs</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>info</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="rigs.controllers.s1_servo--s1servocontroller.com_vector" />

#### `S1ServoController.com_vector`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.controllers.s1&#95;servo.S1ServoController.com&#95;vector</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/controllers/s1_servo.py#L414">Source ↗</a>
</div>
<pre className="py-api-signature"><code>S1ServoController.com&#95;vector(<span className="py-api-param">inner&#95;obs</span>) → <span className="py-api-type">np.ndarray</span> | <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

COM observation (training COM switch); needs ``inner_obs["com"]``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>inner&#95;obs</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">np.ndarray</span> | <span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="rigs.controllers.s1_servo--s1servocontroller.observation_vector" />

#### `S1ServoController.observation_vector`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.controllers.s1&#95;servo.S1ServoController.observation&#95;vector</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/controllers/s1_servo.py#L425">Source ↗</a>
</div>
<pre className="py-api-signature"><code>S1ServoController.observation&#95;vector(<span className="py-api-param">command</span>, <span className="py-api-param">inner&#95;obs</span>) → <span className="py-api-type">np.ndarray</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>command</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>inner&#95;obs</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">np.ndarray</span></code></p>

</div>
</section>

<a id="rigs.controllers.s1_servo--s1servocontroller.on_command" />

#### `S1ServoController.on_command`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.controllers.s1&#95;servo.S1ServoController.on&#95;command</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/controllers/s1_servo.py#L448">Source ↗</a>
</div>
<pre className="py-api-signature"><code>S1ServoController.on&#95;command(<span className="py-api-param">command</span>, <span className="py-api-param">inner&#95;obs</span>) → <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>command</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>inner&#95;obs</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="rigs.controllers.s1_servo--s1servocontroller.control" />

#### `S1ServoController.control`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.controllers.s1&#95;servo.S1ServoController.control</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/controllers/s1_servo.py#L462">Source ↗</a>
</div>
<pre className="py-api-signature"><code>S1ServoController.control(<span className="py-api-param">command</span>, <span className="py-api-param">inner&#95;obs</span>) → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>command</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>inner&#95;obs</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></p>

</div>
</section>

<a id="rigs.controllers.s1_servo--s1servocontroller.observe" />

#### `S1ServoController.observe`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.controllers.s1&#95;servo.S1ServoController.observe</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/controllers/s1_servo.py#L467">Source ↗</a>
</div>
<pre className="py-api-signature"><code>S1ServoController.observe(<span className="py-api-param">inner&#95;obs</span>, <span className="py-api-param">window</span>: <a className="py-api-type" href="/api/controllers#vuer_env.controller--controlwindow">ControlWindow</a>) → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>inner&#95;obs</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>window</code></td><td><code><a className="py-api-type" href="/api/controllers#vuer_env.controller--controlwindow">ControlWindow</a></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></p>

</div>
</section>

<a id="rigs.controllers.s1_servo--s1trajectoryservocontroller" />

### `S1TrajectoryServoController`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">rigs.controllers.s1&#95;servo.S1TrajectoryServoController</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/controllers/s1_servo.py#L506">Source ↗</a>
</div>
<pre className="py-api-signature"><code>S1TrajectoryServoController(<span className="py-api-param">env</span> = <span className="py-api-default">None</span>, *, <span className="py-api-param">policy&#95;dir</span>: <span className="py-api-type">str</span> | <span className="py-api-type">Path</span> = <span className="py-api-default">DEFAULT&#95;TRAJ&#95;POLICY&#95;DIR</span>, <span className="py-api-param">&#42;&#42;kwargs</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/controllers#rigs.controllers.s1_servo--s1servocontroller">S1ServoController</a></p>
<div className="py-api-description">

Gaze + hand-pose servo conditioned on the next K waypoints (Rigs-S1-Traj-Servo).

Command: ``{"head": (K, 3), "arm_left": (K, 7), "arm_right": (K, 7)}``; row k is
the reference at ``now + k * waypoint_dt`` (``self.horizon``, ``self.waypoint_dt``
from the policy metadata; K = 10, dt = 0.1 s by default), so row 0 is the target
now. Quaternions are xyzw. Omitted parts keep their last waypoints; send a new
window every outer step (50 Hz) to follow a trajectory.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>policy&#95;dir</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">Path</span></code><br /><span className="py-api-default"> = DEFAULT&#95;TRAJ&#95;POLICY&#95;DIR</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>&#42;&#42;kwargs</code></td><td><code>—</code><br /><span className="py-api-default">variadic</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `joints` — from [`rigs.controllers.s1_servo.S1ServoController`](api-controllers.md#rigs.controllers.s1_servo--s1servocontroller)
- `poses` — from [`rigs.controllers.s1_servo.S1ServoController`](api-controllers.md#rigs.controllers.s1_servo--s1servocontroller)
- `on_reset` — from [`rigs.controllers.s1_servo.S1ServoController`](api-controllers.md#rigs.controllers.s1_servo--s1servocontroller)
- `com_vector` — from [`rigs.controllers.s1_servo.S1ServoController`](api-controllers.md#rigs.controllers.s1_servo--s1servocontroller)
- `on_command` — from [`rigs.controllers.s1_servo.S1ServoController`](api-controllers.md#rigs.controllers.s1_servo--s1servocontroller)
- `control` — from [`rigs.controllers.s1_servo.S1ServoController`](api-controllers.md#rigs.controllers.s1_servo--s1servocontroller)
- `reset` — from [`vuer_env.controller.ControllerEnv`](api-controllers.md#vuer_env.controller--controllerenv)
- `tick` — from [`vuer_env.controller.ControllerEnv`](api-controllers.md#vuer_env.controller--controllerenv)
- `step` — from [`vuer_env.controller.ControllerEnv`](api-controllers.md#vuer_env.controller--controllerenv)
- `close` — from [`vuer_env.controller.ControllerEnv`](api-controllers.md#vuer_env.controller--controllerenv)
- `safe_command` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `observation_space` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `inner` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `spec` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `level` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `command` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `ticks_since_command` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `env` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `unwrapped` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `layers` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `levels` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)

</div>
</section>

<a id="rigs.controllers.s1_servo--s1trajectoryservocontroller.__init__" />

#### `S1TrajectoryServoController.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.controllers.s1&#95;servo.S1TrajectoryServoController.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/controllers/s1_servo.py#L516">Source ↗</a>
</div>
<pre className="py-api-signature"><code>S1TrajectoryServoController.&#95;&#95;init&#95;&#95;(<span className="py-api-param">env</span> = <span className="py-api-default">None</span>, *, <span className="py-api-param">policy&#95;dir</span>: <span className="py-api-type">str</span> | <span className="py-api-type">Path</span> = <span className="py-api-default">DEFAULT&#95;TRAJ&#95;POLICY&#95;DIR</span>, <span className="py-api-param">&#42;&#42;kwargs</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>policy&#95;dir</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">Path</span></code><br /><span className="py-api-default"> = DEFAULT&#95;TRAJ&#95;POLICY&#95;DIR</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>&#42;&#42;kwargs</code></td><td><code>—</code><br /><span className="py-api-default">variadic</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="rigs.controllers.s1_servo--s1trajectoryservocontroller.action_space" />

#### `S1TrajectoryServoController.action_space`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">rigs.controllers.s1&#95;servo.S1TrajectoryServoController.action&#95;space</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/controllers/s1_servo.py#L524">Source ↗</a>
</div>
<pre className="py-api-signature"><code>S1TrajectoryServoController.action&#95;space: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--dict">Dict</a></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><a className="py-api-type" href="/api/spaces#vuer_env.spaces--dict">Dict</a></code></p>

</div>
</section>

<a id="rigs.controllers.s1_servo--s1trajectoryservocontroller.initial_command" />

#### `S1TrajectoryServoController.initial_command`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.controllers.s1&#95;servo.S1TrajectoryServoController.initial&#95;command</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/controllers/s1_servo.py#L527">Source ↗</a>
</div>
<pre className="py-api-signature"><code>S1TrajectoryServoController.initial&#95;command(<span className="py-api-param">inner&#95;obs</span>) → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>inner&#95;obs</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></p>

</div>
</section>

<a id="rigs.controllers.s1_servo--s1trajectoryservocontroller.observation_vector" />

#### `S1TrajectoryServoController.observation_vector`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.controllers.s1&#95;servo.S1TrajectoryServoController.observation&#95;vector</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/controllers/s1_servo.py#L531">Source ↗</a>
</div>
<pre className="py-api-signature"><code>S1TrajectoryServoController.observation&#95;vector(<span className="py-api-param">command</span>, <span className="py-api-param">inner&#95;obs</span>) → <span className="py-api-type">np.ndarray</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>command</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>inner&#95;obs</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">np.ndarray</span></code></p>

</div>
</section>

<a id="rigs.controllers.s1_servo--s1trajectoryservocontroller.observe" />

#### `S1TrajectoryServoController.observe`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.controllers.s1&#95;servo.S1TrajectoryServoController.observe</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/controllers/s1_servo.py#L550">Source ↗</a>
</div>
<pre className="py-api-signature"><code>S1TrajectoryServoController.observe(<span className="py-api-param">inner&#95;obs</span>, <span className="py-api-param">window</span>: <a className="py-api-type" href="/api/controllers#vuer_env.controller--controlwindow">ControlWindow</a>) → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>inner&#95;obs</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>window</code></td><td><code><a className="py-api-type" href="/api/controllers#vuer_env.controller--controlwindow">ControlWindow</a></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></p>

</div>
</section>

<a id="rigs.controllers.s1_servo--public-imports" />

### Public imports

These symbols are available from this module. Their definitions are documented in the linked modules.

- [`ControllerEnv`](api-controllers.md#vuer_env.controller--controllerenv) — `vuer_env.controller.ControllerEnv`
- [`ControlWindow`](api-controllers.md#vuer_env.controller--controlwindow) — `vuer_env.controller.ControlWindow`
- [`Dict`](api-spaces.md#vuer_env.spaces--dict) — `vuer_env.spaces.Dict`
- [`PoseSpace`](api-spaces.md#vuer_env.spaces--posespace) — `vuer_env.spaces.PoseSpace`
- [`TensorSpace`](api-spaces.md#vuer_env.spaces--tensorspace) — `vuer_env.spaces.TensorSpace`
<a id="rigs.controllers.smooth" />

## rigs.controllers.smooth

Smooth joint motion for streamed-target control.

The robot side applies only a minimal safety core (owner, deadman, joint-limit
clamp, latched stop); it has no speed limits. Whoever streams targets must make
them smooth. This module turns joint *goals* into velocity- and
acceleration-limited setpoints:

* ``SmoothSetpoints``: an online generator. Goals may change during a motion;
  ``halt`` decelerates to the nearest stopping point.
* ``SmoothJointController``: a ``ControllerEnv`` whose command is joint goals
  per part and whose inner action is the next smooth setpoint (simulation).
* ``stream_move``: streams a smooth move to a robot through a control session
  (``env.control()``), with a smooth halt on interrupt.

Defaults (0.1 rad/s, 0.5 rad/s^2) are the conservative values used in the first
supervised S1 tests on 2026-11-21. The per-tick step is shared with the
``joint_follow`` mode of ``vuer_env.executor``, which the web panel's Continuous
mode uses on the server side.

<a id="rigs.controllers.smooth--smoothsetpoints" />

### `SmoothSetpoints`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">rigs.controllers.smooth.SmoothSetpoints</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/controllers/smooth.py#L51">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SmoothSetpoints(<span className="py-api-param">start</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Iterable</span>[<span className="py-api-type">float</span>]], *, <span className="py-api-param">max&#95;velocity</span>: <span className="py-api-type">float</span> = <span className="py-api-default">DEFAULT&#95;MAX&#95;VELOCITY</span>, <span className="py-api-param">max&#95;acceleration</span>: <span className="py-api-type">float</span> = <span className="py-api-default">DEFAULT&#95;MAX&#95;ACCELERATION</span>)</code></pre>
<div className="py-api-description">

Per-joint velocity- and acceleration-limited setpoints toward goals.

Each joint follows the time-optimal bang-bang profile toward its goal,
re-planned every step, so a new goal is followed without a jump in
position or velocity. The step is ``vuer_env.executor.follow_step``, the
same one as the ``joint_follow`` mode of the robot and sim executor. Goals
for parts in the S1 joint catalog are clamped to the authored joint limits.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>start</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Iterable</span>[<span className="py-api-type">float</span>]]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>max&#95;velocity</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = DEFAULT&#95;MAX&#95;VELOCITY</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>max&#95;acceleration</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = DEFAULT&#95;MAX&#95;ACCELERATION</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="rigs.controllers.smooth--smoothsetpoints.__init__" />

#### `SmoothSetpoints.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.controllers.smooth.SmoothSetpoints.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/controllers/smooth.py#L61">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SmoothSetpoints.&#95;&#95;init&#95;&#95;(<span className="py-api-param">start</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Iterable</span>[<span className="py-api-type">float</span>]], *, <span className="py-api-param">max&#95;velocity</span>: <span className="py-api-type">float</span> = <span className="py-api-default">DEFAULT&#95;MAX&#95;VELOCITY</span>, <span className="py-api-param">max&#95;acceleration</span>: <span className="py-api-type">float</span> = <span className="py-api-default">DEFAULT&#95;MAX&#95;ACCELERATION</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>start</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Iterable</span>[<span className="py-api-type">float</span>]]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>max&#95;velocity</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = DEFAULT&#95;MAX&#95;VELOCITY</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>max&#95;acceleration</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = DEFAULT&#95;MAX&#95;ACCELERATION</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="rigs.controllers.smooth--smoothsetpoints.set_goal" />

#### `SmoothSetpoints.set_goal`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.controllers.smooth.SmoothSetpoints.set&#95;goal</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/controllers/smooth.py#L78">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SmoothSetpoints.set&#95;goal(<span className="py-api-param">part</span>: <span className="py-api-type">str</span>, <span className="py-api-param">values</span>: <span className="py-api-type">Iterable</span>[<span className="py-api-type">float</span>]) → <span className="py-api-type">np.ndarray</span></code></pre>
<div className="py-api-description">

Set the goal of one part; returns the (limit-clamped) goal.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>part</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>values</code></td><td><code><span className="py-api-type">Iterable</span>[<span className="py-api-type">float</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">np.ndarray</span></code></p>

</div>
</section>

<a id="rigs.controllers.smooth--smoothsetpoints.halt" />

#### `SmoothSetpoints.halt`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.controllers.smooth.SmoothSetpoints.halt</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/controllers/smooth.py#L94">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SmoothSetpoints.halt(<span className="py-api-param">parts</span>: <span className="py-api-type">Iterable</span>[<span className="py-api-type">str</span>] | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>) → <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

Decelerate the given parts (default: all) at full deceleration and stay there.

The joints never reverse; the goal becomes wherever each one stops.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>parts</code></td><td><code><span className="py-api-type">Iterable</span>[<span className="py-api-type">str</span>] | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="rigs.controllers.smooth--smoothsetpoints.moving_parts" />

#### `SmoothSetpoints.moving_parts`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.controllers.smooth.SmoothSetpoints.moving&#95;parts</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/controllers/smooth.py#L102">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SmoothSetpoints.moving&#95;parts() → <span className="py-api-type">list</span>[<span className="py-api-type">str</span>]</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">list</span>[<span className="py-api-type">str</span>]</code></p>

</div>
</section>

<a id="rigs.controllers.smooth--smoothsetpoints.moving" />

#### `SmoothSetpoints.moving`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">rigs.controllers.smooth.SmoothSetpoints.moving</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/controllers/smooth.py#L111">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SmoothSetpoints.moving: <span className="py-api-type">bool</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><span className="py-api-type">bool</span></code></p>

</div>
</section>

<a id="rigs.controllers.smooth--smoothsetpoints.step" />

#### `SmoothSetpoints.step`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.controllers.smooth.SmoothSetpoints.step</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/controllers/smooth.py#L114">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SmoothSetpoints.step(<span className="py-api-param">dt</span>: <span className="py-api-type">float</span>) → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">np.ndarray</span>]</code></pre>
<div className="py-api-description">

Advance ``dt`` seconds; return the new positions of the parts that moved.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>dt</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">np.ndarray</span>]</code></p>

</div>
</section>

<a id="rigs.controllers.smooth--smoothsetpoints.positions" />

#### `SmoothSetpoints.positions`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.controllers.smooth.SmoothSetpoints.positions</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/controllers/smooth.py#L134">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SmoothSetpoints.positions(<span className="py-api-param">parts</span>: <span className="py-api-type">Iterable</span>[<span className="py-api-type">str</span>] | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>) → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">np.ndarray</span>]</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>parts</code></td><td><code><span className="py-api-type">Iterable</span>[<span className="py-api-type">str</span>] | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">np.ndarray</span>]</code></p>

</div>
</section>

<a id="rigs.controllers.smooth--smoothjointcontroller" />

### `SmoothJointController`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">rigs.controllers.smooth.SmoothJointController</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/controllers/smooth.py#L138">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SmoothJointController(<span className="py-api-param">env</span> = <span className="py-api-default">None</span>, *, <span className="py-api-param">parts</span>: <span className="py-api-type">Iterable</span>[<span className="py-api-type">str</span>] = <span className="py-api-default">(&#x27;torso&#x27;, &#x27;head&#x27;, &#x27;arm&#95;left&#x27;, &#x27;arm&#95;right&#x27;)</span>, <span className="py-api-param">max&#95;velocity</span>: <span className="py-api-type">float</span> = <span className="py-api-default">DEFAULT&#95;MAX&#95;VELOCITY</span>, <span className="py-api-param">max&#95;acceleration</span>: <span className="py-api-type">float</span> = <span className="py-api-default">DEFAULT&#95;MAX&#95;ACCELERATION</span>, <span className="py-api-param">&#42;&#42;options</span>: <span className="py-api-type">Any</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/controllers#vuer_env.controller--controllerenv">ControllerEnv</a></p>
<div className="py-api-description">

Joint goals per part -&gt; smooth joint-position setpoints at the inner rate.

The command space is the joint-position space of each inner part; omitted
parts keep their goal. After ``reset`` the goal is the measured pose, so an
empty command holds still. Needs ``inner_obs["joints"][part]["position"]``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>parts</code></td><td><code><span className="py-api-type">Iterable</span>[<span className="py-api-type">str</span>]</code><br /><span className="py-api-default"> = (&#x27;torso&#x27;, &#x27;head&#x27;, &#x27;arm&#95;left&#x27;, &#x27;arm&#95;right&#x27;)</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>max&#95;velocity</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = DEFAULT&#95;MAX&#95;VELOCITY</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>max&#95;acceleration</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = DEFAULT&#95;MAX&#95;ACCELERATION</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>&#42;&#42;options</code></td><td><code><span className="py-api-type">Any</span></code><br /><span className="py-api-default">variadic</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `reset` — from [`vuer_env.controller.ControllerEnv`](api-controllers.md#vuer_env.controller--controllerenv)
- `tick` — from [`vuer_env.controller.ControllerEnv`](api-controllers.md#vuer_env.controller--controllerenv)
- `step` — from [`vuer_env.controller.ControllerEnv`](api-controllers.md#vuer_env.controller--controllerenv)
- `close` — from [`vuer_env.controller.ControllerEnv`](api-controllers.md#vuer_env.controller--controllerenv)
- `safe_command` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `observe` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `observation_space` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `inner` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `spec` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `level` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `command` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `ticks_since_command` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `env` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `unwrapped` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `layers` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `levels` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)

</div>
</section>

<a id="rigs.controllers.smooth--smoothjointcontroller.__init__" />

#### `SmoothJointController.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.controllers.smooth.SmoothJointController.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/controllers/smooth.py#L146">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SmoothJointController.&#95;&#95;init&#95;&#95;(<span className="py-api-param">env</span> = <span className="py-api-default">None</span>, *, <span className="py-api-param">parts</span>: <span className="py-api-type">Iterable</span>[<span className="py-api-type">str</span>] = <span className="py-api-default">(&#x27;torso&#x27;, &#x27;head&#x27;, &#x27;arm&#95;left&#x27;, &#x27;arm&#95;right&#x27;)</span>, <span className="py-api-param">max&#95;velocity</span>: <span className="py-api-type">float</span> = <span className="py-api-default">DEFAULT&#95;MAX&#95;VELOCITY</span>, <span className="py-api-param">max&#95;acceleration</span>: <span className="py-api-type">float</span> = <span className="py-api-default">DEFAULT&#95;MAX&#95;ACCELERATION</span>, <span className="py-api-param">&#42;&#42;options</span>: <span className="py-api-type">Any</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>parts</code></td><td><code><span className="py-api-type">Iterable</span>[<span className="py-api-type">str</span>]</code><br /><span className="py-api-default"> = (&#x27;torso&#x27;, &#x27;head&#x27;, &#x27;arm&#95;left&#x27;, &#x27;arm&#95;right&#x27;)</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>max&#95;velocity</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = DEFAULT&#95;MAX&#95;VELOCITY</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>max&#95;acceleration</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = DEFAULT&#95;MAX&#95;ACCELERATION</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>&#42;&#42;options</code></td><td><code><span className="py-api-type">Any</span></code><br /><span className="py-api-default">variadic</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="rigs.controllers.smooth--smoothjointcontroller.action_space" />

#### `SmoothJointController.action_space`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">rigs.controllers.smooth.SmoothJointController.action&#95;space</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/controllers/smooth.py#L161">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SmoothJointController.action&#95;space: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--dict">Dict</a></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><a className="py-api-type" href="/api/spaces#vuer_env.spaces--dict">Dict</a></code></p>

</div>
</section>

<a id="rigs.controllers.smooth--smoothjointcontroller.initial_command" />

#### `SmoothJointController.initial_command`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.controllers.smooth.SmoothJointController.initial&#95;command</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/controllers/smooth.py#L176">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SmoothJointController.initial&#95;command(<span className="py-api-param">inner&#95;obs</span>) → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>inner&#95;obs</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></p>

</div>
</section>

<a id="rigs.controllers.smooth--smoothjointcontroller.on_reset" />

#### `SmoothJointController.on_reset`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.controllers.smooth.SmoothJointController.on&#95;reset</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/controllers/smooth.py#L179">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SmoothJointController.on&#95;reset(<span className="py-api-param">inner&#95;obs</span>, <span className="py-api-param">info</span>) → <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>inner&#95;obs</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>info</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="rigs.controllers.smooth--smoothjointcontroller.on_command" />

#### `SmoothJointController.on_command`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.controllers.smooth.SmoothJointController.on&#95;command</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/controllers/smooth.py#L186">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SmoothJointController.on&#95;command(<span className="py-api-param">command</span>, <span className="py-api-param">inner&#95;obs</span>) → <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>command</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>inner&#95;obs</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="rigs.controllers.smooth--smoothjointcontroller.control" />

#### `SmoothJointController.control`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.controllers.smooth.SmoothJointController.control</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/controllers/smooth.py#L191">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SmoothJointController.control(<span className="py-api-param">command</span>, <span className="py-api-param">inner&#95;obs</span>) → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>command</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>inner&#95;obs</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></p>

</div>
</section>

<a id="rigs.controllers.smooth--stream_move" />

### `stream_move`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">rigs.controllers.smooth.stream&#95;move</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/controllers/smooth.py#L196">Source ↗</a>
</div>
<pre className="py-api-signature"><code>stream&#95;move(<span className="py-api-param">control</span>, <span className="py-api-param">start</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Iterable</span>[<span className="py-api-type">float</span>]], <span className="py-api-param">goals</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Iterable</span>[<span className="py-api-type">float</span>]], *, <span className="py-api-param">rate&#95;hz</span>: <span className="py-api-type">float</span> = <span className="py-api-default">50.0</span>, <span className="py-api-param">max&#95;velocity</span>: <span className="py-api-type">float</span> = <span className="py-api-default">DEFAULT&#95;MAX&#95;VELOCITY</span>, <span className="py-api-param">max&#95;acceleration</span>: <span className="py-api-type">float</span> = <span className="py-api-default">DEFAULT&#95;MAX&#95;ACCELERATION</span>, <span className="py-api-param">timeout&#95;s</span>: <span className="py-api-type">float</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">sleep</span>: <span className="py-api-type">Callable</span>[[<span className="py-api-type">float</span>], <span className="py-api-type">None</span>] = <span className="py-api-default">time.sleep</span>, <span className="py-api-param">clock</span>: <span className="py-api-type">Callable</span>[[], <span className="py-api-type">float</span>] = <span className="py-api-default">time.monotonic</span>) → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">np.ndarray</span>]</code></pre>
<div className="py-api-description">

Stream a smooth move through a sync control session; return the final setpoints.

``start`` must be the measured pose of every part in ``goals`` (the worker
starts from the measured pose). On ``KeyboardInterrupt`` or ``timeout_s`` the
move halts smoothly; the interrupt is re-raised after the halt.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>control</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>start</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Iterable</span>[<span className="py-api-type">float</span>]]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>goals</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Iterable</span>[<span className="py-api-type">float</span>]]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>rate&#95;hz</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = 50.0</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>max&#95;velocity</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = DEFAULT&#95;MAX&#95;VELOCITY</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>max&#95;acceleration</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = DEFAULT&#95;MAX&#95;ACCELERATION</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>timeout&#95;s</code></td><td><code><span className="py-api-type">float</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>sleep</code></td><td><code><span className="py-api-type">Callable</span>[[<span className="py-api-type">float</span>], <span className="py-api-type">None</span>]</code><br /><span className="py-api-default"> = time.sleep</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>clock</code></td><td><code><span className="py-api-type">Callable</span>[[], <span className="py-api-type">float</span>]</code><br /><span className="py-api-default"> = time.monotonic</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">np.ndarray</span>]</code></p>

</div>
</section>

<a id="rigs.controllers.smooth--public-imports" />

### Public imports

These symbols are available from this module. Their definitions are documented in the linked modules.

- [`ControllerEnv`](api-controllers.md#vuer_env.controller--controllerenv) — `vuer_env.controller.ControllerEnv`
- [`Dict`](api-spaces.md#vuer_env.spaces--dict) — `vuer_env.spaces.Dict`
- [`JointSpace`](api-spaces.md#vuer_env.spaces--jointspace) — `vuer_env.spaces.JointSpace`
<a id="vuer_env.controller" />

## vuer_env.controller

``ControllerEnv``: one level of a hierarchical env.

A controller env contains an inner env. Its action space is a high-level
command space; on every inner tick ``control`` turns the current command and
the newest inner observation into one inner action. The outer env is a complete
env (``reset``, ``step``, ``close``, spaces), so a policy can drive any level and
each level can be tested alone.

``ControllerEnv`` runs over any sync ``Env``; ``AsyncControllerEnv`` is its twin
over any ``AsyncEnv`` (for example the remote client). The control logic is
written once; only the calls to the inner env differ. The hooks are sync in
both classes and must not block on I/O.

One inner tick is ``tick()``: apply the command timeout, call ``control`` and
step the inner env once. Execution modes:

* ``"lockstep"`` (implemented; simulator): each outer ``step`` stores the
  command and then calls ``tick()`` exactly ``inner_rate / outer_rate`` times,
  deterministically.
* ``"free_running"`` (robot; not implemented yet): a loop on the inner clock
  calls ``tick()``, and ``step`` only stores the command (``_accept_command``)
  and returns the newest observation.

Hooks for subclasses: ``action_space`` (the command space), ``control``
(required), ``on_command`` (once per outer step, e.g. policy inference),
``observe``, ``on_reset``, ``initial_command`` and ``safe_command``.
``command_timeout_s`` is in seconds of env time. The level counts inner ticks
since the last non-empty command (one tick is ``1 / inner_rate_hz`` of env time);
then ``safe_command`` replaces the command. In lockstep it fires only when the
caller sends empty commands for longer than the timeout.

``step(action, dt=x)`` runs the inner ticks in ``x`` seconds of env time instead
of one outer period. The remainder carries to the next step, so the mean rate is
exact. ``info["ticks"]`` gives the inner ticks of the step.

Controllers are ``Layer`` objects (``vuer_env.wrappers``): ``env`` is the wrapped
env, and ``unwrapped``, ``layers`` and ``levels`` walk through wrappers and
controllers alike.

<a id="vuer_env.controller--controlwindow" />

### `ControlWindow`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">dataclass</span>
<code className="py-api-name">vuer&#95;env.controller.ControlWindow</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/controller.py#L57">Source ↗</a>
</div>
<pre className="py-api-signature"><code>ControlWindow(<span className="py-api-param">observations</span>: <span className="py-api-type">list</span>[<span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]] = <span className="py-api-default">field(default&#95;factory=list)</span>, <span className="py-api-param">actions</span>: <span className="py-api-type">list</span>[<span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]] = <span className="py-api-default">field(default&#95;factory=list)</span>, <span className="py-api-param">infos</span>: <span className="py-api-type">list</span>[<span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]] = <span className="py-api-default">field(default&#95;factory=list)</span>)</code></pre>
<div className="py-api-description">

What happened at the inner level during one outer step.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>observations</code></td><td><code><span className="py-api-type">list</span>[<span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]]</code><br /><span className="py-api-default"> = field(default&#95;factory=list)</span></td><td>—</td></tr>
<tr><td><code>actions</code></td><td><code><span className="py-api-type">list</span>[<span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]]</code><br /><span className="py-api-default"> = field(default&#95;factory=list)</span></td><td>—</td></tr>
<tr><td><code>infos</code></td><td><code><span className="py-api-type">list</span>[<span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]]</code><br /><span className="py-api-default"> = field(default&#95;factory=list)</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.controller--controlwindow.observations" /><code>observations</code></td><td><code><span className="py-api-type">list</span>[<span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]] = field(default&#95;factory=list)</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.controller--controlwindow.actions" /><code>actions</code></td><td><code><span className="py-api-type">list</span>[<span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]] = field(default&#95;factory=list)</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.controller--controlwindow.infos" /><code>infos</code></td><td><code><span className="py-api-type">list</span>[<span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]] = field(default&#95;factory=list)</code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.controller--controlwindow.inner_steps" />

#### `ControlWindow.inner_steps`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.controller.ControlWindow.inner&#95;steps</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/controller.py#L65">Source ↗</a>
</div>
<pre className="py-api-signature"><code>ControlWindow.inner&#95;steps: <span className="py-api-type">int</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><span className="py-api-type">int</span></code></p>

</div>
</section>

<a id="vuer_env.controller--innertick" />

### `InnerTick`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">dataclass</span>
<code className="py-api-name">vuer&#95;env.controller.InnerTick</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/controller.py#L70">Source ↗</a>
</div>
<pre className="py-api-signature"><code>InnerTick(<span className="py-api-param">action</span>: <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>], <span className="py-api-param">observation</span>: <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>], <span className="py-api-param">reward</span>: <span className="py-api-type">float</span>, <span className="py-api-param">terminated</span>: <span className="py-api-type">bool</span>, <span className="py-api-param">truncated</span>: <span className="py-api-type">bool</span>, <span className="py-api-param">info</span>: <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>])</code></pre>
<div className="py-api-description">

The result of one ``tick()``: the inner action and the inner step result.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>action</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>observation</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>reward</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>terminated</code></td><td><code><span className="py-api-type">bool</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>truncated</code></td><td><code><span className="py-api-type">bool</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>info</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.controller--innertick.action" /><code>action</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.controller--innertick.observation" /><code>observation</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.controller--innertick.reward" /><code>reward</code></td><td><code><span className="py-api-type">float</span></code></td><td>—</td></tr>
<tr><td><a id="vuer_env.controller--innertick.terminated" /><code>terminated</code></td><td><code><span className="py-api-type">bool</span></code></td><td>—</td></tr>
<tr><td><a id="vuer_env.controller--innertick.truncated" /><code>truncated</code></td><td><code><span className="py-api-type">bool</span></code></td><td>—</td></tr>
<tr><td><a id="vuer_env.controller--innertick.info" /><code>info</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.controller--controllerenv" />

### `ControllerEnv`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.controller.ControllerEnv</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/controller.py#L270">Source ↗</a>
</div>
<pre className="py-api-signature"><code>ControllerEnv(<span className="py-api-param">env</span>: <a className="py-api-type" href="/api/interface#vuer_env.interface--env">Env</a> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">&#42;&#42;options</span>: <span className="py-api-type">Any</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/controllers#vuer_env.controller--_controllerlogic">&#95;ControllerLogic</a>, <a className="py-api-type" href="/api/interface#vuer_env.interface--env">Env</a></p>
<div className="py-api-description">

Base class of a controller level over a sync inner ``Env``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code><a className="py-api-type" href="/api/interface#vuer_env.interface--env">Env</a> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>&#42;&#42;options</code></td><td><code><span className="py-api-type">Any</span></code><br /><span className="py-api-default">variadic</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `action_space` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `control` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `on_command` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `on_reset` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `initial_command` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `safe_command` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `observe` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `observation_space` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `inner` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `spec` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `level` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `command` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `ticks_since_command` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `env` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `unwrapped` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `layers` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `levels` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)

</div>
</section>

<a id="vuer_env.controller--controllerenv.__init__" />

#### `ControllerEnv.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.controller.ControllerEnv.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/controller.py#L273">Source ↗</a>
</div>
<pre className="py-api-signature"><code>ControllerEnv.&#95;&#95;init&#95;&#95;(<span className="py-api-param">env</span>: <a className="py-api-type" href="/api/interface#vuer_env.interface--env">Env</a> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">&#42;&#42;options</span>: <span className="py-api-type">Any</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code><a className="py-api-type" href="/api/interface#vuer_env.interface--env">Env</a> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>&#42;&#42;options</code></td><td><code><span className="py-api-type">Any</span></code><br /><span className="py-api-default">variadic</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.controller--controllerenv.reset" />

#### `ControllerEnv.reset`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.controller.ControllerEnv.reset</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/controller.py#L278">Source ↗</a>
</div>
<pre className="py-api-signature"><code>ControllerEnv.reset(*, <span className="py-api-param">seed</span> = <span className="py-api-default">None</span>, <span className="py-api-param">options</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>seed</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>options</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.controller--controllerenv.tick" />

#### `ControllerEnv.tick`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.controller.ControllerEnv.tick</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/controller.py#L282">Source ↗</a>
</div>
<pre className="py-api-signature"><code>ControllerEnv.tick() → <a className="py-api-type" href="/api/controllers#vuer_env.controller--innertick">InnerTick</a></code></pre>
<div className="py-api-description">

Run one inner tick: command timeout, ``control``, one inner ``step``.

<p className="py-api-section-label">Returns</p>
<p><code><a className="py-api-type" href="/api/controllers#vuer_env.controller--innertick">InnerTick</a></code></p>

</div>
</section>

<a id="vuer_env.controller--controllerenv.step" />

#### `ControllerEnv.step`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.controller.ControllerEnv.step</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/controller.py#L287">Source ↗</a>
</div>
<pre className="py-api-signature"><code>ControllerEnv.step(<span className="py-api-param">action</span>, *, <span className="py-api-param">modes</span> = <span className="py-api-default">None</span>, <span className="py-api-param">dt</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>action</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>modes</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>dt</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.controller--controllerenv.close" />

#### `ControllerEnv.close`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.controller.ControllerEnv.close</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/controller.py#L299">Source ↗</a>
</div>
<pre className="py-api-signature"><code>ControllerEnv.close() → <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="vuer_env.controller--asynccontrollerenv" />

### `AsyncControllerEnv`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.controller.AsyncControllerEnv</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/controller.py#L303">Source ↗</a>
</div>
<pre className="py-api-signature"><code>AsyncControllerEnv(<span className="py-api-param">env</span>: <a className="py-api-type" href="/api/interface#vuer_env.interface--asyncenv">AsyncEnv</a> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">&#42;&#42;options</span>: <span className="py-api-type">Any</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/controllers#vuer_env.controller--_controllerlogic">&#95;ControllerLogic</a>, <a className="py-api-type" href="/api/interface#vuer_env.interface--asyncenv">AsyncEnv</a></p>
<div className="py-api-description">

Async twin of ``ControllerEnv``: the inner env is an ``AsyncEnv``; hooks stay sync.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code><a className="py-api-type" href="/api/interface#vuer_env.interface--asyncenv">AsyncEnv</a> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>&#42;&#42;options</code></td><td><code><span className="py-api-type">Any</span></code><br /><span className="py-api-default">variadic</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `action_space` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `control` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `on_command` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `on_reset` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `initial_command` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `safe_command` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `observe` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `observation_space` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `inner` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `spec` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `level` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `command` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `ticks_since_command` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `env` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `unwrapped` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `layers` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `levels` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)

</div>
</section>

<a id="vuer_env.controller--asynccontrollerenv.__init__" />

#### `AsyncControllerEnv.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.controller.AsyncControllerEnv.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/controller.py#L306">Source ↗</a>
</div>
<pre className="py-api-signature"><code>AsyncControllerEnv.&#95;&#95;init&#95;&#95;(<span className="py-api-param">env</span>: <a className="py-api-type" href="/api/interface#vuer_env.interface--asyncenv">AsyncEnv</a> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">&#42;&#42;options</span>: <span className="py-api-type">Any</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code><a className="py-api-type" href="/api/interface#vuer_env.interface--asyncenv">AsyncEnv</a> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>&#42;&#42;options</code></td><td><code><span className="py-api-type">Any</span></code><br /><span className="py-api-default">variadic</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.controller--asynccontrollerenv.reset" />

#### `AsyncControllerEnv.reset`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async method</span>
<code className="py-api-name">vuer&#95;env.controller.AsyncControllerEnv.reset</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/controller.py#L311">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async AsyncControllerEnv.reset(*, <span className="py-api-param">seed</span> = <span className="py-api-default">None</span>, <span className="py-api-param">options</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>seed</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>options</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.controller--asynccontrollerenv.tick" />

#### `AsyncControllerEnv.tick`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async method</span>
<code className="py-api-name">vuer&#95;env.controller.AsyncControllerEnv.tick</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/controller.py#L315">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async AsyncControllerEnv.tick() → <a className="py-api-type" href="/api/controllers#vuer_env.controller--innertick">InnerTick</a></code></pre>
<div className="py-api-description">

Run one inner tick: command timeout, ``control``, one inner ``step``.

<p className="py-api-section-label">Returns</p>
<p><code><a className="py-api-type" href="/api/controllers#vuer_env.controller--innertick">InnerTick</a></code></p>

</div>
</section>

<a id="vuer_env.controller--asynccontrollerenv.step" />

#### `AsyncControllerEnv.step`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async method</span>
<code className="py-api-name">vuer&#95;env.controller.AsyncControllerEnv.step</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/controller.py#L320">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async AsyncControllerEnv.step(<span className="py-api-param">action</span>, *, <span className="py-api-param">modes</span> = <span className="py-api-default">None</span>, <span className="py-api-param">dt</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>action</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>modes</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>dt</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.controller--asynccontrollerenv.close" />

#### `AsyncControllerEnv.close`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async method</span>
<code className="py-api-name">vuer&#95;env.controller.AsyncControllerEnv.close</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/controller.py#L332">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async AsyncControllerEnv.close() → <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="vuer_env.controller--execution" />

### `Execution`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">type alias</span>
<code className="py-api-name">vuer&#95;env.controller.Execution</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/controller.py#L53">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Execution = <span className="py-api-type">Literal</span>[&#x27;<span className="py-api-type">lockstep</span>&#x27;, &#x27;<span className="py-api-type">free&#95;running</span>&#x27;]</code></pre>
<div className="py-api-description">

</div>
</section>
<a id="vuer_env.controller--_controllerlogic" />

### `_ControllerLogic`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.controller.&#95;ControllerLogic</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/controller.py#L81">Source ↗</a>
</div>
<pre className="py-api-signature"><code>&#95;ControllerLogic(<span className="py-api-param">env</span>, *, <span className="py-api-param">rate&#95;hz</span>: <span className="py-api-type">float</span> = <span className="py-api-default">50.0</span>, <span className="py-api-param">inner&#95;rate&#95;hz</span>: <span className="py-api-type">float</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">command&#95;timeout&#95;s</span>: <span className="py-api-type">float</span> | <span className="py-api-type">None</span> = <span className="py-api-default">0.2</span>, <span className="py-api-param">execution</span>: <a className="py-api-type" href="/api/controllers#vuer_env.controller--execution">Execution</a> = <span className="py-api-default">&#x27;lockstep&#x27;</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/wrappers#vuer_env.wrappers--layer">Layer</a></p>
<div className="py-api-description">

Everything of a controller level except the calls to the inner env.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>rate&#95;hz</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = 50.0</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>inner&#95;rate&#95;hz</code></td><td><code><span className="py-api-type">float</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>command&#95;timeout&#95;s</code></td><td><code><span className="py-api-type">float</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = 0.2</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>execution</code></td><td><code><a className="py-api-type" href="/api/controllers#vuer_env.controller--execution">Execution</a></code><br /><span className="py-api-default"> = &#x27;lockstep&#x27;</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `env` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `unwrapped` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `layers` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `levels` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)

</div>
</section>

<a id="vuer_env.controller--_controllerlogic.__init__" />

#### `_ControllerLogic.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.controller.&#95;ControllerLogic.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/controller.py#L84">Source ↗</a>
</div>
<pre className="py-api-signature"><code>&#95;ControllerLogic.&#95;&#95;init&#95;&#95;(<span className="py-api-param">env</span>, *, <span className="py-api-param">rate&#95;hz</span>: <span className="py-api-type">float</span> = <span className="py-api-default">50.0</span>, <span className="py-api-param">inner&#95;rate&#95;hz</span>: <span className="py-api-type">float</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">command&#95;timeout&#95;s</span>: <span className="py-api-type">float</span> | <span className="py-api-type">None</span> = <span className="py-api-default">0.2</span>, <span className="py-api-param">execution</span>: <a className="py-api-type" href="/api/controllers#vuer_env.controller--execution">Execution</a> = <span className="py-api-default">&#x27;lockstep&#x27;</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>rate&#95;hz</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = 50.0</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>inner&#95;rate&#95;hz</code></td><td><code><span className="py-api-type">float</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>command&#95;timeout&#95;s</code></td><td><code><span className="py-api-type">float</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = 0.2</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>execution</code></td><td><code><a className="py-api-type" href="/api/controllers#vuer_env.controller--execution">Execution</a></code><br /><span className="py-api-default"> = &#x27;lockstep&#x27;</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.controller--_controllerlogic.action_space" />

#### `_ControllerLogic.action_space`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.controller.&#95;ControllerLogic.action&#95;space</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/controller.py#L125">Source ↗</a>
</div>
<pre className="py-api-signature"><code>&#95;ControllerLogic.action&#95;space: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--space">Space</a></code></pre>
<div className="py-api-description">

The command space of this level.

<p className="py-api-section-label">Type</p>
<p><code><a className="py-api-type" href="/api/spaces#vuer_env.spaces--space">Space</a></code></p>

</div>
</section>

<a id="vuer_env.controller--_controllerlogic.control" />

#### `_ControllerLogic.control`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.controller.&#95;ControllerLogic.control</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/controller.py#L129">Source ↗</a>
</div>
<pre className="py-api-signature"><code>&#95;ControllerLogic.control(<span className="py-api-param">command</span>: <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>], <span className="py-api-param">inner&#95;obs</span>: <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]) → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></pre>
<div className="py-api-description">

Called once per inner tick. Return one inner action. Must not block on I/O.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>command</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>inner&#95;obs</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></p>

</div>
</section>

<a id="vuer_env.controller--_controllerlogic.on_command" />

#### `_ControllerLogic.on_command`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.controller.&#95;ControllerLogic.on&#95;command</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/controller.py#L132">Source ↗</a>
</div>
<pre className="py-api-signature"><code>&#95;ControllerLogic.on&#95;command(<span className="py-api-param">command</span>: <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>], <span className="py-api-param">inner&#95;obs</span>: <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]) → <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

Called once per outer step with the new command, before the inner ticks.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>command</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>inner&#95;obs</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="vuer_env.controller--_controllerlogic.on_reset" />

#### `_ControllerLogic.on_reset`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.controller.&#95;ControllerLogic.on&#95;reset</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/controller.py#L135">Source ↗</a>
</div>
<pre className="py-api-signature"><code>&#95;ControllerLogic.on&#95;reset(<span className="py-api-param">inner&#95;obs</span>: <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>], <span className="py-api-param">info</span>: <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]) → <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

Reset controller state (policy history, filters) after the inner reset.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>inner&#95;obs</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>info</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="vuer_env.controller--_controllerlogic.initial_command" />

#### `_ControllerLogic.initial_command`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.controller.&#95;ControllerLogic.initial&#95;command</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/controller.py#L138">Source ↗</a>
</div>
<pre className="py-api-signature"><code>&#95;ControllerLogic.initial&#95;command(<span className="py-api-param">inner&#95;obs</span>: <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]) → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></pre>
<div className="py-api-description">

The command in force after reset and for parts a command omits.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>inner&#95;obs</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></p>

</div>
</section>

<a id="vuer_env.controller--_controllerlogic.safe_command" />

#### `_ControllerLogic.safe_command`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.controller.&#95;ControllerLogic.safe&#95;command</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/controller.py#L142">Source ↗</a>
</div>
<pre className="py-api-signature"><code>&#95;ControllerLogic.safe&#95;command(<span className="py-api-param">inner&#95;obs</span>: <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]) → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>] | <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

Command used after ``command_timeout_s`` without a new one; None holds the last.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>inner&#95;obs</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>] | <span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="vuer_env.controller--_controllerlogic.observe" />

#### `_ControllerLogic.observe`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.controller.&#95;ControllerLogic.observe</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/controller.py#L146">Source ↗</a>
</div>
<pre className="py-api-signature"><code>&#95;ControllerLogic.observe(<span className="py-api-param">inner&#95;obs</span>: <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>], <span className="py-api-param">window</span>: <a className="py-api-type" href="/api/controllers#vuer_env.controller--controlwindow">ControlWindow</a>) → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></pre>
<div className="py-api-description">

Build the outer observation once per outer step (default: the inner one).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>inner&#95;obs</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>window</code></td><td><code><a className="py-api-type" href="/api/controllers#vuer_env.controller--controlwindow">ControlWindow</a></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></p>

</div>
</section>

<a id="vuer_env.controller--_controllerlogic.observation_space" />

#### `_ControllerLogic.observation_space`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.controller.&#95;ControllerLogic.observation&#95;space</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/controller.py#L151">Source ↗</a>
</div>
<pre className="py-api-signature"><code>&#95;ControllerLogic.observation&#95;space: <span className="py-api-type">Any</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><span className="py-api-type">Any</span></code></p>

</div>
</section>

<a id="vuer_env.controller--_controllerlogic.inner" />

#### `_ControllerLogic.inner`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.controller.&#95;ControllerLogic.inner</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/controller.py#L157">Source ↗</a>
</div>
<pre className="py-api-signature"><code>&#95;ControllerLogic.inner</code></pre>
<p className="py-api-meta">Writable property</p>
<div className="py-api-description">

Compatibility alias for ``env``.

</div>
</section>

<a id="vuer_env.controller--_controllerlogic.spec" />

#### `_ControllerLogic.spec`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.controller.&#95;ControllerLogic.spec</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/controller.py#L166">Source ↗</a>
</div>
<pre className="py-api-signature"><code>&#95;ControllerLogic.spec: <a className="py-api-type" href="/api/interface#vuer_env.interface--envspec">EnvSpec</a></code></pre>
<div className="py-api-description">

The inner spec, with this level's rate.

<p className="py-api-section-label">Type</p>
<p><code><a className="py-api-type" href="/api/interface#vuer_env.interface--envspec">EnvSpec</a></code></p>

</div>
</section>

<a id="vuer_env.controller--_controllerlogic.level" />

#### `_ControllerLogic.level`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.controller.&#95;ControllerLogic.level</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/controller.py#L173">Source ↗</a>
</div>
<pre className="py-api-signature"><code>&#95;ControllerLogic.level(<span className="py-api-param">inner&#95;rate&#95;hz</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>inner&#95;rate&#95;hz</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.controller--_controllerlogic.command" />

#### `_ControllerLogic.command`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.controller.&#95;ControllerLogic.command</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/controller.py#L185">Source ↗</a>
</div>
<pre className="py-api-signature"><code>&#95;ControllerLogic.command: <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>] | <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

The command currently in force (after merging omitted parts).

<p className="py-api-section-label">Type</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>] | <span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="vuer_env.controller--_controllerlogic.ticks_since_command" />

#### `_ControllerLogic.ticks_since_command`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.controller.&#95;ControllerLogic.ticks&#95;since&#95;command</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/controller.py#L190">Source ↗</a>
</div>
<pre className="py-api-signature"><code>&#95;ControllerLogic.ticks&#95;since&#95;command: <span className="py-api-type">int</span></code></pre>
<div className="py-api-description">

Inner ticks since the last non-empty command.

<p className="py-api-section-label">Type</p>
<p><code><span className="py-api-type">int</span></code></p>

</div>
</section>
