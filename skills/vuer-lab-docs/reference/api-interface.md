import "../autodoc.css"

# Interface

The env interface (Env, AsyncEnv), config types and describe_env, shared by all robots.

## API index

| Name | Kind | Defined in |
| --- | --- | --- |
| [`Actions`](api-interface.md#vuer_env.interface--actions) | class | `vuer_env.interface` |
| [`Camera`](api-interface.md#vuer_env.interface--camera) | class | `vuer_env.interface` |
| [`Lidar`](api-interface.md#vuer_env.interface--lidar) | class | `vuer_env.interface` |
| [`Imu`](api-interface.md#vuer_env.interface--imu) | class | `vuer_env.interface` |
| [`Observations`](api-interface.md#vuer_env.interface--observations) | class | `vuer_env.interface` |
| [`Reset`](api-interface.md#vuer_env.interface--reset) | class | `vuer_env.interface` |
| [`EnvConfig`](api-interface.md#vuer_env.interface--envconfig) | class | `vuer_env.interface` |
| [`EnvSpec`](api-interface.md#vuer_env.interface--envspec) | class | `vuer_env.interface` |
| [`describe_env`](api-interface.md#vuer_env.interface--describe_env) | function | `vuer_env.interface` |
| [`step_options`](api-interface.md#vuer_env.interface--step_options) | function | `vuer_env.interface` |
| [`Env`](api-interface.md#vuer_env.interface--env) | class | `vuer_env.interface` |
| [`AsyncEnv`](api-interface.md#vuer_env.interface--asyncenv) | class | `vuer_env.interface` |
| [`Observation`](api-interface.md#vuer_env.interface--observation) | type alias | `vuer_env.interface` |
| [`Info`](api-interface.md#vuer_env.interface--info) | type alias | `vuer_env.interface` |
| [`Action`](api-interface.md#vuer_env.interface--action) | type alias | `vuer_env.interface` |
| [`StepResult`](api-interface.md#vuer_env.interface--stepresult) | type alias | `vuer_env.interface` |

<a id="vuer_env.interface" />

## vuer_env.interface

The ``vuer_env`` interface: the ``Env`` / ``AsyncEnv`` ABCs and their config types.

Every backend implements this contract: a simulator, a robot driver, or the
remote client. The ABCs are gym-like and minimal::

```python
obs, info = env.reset(seed=None, options=None)
obs, reward, terminated, truncated, info = env.step(action, modes=None, dt=None)
env.close()
env.spec, env.action_space, env.observation_space
```

``Env`` (sync) and ``AsyncEnv`` (async) declare the same core with the same
signatures; ``tests/test_interface.py`` keeps them in lockstep.
``vuer_env.adapters`` converts one into the other.

``EnvSpec`` describes a constructed env. ``EnvSpec.to_dict`` / ``from_dict``
and ``describe_env`` turn it into plain data for the wire and for UIs.

The config types (``Actions``, ``Observations``, ``Camera``, ``Lidar``, ``Imu``,
``Reset``, ``EnvConfig``) are ``@proto`` classes for robot-shaped envs. Make
instances with keyword overrides (``Reset(pose="home")``); do not assign on the
class, which changes the defaults globally. Robot packages subclass them and
re-apply ``@proto`` to add fields.

<a id="vuer_env.interface--actions" />

### `Actions`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.interface.Actions</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/interface.py#L41">Source ↗</a>
</div>
<pre className="py-api-signature"><code>class Actions</code></pre>
<div className="py-api-description">

How each body part is commanded; fixes the action space for the env's lifetime.

The base class only carries settings shared by every robot. Robot packages
subclass it and add one field per body part holding that part's mode.

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.interface--actions.smoothing" /><code>smoothing</code></td><td><code><span className="py-api-type">Literal</span>[&#x27;<span className="py-api-type">filter</span>&#x27;, &#x27;<span className="py-api-type">direct</span>&#x27;] = &#x27;filter&#x27;</code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.interface--actions.parts" />

#### `Actions.parts`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.interface.Actions.parts</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/interface.py#L50">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Actions.parts() → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">str</span>]</code></pre>
<div className="py-api-description">

Return ``{part: mode}`` for every body-part field (all fields but shared settings).

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">str</span>]</code></p>

</div>
</section>

<a id="vuer_env.interface--camera" />

### `Camera`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.interface.Camera</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/interface.py#L64">Source ↗</a>
</div>
<pre className="py-api-signature"><code>class Camera</code></pre>
<div className="py-api-description">

One camera stream.

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.interface--camera.modes" /><code>modes</code></td><td><code><span className="py-api-type">tuple</span>[<span className="py-api-type">str</span>, ...] = (&#x27;rgb&#x27;,)</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.interface--camera.resolution" /><code>resolution</code></td><td><code><span className="py-api-type">tuple</span>[<span className="py-api-type">int</span>, <span className="py-api-type">int</span>] = (640, 480)</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.interface--camera.rate&#95;hz" /><code>rate&#95;hz</code></td><td><code><span className="py-api-type">float</span> = 30.0</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.interface--camera.enabled" /><code>enabled</code></td><td><code><span className="py-api-type">bool</span> = True</code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.interface--lidar" />

### `Lidar`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.interface.Lidar</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/interface.py#L74">Source ↗</a>
</div>
<pre className="py-api-signature"><code>class Lidar</code></pre>
<div className="py-api-description">

One lidar stream.

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.interface--lidar.mode" /><code>mode</code></td><td><code><span className="py-api-type">Literal</span>[&#x27;<span className="py-api-type">points</span>&#x27;, &#x27;<span className="py-api-type">range&#95;image</span>&#x27;, &#x27;<span className="py-api-type">off</span>&#x27;] = &#x27;points&#x27;</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.interface--lidar.max&#95;points" /><code>max&#95;points</code></td><td><code><span className="py-api-type">int</span> = 20000</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.interface--lidar.rate&#95;hz" /><code>rate&#95;hz</code></td><td><code><span className="py-api-type">float</span> = 10.0</code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.interface--imu" />

### `Imu`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.interface.Imu</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/interface.py#L83">Source ↗</a>
</div>
<pre className="py-api-signature"><code>class Imu</code></pre>
<div className="py-api-description">

One inertial measurement unit: specific force, angular rate and orientation.

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.interface--imu.rate&#95;hz" /><code>rate&#95;hz</code></td><td><code><span className="py-api-type">float</span> = 200.0</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.interface--imu.enabled" /><code>enabled</code></td><td><code><span className="py-api-type">bool</span> = True</code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.interface--observations" />

### `Observations`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.interface.Observations</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/interface.py#L91">Source ↗</a>
</div>
<pre className="py-api-signature"><code>class Observations</code></pre>
<div className="py-api-description">

What each observation contains and how samples are aligned to the step tick.

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.interface--observations.joints&#95;rate&#95;hz" /><code>joints&#95;rate&#95;hz</code></td><td><code><span className="py-api-type">float</span> = 250.0</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.interface--observations.joint&#95;quantities" /><code>joint&#95;quantities</code></td><td><code><span className="py-api-type">tuple</span>[<span className="py-api-type">str</span>, ...] = (&#x27;position&#x27;, &#x27;velocity&#x27;)</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.interface--observations.cameras" /><code>cameras</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <a className="py-api-type" href="/api/interface#vuer_env.interface--camera">Camera</a>] | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.interface--observations.lidars" /><code>lidars</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <a className="py-api-type" href="/api/interface#vuer_env.interface--lidar">Lidar</a>] | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.interface--observations.imus" /><code>imus</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <a className="py-api-type" href="/api/interface#vuer_env.interface--imu">Imu</a>] | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.interface--observations.alignment" /><code>alignment</code></td><td><code><span className="py-api-type">Literal</span>[&#x27;<span className="py-api-type">nearest&#95;to&#95;tick</span>&#x27;, &#x27;<span className="py-api-type">latest</span>&#x27;, &#x27;<span className="py-api-type">hardware&#95;sync</span>&#x27;] = &#x27;nearest&#95;to&#95;tick&#x27;</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.interface--observations.max&#95;skew&#95;s" /><code>max&#95;skew&#95;s</code></td><td><code><span className="py-api-type">float</span> = 0.05</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.interface--observations.frame" /><code>frame</code></td><td><code><span className="py-api-type">Literal</span>[&#x27;<span className="py-api-type">base&#95;link</span>&#x27;, &#x27;<span className="py-api-type">world</span>&#x27;, &#x27;<span className="py-api-type">sensor</span>&#x27;] = &#x27;base&#95;link&#x27;</code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.interface--reset" />

### `Reset`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.interface.Reset</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/interface.py#L108">Source ↗</a>
</div>
<pre className="py-api-signature"><code>class Reset</code></pre>
<div className="py-api-description">

Default reset behavior; ``env.reset(options=...)`` overrides any field for one call.

``pose`` is "current" (no motion), "home", "gravity_compensation", or
``{part: [targets]}``. The final list of named poses comes from the robot's
user manual; robot packages may narrow it.

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.interface--reset.pose" /><code>pose</code></td><td><code><span className="py-api-type">Any</span> = &#x27;current&#x27;</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.interface--reset.duration&#95;s" /><code>duration&#95;s</code></td><td><code><span className="py-api-type">float</span> | <span className="py-api-type">None</span> = 5.0</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.interface--reset.timeout&#95;s" /><code>timeout&#95;s</code></td><td><code><span className="py-api-type">float</span> = 30.0</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.interface--reset.settle&#95;s" /><code>settle&#95;s</code></td><td><code><span className="py-api-type">float</span> = 0.5</code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.interface--envconfig" />

### `EnvConfig`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.interface.EnvConfig</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/interface.py#L126">Source ↗</a>
</div>
<pre className="py-api-signature"><code>class EnvConfig</code></pre>
<div className="py-api-description">

Everything ``make`` accepts. Remote mode sets ``url``; direct mode sets ``backend``.

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.interface--envconfig.robot" /><code>robot</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.interface--envconfig.backend" /><code>backend</code></td><td><code><span className="py-api-type">Literal</span>[&#x27;<span className="py-api-type">sim</span>&#x27;, &#x27;<span className="py-api-type">robot</span>&#x27;] | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.interface--envconfig.url" /><code>url</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.interface--envconfig.token" /><code>token</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.interface--envconfig.rate&#95;hz" /><code>rate&#95;hz</code></td><td><code><span className="py-api-type">float</span> = 30.0</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.interface--envconfig.timing" /><code>timing</code></td><td><code><span className="py-api-type">Literal</span>[&#x27;<span className="py-api-type">fixed&#95;rate</span>&#x27;, &#x27;<span className="py-api-type">free</span>&#x27;, &#x27;<span className="py-api-type">manual</span>&#x27;] = &#x27;fixed&#95;rate&#x27;</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.interface--envconfig.supervised" /><code>supervised</code></td><td><code><span className="py-api-type">bool</span> = False</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.interface--envconfig.actions" /><code>actions</code></td><td><code><a className="py-api-type" href="/api/interface#vuer_env.interface--actions">Actions</a> | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.interface--envconfig.observations" /><code>observations</code></td><td><code><a className="py-api-type" href="/api/interface#vuer_env.interface--observations">Observations</a> | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.interface--envconfig.reset" /><code>reset</code></td><td><code><a className="py-api-type" href="/api/interface#vuer_env.interface--reset">Reset</a> | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.interface--envconfig.connection" />

#### `EnvConfig.connection`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.interface.EnvConfig.connection</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/interface.py#L149">Source ↗</a>
</div>
<pre className="py-api-signature"><code>EnvConfig.connection: <span className="py-api-type">Literal</span>[&#x27;<span className="py-api-type">direct</span>&#x27;, &#x27;<span className="py-api-type">remote</span>&#x27;]</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><span className="py-api-type">Literal</span>[&#x27;<span className="py-api-type">direct</span>&#x27;, &#x27;<span className="py-api-type">remote</span>&#x27;]</code></p>

</div>
</section>

<a id="vuer_env.interface--envspec" />

### `EnvSpec`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.interface.EnvSpec</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/interface.py#L154">Source ↗</a>
</div>
<pre className="py-api-signature"><code>class EnvSpec</code></pre>
<div className="py-api-description">

What a constructed env reports about itself; identical across backends.

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.interface--envspec.robot" /><code>robot</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.interface--envspec.backend" /><code>backend</code></td><td><code><span className="py-api-type">Literal</span>[&#x27;<span className="py-api-type">sim</span>&#x27;, &#x27;<span className="py-api-type">robot</span>&#x27;] | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.interface--envspec.connection" /><code>connection</code></td><td><code><span className="py-api-type">Literal</span>[&#x27;<span className="py-api-type">direct</span>&#x27;, &#x27;<span className="py-api-type">remote</span>&#x27;] | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.interface--envspec.rate&#95;hz" /><code>rate&#95;hz</code></td><td><code><span className="py-api-type">float</span> = 30.0</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.interface--envspec.groups" /><code>groups</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">tuple</span>[<span className="py-api-type">str</span>, ...]] | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.interface--envspec.actions" /><code>actions</code></td><td><code><a className="py-api-type" href="/api/interface#vuer_env.interface--actions">Actions</a> | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.interface--envspec.observations" /><code>observations</code></td><td><code><a className="py-api-type" href="/api/interface#vuer_env.interface--observations">Observations</a> | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.interface--envspec.reset" /><code>reset</code></td><td><code><a className="py-api-type" href="/api/interface#vuer_env.interface--reset">Reset</a> | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.interface--envspec.registry" /><code>registry</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>] | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.interface--envspec.base&#95;limits" /><code>base&#95;limits</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>] | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.interface--envspec.to_dict" />

#### `EnvSpec.to_dict`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.interface.EnvSpec.to&#95;dict</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/interface.py#L170">Source ↗</a>
</div>
<pre className="py-api-signature"><code>EnvSpec.to&#95;dict() → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></pre>
<div className="py-api-description">

Return this spec as plain data (JSON and MessagePack safe).

Nested config types become dicts of all their fields, including the
fields that robot subclasses add. Tuples become lists.

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></p>

</div>
</section>

<a id="vuer_env.interface--envspec.from_dict" />

#### `EnvSpec.from_dict`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class method</span>
<code className="py-api-name">vuer&#95;env.interface.EnvSpec.from&#95;dict</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/interface.py#L179">Source ↗</a>
</div>
<pre className="py-api-signature"><code>EnvSpec.from&#95;dict(<span className="py-api-param">data</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]) → &#x27;<a className="py-api-type" href="/api/interface#vuer_env.interface--envspec">EnvSpec</a>&#x27;</code></pre>
<div className="py-api-description">

Rebuild a spec from ``to_dict`` output, without the robot package.

``actions``, ``observations`` and ``reset`` come back as instances of
``Actions``, ``Observations`` and ``Reset``. Fields that a robot subclass
added are kept on a generated subclass, so ``spec.actions.parts()``
still works. Lists become tuples. Unknown top-level keys are ignored.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>data</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code>&#x27;<a className="py-api-type" href="/api/interface#vuer_env.interface--envspec">EnvSpec</a>&#x27;</code></p>

</div>
</section>

<a id="vuer_env.interface--describe_env" />

### `describe_env`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.interface.describe&#95;env</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/interface.py#L210">Source ↗</a>
</div>
<pre className="py-api-signature"><code>describe&#95;env(<span className="py-api-param">env</span>: &#x27;<a className="py-api-type" href="/api/interface#vuer_env.interface--env">Env</a> | <a className="py-api-type" href="/api/interface#vuer_env.interface--asyncenv">AsyncEnv</a>&#x27;) → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></pre>
<div className="py-api-description">

Describe any env as plain data: its spec and both spaces.

Remote servers send this for the ``describe`` op; clients rebuild the
spaces with ``vuer_env.spaces.from_description``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>&#x27;<a className="py-api-type" href="/api/interface#vuer_env.interface--env">Env</a> | <a className="py-api-type" href="/api/interface#vuer_env.interface--asyncenv">AsyncEnv</a>&#x27;</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></p>

</div>
</section>

<a id="vuer_env.interface--step_options" />

### `step_options`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.interface.step&#95;options</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/interface.py#L264">Source ↗</a>
</div>
<pre className="py-api-signature"><code>step&#95;options(<span className="py-api-param">modes</span>: <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">str</span>] | <span className="py-api-type">None</span>, <span className="py-api-param">dt</span>: <span className="py-api-type">float</span> | <span className="py-api-type">None</span>) → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></pre>
<div className="py-api-description">

Keyword arguments for an inner ``step``: ``dt`` only when it is set.

Layers pass ``dt`` on like this, so inner envs written before ``dt`` still work.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>modes</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">str</span>] | <span className="py-api-type">None</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>dt</code></td><td><code><span className="py-api-type">float</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></p>

</div>
</section>

<a id="vuer_env.interface--env" />

### `Env`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.interface.Env</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/interface.py#L275">Source ↗</a>
</div>
<pre className="py-api-signature"><code>class Env(ABC)</code></pre>
<p className="py-api-meta">Bases: <span className="py-api-type">ABC</span></p>
<div className="py-api-description">

Blocking environment. Subclasses implement the abstract core; extras go elsewhere.

</div>
</section>

<a id="vuer_env.interface--env.unwrapped" />

#### `Env.unwrapped`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.interface.Env.unwrapped</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/interface.py#L279">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Env.unwrapped: &#x27;<a className="py-api-type" href="/api/interface#vuer_env.interface--env">Env</a>&#x27;</code></pre>
<div className="py-api-description">

The innermost env; wrappers override this.

<p className="py-api-section-label">Type</p>
<p><code>&#x27;<a className="py-api-type" href="/api/interface#vuer_env.interface--env">Env</a>&#x27;</code></p>

</div>
</section>

<a id="vuer_env.interface--env.spec" />

#### `Env.spec`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.interface.Env.spec</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/interface.py#L285">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Env.spec: <a className="py-api-type" href="/api/interface#vuer_env.interface--envspec">EnvSpec</a></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><a className="py-api-type" href="/api/interface#vuer_env.interface--envspec">EnvSpec</a></code></p>

</div>
</section>

<a id="vuer_env.interface--env.action_space" />

#### `Env.action_space`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.interface.Env.action&#95;space</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/interface.py#L289">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Env.action&#95;space: <span className="py-api-type">Any</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><span className="py-api-type">Any</span></code></p>

</div>
</section>

<a id="vuer_env.interface--env.observation_space" />

#### `Env.observation_space`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.interface.Env.observation&#95;space</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/interface.py#L293">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Env.observation&#95;space: <span className="py-api-type">Any</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><span className="py-api-type">Any</span></code></p>

</div>
</section>

<a id="vuer_env.interface--env.reset" />

#### `Env.reset`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.interface.Env.reset</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/interface.py#L296">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Env.reset(*, <span className="py-api-param">seed</span>: <span className="py-api-type">int</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">options</span>: <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>] | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>) → <span className="py-api-type">tuple</span>[<a className="py-api-type" href="/api/interface#vuer_env.interface--observation">Observation</a>, <a className="py-api-type" href="/api/interface#vuer_env.interface--info">Info</a>]</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>seed</code></td><td><code><span className="py-api-type">int</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>options</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>] | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">tuple</span>[<a className="py-api-type" href="/api/interface#vuer_env.interface--observation">Observation</a>, <a className="py-api-type" href="/api/interface#vuer_env.interface--info">Info</a>]</code></p>

</div>
</section>

<a id="vuer_env.interface--env.step" />

#### `Env.step`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.interface.Env.step</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/interface.py#L301">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Env.step(<span className="py-api-param">action</span>: <a className="py-api-type" href="/api/interface#vuer_env.interface--action">Action</a>, *, <span className="py-api-param">modes</span>: <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">str</span>] | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">dt</span>: <span className="py-api-type">float</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>) → <a className="py-api-type" href="/api/interface#vuer_env.interface--stepresult">StepResult</a></code></pre>
<div className="py-api-description">

Apply one action and return the Gymnasium five-tuple.

``modes`` sets the form of some parts for this action, for example
``{"arm_left": "joint_trajectory"}``. Parts not in ``modes`` use the
default mode of the spec.

``dt`` is the env time to advance, in seconds. ``None`` advances one base
tick, or, when the action holds a trajectory or a goal, until its end.
With ``dt`` the env holds instant actions for each tick in ``dt``; the
remainder carries to the next step, so the mean rate is exact.
``info["ticks"]`` gives the number of ticks advanced.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>action</code></td><td><code><a className="py-api-type" href="/api/interface#vuer_env.interface--action">Action</a></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>modes</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">str</span>] | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>dt</code></td><td><code><span className="py-api-type">float</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><a className="py-api-type" href="/api/interface#vuer_env.interface--stepresult">StepResult</a></code></p>

</div>
</section>

<a id="vuer_env.interface--env.close" />

#### `Env.close`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.interface.Env.close</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/interface.py#L318">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Env.close() → <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="vuer_env.interface--asyncenv" />

### `AsyncEnv`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.interface.AsyncEnv</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/interface.py#L327">Source ↗</a>
</div>
<pre className="py-api-signature"><code>class AsyncEnv(ABC)</code></pre>
<p className="py-api-meta">Bases: <span className="py-api-type">ABC</span></p>
<div className="py-api-description">

Asyncio twin of ``Env``: same members and signatures, coroutine methods.

</div>
</section>

<a id="vuer_env.interface--asyncenv.unwrapped" />

#### `AsyncEnv.unwrapped`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.interface.AsyncEnv.unwrapped</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/interface.py#L331">Source ↗</a>
</div>
<pre className="py-api-signature"><code>AsyncEnv.unwrapped: &#x27;<a className="py-api-type" href="/api/interface#vuer_env.interface--asyncenv">AsyncEnv</a>&#x27;</code></pre>
<div className="py-api-description">

The innermost env; wrappers override this.

<p className="py-api-section-label">Type</p>
<p><code>&#x27;<a className="py-api-type" href="/api/interface#vuer_env.interface--asyncenv">AsyncEnv</a>&#x27;</code></p>

</div>
</section>

<a id="vuer_env.interface--asyncenv.spec" />

#### `AsyncEnv.spec`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.interface.AsyncEnv.spec</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/interface.py#L337">Source ↗</a>
</div>
<pre className="py-api-signature"><code>AsyncEnv.spec: <a className="py-api-type" href="/api/interface#vuer_env.interface--envspec">EnvSpec</a></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><a className="py-api-type" href="/api/interface#vuer_env.interface--envspec">EnvSpec</a></code></p>

</div>
</section>

<a id="vuer_env.interface--asyncenv.action_space" />

#### `AsyncEnv.action_space`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.interface.AsyncEnv.action&#95;space</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/interface.py#L341">Source ↗</a>
</div>
<pre className="py-api-signature"><code>AsyncEnv.action&#95;space: <span className="py-api-type">Any</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><span className="py-api-type">Any</span></code></p>

</div>
</section>

<a id="vuer_env.interface--asyncenv.observation_space" />

#### `AsyncEnv.observation_space`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.interface.AsyncEnv.observation&#95;space</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/interface.py#L345">Source ↗</a>
</div>
<pre className="py-api-signature"><code>AsyncEnv.observation&#95;space: <span className="py-api-type">Any</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><span className="py-api-type">Any</span></code></p>

</div>
</section>

<a id="vuer_env.interface--asyncenv.reset" />

#### `AsyncEnv.reset`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async method</span>
<code className="py-api-name">vuer&#95;env.interface.AsyncEnv.reset</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/interface.py#L348">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async AsyncEnv.reset(*, <span className="py-api-param">seed</span>: <span className="py-api-type">int</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">options</span>: <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>] | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>) → <span className="py-api-type">tuple</span>[<a className="py-api-type" href="/api/interface#vuer_env.interface--observation">Observation</a>, <a className="py-api-type" href="/api/interface#vuer_env.interface--info">Info</a>]</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>seed</code></td><td><code><span className="py-api-type">int</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>options</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>] | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">tuple</span>[<a className="py-api-type" href="/api/interface#vuer_env.interface--observation">Observation</a>, <a className="py-api-type" href="/api/interface#vuer_env.interface--info">Info</a>]</code></p>

</div>
</section>

<a id="vuer_env.interface--asyncenv.step" />

#### `AsyncEnv.step`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async method</span>
<code className="py-api-name">vuer&#95;env.interface.AsyncEnv.step</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/interface.py#L353">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async AsyncEnv.step(<span className="py-api-param">action</span>: <a className="py-api-type" href="/api/interface#vuer_env.interface--action">Action</a>, *, <span className="py-api-param">modes</span>: <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">str</span>] | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">dt</span>: <span className="py-api-type">float</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>) → <a className="py-api-type" href="/api/interface#vuer_env.interface--stepresult">StepResult</a></code></pre>
<div className="py-api-description">

Apply one action and return the Gymnasium five-tuple.

``modes`` sets the form of some parts for this action, for example
``{"arm_left": "joint_trajectory"}``. Parts not in ``modes`` use the
default mode of the spec.

``dt`` is the env time to advance, in seconds. ``None`` advances one base
tick, or, when the action holds a trajectory or a goal, until its end.
With ``dt`` the env holds instant actions for each tick in ``dt``; the
remainder carries to the next step, so the mean rate is exact.
``info["ticks"]`` gives the number of ticks advanced.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>action</code></td><td><code><a className="py-api-type" href="/api/interface#vuer_env.interface--action">Action</a></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>modes</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">str</span>] | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>dt</code></td><td><code><span className="py-api-type">float</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><a className="py-api-type" href="/api/interface#vuer_env.interface--stepresult">StepResult</a></code></p>

</div>
</section>

<a id="vuer_env.interface--asyncenv.close" />

#### `AsyncEnv.close`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async method</span>
<code className="py-api-name">vuer&#95;env.interface.AsyncEnv.close</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/interface.py#L370">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async AsyncEnv.close() → <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="vuer_env.interface--observation" />

### `Observation`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">type alias</span>
<code className="py-api-name">vuer&#95;env.interface.Observation</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/interface.py#L31">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Observation = <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.interface--info" />

### `Info`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">type alias</span>
<code className="py-api-name">vuer&#95;env.interface.Info</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/interface.py#L32">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Info = <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.interface--action" />

### `Action`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">type alias</span>
<code className="py-api-name">vuer&#95;env.interface.Action</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/interface.py#L33">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Action = <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.interface--stepresult" />

### `StepResult`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">type alias</span>
<code className="py-api-name">vuer&#95;env.interface.StepResult</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/interface.py#L34">Source ↗</a>
</div>
<pre className="py-api-signature"><code>StepResult = <span className="py-api-type">tuple</span>[<a className="py-api-type" href="/api/interface#vuer_env.interface--observation">Observation</a>, <span className="py-api-type">float</span>, <span className="py-api-type">bool</span>, <span className="py-api-type">bool</span>, <a className="py-api-type" href="/api/interface#vuer_env.interface--info">Info</a>]</code></pre>
<div className="py-api-description">

</div>
</section>
