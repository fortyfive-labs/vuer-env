import "../autodoc.css"

# Rates and timing

FixedRate and AsyncFixedRate: a slower env over the 250 Hz base env; fixed-rate loop timing.

## API index

| Name | Kind | Defined in |
| --- | --- | --- |
| [`FixedRate`](api-timing.md#vuer_env.rate--fixedrate) | class | `vuer_env.rate` |
| [`AsyncFixedRate`](api-timing.md#vuer_env.rate--asyncfixedrate) | class | `vuer_env.rate` |
| [`_RateLogic`](api-timing.md#vuer_env.rate--_ratelogic) | class | `vuer_env.rate` |
| [`Tick`](api-timing.md#vuer_env.timing--tick) | class | `vuer_env.timing` |
| [`Rate`](api-timing.md#vuer_env.timing--rate) | class | `vuer_env.timing` |
| [`AsyncRate`](api-timing.md#vuer_env.timing--asyncrate) | class | `vuer_env.timing` |

<a id="vuer_env.rate" />

## vuer_env.rate

Lower-rate envs over a fast base env: one wrapper for every robot.

The base env of each robot steps at its own fast rate (250 Hz for the S1 and the
Rizon 4s). ``FixedRate(env, rate_hz=30)`` is an env that steps at 30 Hz: each
outer ``step`` holds the action for the inner ticks that fall in 1/30 s, then
returns the last observation. The number of inner ticks per step comes from exact
fractions, so the mean rate is exact even when the rates do not divide (250 / 30
gives 8, 8, 9, 8, 8, 9, ... ticks). ``info["ticks"]`` gives the count for the step.

When the inner ``step`` takes ``dt``, the wrapper makes one inner call with
``dt = ticks / inner_rate``: the inner env runs the ticks (on the server, for a
remote env). Otherwise it calls the inner ``step`` once per tick. ``step(...,
dt=x)`` on the wrapper passes ``dt`` through and does not use the schedule.

The wrapper needs only ``spec.rate_hz`` of the inner env, so it works over any
robot, in the sim and on the robot, local or remote.

<a id="vuer_env.rate--fixedrate" />

### `FixedRate`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.rate.FixedRate</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/rate.py#L94">Source ↗</a>
</div>
<pre className="py-api-signature"><code>FixedRate(<span className="py-api-param">env</span>, <span className="py-api-param">rate&#95;hz</span>: <span className="py-api-type">float</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/timing#vuer_env.rate--_ratelogic">&#95;RateLogic</a>, <a className="py-api-type" href="/api/wrappers#vuer_env.wrappers--wrapper">Wrapper</a></p>
<div className="py-api-description">

Sync env at ``rate_hz`` over a faster sync env; the action is held for each tick.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>rate&#95;hz</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `next_ticks` — from [`vuer_env.rate._RateLogic`](api-timing.md#vuer_env.rate--_ratelogic)
- `spec` — from [`vuer_env.rate._RateLogic`](api-timing.md#vuer_env.rate--_ratelogic)
- `level` — from [`vuer_env.rate._RateLogic`](api-timing.md#vuer_env.rate--_ratelogic)
- `close` — from [`vuer_env.wrappers.Wrapper`](api-wrappers.md#vuer_env.wrappers--wrapper)
- `action_space` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `observation_space` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `action` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `observation` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `on_modes` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `on_reset` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `on_step` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `env` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `unwrapped` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `layers` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `levels` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)

</div>
</section>

<a id="vuer_env.rate--fixedrate.__init__" />

#### `FixedRate.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.rate.FixedRate.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/rate.py#L97">Source ↗</a>
</div>
<pre className="py-api-signature"><code>FixedRate.&#95;&#95;init&#95;&#95;(<span className="py-api-param">env</span>, <span className="py-api-param">rate&#95;hz</span>: <span className="py-api-type">float</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>rate&#95;hz</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.rate--fixedrate.reset" />

#### `FixedRate.reset`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.rate.FixedRate.reset</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/rate.py#L101">Source ↗</a>
</div>
<pre className="py-api-signature"><code>FixedRate.reset(*, <span className="py-api-param">seed</span> = <span className="py-api-default">None</span>, <span className="py-api-param">options</span> = <span className="py-api-default">None</span>)</code></pre>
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

<a id="vuer_env.rate--fixedrate.step" />

#### `FixedRate.step`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.rate.FixedRate.step</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/rate.py#L105">Source ↗</a>
</div>
<pre className="py-api-signature"><code>FixedRate.step(<span className="py-api-param">action</span>, *, <span className="py-api-param">modes</span> = <span className="py-api-default">None</span>, <span className="py-api-param">dt</span> = <span className="py-api-default">None</span>)</code></pre>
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

<a id="vuer_env.rate--asyncfixedrate" />

### `AsyncFixedRate`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.rate.AsyncFixedRate</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/rate.py#L130">Source ↗</a>
</div>
<pre className="py-api-signature"><code>AsyncFixedRate(<span className="py-api-param">env</span>, <span className="py-api-param">rate&#95;hz</span>: <span className="py-api-type">float</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/timing#vuer_env.rate--_ratelogic">&#95;RateLogic</a>, <a className="py-api-type" href="/api/wrappers#vuer_env.wrappers--asyncwrapper">AsyncWrapper</a></p>
<div className="py-api-description">

Async twin of ``FixedRate``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>rate&#95;hz</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `next_ticks` — from [`vuer_env.rate._RateLogic`](api-timing.md#vuer_env.rate--_ratelogic)
- `spec` — from [`vuer_env.rate._RateLogic`](api-timing.md#vuer_env.rate--_ratelogic)
- `level` — from [`vuer_env.rate._RateLogic`](api-timing.md#vuer_env.rate--_ratelogic)
- `close` — from [`vuer_env.wrappers.AsyncWrapper`](api-wrappers.md#vuer_env.wrappers--asyncwrapper)
- `action_space` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `observation_space` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `action` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `observation` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `on_modes` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `on_reset` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `on_step` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `env` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `unwrapped` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `layers` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `levels` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)

</div>
</section>

<a id="vuer_env.rate--asyncfixedrate.__init__" />

#### `AsyncFixedRate.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.rate.AsyncFixedRate.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/rate.py#L133">Source ↗</a>
</div>
<pre className="py-api-signature"><code>AsyncFixedRate.&#95;&#95;init&#95;&#95;(<span className="py-api-param">env</span>, <span className="py-api-param">rate&#95;hz</span>: <span className="py-api-type">float</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>rate&#95;hz</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.rate--asyncfixedrate.reset" />

#### `AsyncFixedRate.reset`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async method</span>
<code className="py-api-name">vuer&#95;env.rate.AsyncFixedRate.reset</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/rate.py#L137">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async AsyncFixedRate.reset(*, <span className="py-api-param">seed</span> = <span className="py-api-default">None</span>, <span className="py-api-param">options</span> = <span className="py-api-default">None</span>)</code></pre>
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

<a id="vuer_env.rate--asyncfixedrate.step" />

#### `AsyncFixedRate.step`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async method</span>
<code className="py-api-name">vuer&#95;env.rate.AsyncFixedRate.step</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/rate.py#L141">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async AsyncFixedRate.step(<span className="py-api-param">action</span>, *, <span className="py-api-param">modes</span> = <span className="py-api-default">None</span>, <span className="py-api-param">dt</span> = <span className="py-api-default">None</span>)</code></pre>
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
<a id="vuer_env.rate--_ratelogic" />

### `_RateLogic`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.rate.&#95;RateLogic</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/rate.py#L34">Source ↗</a>
</div>
<pre className="py-api-signature"><code>class &#95;RateLogic</code></pre>
<div className="py-api-description">

Tick scheduling shared by the sync and async wrappers.

</div>
</section>

<a id="vuer_env.rate--_ratelogic.next_ticks" />

#### `_RateLogic.next_ticks`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.rate.&#95;RateLogic.next&#95;ticks</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/rate.py#L52">Source ↗</a>
</div>
<pre className="py-api-signature"><code>&#95;RateLogic.next&#95;ticks() → <span className="py-api-type">int</span></code></pre>
<div className="py-api-description">

Inner ticks for the next outer step (floor of the running total, no drift).

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">int</span></code></p>

</div>
</section>

<a id="vuer_env.rate--_ratelogic.spec" />

#### `_RateLogic.spec`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.rate.&#95;RateLogic.spec</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/rate.py#L58">Source ↗</a>
</div>
<pre className="py-api-signature"><code>&#95;RateLogic.spec: <a className="py-api-type" href="/api/interface#vuer_env.interface--envspec">EnvSpec</a></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><a className="py-api-type" href="/api/interface#vuer_env.interface--envspec">EnvSpec</a></code></p>

</div>
</section>

<a id="vuer_env.rate--_ratelogic.level" />

#### `_RateLogic.level`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.rate.&#95;RateLogic.level</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/rate.py#L64">Source ↗</a>
</div>
<pre className="py-api-signature"><code>&#95;RateLogic.level(<span className="py-api-param">inner&#95;rate&#95;hz</span>)</code></pre>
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
<a id="vuer_env.timing" />

## vuer_env.timing

Fixed-rate loop timing that accounts for inference time (the default of ``step``).

The loop keeps absolute deadlines ``start + k * period``. Each ``sleep()`` waits
only for the rest of the current period, so the time a policy spends on
inference is part of the period, and drift does not accumulate. When a
period is overrun, the missed ticks are skipped (no burst of catch-up steps)
and counted in ``Tick.late_ticks``.

``Rate`` is the blocking version and ``AsyncRate`` the asyncio version; they
share the same arithmetic and the same ``Tick`` result.

<a id="vuer_env.timing--tick" />

### `Tick`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">dataclass</span>
<code className="py-api-name">vuer&#95;env.timing.Tick</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/timing.py#L23">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Tick(<span className="py-api-param">index</span>: <span className="py-api-type">int</span>, <span className="py-api-param">late&#95;ticks</span>: <span className="py-api-type">int</span>, <span className="py-api-param">slack&#95;s</span>: <span className="py-api-type">float</span>, <span className="py-api-param">deadline&#95;s</span>: <span className="py-api-type">float</span>)</code></pre>
<div className="py-api-description">

Result of one ``sleep()``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>index</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>late&#95;ticks</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>slack&#95;s</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>deadline&#95;s</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.timing--tick.index" /><code>index</code></td><td><code><span className="py-api-type">int</span></code></td><td>—</td></tr>
<tr><td><a id="vuer_env.timing--tick.late&#95;ticks" /><code>late&#95;ticks</code></td><td><code><span className="py-api-type">int</span></code></td><td>—</td></tr>
<tr><td><a id="vuer_env.timing--tick.slack&#95;s" /><code>slack&#95;s</code></td><td><code><span className="py-api-type">float</span></code></td><td>—</td></tr>
<tr><td><a id="vuer_env.timing--tick.deadline&#95;s" /><code>deadline&#95;s</code></td><td><code><span className="py-api-type">float</span></code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.timing--rate" />

### `Rate`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.timing.Rate</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/timing.py#L61">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Rate(<span className="py-api-param">hz</span>: <span className="py-api-type">float</span>, *, <span className="py-api-param">clock</span>: <span className="py-api-type">Callable</span>[[], <span className="py-api-type">float</span>] = <span className="py-api-default">time.monotonic</span>, <span className="py-api-param">sleep</span>: <span className="py-api-type">Callable</span>[[<span className="py-api-type">float</span>], <span className="py-api-type">None</span>] = <span className="py-api-default">time.sleep</span>)</code></pre>
<div className="py-api-description">

Blocking fixed-rate timer. Call ``sleep()`` once per loop iteration.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>hz</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>clock</code></td><td><code><span className="py-api-type">Callable</span>[[], <span className="py-api-type">float</span>]</code><br /><span className="py-api-default"> = time.monotonic</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>sleep</code></td><td><code><span className="py-api-type">Callable</span>[[<span className="py-api-type">float</span>], <span className="py-api-type">None</span>]</code><br /><span className="py-api-default"> = time.sleep</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.timing--rate.__init__" />

#### `Rate.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.timing.Rate.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/timing.py#L64">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Rate.&#95;&#95;init&#95;&#95;(<span className="py-api-param">hz</span>: <span className="py-api-type">float</span>, *, <span className="py-api-param">clock</span>: <span className="py-api-type">Callable</span>[[], <span className="py-api-type">float</span>] = <span className="py-api-default">time.monotonic</span>, <span className="py-api-param">sleep</span>: <span className="py-api-type">Callable</span>[[<span className="py-api-type">float</span>], <span className="py-api-type">None</span>] = <span className="py-api-default">time.sleep</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>hz</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>clock</code></td><td><code><span className="py-api-type">Callable</span>[[], <span className="py-api-type">float</span>]</code><br /><span className="py-api-default"> = time.monotonic</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>sleep</code></td><td><code><span className="py-api-type">Callable</span>[[<span className="py-api-type">float</span>], <span className="py-api-type">None</span>]</code><br /><span className="py-api-default"> = time.sleep</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.timing--rate.period" />

#### `Rate.period`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.timing.Rate.period</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/timing.py#L75">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Rate.period: <span className="py-api-type">float</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><span className="py-api-type">float</span></code></p>

</div>
</section>

<a id="vuer_env.timing--rate.clock" />

#### `Rate.clock`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.timing.Rate.clock</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/timing.py#L79">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Rate.clock: <span className="py-api-type">Callable</span>[[], <span className="py-api-type">float</span>]</code></pre>
<div className="py-api-description">

The clock of the schedule (``time.monotonic``, or a sim clock).

<p className="py-api-section-label">Type</p>
<p><code><span className="py-api-type">Callable</span>[[], <span className="py-api-type">float</span>]</code></p>

</div>
</section>

<a id="vuer_env.timing--rate.reset" />

#### `Rate.reset`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.timing.Rate.reset</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/timing.py#L83">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Rate.reset() → <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="vuer_env.timing--rate.sleep" />

#### `Rate.sleep`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.timing.Rate.sleep</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/timing.py#L86">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Rate.sleep() → <a className="py-api-type" href="/api/timing#vuer_env.timing--tick">Tick</a></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><a className="py-api-type" href="/api/timing#vuer_env.timing--tick">Tick</a></code></p>

</div>
</section>

<a id="vuer_env.timing--asyncrate" />

### `AsyncRate`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.timing.AsyncRate</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/timing.py#L93">Source ↗</a>
</div>
<pre className="py-api-signature"><code>AsyncRate(<span className="py-api-param">hz</span>: <span className="py-api-type">float</span>, *, <span className="py-api-param">clock</span>: <span className="py-api-type">Callable</span>[[], <span className="py-api-type">float</span>] = <span className="py-api-default">time.monotonic</span>, <span className="py-api-param">sleep</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

Asyncio fixed-rate timer. ``await rate.sleep()`` once per loop iteration.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>hz</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>clock</code></td><td><code><span className="py-api-type">Callable</span>[[], <span className="py-api-type">float</span>]</code><br /><span className="py-api-default"> = time.monotonic</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>sleep</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.timing--asyncrate.__init__" />

#### `AsyncRate.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.timing.AsyncRate.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/timing.py#L96">Source ↗</a>
</div>
<pre className="py-api-signature"><code>AsyncRate.&#95;&#95;init&#95;&#95;(<span className="py-api-param">hz</span>: <span className="py-api-type">float</span>, *, <span className="py-api-param">clock</span>: <span className="py-api-type">Callable</span>[[], <span className="py-api-type">float</span>] = <span className="py-api-default">time.monotonic</span>, <span className="py-api-param">sleep</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>hz</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>clock</code></td><td><code><span className="py-api-type">Callable</span>[[], <span className="py-api-type">float</span>]</code><br /><span className="py-api-default"> = time.monotonic</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>sleep</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.timing--asyncrate.period" />

#### `AsyncRate.period`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.timing.AsyncRate.period</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/timing.py#L101">Source ↗</a>
</div>
<pre className="py-api-signature"><code>AsyncRate.period: <span className="py-api-type">float</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><span className="py-api-type">float</span></code></p>

</div>
</section>

<a id="vuer_env.timing--asyncrate.reset" />

#### `AsyncRate.reset`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.timing.AsyncRate.reset</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/timing.py#L104">Source ↗</a>
</div>
<pre className="py-api-signature"><code>AsyncRate.reset() → <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="vuer_env.timing--asyncrate.sleep" />

#### `AsyncRate.sleep`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async method</span>
<code className="py-api-name">vuer&#95;env.timing.AsyncRate.sleep</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/timing.py#L107">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async AsyncRate.sleep() → <a className="py-api-type" href="/api/timing#vuer_env.timing--tick">Tick</a></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><a className="py-api-type" href="/api/timing#vuer_env.timing--tick">Tick</a></code></p>

</div>
</section>
