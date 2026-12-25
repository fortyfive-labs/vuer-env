import "../autodoc.css"

# Registry

Env ids, make() and the sync/async adapters: one call for every simulator backend and the robot.

## API index

| Name | Kind | Defined in |
| --- | --- | --- |
| [`AsyncFromSync`](api-registry.md#vuer_env.adapters--asyncfromsync) | class | `vuer_env.adapters` |
| [`SyncFromAsync`](api-registry.md#vuer_env.adapters--syncfromasync) | class | `vuer_env.adapters` |
| [`EnvEntry`](api-registry.md#vuer_env.registry--enventry) | class | `vuer_env.registry` |
| [`register`](api-registry.md#vuer_env.registry--register) | function | `vuer_env.registry` |
| [`get`](api-registry.md#vuer_env.registry--get) | function | `vuer_env.registry` |
| [`list`](api-registry.md#vuer_env.registry--list) | function | `vuer_env.registry` |
| [`spec`](api-registry.md#vuer_env.registry--spec) | function | `vuer_env.registry` |
| [`make`](api-registry.md#vuer_env.registry--make) | function | `vuer_env.registry` |
| [`make_async`](api-registry.md#vuer_env.registry--make_async) | function | `vuer_env.registry` |
| [`ENTRY_POINT_GROUP`](api-registry.md#vuer_env.registry--entry_point_group) | attribute | `vuer_env.registry` |

<a id="vuer_env.adapters" />

## vuer_env.adapters

Turn a sync ``Env`` into an ``AsyncEnv`` and back.

``AsyncFromSync`` runs every call of a sync env on one private worker thread.
Simulators and their GL/CUDA contexts are bound to the thread that created
them, so ``AsyncFromSync.create(factory)`` also builds the env on that thread.

``SyncFromAsync`` owns an event loop on a daemon thread and runs every
coroutine of an async env there, so background tasks of the env (readers,
keepalives) keep running while the caller blocks between calls. Build the async
env on that loop with ``SyncFromAsync.create(factory)`` when it binds to the
running loop at construction.

<a id="vuer_env.adapters--asyncfromsync" />

### `AsyncFromSync`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.adapters.AsyncFromSync</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/adapters.py#L35">Source ↗</a>
</div>
<pre className="py-api-signature"><code>AsyncFromSync(<span className="py-api-param">env</span>: <a className="py-api-type" href="/api/interface#vuer_env.interface--env">Env</a>, *, <span className="py-api-param">executor</span>: <span className="py-api-type">ThreadPoolExecutor</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/interface#vuer_env.interface--asyncenv">AsyncEnv</a></p>
<div className="py-api-description">

Async view of a sync env; all calls run on one worker thread.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code><a className="py-api-type" href="/api/interface#vuer_env.interface--env">Env</a></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>executor</code></td><td><code><span className="py-api-type">ThreadPoolExecutor</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.adapters--asyncfromsync.__init__" />

#### `AsyncFromSync.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.adapters.AsyncFromSync.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/adapters.py#L38">Source ↗</a>
</div>
<pre className="py-api-signature"><code>AsyncFromSync.&#95;&#95;init&#95;&#95;(<span className="py-api-param">env</span>: <a className="py-api-type" href="/api/interface#vuer_env.interface--env">Env</a>, *, <span className="py-api-param">executor</span>: <span className="py-api-type">ThreadPoolExecutor</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code><a className="py-api-type" href="/api/interface#vuer_env.interface--env">Env</a></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>executor</code></td><td><code><span className="py-api-type">ThreadPoolExecutor</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.adapters--asyncfromsync.create" />

#### `AsyncFromSync.create`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async class method</span>
<code className="py-api-name">vuer&#95;env.adapters.AsyncFromSync.create</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/adapters.py#L44">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async AsyncFromSync.create(<span className="py-api-param">factory</span>: <span className="py-api-type">Callable</span>[[], <a className="py-api-type" href="/api/interface#vuer_env.interface--env">Env</a>]) → &#x27;<a className="py-api-type" href="/api/registry#vuer_env.adapters--asyncfromsync">AsyncFromSync</a>&#x27;</code></pre>
<div className="py-api-description">

Build the env with ``factory()`` on the worker thread, then wrap it.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>factory</code></td><td><code><span className="py-api-type">Callable</span>[[], <a className="py-api-type" href="/api/interface#vuer_env.interface--env">Env</a>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code>&#x27;<a className="py-api-type" href="/api/registry#vuer_env.adapters--asyncfromsync">AsyncFromSync</a>&#x27;</code></p>

</div>
</section>

<a id="vuer_env.adapters--asyncfromsync.env" />

#### `AsyncFromSync.env`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.adapters.AsyncFromSync.env</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/adapters.py#L62">Source ↗</a>
</div>
<pre className="py-api-signature"><code>AsyncFromSync.env: <a className="py-api-type" href="/api/interface#vuer_env.interface--env">Env</a></code></pre>
<div className="py-api-description">

The wrapped sync env.

<p className="py-api-section-label">Type</p>
<p><code><a className="py-api-type" href="/api/interface#vuer_env.interface--env">Env</a></code></p>

</div>
</section>

<a id="vuer_env.adapters--asyncfromsync.unwrapped" />

#### `AsyncFromSync.unwrapped`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.adapters.AsyncFromSync.unwrapped</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/adapters.py#L67">Source ↗</a>
</div>
<pre className="py-api-signature"><code>AsyncFromSync.unwrapped: <a className="py-api-type" href="/api/interface#vuer_env.interface--env">Env</a></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><a className="py-api-type" href="/api/interface#vuer_env.interface--env">Env</a></code></p>

</div>
</section>

<a id="vuer_env.adapters--asyncfromsync.spec" />

#### `AsyncFromSync.spec`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.adapters.AsyncFromSync.spec</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/adapters.py#L71">Source ↗</a>
</div>
<pre className="py-api-signature"><code>AsyncFromSync.spec: <a className="py-api-type" href="/api/interface#vuer_env.interface--envspec">EnvSpec</a></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><a className="py-api-type" href="/api/interface#vuer_env.interface--envspec">EnvSpec</a></code></p>

</div>
</section>

<a id="vuer_env.adapters--asyncfromsync.action_space" />

#### `AsyncFromSync.action_space`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.adapters.AsyncFromSync.action&#95;space</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/adapters.py#L75">Source ↗</a>
</div>
<pre className="py-api-signature"><code>AsyncFromSync.action&#95;space: <span className="py-api-type">Any</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><span className="py-api-type">Any</span></code></p>

</div>
</section>

<a id="vuer_env.adapters--asyncfromsync.observation_space" />

#### `AsyncFromSync.observation_space`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.adapters.AsyncFromSync.observation&#95;space</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/adapters.py#L79">Source ↗</a>
</div>
<pre className="py-api-signature"><code>AsyncFromSync.observation&#95;space: <span className="py-api-type">Any</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><span className="py-api-type">Any</span></code></p>

</div>
</section>

<a id="vuer_env.adapters--asyncfromsync.reset" />

#### `AsyncFromSync.reset`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async method</span>
<code className="py-api-name">vuer&#95;env.adapters.AsyncFromSync.reset</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/adapters.py#L82">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async AsyncFromSync.reset(*, <span className="py-api-param">seed</span>: <span className="py-api-type">int</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">options</span>: <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>] | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>) → <span className="py-api-type">tuple</span>[<a className="py-api-type" href="/api/interface#vuer_env.interface--observation">Observation</a>, <a className="py-api-type" href="/api/interface#vuer_env.interface--info">Info</a>]</code></pre>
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

<a id="vuer_env.adapters--asyncfromsync.step" />

#### `AsyncFromSync.step`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async method</span>
<code className="py-api-name">vuer&#95;env.adapters.AsyncFromSync.step</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/adapters.py#L87">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async AsyncFromSync.step(<span className="py-api-param">action</span>: <a className="py-api-type" href="/api/interface#vuer_env.interface--action">Action</a>, *, <span className="py-api-param">modes</span>: <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">str</span>] | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">dt</span>: <span className="py-api-type">float</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>) → <a className="py-api-type" href="/api/interface#vuer_env.interface--stepresult">StepResult</a></code></pre>
<div className="py-api-description">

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

<a id="vuer_env.adapters--asyncfromsync.call" />

#### `AsyncFromSync.call`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async method</span>
<code className="py-api-name">vuer&#95;env.adapters.AsyncFromSync.call</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/adapters.py#L92">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async AsyncFromSync.call(<span className="py-api-param">name</span>: <span className="py-api-type">str</span>, <span className="py-api-param">&#42;args</span>, <span className="py-api-param">&#42;&#42;kwargs</span>) → <span className="py-api-type">Any</span></code></pre>
<div className="py-api-description">

Run any other method of the sync env (for example ``render``) on the worker thread.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>name</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>&#42;args</code></td><td><code>—</code><br /><span className="py-api-default">variadic</span></td><td>—</td></tr>
<tr><td><code>&#42;&#42;kwargs</code></td><td><code>—</code><br /><span className="py-api-default">variadic</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">Any</span></code></p>

</div>
</section>

<a id="vuer_env.adapters--asyncfromsync.close" />

#### `AsyncFromSync.close`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async method</span>
<code className="py-api-name">vuer&#95;env.adapters.AsyncFromSync.close</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/adapters.py#L96">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async AsyncFromSync.close() → <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="vuer_env.adapters--syncfromasync" />

### `SyncFromAsync`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.adapters.SyncFromAsync</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/adapters.py#L106">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SyncFromAsync(<span className="py-api-param">env</span>: <a className="py-api-type" href="/api/interface#vuer_env.interface--asyncenv">AsyncEnv</a>, *, <span className="py-api-param">timeout</span>: <span className="py-api-type">float</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">&#95;loop</span> = <span className="py-api-default">None</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/interface#vuer_env.interface--env">Env</a></p>
<div className="py-api-description">

Blocking view of an async env; all coroutines run on a private event loop thread.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code><a className="py-api-type" href="/api/interface#vuer_env.interface--asyncenv">AsyncEnv</a></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>timeout</code></td><td><code><span className="py-api-type">float</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>&#95;loop</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.adapters--syncfromasync.__init__" />

#### `SyncFromAsync.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.adapters.SyncFromAsync.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/adapters.py#L109">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SyncFromAsync.&#95;&#95;init&#95;&#95;(<span className="py-api-param">env</span>: <a className="py-api-type" href="/api/interface#vuer_env.interface--asyncenv">AsyncEnv</a>, *, <span className="py-api-param">timeout</span>: <span className="py-api-type">float</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">&#95;loop</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code><a className="py-api-type" href="/api/interface#vuer_env.interface--asyncenv">AsyncEnv</a></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>timeout</code></td><td><code><span className="py-api-type">float</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>&#95;loop</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.adapters--syncfromasync.create" />

#### `SyncFromAsync.create`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class method</span>
<code className="py-api-name">vuer&#95;env.adapters.SyncFromAsync.create</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/adapters.py#L115">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SyncFromAsync.create(<span className="py-api-param">factory</span>: <span className="py-api-type">Callable</span>[[], <a className="py-api-type" href="/api/interface#vuer_env.interface--asyncenv">AsyncEnv</a> | <span className="py-api-type">Awaitable</span>[<a className="py-api-type" href="/api/interface#vuer_env.interface--asyncenv">AsyncEnv</a>]], *, <span className="py-api-param">timeout</span>: <span className="py-api-type">float</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>) → &#x27;<a className="py-api-type" href="/api/registry#vuer_env.adapters--syncfromasync">SyncFromAsync</a>&#x27;</code></pre>
<div className="py-api-description">

Build the async env on the private loop, then wrap it.

``factory`` returns an ``AsyncEnv`` or an awaitable of one (for example
``lambda: vuer_env.aio.make(url, token=token)``).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>factory</code></td><td><code><span className="py-api-type">Callable</span>[[], <a className="py-api-type" href="/api/interface#vuer_env.interface--asyncenv">AsyncEnv</a> | <span className="py-api-type">Awaitable</span>[<a className="py-api-type" href="/api/interface#vuer_env.interface--asyncenv">AsyncEnv</a>]]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>timeout</code></td><td><code><span className="py-api-type">float</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code>&#x27;<a className="py-api-type" href="/api/registry#vuer_env.adapters--syncfromasync">SyncFromAsync</a>&#x27;</code></p>

</div>
</section>

<a id="vuer_env.adapters--syncfromasync.env" />

#### `SyncFromAsync.env`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.adapters.SyncFromAsync.env</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/adapters.py#L143">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SyncFromAsync.env: <a className="py-api-type" href="/api/interface#vuer_env.interface--asyncenv">AsyncEnv</a></code></pre>
<div className="py-api-description">

The wrapped async env.

<p className="py-api-section-label">Type</p>
<p><code><a className="py-api-type" href="/api/interface#vuer_env.interface--asyncenv">AsyncEnv</a></code></p>

</div>
</section>

<a id="vuer_env.adapters--syncfromasync.unwrapped" />

#### `SyncFromAsync.unwrapped`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.adapters.SyncFromAsync.unwrapped</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/adapters.py#L148">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SyncFromAsync.unwrapped: <a className="py-api-type" href="/api/interface#vuer_env.interface--asyncenv">AsyncEnv</a></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><a className="py-api-type" href="/api/interface#vuer_env.interface--asyncenv">AsyncEnv</a></code></p>

</div>
</section>

<a id="vuer_env.adapters--syncfromasync.spec" />

#### `SyncFromAsync.spec`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.adapters.SyncFromAsync.spec</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/adapters.py#L152">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SyncFromAsync.spec: <a className="py-api-type" href="/api/interface#vuer_env.interface--envspec">EnvSpec</a></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><a className="py-api-type" href="/api/interface#vuer_env.interface--envspec">EnvSpec</a></code></p>

</div>
</section>

<a id="vuer_env.adapters--syncfromasync.action_space" />

#### `SyncFromAsync.action_space`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.adapters.SyncFromAsync.action&#95;space</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/adapters.py#L156">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SyncFromAsync.action&#95;space: <span className="py-api-type">Any</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><span className="py-api-type">Any</span></code></p>

</div>
</section>

<a id="vuer_env.adapters--syncfromasync.observation_space" />

#### `SyncFromAsync.observation_space`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.adapters.SyncFromAsync.observation&#95;space</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/adapters.py#L160">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SyncFromAsync.observation&#95;space: <span className="py-api-type">Any</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><span className="py-api-type">Any</span></code></p>

</div>
</section>

<a id="vuer_env.adapters--syncfromasync.reset" />

#### `SyncFromAsync.reset`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.adapters.SyncFromAsync.reset</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/adapters.py#L163">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SyncFromAsync.reset(*, <span className="py-api-param">seed</span>: <span className="py-api-type">int</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">options</span>: <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>] | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>) → <span className="py-api-type">tuple</span>[<a className="py-api-type" href="/api/interface#vuer_env.interface--observation">Observation</a>, <a className="py-api-type" href="/api/interface#vuer_env.interface--info">Info</a>]</code></pre>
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

<a id="vuer_env.adapters--syncfromasync.step" />

#### `SyncFromAsync.step`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.adapters.SyncFromAsync.step</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/adapters.py#L168">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SyncFromAsync.step(<span className="py-api-param">action</span>: <a className="py-api-type" href="/api/interface#vuer_env.interface--action">Action</a>, *, <span className="py-api-param">modes</span>: <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">str</span>] | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">dt</span>: <span className="py-api-type">float</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>) → <a className="py-api-type" href="/api/interface#vuer_env.interface--stepresult">StepResult</a></code></pre>
<div className="py-api-description">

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

<a id="vuer_env.adapters--syncfromasync.call" />

#### `SyncFromAsync.call`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.adapters.SyncFromAsync.call</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/adapters.py#L173">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SyncFromAsync.call(<span className="py-api-param">name</span>: <span className="py-api-type">str</span>, <span className="py-api-param">&#42;args</span>, <span className="py-api-param">&#42;&#42;kwargs</span>) → <span className="py-api-type">Any</span></code></pre>
<div className="py-api-description">

Run any other coroutine method of the async env and wait for its result.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>name</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>&#42;args</code></td><td><code>—</code><br /><span className="py-api-default">variadic</span></td><td>—</td></tr>
<tr><td><code>&#42;&#42;kwargs</code></td><td><code>—</code><br /><span className="py-api-default">variadic</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">Any</span></code></p>

</div>
</section>

<a id="vuer_env.adapters--syncfromasync.close" />

#### `SyncFromAsync.close`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.adapters.SyncFromAsync.close</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/adapters.py#L177">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SyncFromAsync.close() → <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">None</span></code></p>

</div>
</section>
<a id="vuer_env.registry" />

## vuer_env.registry

Env registry: register an env id once, then make the env by its id.

An entry is an id, an entry point and default keyword arguments. The entry
point is an import string (``"package.module:Class"``) or a callable, so
registering an id imports no simulator. ``make(id, **kw)`` builds the env::

```python
env = vuer_env.registry.make("fortyfive/s1-tabletop-mujoco-v0")              # Env
env = await vuer_env.registry.make_async("fortyfive/s1-tabletop-mujoco-v0")  # AsyncEnv
```

The entry point may build a sync ``Env`` or an ``AsyncEnv``; ``make`` and
``make_async`` adapt it with ``vuer_env.adapters`` when needed.

Two calling conventions:

* Plain: ``register(id, entry_point, **defaults)``. ``make`` calls
  ``entry_point(**{**defaults, **kw})``.
* Typed config: use ``register`` as a decorator on an ``EnvConfig`` subclass.
  ``make`` calls ``entry_point(config(**{**defaults, **kw}), entry=entry)``.

Packages add entries through the entry-point group ``vuer_env.envs``. Each
entry point is a module (importing it registers its ids) or a function (called
with no arguments). The group loads lazily, on the first ``get``, ``list`` or
``make``.

<a id="vuer_env.registry--enventry" />

### `EnvEntry`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">dataclass</span>
<code className="py-api-name">vuer&#95;env.registry.EnvEntry</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/registry.py#L52">Source ↗</a>
</div>
<pre className="py-api-signature"><code>EnvEntry(<span className="py-api-param">id</span>: <span className="py-api-type">str</span>, <span className="py-api-param">entry&#95;point</span>: <span className="py-api-type">str</span> | <span className="py-api-type">Callable</span>[..., <span className="py-api-type">Any</span>], <span className="py-api-param">kind</span>: <span className="py-api-type">str</span> = <span className="py-api-default">&#x27;sim&#x27;</span>, <span className="py-api-param">config</span>: <span className="py-api-type">type</span>[<a className="py-api-type" href="/api/interface#vuer_env.interface--envconfig">EnvConfig</a>] | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">source</span>: <span className="py-api-type">str</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">defaults</span>: <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>] = <span className="py-api-default">field(default&#95;factory=dict)</span>)</code></pre>
<div className="py-api-description">

One registry entry.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>id</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>entry&#95;point</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">Callable</span>[..., <span className="py-api-type">Any</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>kind</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default"> = &#x27;sim&#x27;</span></td><td>—</td></tr>
<tr><td><code>config</code></td><td><code><span className="py-api-type">type</span>[<a className="py-api-type" href="/api/interface#vuer_env.interface--envconfig">EnvConfig</a>] | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>source</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>defaults</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code><br /><span className="py-api-default"> = field(default&#95;factory=dict)</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.registry--enventry.id" /><code>id</code></td><td><code><span className="py-api-type">str</span></code></td><td>—</td></tr>
<tr><td><a id="vuer_env.registry--enventry.entry&#95;point" /><code>entry&#95;point</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">Callable</span>[..., <span className="py-api-type">Any</span>]</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.registry--enventry.kind" /><code>kind</code></td><td><code><span className="py-api-type">str</span> = &#x27;sim&#x27;</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.registry--enventry.config" /><code>config</code></td><td><code><span className="py-api-type">type</span>[<a className="py-api-type" href="/api/interface#vuer_env.interface--envconfig">EnvConfig</a>] | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.registry--enventry.source" /><code>source</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.registry--enventry.defaults" /><code>defaults</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>] = field(default&#95;factory=dict)</code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.registry--enventry.version" />

#### `EnvEntry.version`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.registry.EnvEntry.version</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/registry.py#L63">Source ↗</a>
</div>
<pre className="py-api-signature"><code>EnvEntry.version: <span className="py-api-type">str</span> | <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><span className="py-api-type">str</span> | <span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="vuer_env.registry--enventry.describe" />

#### `EnvEntry.describe`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.registry.EnvEntry.describe</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/registry.py#L67">Source ↗</a>
</div>
<pre className="py-api-signature"><code>EnvEntry.describe() → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></p>

</div>
</section>

<a id="vuer_env.registry--enventry.load" />

#### `EnvEntry.load`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.registry.EnvEntry.load</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/registry.py#L79">Source ↗</a>
</div>
<pre className="py-api-signature"><code>EnvEntry.load() → <span className="py-api-type">Callable</span>[..., <span className="py-api-type">Any</span>]</code></pre>
<div className="py-api-description">

Import and return the entry point.

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">Callable</span>[..., <span className="py-api-type">Any</span>]</code></p>

</div>
</section>

<a id="vuer_env.registry--enventry.build" />

#### `EnvEntry.build`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.registry.EnvEntry.build</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/registry.py#L89">Source ↗</a>
</div>
<pre className="py-api-signature"><code>EnvEntry.build(<span className="py-api-param">&#42;&#42;overrides</span>) → <span className="py-api-type">Any</span></code></pre>
<div className="py-api-description">

Call the entry point; the result is an ``Env``, an ``AsyncEnv`` or an awaitable.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>&#42;&#42;overrides</code></td><td><code>—</code><br /><span className="py-api-default">variadic</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">Any</span></code></p>

</div>
</section>

<a id="vuer_env.registry--register" />

### `register`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.registry.register</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/registry.py#L118">Source ↗</a>
</div>
<pre className="py-api-signature"><code>register(<span className="py-api-param">env&#95;id</span>: <span className="py-api-type">str</span>, <span className="py-api-param">entry&#95;point</span>: <span className="py-api-type">str</span> | <span className="py-api-type">Callable</span>[..., <span className="py-api-type">Any</span>], *, <span className="py-api-param">kind</span>: <span className="py-api-type">str</span> = <span className="py-api-default">&#x27;sim&#x27;</span>, <span className="py-api-param">source</span>: <span className="py-api-type">str</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">&#42;&#42;defaults</span>) → <span className="py-api-type">&#95;Registration</span></code></pre>
<div className="py-api-description">

Register ``env_id``. Keyword arguments other than ``kind``/``source`` are defaults.

The result also works as a class decorator on an ``EnvConfig`` subclass,
which then becomes the entry's typed config.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env&#95;id</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>entry&#95;point</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">Callable</span>[..., <span className="py-api-type">Any</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>kind</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default"> = &#x27;sim&#x27;</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>source</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>&#42;&#42;defaults</code></td><td><code>—</code><br /><span className="py-api-default">variadic</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">&#95;Registration</span></code></p>

</div>
</section>

<a id="vuer_env.registry--get" />

### `get`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.registry.get</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/registry.py#L168">Source ↗</a>
</div>
<pre className="py-api-signature"><code>get(<span className="py-api-param">env&#95;id</span>: <span className="py-api-type">str</span>) → <a className="py-api-type" href="/api/registry#vuer_env.registry--enventry">EnvEntry</a></code></pre>
<div className="py-api-description">

Return the entry of ``env_id``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env&#95;id</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><a className="py-api-type" href="/api/registry#vuer_env.registry--enventry">EnvEntry</a></code></p>

</div>
</section>

<a id="vuer_env.registry--list" />

### `list`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.registry.list</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/registry.py#L178">Source ↗</a>
</div>
<pre className="py-api-signature"><code>list(<span className="py-api-param">kind</span>: <span className="py-api-type">str</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>) → <a className="py-api-type" href="/api/registry#vuer_env.registry--list">list</a>[<span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]]</code></pre>
<div className="py-api-description">

Ids, kinds and sources of the registered entries.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>kind</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><a className="py-api-type" href="/api/registry#vuer_env.registry--list">list</a>[<span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]]</code></p>

</div>
</section>

<a id="vuer_env.registry--spec" />

### `spec`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.registry.spec</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/registry.py#L184">Source ↗</a>
</div>
<pre className="py-api-signature"><code>spec(<span className="py-api-param">env&#95;id</span>: <span className="py-api-type">str</span>, <span className="py-api-param">&#42;&#42;overrides</span>)</code></pre>
<div className="py-api-description">

Return the typed config of ``env_id`` with overrides, without building the env.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env&#95;id</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>&#42;&#42;overrides</code></td><td><code>—</code><br /><span className="py-api-default">variadic</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.registry--make" />

### `make`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.registry.make</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/registry.py#L192">Source ↗</a>
</div>
<pre className="py-api-signature"><code>make(<span className="py-api-param">env&#95;id</span>: <span className="py-api-type">str</span>, <span className="py-api-param">&#42;&#42;overrides</span>) → <a className="py-api-type" href="/api/interface#vuer_env.interface--env">Env</a></code></pre>
<div className="py-api-description">

Build the env of ``env_id`` as a sync ``Env``. Keywords override the defaults.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env&#95;id</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>&#42;&#42;overrides</code></td><td><code>—</code><br /><span className="py-api-default">variadic</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><a className="py-api-type" href="/api/interface#vuer_env.interface--env">Env</a></code></p>

</div>
</section>

<a id="vuer_env.registry--make_async" />

### `make_async`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async function</span>
<code className="py-api-name">vuer&#95;env.registry.make&#95;async</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/registry.py#L200">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async make&#95;async(<span className="py-api-param">env&#95;id</span>: <span className="py-api-type">str</span>, <span className="py-api-param">&#42;&#42;overrides</span>) → <a className="py-api-type" href="/api/interface#vuer_env.interface--asyncenv">AsyncEnv</a></code></pre>
<div className="py-api-description">

Build the env of ``env_id`` as an ``AsyncEnv``.

A sync env is built and run on its own worker thread (``AsyncFromSync``).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env&#95;id</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>&#42;&#42;overrides</code></td><td><code>—</code><br /><span className="py-api-default">variadic</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><a className="py-api-type" href="/api/interface#vuer_env.interface--asyncenv">AsyncEnv</a></code></p>

</div>
</section>

<a id="vuer_env.registry--entry_point_group" />

### `ENTRY_POINT_GROUP`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">vuer&#95;env.registry.ENTRY&#95;POINT&#95;GROUP</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/registry.py#L48">Source ↗</a>
</div>
<pre className="py-api-signature"><code>ENTRY&#95;POINT&#95;GROUP = &#x27;vuer&#95;env.envs&#x27;</code></pre>
<div className="py-api-description">

</div>
</section>
