import "../autodoc.css"

# Control client

Client-side control session: acquire, keep the lease, step, release.

## API index

| Name | Kind | Defined in |
| --- | --- | --- |
| [`ControlSession`](api-control-client.md#vuer_env.control_client--controlsession) | class | `vuer_env.control_client` |
| [`KEEPALIVES_PER_LEASE`](api-control-client.md#vuer_env.control_client--keepalives_per_lease) | attribute | `vuer_env.control_client` |

<a id="vuer_env.control_client" />

## vuer_env.control_client

Client-side control session: acquire, stream targets, keep the lease, release.

All safety checks run in the robot server's SDK worker. This session only
keeps the lease alive between commands and releases control on exit. The lease
length is a launch parameter of the server (``--idle-timeout-s``); the session
reads it from ``control_status``.

<a id="vuer_env.control_client--controlsession" />

### `ControlSession`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.control&#95;client.ControlSession</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/control_client.py#L18">Source ↗</a>
</div>
<pre className="py-api-signature"><code>ControlSession(<span className="py-api-param">env</span>, *, <span className="py-api-param">keepalive&#95;s</span>: <span className="py-api-type">float</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">yielding</span>: <span className="py-api-type">bool</span> = <span className="py-api-default">False</span>)</code></pre>
<div className="py-api-description">

``keepalive_s=None`` sends keepalives at 1/5 of the server lease.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>keepalive&#95;s</code></td><td><code><span className="py-api-type">float</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>yielding</code></td><td><code><span className="py-api-type">bool</span></code><br /><span className="py-api-default"> = False</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.control_client--controlsession.__init__" />

#### `ControlSession.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.control&#95;client.ControlSession.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/control_client.py#L21">Source ↗</a>
</div>
<pre className="py-api-signature"><code>ControlSession.&#95;&#95;init&#95;&#95;(<span className="py-api-param">env</span>, *, <span className="py-api-param">keepalive&#95;s</span>: <span className="py-api-type">float</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">yielding</span>: <span className="py-api-type">bool</span> = <span className="py-api-default">False</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>keepalive&#95;s</code></td><td><code><span className="py-api-type">float</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>yielding</code></td><td><code><span className="py-api-type">bool</span></code><br /><span className="py-api-default"> = False</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.control_client--controlsession.preempted" />

#### `ControlSession.preempted`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.control&#95;client.ControlSession.preempted</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/control_client.py#L68">Source ↗</a>
</div>
<pre className="py-api-signature"><code>ControlSession.preempted: <span className="py-api-type">bool</span></code></pre>
<div className="py-api-description">

True when a yielding session lost control to another viewer.

<p className="py-api-section-label">Type</p>
<p><code><span className="py-api-type">bool</span></code></p>

</div>
</section>

<a id="vuer_env.control_client--controlsession.step" />

#### `ControlSession.step`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async method</span>
<code className="py-api-name">vuer&#95;env.control&#95;client.ControlSession.step</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/control_client.py#L78">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async ControlSession.step(<span className="py-api-param">action</span>, *, <span className="py-api-param">modes</span> = <span className="py-api-default">None</span>, <span className="py-api-param">dt</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

``env.step`` inside this session: the same result; it also counts as a keepalive.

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

<a id="vuer_env.control_client--controlsession.command" />

#### `ControlSession.command`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async method</span>
<code className="py-api-name">vuer&#95;env.control&#95;client.ControlSession.command</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/control_client.py#L90">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async ControlSession.command(<span className="py-api-param">targets</span> = <span className="py-api-default">None</span>, <span className="py-api-param">chassis</span> = <span className="py-api-default">None</span>) → <span className="py-api-type">dict</span></code></pre>
<div className="py-api-description">

Deprecated: use ``step``. Stream joint targets and a chassis velocity ``[vx, vy, wz]``.

Parts that are not given keep their last target. The chassis velocity is
zero when ``chassis`` is omitted. The worker clamps targets to the joint
limits and reports clamped parts in the result.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>targets</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>chassis</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span></code></p>

</div>
</section>

<a id="vuer_env.control_client--controlsession.stop" />

#### `ControlSession.stop`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async method</span>
<code className="py-api-name">vuer&#95;env.control&#95;client.ControlSession.stop</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/control_client.py#L106">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async ControlSession.stop() → <span className="py-api-type">dict</span></code></pre>
<div className="py-api-description">

Latch a software stop. Release and acquire again to continue.

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span></code></p>

</div>
</section>

<a id="vuer_env.control_client--controlsession.status" />

#### `ControlSession.status`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async method</span>
<code className="py-api-name">vuer&#95;env.control&#95;client.ControlSession.status</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/control_client.py#L110">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async ControlSession.status() → <span className="py-api-type">dict</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span></code></p>

</div>
</section>

<a id="vuer_env.control_client--keepalives_per_lease" />

### `KEEPALIVES_PER_LEASE`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">vuer&#95;env.control&#95;client.KEEPALIVES&#95;PER&#95;LEASE</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/control_client.py#L15">Source ↗</a>
</div>
<pre className="py-api-signature"><code>KEEPALIVES&#95;PER&#95;LEASE = 5</code></pre>
<div className="py-api-description">

</div>
</section>
