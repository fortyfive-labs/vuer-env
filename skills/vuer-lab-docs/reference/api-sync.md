import "../autodoc.css"

# Sync API

The blocking API: same names, arguments and return values as the async API.

## API index

| Name | Kind | Defined in |
| --- | --- | --- |
| [`ControlSession`](api-sync.md#vuer_env.sync--controlsession) | class | `vuer_env.sync` |
| [`RobotEnv`](api-sync.md#vuer_env.sync--robotenv) | class | `vuer_env.sync` |
| [`is_remote`](api-sync.md#vuer_env.sync--is_remote) | function | `vuer_env.sync` |
| [`make`](api-sync.md#vuer_env.sync--make) | function | `vuer_env.sync` |

<a id="vuer_env.sync" />

## vuer_env.sync

Blocking mirror of the async API: same names, arguments and return values.

Each environment owns one private event loop on a daemon thread. Every sync
method submits the matching coroutine to that loop and waits for its result,
so keepalives, control leases and the sensor reader keep running while caller
code blocks between calls. Methods are generated from ``AsyncRobotEnv`` and
``ControlSession``; adding an async method adds its sync twin automatically.

<a id="vuer_env.sync--controlsession" />

### `ControlSession`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.sync.ControlSession</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/sync.py#L86">Source ↗</a>
</div>
<pre className="py-api-signature"><code>ControlSession(<span className="py-api-param">env</span>, <span className="py-api-param">async&#95;session</span>)</code></pre>
<div className="py-api-description">

Blocking ``env.control(...)`` context; see ``vuer_env.aio`` for semantics.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>async&#95;session</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.sync--controlsession.__init__" />

#### `ControlSession.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.sync.ControlSession.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/sync.py#L89">Source ↗</a>
</div>
<pre className="py-api-signature"><code>ControlSession.&#95;&#95;init&#95;&#95;(<span className="py-api-param">env</span>, <span className="py-api-param">async&#95;session</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>async&#95;session</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.sync--robotenv" />

### `RobotEnv`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.sync.RobotEnv</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/sync.py#L107">Source ↗</a>
</div>
<pre className="py-api-signature"><code>RobotEnv(<span className="py-api-param">async&#95;env</span>, <span className="py-api-param">loop&#95;thread</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/interface#vuer_env.interface--env">Env</a></p>
<div className="py-api-description">

Blocking remote env; mirrors ``vuer_env.aio.AsyncRobotEnv``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>async&#95;env</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>loop&#95;thread</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `unwrapped` — from [`vuer_env.interface.Env`](api-interface.md#vuer_env.interface--env)

</div>
</section>

<a id="vuer_env.sync--robotenv.__init__" />

#### `RobotEnv.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.sync.RobotEnv.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/sync.py#L110">Source ↗</a>
</div>
<pre className="py-api-signature"><code>RobotEnv.&#95;&#95;init&#95;&#95;(<span className="py-api-param">async&#95;env</span>, <span className="py-api-param">loop&#95;thread</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>async&#95;env</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>loop&#95;thread</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.sync--robotenv.spec" />

#### `RobotEnv.spec`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.sync.RobotEnv.spec</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/sync.py#L121">Source ↗</a>
</div>
<pre className="py-api-signature"><code>RobotEnv.spec</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.sync--robotenv.action_space" />

#### `RobotEnv.action_space`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.sync.RobotEnv.action&#95;space</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/sync.py#L125">Source ↗</a>
</div>
<pre className="py-api-signature"><code>RobotEnv.action&#95;space</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.sync--robotenv.observation_space" />

#### `RobotEnv.observation_space`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.sync.RobotEnv.observation&#95;space</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/sync.py#L129">Source ↗</a>
</div>
<pre className="py-api-signature"><code>RobotEnv.observation&#95;space</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.sync--robotenv.reset" />

#### `RobotEnv.reset`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.sync.RobotEnv.reset</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/sync.py#L133">Source ↗</a>
</div>
<pre className="py-api-signature"><code>RobotEnv.reset(*, <span className="py-api-param">seed</span> = <span className="py-api-default">None</span>, <span className="py-api-param">options</span> = <span className="py-api-default">None</span>)</code></pre>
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

<a id="vuer_env.sync--robotenv.step" />

#### `RobotEnv.step`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.sync.RobotEnv.step</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/sync.py#L137">Source ↗</a>
</div>
<pre className="py-api-signature"><code>RobotEnv.step(<span className="py-api-param">action</span>, *, <span className="py-api-param">modes</span> = <span className="py-api-default">None</span>, <span className="py-api-param">dt</span> = <span className="py-api-default">None</span>)</code></pre>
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

<a id="vuer_env.sync--robotenv.control" />

#### `RobotEnv.control`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.sync.RobotEnv.control</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/sync.py#L143">Source ↗</a>
</div>
<pre className="py-api-signature"><code>RobotEnv.control(<span className="py-api-param">&#42;&#42;kwargs</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>&#42;&#42;kwargs</code></td><td><code>—</code><br /><span className="py-api-default">variadic</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.sync--robotenv.close" />

#### `RobotEnv.close`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.sync.RobotEnv.close</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/sync.py#L147">Source ↗</a>
</div>
<pre className="py-api-signature"><code>RobotEnv.close()</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.sync--is_remote" />

### `is_remote`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.sync.is&#95;remote</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/sync.py#L161">Source ↗</a>
</div>
<pre className="py-api-signature"><code>is&#95;remote(<span className="py-api-param">target</span>)</code></pre>
<div className="py-api-description">

True when ``target`` is a ``ws://`` or ``wss://`` server URL.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>target</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.sync--make" />

### `make`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.sync.make</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/sync.py#L180">Source ↗</a>
</div>
<pre className="py-api-signature"><code>make(<span className="py-api-param">target</span> = <span className="py-api-default">&#x27;ws://127.0.0.1:8767&#x27;</span>, *, <span className="py-api-param">token</span> = <span className="py-api-default">None</span>, <span className="py-api-param">timeout</span> = <span className="py-api-default">None</span>, <span className="py-api-param">&#42;&#42;overrides</span>)</code></pre>
<div className="py-api-description">

Make a blocking env: local by registry id, or remote by ``ws://``/``wss://`` URL.

``make("fortyfive/s1-tabletop-mujoco-v0", **overrides)`` builds the env in
this process. ``make("ws://host:8767", token=...)`` connects to an env server
(``timeout`` in seconds, default 2) and returns ``RobotEnv``. Both return an
``Env``. No robot SDK or motion is initialized.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>target</code></td><td><code>—</code><br /><span className="py-api-default"> = &#x27;ws://127.0.0.1:8767&#x27;</span></td><td>—</td></tr>
<tr><td><code>token</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>timeout</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>&#42;&#42;overrides</code></td><td><code>—</code><br /><span className="py-api-default">variadic</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.sync--public-imports" />

### Public imports

These symbols are available from this module. Their definitions are documented in the linked modules.

- [`AsyncRobotEnv`](api-aio.md#vuer_env.client--asyncrobotenv) — `vuer_env.client.AsyncRobotEnv`
- [`AsyncControlSession`](api-control-client.md#vuer_env.control_client--controlsession) — `vuer_env.control_client.ControlSession`
- [`Env`](api-interface.md#vuer_env.interface--env) — `vuer_env.interface.Env`
