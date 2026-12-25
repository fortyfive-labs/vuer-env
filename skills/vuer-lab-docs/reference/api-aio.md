import "../autodoc.css"

# Async API

The async API and the remote client: await make(...), step(action, *, modes, dt), describe.

## API index

| Name | Kind | Defined in |
| --- | --- | --- |
| [`make`](api-aio.md#vuer_env.aio--make) | function | `vuer_env.aio` |
| [`AsyncRobotEnv`](api-aio.md#vuer_env.client--asyncrobotenv) | class | `vuer_env.client` |
| [`make`](api-aio.md#vuer_env.client--make) | function | `vuer_env.client` |
| [`GOAL_WAIT_S`](api-aio.md#vuer_env.client--goal_wait_s) | attribute | `vuer_env.client` |

<a id="vuer_env.aio" />

## vuer_env.aio

Async API. Mirrors ``vuer_env`` (sync) name for name: ``await make(...)``.

<a id="vuer_env.aio--make" />

### `make`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async function</span>
<code className="py-api-name">vuer&#95;env.aio.make</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/aio.py#L10">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async make(<span className="py-api-param">target</span> = <span className="py-api-default">&#x27;ws://127.0.0.1:8767&#x27;</span>, *, <span className="py-api-param">token</span> = <span className="py-api-default">None</span>, <span className="py-api-param">timeout</span> = <span className="py-api-default">None</span>, <span className="py-api-param">&#42;&#42;overrides</span>)</code></pre>
<div className="py-api-description">

Make an async env: local by registry id, or remote by ``ws://``/``wss://`` URL.

``await make("fortyfive/s1-tabletop-mujoco-v0", **overrides)`` builds the env
in this process (it runs on its own thread). ``await make("ws://host:8767",
token=...)`` connects to an env server (``timeout`` in seconds, default 2) and
returns ``AsyncRobotEnv``. Both return an ``AsyncEnv``.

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

<a id="vuer_env.aio--public-imports" />

### Public imports

These symbols are available from this module. Their definitions are documented in the linked modules.

- [`AsyncRobotEnv`](api-aio.md#vuer_env.client--asyncrobotenv) — `vuer_env.client.AsyncRobotEnv`
- [`ControlSession`](api-control-client.md#vuer_env.control_client--controlsession) — `vuer_env.control_client.ControlSession`
<a id="vuer_env.client" />

## vuer_env.client

Async remote env: an ``AsyncEnv`` over the MessagePack WebSocket protocol.

Failed or cancelled requests are never retried.

<a id="vuer_env.client--asyncrobotenv" />

### `AsyncRobotEnv`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.client.AsyncRobotEnv</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/client.py#L49">Source ↗</a>
</div>
<pre className="py-api-signature"><code>AsyncRobotEnv(<span className="py-api-param">connection</span>, *, <span className="py-api-param">timeout</span> = <span className="py-api-default">2.0</span>, <span className="py-api-param">auth</span> = <span className="py-api-default">None</span>, <span className="py-api-param">description</span> = <span className="py-api-default">None</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/interface#vuer_env.interface--asyncenv">AsyncEnv</a></p>
<div className="py-api-description">

Remote env. ``spec`` and the spaces come from the server's ``describe`` op.

A space the server does not know (for example on a read-only ROS server) is
``None``; ``description["unknown"]`` lists those names.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>connection</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>timeout</code></td><td><code>—</code><br /><span className="py-api-default"> = 2.0</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>auth</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>description</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `unwrapped` — from [`vuer_env.interface.AsyncEnv`](api-interface.md#vuer_env.interface--asyncenv)

</div>
</section>

<a id="vuer_env.client--asyncrobotenv.__init__" />

#### `AsyncRobotEnv.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.client.AsyncRobotEnv.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/client.py#L56">Source ↗</a>
</div>
<pre className="py-api-signature"><code>AsyncRobotEnv.&#95;&#95;init&#95;&#95;(<span className="py-api-param">connection</span>, *, <span className="py-api-param">timeout</span> = <span className="py-api-default">2.0</span>, <span className="py-api-param">auth</span> = <span className="py-api-default">None</span>, <span className="py-api-param">description</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>connection</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>timeout</code></td><td><code>—</code><br /><span className="py-api-default"> = 2.0</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>auth</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>description</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.client--asyncrobotenv.spec" />

#### `AsyncRobotEnv.spec`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.client.AsyncRobotEnv.spec</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/client.py#L97">Source ↗</a>
</div>
<pre className="py-api-signature"><code>AsyncRobotEnv.spec</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.client--asyncrobotenv.action_space" />

#### `AsyncRobotEnv.action_space`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.client.AsyncRobotEnv.action&#95;space</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/client.py#L101">Source ↗</a>
</div>
<pre className="py-api-signature"><code>AsyncRobotEnv.action&#95;space</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.client--asyncrobotenv.observation_space" />

#### `AsyncRobotEnv.observation_space`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.client.AsyncRobotEnv.observation&#95;space</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/client.py#L105">Source ↗</a>
</div>
<pre className="py-api-signature"><code>AsyncRobotEnv.observation&#95;space</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.client--asyncrobotenv.stream_ack" />

#### `AsyncRobotEnv.stream_ack`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async method</span>
<code className="py-api-name">vuer&#95;env.client.AsyncRobotEnv.stream&#95;ack</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/client.py#L179">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async AsyncRobotEnv.stream&#95;ack(<span className="py-api-param">frames</span>: <span className="py-api-type">int</span> = <span className="py-api-default">1</span>)</code></pre>
<div className="py-api-description">

Ack ``frames`` received sensor frames (acknowledged streams): a notification.

The server sends no reply (``sensor_stream_ack_batch``), so an ack never waits
and never queues ahead of a control reply.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>frames</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default"> = 1</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.client--asyncrobotenv.control" />

#### `AsyncRobotEnv.control`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.client.AsyncRobotEnv.control</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/client.py#L240">Source ↗</a>
</div>
<pre className="py-api-signature"><code>AsyncRobotEnv.control(*, <span className="py-api-param">keepalive&#95;s</span>: <span className="py-api-type">float</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">yielding</span>: <span className="py-api-type">bool</span> = <span className="py-api-default">False</span>)</code></pre>
<div className="py-api-description">

Exclusive robot control as a context: acquire on entry, release on exit.

Inside the context, send commands with ``env.step(action, modes=..., dt=...)``
(or ``session.step``). A background keepalive renews the server lease
(``--idle-timeout-s``) between steps. With
``yielding=True`` the next viewer that acquires takes control from this
session; ``command`` then raises and ``session.preempted`` is true.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>keepalive&#95;s</code></td><td><code><span className="py-api-type">float</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>yielding</code></td><td><code><span className="py-api-type">bool</span></code><br /><span className="py-api-default"> = False</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.client--asyncrobotenv.control_status" />

#### `AsyncRobotEnv.control_status`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async method</span>
<code className="py-api-name">vuer&#95;env.client.AsyncRobotEnv.control&#95;status</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/client.py#L253">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async AsyncRobotEnv.control&#95;status()</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.client--asyncrobotenv.control_acquire" />

#### `AsyncRobotEnv.control_acquire`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async method</span>
<code className="py-api-name">vuer&#95;env.client.AsyncRobotEnv.control&#95;acquire</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/client.py#L256">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async AsyncRobotEnv.control&#95;acquire(*, <span className="py-api-param">yielding</span> = <span className="py-api-default">False</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>yielding</code></td><td><code>—</code><br /><span className="py-api-default"> = False</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.client--asyncrobotenv.control_command" />

#### `AsyncRobotEnv.control_command`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async method</span>
<code className="py-api-name">vuer&#95;env.client.AsyncRobotEnv.control&#95;command</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/client.py#L259">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async AsyncRobotEnv.control&#95;command(*, <span className="py-api-param">targets</span> = <span className="py-api-default">None</span>, <span className="py-api-param">chassis</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

Deprecated: use ``step(action, modes=..., dt=...)`` inside ``env.control()``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>targets</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>chassis</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.client--asyncrobotenv.control_keepalive" />

#### `AsyncRobotEnv.control_keepalive`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async method</span>
<code className="py-api-name">vuer&#95;env.client.AsyncRobotEnv.control&#95;keepalive</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/client.py#L273">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async AsyncRobotEnv.control&#95;keepalive()</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.client--asyncrobotenv.control_stop" />

#### `AsyncRobotEnv.control_stop`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async method</span>
<code className="py-api-name">vuer&#95;env.client.AsyncRobotEnv.control&#95;stop</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/client.py#L276">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async AsyncRobotEnv.control&#95;stop()</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.client--asyncrobotenv.control_release" />

#### `AsyncRobotEnv.control_release`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async method</span>
<code className="py-api-name">vuer&#95;env.client.AsyncRobotEnv.control&#95;release</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/client.py#L279">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async AsyncRobotEnv.control&#95;release()</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.client--asyncrobotenv.call" />

#### `AsyncRobotEnv.call`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async method</span>
<code className="py-api-name">vuer&#95;env.client.AsyncRobotEnv.call</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/client.py#L282">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async AsyncRobotEnv.call(<span className="py-api-param">name</span>, <span className="py-api-param">&#42;args</span>, <span className="py-api-param">&#42;&#42;kwargs</span>)</code></pre>
<div className="py-api-description">

Call a method that a stack wrapper declares (``describe()["stack"]``).

``call("map_tiles", 0)``, ``call("map_status")``, ``call("trajectory", None)``,
``call("occupancy_tiles", since=0)``, ``call("save_map")`` (bytes). The return
value comes back as it is; a ``tiles`` reply too large for one message has
``more: true`` and continues with ``after=reply["cursor"]``. Navigation goes
through ``step``: ``step({"goal": {...}})``, ``step(&#123;"route": [...], "frame":
"odom"&#125;)``, ``step(&#123;"cancel": 1&#125;)``; ``obs["nav"]`` has the route and its plan.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>name</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>&#42;args</code></td><td><code>—</code><br /><span className="py-api-default">variadic</span></td><td>—</td></tr>
<tr><td><code>&#42;&#42;kwargs</code></td><td><code>—</code><br /><span className="py-api-default">variadic</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.client--asyncrobotenv.stream" />

#### `AsyncRobotEnv.stream`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async method</span>
<code className="py-api-name">vuer&#95;env.client.AsyncRobotEnv.stream</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/client.py#L313">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async AsyncRobotEnv.stream(*, <span className="py-api-param">enabled</span> = <span className="py-api-default">True</span>, <span className="py-api-param">max&#95;hz</span> = <span className="py-api-default">60.0</span>)</code></pre>
<div className="py-api-description">

Opt into fresh per-topic events and automatic read-only heartbeats.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>enabled</code></td><td><code>—</code><br /><span className="py-api-default"> = True</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>max&#95;hz</code></td><td><code>—</code><br /><span className="py-api-default"> = 60.0</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.client--asyncrobotenv.ping" />

#### `AsyncRobotEnv.ping`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async method</span>
<code className="py-api-name">vuer&#95;env.client.AsyncRobotEnv.ping</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/client.py#L325">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async AsyncRobotEnv.ping()</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.client--asyncrobotenv.next_sample" />

#### `AsyncRobotEnv.next_sample`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async method</span>
<code className="py-api-name">vuer&#95;env.client.AsyncRobotEnv.next&#95;sample</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/client.py#L328">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async AsyncRobotEnv.next&#95;sample(<span className="py-api-param">timeout</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

Return the latest unread topic event, coalescing slow consumers per topic.

``timeout`` (seconds) bounds the wait; ``None`` waits indefinitely.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>timeout</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.client--asyncrobotenv.describe" />

#### `AsyncRobotEnv.describe`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async method</span>
<code className="py-api-name">vuer&#95;env.client.AsyncRobotEnv.describe</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/client.py#L348">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async AsyncRobotEnv.describe()</code></pre>
<div className="py-api-description">

Fetch ``{spec, action_space, observation_space}`` again and update the cache.

</div>
</section>

<a id="vuer_env.client--asyncrobotenv.reset" />

#### `AsyncRobotEnv.reset`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async method</span>
<code className="py-api-name">vuer&#95;env.client.AsyncRobotEnv.reset</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/client.py#L354">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async AsyncRobotEnv.reset(*, <span className="py-api-param">seed</span> = <span className="py-api-default">None</span>, <span className="py-api-param">options</span> = <span className="py-api-default">None</span>)</code></pre>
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

<a id="vuer_env.client--asyncrobotenv.step" />

#### `AsyncRobotEnv.step`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async method</span>
<code className="py-api-name">vuer&#95;env.client.AsyncRobotEnv.step</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/client.py#L358">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async AsyncRobotEnv.step(<span className="py-api-param">action</span>, *, <span className="py-api-param">modes</span> = <span className="py-api-default">None</span>, <span className="py-api-param">dt</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

Gym step. ``modes`` sets the mode per part; ``dt`` is env time to advance (s).

``dt=None`` advances one base tick, or until every trajectory and goal in
the action ends. On a robot or live-sim server, acquire control first
(``env.control()``); the server sends the action to its worker.
``info["control"]`` gives the per-part state, reason and progress.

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

<a id="vuer_env.client--asyncrobotenv.topics" />

#### `AsyncRobotEnv.topics`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async method</span>
<code className="py-api-name">vuer&#95;env.client.AsyncRobotEnv.topics</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/client.py#L380">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async AsyncRobotEnv.topics()</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.client--asyncrobotenv.configure" />

#### `AsyncRobotEnv.configure`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async method</span>
<code className="py-api-name">vuer&#95;env.client.AsyncRobotEnv.configure</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/client.py#L383">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async AsyncRobotEnv.configure(*, <span className="py-api-param">topics</span>, <span className="py-api-param">max&#95;hz</span> = <span className="py-api-default">10.0</span>, <span className="py-api-param">cloud&#95;points</span> = <span className="py-api-default">2048</span>)</code></pre>
<div className="py-api-description">

Select observations and a cloud preview cap (2,048, 8,192, or 30,000 points).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>topics</code></td><td><code>—</code><br /><span className="py-api-default">keyword-only</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>max&#95;hz</code></td><td><code>—</code><br /><span className="py-api-default"> = 10.0</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>cloud&#95;points</code></td><td><code>—</code><br /><span className="py-api-default"> = 2048</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.client--asyncrobotenv.observe" />

#### `AsyncRobotEnv.observe`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async method</span>
<code className="py-api-name">vuer&#95;env.client.AsyncRobotEnv.observe</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/client.py#L397">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async AsyncRobotEnv.observe()</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.client--asyncrobotenv.sim_status" />

#### `AsyncRobotEnv.sim_status`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async method</span>
<code className="py-api-name">vuer&#95;env.client.AsyncRobotEnv.sim&#95;status</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/client.py#L401">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async AsyncRobotEnv.sim&#95;status(<span className="py-api-param">&#42;&#42;settings</span>)</code></pre>
<div className="py-api-description">

Simulator only: set mode, battery or error-code faults to test viewer alarms.

Keys: ``mode``, ``pmu_other_status``, ``soc_pct``, ``discharge_pct_per_h``,
``faults`` (&#123;component: [codes]&#125;) and ``clear_faults``. Returns the settings.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>&#42;&#42;settings</code></td><td><code>—</code><br /><span className="py-api-default">variadic</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.client--asyncrobotenv.sim_errors" />

#### `AsyncRobotEnv.sim_errors`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async method</span>
<code className="py-api-name">vuer&#95;env.client.AsyncRobotEnv.sim&#95;errors</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/client.py#L409">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async AsyncRobotEnv.sim&#95;errors(<span className="py-api-param">&#42;&#42;settings</span>)</code></pre>
<div className="py-api-description">

Simulator only: read (no arguments) or set the persistent sensor errors.

Keys: ``preset`` (``rigs.sim.errors.SIM_ERROR_PRESETS``: ``off``, ``s1-measured``,
``lidar-rear-2deg``, ``odom-drift``, ``imu-bias``, ``combined``) or ``items``
(``vuer_env.perturb`` configs), and ``seed``. Returns the status. A viewer must
own control to change them.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>&#42;&#42;settings</code></td><td><code>—</code><br /><span className="py-api-default">variadic</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.client--asyncrobotenv.renew_session" />

#### `AsyncRobotEnv.renew_session`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async method</span>
<code className="py-api-name">vuer&#95;env.client.AsyncRobotEnv.renew&#95;session</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/client.py#L419">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async AsyncRobotEnv.renew&#95;session()</code></pre>
<div className="py-api-description">

Rotate the reconnect credential; retain the returned token before disconnecting.

</div>
</section>

<a id="vuer_env.client--asyncrobotenv.list_views" />

#### `AsyncRobotEnv.list_views`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async method</span>
<code className="py-api-name">vuer&#95;env.client.AsyncRobotEnv.list&#95;views</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/client.py#L427">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async AsyncRobotEnv.list&#95;views()</code></pre>
<div className="py-api-description">

Admin-only: list registered 3D canvases by opaque IDs.

</div>
</section>

<a id="vuer_env.client--asyncrobotenv.capture_view" />

#### `AsyncRobotEnv.capture_view`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async method</span>
<code className="py-api-name">vuer&#95;env.client.AsyncRobotEnv.capture&#95;view</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/client.py#L431">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async AsyncRobotEnv.capture&#95;view(<span className="py-api-param">view&#95;id</span>)</code></pre>
<div className="py-api-description">

Admin-only: request a bounded JPEG from a registered client canvas.

Create the admin client with timeout&gt;=6 seconds for screenshot requests.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>view&#95;id</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.client--asyncrobotenv.issue_access_token" />

#### `AsyncRobotEnv.issue_access_token`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async method</span>
<code className="py-api-name">vuer&#95;env.client.AsyncRobotEnv.issue&#95;access&#95;token</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/client.py#L438">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async AsyncRobotEnv.issue&#95;access&#95;token(<span className="py-api-param">ttl&#95;s</span> = <span className="py-api-default">None</span>, *, <span className="py-api-param">uses</span> = <span className="py-api-default">1</span>, <span className="py-api-param">reusable</span> = <span className="py-api-default">False</span>)</code></pre>
<div className="py-api-description">

Admin-only: issue a pending access credential.

By default the credential is single-use. ``uses`` (1 to 50) lets that many
viewers redeem it; ``reusable=True`` allows unlimited redemptions until it
expires. Each redemption gets its own session with the viewer role.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>ttl&#95;s</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>uses</code></td><td><code>—</code><br /><span className="py-api-default"> = 1</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>reusable</code></td><td><code>—</code><br /><span className="py-api-default"> = False</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.client--asyncrobotenv.stop" />

#### `AsyncRobotEnv.stop`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async method</span>
<code className="py-api-name">vuer&#95;env.client.AsyncRobotEnv.stop</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/client.py#L452">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async AsyncRobotEnv.stop()</code></pre>
<div className="py-api-description">

Stop the environment backend; this is not the scoped SDK physical-control stop.

</div>
</section>

<a id="vuer_env.client--asyncrobotenv.close" />

#### `AsyncRobotEnv.close`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async method</span>
<code className="py-api-name">vuer&#95;env.client.AsyncRobotEnv.close</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/client.py#L456">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async AsyncRobotEnv.close()</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.client--make" />

### `make`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async function</span>
<code className="py-api-name">vuer&#95;env.client.make</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/client.py#L471">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async make(<span className="py-api-param">url</span> = <span className="py-api-default">&#x27;ws://127.0.0.1:8767&#x27;</span>, *, <span className="py-api-param">token</span>, <span className="py-api-param">timeout</span> = <span className="py-api-default">2.0</span>)</code></pre>
<div className="py-api-description">

Connect to a remote env server; the factory behind ``vuer_env.aio.make(url)``.

Authenticates with ``token`` and fetches the env description once. No robot
SDK or motion is initialized.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>url</code></td><td><code>—</code><br /><span className="py-api-default"> = &#x27;ws://127.0.0.1:8767&#x27;</span></td><td>—</td></tr>
<tr><td><code>token</code></td><td><code>—</code><br /><span className="py-api-default">keyword-only</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>timeout</code></td><td><code>—</code><br /><span className="py-api-default"> = 2.0</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.client--goal_wait_s" />

### `GOAL_WAIT_S`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">vuer&#95;env.client.GOAL&#95;WAIT&#95;S</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/client.py#L27">Source ↗</a>
</div>
<pre className="py-api-signature"><code>GOAL&#95;WAIT&#95;S = 60.0</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.client--public-imports" />

### Public imports

These symbols are available from this module. Their definitions are documented in the linked modules.

- [`AsyncEnv`](api-interface.md#vuer_env.interface--asyncenv) — `vuer_env.interface.AsyncEnv`
- [`EnvSpec`](api-interface.md#vuer_env.interface--envspec) — `vuer_env.interface.EnvSpec`
