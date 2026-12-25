import "../autodoc.css"

# Spaces

Space base classes for actions and observations.

## API index

| Name | Kind | Defined in |
| --- | --- | --- |
| [`registered_kinds`](api-spaces.md#vuer_env.spaces--registered_kinds) | function | `vuer_env.spaces` |
| [`from_description`](api-spaces.md#vuer_env.spaces--from_description) | function | `vuer_env.spaces` |
| [`Space`](api-spaces.md#vuer_env.spaces--space) | class | `vuer_env.spaces` |
| [`Box`](api-spaces.md#vuer_env.spaces--box) | class | `vuer_env.spaces` |
| [`Discrete`](api-spaces.md#vuer_env.spaces--discrete) | class | `vuer_env.spaces` |
| [`Dict`](api-spaces.md#vuer_env.spaces--dict) | class | `vuer_env.spaces` |
| [`JointSpace`](api-spaces.md#vuer_env.spaces--jointspace) | class | `vuer_env.spaces` |
| [`JointTrajectorySpace`](api-spaces.md#vuer_env.spaces--jointtrajectoryspace) | class | `vuer_env.spaces` |
| [`PoseSpace`](api-spaces.md#vuer_env.spaces--posespace) | class | `vuer_env.spaces` |
| [`TwistSpace`](api-spaces.md#vuer_env.spaces--twistspace) | class | `vuer_env.spaces` |
| [`ImageSpace`](api-spaces.md#vuer_env.spaces--imagespace) | class | `vuer_env.spaces` |
| [`PointCloudSpace`](api-spaces.md#vuer_env.spaces--pointcloudspace) | class | `vuer_env.spaces` |
| [`TensorSpace`](api-spaces.md#vuer_env.spaces--tensorspace) | class | `vuer_env.spaces` |
| [`RotationSpace`](api-spaces.md#vuer_env.spaces--rotationspace) | class | `vuer_env.spaces` |
| [`WrenchSpace`](api-spaces.md#vuer_env.spaces--wrenchspace) | class | `vuer_env.spaces` |
| [`FieldSpace`](api-spaces.md#vuer_env.spaces--fieldspace) | class | `vuer_env.spaces` |
| [`Frame`](api-spaces.md#vuer_env.spaces--frame) | attribute | `vuer_env.spaces` |
| [`Encoding`](api-spaces.md#vuer_env.spaces--encoding) | type alias | `vuer_env.spaces` |
| [`Rotation`](api-spaces.md#vuer_env.spaces--rotation) | type alias | `vuer_env.spaces` |

<a id="vuer_env.spaces" />

## vuer_env.spaces

``vuer_env`` spaces: what an env accepts as actions and returns as observations.

Two layers:

* Generic spaces: ``Space`` (abstract), ``Box``, ``Discrete`` and ``Dict``.
  They follow the Gymnasium meaning of ``contains`` and ``sample``.
* Robot spaces built on them: ``JointSpace``, ``JointTrajectorySpace``, ``PoseSpace``,
  ``TwistSpace``,
  ``ImageSpace``, ``PointCloudSpace`` and the physical quantities
  ``RotationSpace``, ``WrenchSpace``, ``FieldSpace`` and the labelled fallback
  ``TensorSpace``. They add the data that a robot needs and Gymnasium does not
  have: names, units, the physical quantity, reference frames, rotation
  representations, image encodings and point validity.

Extend any class in any package: a subclass that sets ``kind`` registers itself,
and ``from_description`` rebuilds it from plain data.

Every space can ``describe()`` itself as plain data (for ``describe_env``, the
registry and remote clients) and convert to Gymnasium with ``to_gymnasium()``
when Gymnasium is installed. Robot packages subclass these classes; they never
need Gymnasium themselves.

<a id="vuer_env.spaces--registered_kinds" />

### `registered_kinds`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.spaces.registered&#95;kinds</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L48">Source ↗</a>
</div>
<pre className="py-api-signature"><code>registered&#95;kinds() → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">type</span>[<a className="py-api-type" href="/api/spaces#vuer_env.spaces--space">Space</a>]]</code></pre>
<div className="py-api-description">

Return ``{kind: class}`` for every registered space, including other packages' spaces.

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">type</span>[<a className="py-api-type" href="/api/spaces#vuer_env.spaces--space">Space</a>]]</code></p>

</div>
</section>

<a id="vuer_env.spaces--from_description" />

### `from_description`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.spaces.from&#95;description</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L53">Source ↗</a>
</div>
<pre className="py-api-signature"><code>from&#95;description(<span className="py-api-param">data</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]) → <a className="py-api-type" href="/api/spaces#vuer_env.spaces--space">Space</a></code></pre>
<div className="py-api-description">

Rebuild a space from ``describe()`` output, for any registered ``kind``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>data</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><a className="py-api-type" href="/api/spaces#vuer_env.spaces--space">Space</a></code></p>

</div>
</section>

<a id="vuer_env.spaces--space" />

### `Space`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.spaces.Space</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L74">Source ↗</a>
</div>
<pre className="py-api-signature"><code>class Space(ABC)</code></pre>
<p className="py-api-meta">Bases: <span className="py-api-type">ABC</span></p>
<div className="py-api-description">

Abstract base: a set of valid values with a sampler and a plain-data description.

Extend it (or any subclass) in any package. A subclass that sets ``kind``
registers itself, so ``from_description`` can rebuild it from plain data.
Keep ``describe()`` keys equal to the ``__init__`` parameter names, or
override ``from_description``.

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.spaces--space.kind" /><code>kind</code></td><td><code><span className="py-api-type">str</span> = &#x27;space&#x27;</code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.spaces--space.from_description" />

#### `Space.from_description`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class method</span>
<code className="py-api-name">vuer&#95;env.spaces.Space.from&#95;description</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L102">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Space.from&#95;description(<span className="py-api-param">data</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]) → <a className="py-api-type" href="/api/spaces#vuer_env.spaces--space">Space</a></code></pre>
<div className="py-api-description">

Default: pass the description keys that match ``__init__`` parameters.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>data</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><a className="py-api-type" href="/api/spaces#vuer_env.spaces--space">Space</a></code></p>

</div>
</section>

<a id="vuer_env.spaces--space.contains" />

#### `Space.contains`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.Space.contains</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L113">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Space.contains(<span className="py-api-param">value</span>: <span className="py-api-type">Any</span>) → <span className="py-api-type">bool</span></code></pre>
<div className="py-api-description">

Return True when ``value`` is a member of this space.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>value</code></td><td><code><span className="py-api-type">Any</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">bool</span></code></p>

</div>
</section>

<a id="vuer_env.spaces--space.sample" />

#### `Space.sample`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.Space.sample</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L117">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Space.sample(<span className="py-api-param">rng</span>: <span className="py-api-type">np.random.Generator</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>) → <span className="py-api-type">Any</span></code></pre>
<div className="py-api-description">

Return one random member of this space.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>rng</code></td><td><code><span className="py-api-type">np.random.Generator</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">Any</span></code></p>

</div>
</section>

<a id="vuer_env.spaces--space.describe" />

#### `Space.describe`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.Space.describe</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L121">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Space.describe() → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></pre>
<div className="py-api-description">

Return this space as plain data (JSON/YAML/msgpack friendly).

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></p>

</div>
</section>

<a id="vuer_env.spaces--space.to_gymnasium" />

#### `Space.to_gymnasium`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.Space.to&#95;gymnasium</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L125">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Space.to&#95;gymnasium() → <span className="py-api-type">Any</span></code></pre>
<div className="py-api-description">

Return the equivalent Gymnasium space (extra metadata is dropped).

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">Any</span></code></p>

</div>
</section>

<a id="vuer_env.spaces--box" />

### `Box`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.spaces.Box</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L153">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Box(<span className="py-api-param">low</span>, <span className="py-api-param">high</span>, <span className="py-api-param">shape</span>: <span className="py-api-type">Sequence</span>[<span className="py-api-type">int</span>] | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">dtype</span> = <span className="py-api-default">np.float64</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--space">Space</a></p>
<div className="py-api-description">

Fixed-shape array with element-wise bounds; infinite bounds are allowed.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>low</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>high</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>shape</code></td><td><code><span className="py-api-type">Sequence</span>[<span className="py-api-type">int</span>] | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>dtype</code></td><td><code>—</code><br /><span className="py-api-default"> = np.float64</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.spaces--box.kind" /><code>kind</code></td><td><code>&#x27;box&#x27;</code></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `from_description` — from [`vuer_env.spaces.Space`](api-spaces.md#vuer_env.spaces--space)

</div>
</section>

<a id="vuer_env.spaces--box.__init__" />

#### `Box.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.Box.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L158">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Box.&#95;&#95;init&#95;&#95;(<span className="py-api-param">low</span>, <span className="py-api-param">high</span>, <span className="py-api-param">shape</span>: <span className="py-api-type">Sequence</span>[<span className="py-api-type">int</span>] | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">dtype</span> = <span className="py-api-default">np.float64</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>low</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>high</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>shape</code></td><td><code><span className="py-api-type">Sequence</span>[<span className="py-api-type">int</span>] | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>dtype</code></td><td><code>—</code><br /><span className="py-api-default"> = np.float64</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.spaces--box.contains" />

#### `Box.contains`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.Box.contains</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L168">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Box.contains(<span className="py-api-param">value</span>) → <span className="py-api-type">bool</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>value</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">bool</span></code></p>

</div>
</section>

<a id="vuer_env.spaces--box.sample" />

#### `Box.sample`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.Box.sample</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L180">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Box.sample(<span className="py-api-param">rng</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>rng</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.spaces--box.describe" />

#### `Box.describe`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.Box.describe</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L190">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Box.describe()</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.spaces--box.to_gymnasium" />

#### `Box.to_gymnasium`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.Box.to&#95;gymnasium</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L202">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Box.to&#95;gymnasium()</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.spaces--discrete" />

### `Discrete`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.spaces.Discrete</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L206">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Discrete(<span className="py-api-param">n</span>: <span className="py-api-type">int</span>, <span className="py-api-param">start</span>: <span className="py-api-type">int</span> = <span className="py-api-default">0</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--space">Space</a></p>
<div className="py-api-description">

Integers ``start .. start + n - 1``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>n</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>start</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default"> = 0</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.spaces--discrete.kind" /><code>kind</code></td><td><code>&#x27;discrete&#x27;</code></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `from_description` — from [`vuer_env.spaces.Space`](api-spaces.md#vuer_env.spaces--space)

</div>
</section>

<a id="vuer_env.spaces--discrete.__init__" />

#### `Discrete.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.Discrete.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L211">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Discrete.&#95;&#95;init&#95;&#95;(<span className="py-api-param">n</span>: <span className="py-api-type">int</span>, <span className="py-api-param">start</span>: <span className="py-api-type">int</span> = <span className="py-api-default">0</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>n</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>start</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default"> = 0</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.spaces--discrete.contains" />

#### `Discrete.contains`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.Discrete.contains</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L216">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Discrete.contains(<span className="py-api-param">value</span>) → <span className="py-api-type">bool</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>value</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">bool</span></code></p>

</div>
</section>

<a id="vuer_env.spaces--discrete.sample" />

#### `Discrete.sample`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.Discrete.sample</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L221">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Discrete.sample(<span className="py-api-param">rng</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>rng</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.spaces--discrete.describe" />

#### `Discrete.describe`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.Discrete.describe</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L224">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Discrete.describe()</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.spaces--discrete.to_gymnasium" />

#### `Discrete.to_gymnasium`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.Discrete.to&#95;gymnasium</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L227">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Discrete.to&#95;gymnasium()</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.spaces--dict" />

### `Dict`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.spaces.Dict</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L231">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Dict(<span className="py-api-param">spaces</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <a className="py-api-type" href="/api/spaces#vuer_env.spaces--space">Space</a>], *, <span className="py-api-param">required</span>: <span className="py-api-type">bool</span> = <span className="py-api-default">True</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--space">Space</a>, <span className="py-api-type">Mapping</span></p>
<div className="py-api-description">

Named sub-spaces. ``required=False`` lets values omit keys (omitted parts hold).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>spaces</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <a className="py-api-type" href="/api/spaces#vuer_env.spaces--space">Space</a>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>required</code></td><td><code><span className="py-api-type">bool</span></code><br /><span className="py-api-default"> = True</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.spaces--dict.kind" /><code>kind</code></td><td><code>&#x27;dict&#x27;</code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.spaces--dict.__init__" />

#### `Dict.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.Dict.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L236">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Dict.&#95;&#95;init&#95;&#95;(<span className="py-api-param">spaces</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <a className="py-api-type" href="/api/spaces#vuer_env.spaces--space">Space</a>], *, <span className="py-api-param">required</span>: <span className="py-api-type">bool</span> = <span className="py-api-default">True</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>spaces</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <a className="py-api-type" href="/api/spaces#vuer_env.spaces--space">Space</a>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>required</code></td><td><code><span className="py-api-type">bool</span></code><br /><span className="py-api-default"> = True</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.spaces--dict.contains" />

#### `Dict.contains`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.Dict.contains</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L249">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Dict.contains(<span className="py-api-param">value</span>) → <span className="py-api-type">bool</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>value</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">bool</span></code></p>

</div>
</section>

<a id="vuer_env.spaces--dict.sample" />

#### `Dict.sample`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.Dict.sample</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L256">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Dict.sample(<span className="py-api-param">rng</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>rng</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.spaces--dict.describe" />

#### `Dict.describe`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.Dict.describe</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L260">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Dict.describe()</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.spaces--dict.to_gymnasium" />

#### `Dict.to_gymnasium`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.Dict.to&#95;gymnasium</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L267">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Dict.to&#95;gymnasium()</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.spaces--dict.from_description" />

#### `Dict.from_description`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class method</span>
<code className="py-api-name">vuer&#95;env.spaces.Dict.from&#95;description</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L273">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Dict.from&#95;description(<span className="py-api-param">data</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>data</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.spaces--jointspace" />

### `JointSpace`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.spaces.JointSpace</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L284">Source ↗</a>
</div>
<pre className="py-api-signature"><code>JointSpace(<span className="py-api-param">names</span>: <span className="py-api-type">Sequence</span>[<span className="py-api-type">str</span>], <span className="py-api-param">low</span>, <span className="py-api-param">high</span>, *, <span className="py-api-param">quantity</span>: <span className="py-api-type">Literal</span>[&#x27;<span className="py-api-type">position</span>&#x27;, &#x27;<span className="py-api-type">velocity</span>&#x27;, &#x27;<span className="py-api-type">torque</span>&#x27;] = <span className="py-api-default">&#x27;position&#x27;</span>, <span className="py-api-param">unit</span>: <span className="py-api-type">str</span> = <span className="py-api-default">&#x27;rad&#x27;</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--box">Box</a></p>
<div className="py-api-description">

Named joints of one body part: position, velocity or torque, with units.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>names</code></td><td><code><span className="py-api-type">Sequence</span>[<span className="py-api-type">str</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>low</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>high</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>quantity</code></td><td><code><span className="py-api-type">Literal</span>[&#x27;<span className="py-api-type">position</span>&#x27;, &#x27;<span className="py-api-type">velocity</span>&#x27;, &#x27;<span className="py-api-type">torque</span>&#x27;]</code><br /><span className="py-api-default"> = &#x27;position&#x27;</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>unit</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default"> = &#x27;rad&#x27;</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.spaces--jointspace.kind" /><code>kind</code></td><td><code>&#x27;joints&#x27;</code></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `contains` — from [`vuer_env.spaces.Box`](api-spaces.md#vuer_env.spaces--box)
- `sample` — from [`vuer_env.spaces.Box`](api-spaces.md#vuer_env.spaces--box)
- `to_gymnasium` — from [`vuer_env.spaces.Box`](api-spaces.md#vuer_env.spaces--box)
- `from_description` — from [`vuer_env.spaces.Space`](api-spaces.md#vuer_env.spaces--space)

</div>
</section>

<a id="vuer_env.spaces--jointspace.__init__" />

#### `JointSpace.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.JointSpace.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L289">Source ↗</a>
</div>
<pre className="py-api-signature"><code>JointSpace.&#95;&#95;init&#95;&#95;(<span className="py-api-param">names</span>: <span className="py-api-type">Sequence</span>[<span className="py-api-type">str</span>], <span className="py-api-param">low</span>, <span className="py-api-param">high</span>, *, <span className="py-api-param">quantity</span>: <span className="py-api-type">Literal</span>[&#x27;<span className="py-api-type">position</span>&#x27;, &#x27;<span className="py-api-type">velocity</span>&#x27;, &#x27;<span className="py-api-type">torque</span>&#x27;] = <span className="py-api-default">&#x27;position&#x27;</span>, <span className="py-api-param">unit</span>: <span className="py-api-type">str</span> = <span className="py-api-default">&#x27;rad&#x27;</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>names</code></td><td><code><span className="py-api-type">Sequence</span>[<span className="py-api-type">str</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>low</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>high</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>quantity</code></td><td><code><span className="py-api-type">Literal</span>[&#x27;<span className="py-api-type">position</span>&#x27;, &#x27;<span className="py-api-type">velocity</span>&#x27;, &#x27;<span className="py-api-type">torque</span>&#x27;]</code><br /><span className="py-api-default"> = &#x27;position&#x27;</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>unit</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default"> = &#x27;rad&#x27;</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.spaces--jointspace.describe" />

#### `JointSpace.describe`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.JointSpace.describe</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L302">Source ↗</a>
</div>
<pre className="py-api-signature"><code>JointSpace.describe()</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.spaces--jointtrajectoryspace" />

### `JointTrajectorySpace`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.spaces.JointTrajectorySpace</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L311">Source ↗</a>
</div>
<pre className="py-api-signature"><code>JointTrajectorySpace(<span className="py-api-param">names</span>: <span className="py-api-type">Sequence</span>[<span className="py-api-type">str</span>], <span className="py-api-param">low</span>, <span className="py-api-param">high</span>, *, <span className="py-api-param">max&#95;knots</span>: <span className="py-api-type">int</span> = <span className="py-api-default">10000</span>, <span className="py-api-param">max&#95;duration&#95;s</span>: <span className="py-api-type">float</span> = <span className="py-api-default">600.0</span>, <span className="py-api-param">unit</span>: <span className="py-api-type">str</span> = <span className="py-api-default">&#x27;rad&#x27;</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--space">Space</a></p>
<div className="py-api-description">

Timed joint knots of one body part: ``{"t": [s, ...], "q": [[rad, ...], ...]}``.

``t`` is in seconds from receipt of the step and increases strictly; the
first value may be 0. ``q`` has one row per time and one value per joint,
inside ``[low, high]``. The executor starts the motion at the measured
position, so the knots need not include it.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>names</code></td><td><code><span className="py-api-type">Sequence</span>[<span className="py-api-type">str</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>low</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>high</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>max&#95;knots</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default"> = 10000</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>max&#95;duration&#95;s</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = 600.0</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>unit</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default"> = &#x27;rad&#x27;</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.spaces--jointtrajectoryspace.kind" /><code>kind</code></td><td><code>&#x27;joint&#95;trajectory&#x27;</code></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `from_description` — from [`vuer_env.spaces.Space`](api-spaces.md#vuer_env.spaces--space)

</div>
</section>

<a id="vuer_env.spaces--jointtrajectoryspace.__init__" />

#### `JointTrajectorySpace.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.JointTrajectorySpace.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L322">Source ↗</a>
</div>
<pre className="py-api-signature"><code>JointTrajectorySpace.&#95;&#95;init&#95;&#95;(<span className="py-api-param">names</span>: <span className="py-api-type">Sequence</span>[<span className="py-api-type">str</span>], <span className="py-api-param">low</span>, <span className="py-api-param">high</span>, *, <span className="py-api-param">max&#95;knots</span>: <span className="py-api-type">int</span> = <span className="py-api-default">10000</span>, <span className="py-api-param">max&#95;duration&#95;s</span>: <span className="py-api-type">float</span> = <span className="py-api-default">600.0</span>, <span className="py-api-param">unit</span>: <span className="py-api-type">str</span> = <span className="py-api-default">&#x27;rad&#x27;</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>names</code></td><td><code><span className="py-api-type">Sequence</span>[<span className="py-api-type">str</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>low</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>high</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>max&#95;knots</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default"> = 10000</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>max&#95;duration&#95;s</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = 600.0</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>unit</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default"> = &#x27;rad&#x27;</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.spaces--jointtrajectoryspace.contains" />

#### `JointTrajectorySpace.contains`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.JointTrajectorySpace.contains</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L340">Source ↗</a>
</div>
<pre className="py-api-signature"><code>JointTrajectorySpace.contains(<span className="py-api-param">value</span>) → <span className="py-api-type">bool</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>value</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">bool</span></code></p>

</div>
</section>

<a id="vuer_env.spaces--jointtrajectoryspace.sample" />

#### `JointTrajectorySpace.sample`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.JointTrajectorySpace.sample</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L362">Source ↗</a>
</div>
<pre className="py-api-signature"><code>JointTrajectorySpace.sample(<span className="py-api-param">rng</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>rng</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.spaces--jointtrajectoryspace.describe" />

#### `JointTrajectorySpace.describe`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.JointTrajectorySpace.describe</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L371">Source ↗</a>
</div>
<pre className="py-api-signature"><code>JointTrajectorySpace.describe()</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.spaces--jointtrajectoryspace.to_gymnasium" />

#### `JointTrajectorySpace.to_gymnasium`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.JointTrajectorySpace.to&#95;gymnasium</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L385">Source ↗</a>
</div>
<pre className="py-api-signature"><code>JointTrajectorySpace.to&#95;gymnasium()</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.spaces--posespace" />

### `PoseSpace`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.spaces.PoseSpace</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L396">Source ↗</a>
</div>
<pre className="py-api-signature"><code>PoseSpace(<span className="py-api-param">frame</span>: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--frame">Frame</a> = <span className="py-api-default">&#x27;base&#95;link&#x27;</span>, <span className="py-api-param">position&#95;low</span> = <span className="py-api-default">-np.inf</span>, <span className="py-api-param">position&#95;high</span> = <span className="py-api-default">np.inf</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--box">Box</a></p>
<div className="py-api-description">

Position (x, y, z) plus unit quaternion (qx, qy, qz, qw) in a reference frame.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>frame</code></td><td><code><a className="py-api-type" href="/api/spaces#vuer_env.spaces--frame">Frame</a></code><br /><span className="py-api-default"> = &#x27;base&#95;link&#x27;</span></td><td>—</td></tr>
<tr><td><code>position&#95;low</code></td><td><code>—</code><br /><span className="py-api-default"> = -np.inf</span></td><td>—</td></tr>
<tr><td><code>position&#95;high</code></td><td><code>—</code><br /><span className="py-api-default"> = np.inf</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.spaces--posespace.kind" /><code>kind</code></td><td><code>&#x27;pose&#x27;</code></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `to_gymnasium` — from [`vuer_env.spaces.Box`](api-spaces.md#vuer_env.spaces--box)

</div>
</section>

<a id="vuer_env.spaces--posespace.__init__" />

#### `PoseSpace.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.PoseSpace.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L401">Source ↗</a>
</div>
<pre className="py-api-signature"><code>PoseSpace.&#95;&#95;init&#95;&#95;(<span className="py-api-param">frame</span>: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--frame">Frame</a> = <span className="py-api-default">&#x27;base&#95;link&#x27;</span>, <span className="py-api-param">position&#95;low</span> = <span className="py-api-default">-np.inf</span>, <span className="py-api-param">position&#95;high</span> = <span className="py-api-default">np.inf</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>frame</code></td><td><code><a className="py-api-type" href="/api/spaces#vuer_env.spaces--frame">Frame</a></code><br /><span className="py-api-default"> = &#x27;base&#95;link&#x27;</span></td><td>—</td></tr>
<tr><td><code>position&#95;low</code></td><td><code>—</code><br /><span className="py-api-default"> = -np.inf</span></td><td>—</td></tr>
<tr><td><code>position&#95;high</code></td><td><code>—</code><br /><span className="py-api-default"> = np.inf</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.spaces--posespace.contains" />

#### `PoseSpace.contains`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.PoseSpace.contains</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L407">Source ↗</a>
</div>
<pre className="py-api-signature"><code>PoseSpace.contains(<span className="py-api-param">value</span>) → <span className="py-api-type">bool</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>value</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">bool</span></code></p>

</div>
</section>

<a id="vuer_env.spaces--posespace.sample" />

#### `PoseSpace.sample`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.PoseSpace.sample</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L412">Source ↗</a>
</div>
<pre className="py-api-signature"><code>PoseSpace.sample(<span className="py-api-param">rng</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>rng</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.spaces--posespace.describe" />

#### `PoseSpace.describe`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.PoseSpace.describe</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L419">Source ↗</a>
</div>
<pre className="py-api-signature"><code>PoseSpace.describe()</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.spaces--posespace.from_description" />

#### `PoseSpace.from_description`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class method</span>
<code className="py-api-name">vuer&#95;env.spaces.PoseSpace.from&#95;description</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L423">Source ↗</a>
</div>
<pre className="py-api-signature"><code>PoseSpace.from&#95;description(<span className="py-api-param">data</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>data</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.spaces--twistspace" />

### `TwistSpace`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.spaces.TwistSpace</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L428">Source ↗</a>
</div>
<pre className="py-api-signature"><code>TwistSpace(<span className="py-api-param">frame</span>: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--frame">Frame</a> = <span className="py-api-default">&#x27;base&#95;link&#x27;</span>, *, <span className="py-api-param">planar</span>: <span className="py-api-type">bool</span> = <span className="py-api-default">True</span>, <span className="py-api-param">low</span> = <span className="py-api-default">-np.inf</span>, <span className="py-api-param">high</span> = <span className="py-api-default">np.inf</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--box">Box</a></p>
<div className="py-api-description">

Velocity of a body in a frame: planar (vx, vy, wz) or spatial (vx, vy, vz, wx, wy, wz).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>frame</code></td><td><code><a className="py-api-type" href="/api/spaces#vuer_env.spaces--frame">Frame</a></code><br /><span className="py-api-default"> = &#x27;base&#95;link&#x27;</span></td><td>—</td></tr>
<tr><td><code>planar</code></td><td><code><span className="py-api-type">bool</span></code><br /><span className="py-api-default"> = True</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>low</code></td><td><code>—</code><br /><span className="py-api-default"> = -np.inf</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>high</code></td><td><code>—</code><br /><span className="py-api-default"> = np.inf</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.spaces--twistspace.kind" /><code>kind</code></td><td><code>&#x27;twist&#x27;</code></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `contains` — from [`vuer_env.spaces.Box`](api-spaces.md#vuer_env.spaces--box)
- `sample` — from [`vuer_env.spaces.Box`](api-spaces.md#vuer_env.spaces--box)
- `to_gymnasium` — from [`vuer_env.spaces.Box`](api-spaces.md#vuer_env.spaces--box)
- `from_description` — from [`vuer_env.spaces.Space`](api-spaces.md#vuer_env.spaces--space)

</div>
</section>

<a id="vuer_env.spaces--twistspace.__init__" />

#### `TwistSpace.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.TwistSpace.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L433">Source ↗</a>
</div>
<pre className="py-api-signature"><code>TwistSpace.&#95;&#95;init&#95;&#95;(<span className="py-api-param">frame</span>: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--frame">Frame</a> = <span className="py-api-default">&#x27;base&#95;link&#x27;</span>, *, <span className="py-api-param">planar</span>: <span className="py-api-type">bool</span> = <span className="py-api-default">True</span>, <span className="py-api-param">low</span> = <span className="py-api-default">-np.inf</span>, <span className="py-api-param">high</span> = <span className="py-api-default">np.inf</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>frame</code></td><td><code><a className="py-api-type" href="/api/spaces#vuer_env.spaces--frame">Frame</a></code><br /><span className="py-api-default"> = &#x27;base&#95;link&#x27;</span></td><td>—</td></tr>
<tr><td><code>planar</code></td><td><code><span className="py-api-type">bool</span></code><br /><span className="py-api-default"> = True</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>low</code></td><td><code>—</code><br /><span className="py-api-default"> = -np.inf</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>high</code></td><td><code>—</code><br /><span className="py-api-default"> = np.inf</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.spaces--twistspace.describe" />

#### `TwistSpace.describe`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.TwistSpace.describe</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L440">Source ↗</a>
</div>
<pre className="py-api-signature"><code>TwistSpace.describe()</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.spaces--imagespace" />

### `ImageSpace`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.spaces.ImageSpace</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L459">Source ↗</a>
</div>
<pre className="py-api-signature"><code>ImageSpace(<span className="py-api-param">height</span>: <span className="py-api-type">int</span>, <span className="py-api-param">width</span>: <span className="py-api-type">int</span>, *, <span className="py-api-param">encoding</span>: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--encoding">Encoding</a> = <span className="py-api-default">&#x27;rgb8&#x27;</span>, <span className="py-api-param">frame</span>: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--frame">Frame</a> = <span className="py-api-default">&#x27;camera&#x27;</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--box">Box</a></p>
<div className="py-api-description">

One camera image with a fixed encoding and size, in the frame of its camera.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>height</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>width</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>encoding</code></td><td><code><a className="py-api-type" href="/api/spaces#vuer_env.spaces--encoding">Encoding</a></code><br /><span className="py-api-default"> = &#x27;rgb8&#x27;</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>frame</code></td><td><code><a className="py-api-type" href="/api/spaces#vuer_env.spaces--frame">Frame</a></code><br /><span className="py-api-default"> = &#x27;camera&#x27;</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.spaces--imagespace.kind" /><code>kind</code></td><td><code>&#x27;image&#x27;</code></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `contains` — from [`vuer_env.spaces.Box`](api-spaces.md#vuer_env.spaces--box)
- `sample` — from [`vuer_env.spaces.Box`](api-spaces.md#vuer_env.spaces--box)
- `to_gymnasium` — from [`vuer_env.spaces.Box`](api-spaces.md#vuer_env.spaces--box)

</div>
</section>

<a id="vuer_env.spaces--imagespace.__init__" />

#### `ImageSpace.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.ImageSpace.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L464">Source ↗</a>
</div>
<pre className="py-api-signature"><code>ImageSpace.&#95;&#95;init&#95;&#95;(<span className="py-api-param">height</span>: <span className="py-api-type">int</span>, <span className="py-api-param">width</span>: <span className="py-api-type">int</span>, *, <span className="py-api-param">encoding</span>: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--encoding">Encoding</a> = <span className="py-api-default">&#x27;rgb8&#x27;</span>, <span className="py-api-param">frame</span>: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--frame">Frame</a> = <span className="py-api-default">&#x27;camera&#x27;</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>height</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>width</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>encoding</code></td><td><code><a className="py-api-type" href="/api/spaces#vuer_env.spaces--encoding">Encoding</a></code><br /><span className="py-api-default"> = &#x27;rgb8&#x27;</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>frame</code></td><td><code><a className="py-api-type" href="/api/spaces#vuer_env.spaces--frame">Frame</a></code><br /><span className="py-api-default"> = &#x27;camera&#x27;</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.spaces--imagespace.describe" />

#### `ImageSpace.describe`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.ImageSpace.describe</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L471">Source ↗</a>
</div>
<pre className="py-api-signature"><code>ImageSpace.describe()</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.spaces--imagespace.from_description" />

#### `ImageSpace.from_description`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class method</span>
<code className="py-api-name">vuer&#95;env.spaces.ImageSpace.from&#95;description</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L482">Source ↗</a>
</div>
<pre className="py-api-signature"><code>ImageSpace.from&#95;description(<span className="py-api-param">data</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>data</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.spaces--pointcloudspace" />

### `PointCloudSpace`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.spaces.PointCloudSpace</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L487">Source ↗</a>
</div>
<pre className="py-api-signature"><code>PointCloudSpace(<span className="py-api-param">max&#95;points</span>: <span className="py-api-type">int</span>, *, <span className="py-api-param">fields</span>: <span className="py-api-type">Sequence</span>[<span className="py-api-type">str</span>] = <span className="py-api-default">(&#x27;x&#x27;, &#x27;y&#x27;, &#x27;z&#x27;)</span>, <span className="py-api-param">frame</span>: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--frame">Frame</a> = <span className="py-api-default">&#x27;base&#95;link&#x27;</span>, <span className="py-api-param">dtype</span> = <span className="py-api-default">np.float32</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--space">Space</a></p>
<div className="py-api-description">

Fixed-capacity point cloud: padded points plus a validity mask.

Value: ``{"points": float array (max_points, len(fields)), "valid": bool array (max_points,)}``.
Simulators feed policies fixed-size arrays with a validity marker (ManiSkill ``w``,
Isaac Lab ``inf``); logging formats (ROS PointCloud2, Foxglove, Rerun) are
variable-length. Fixed capacity plus ``valid`` serves both: drop invalid rows to log.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>max&#95;points</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>fields</code></td><td><code><span className="py-api-type">Sequence</span>[<span className="py-api-type">str</span>]</code><br /><span className="py-api-default"> = (&#x27;x&#x27;, &#x27;y&#x27;, &#x27;z&#x27;)</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>frame</code></td><td><code><a className="py-api-type" href="/api/spaces#vuer_env.spaces--frame">Frame</a></code><br /><span className="py-api-default"> = &#x27;base&#95;link&#x27;</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>dtype</code></td><td><code>—</code><br /><span className="py-api-default"> = np.float32</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.spaces--pointcloudspace.kind" /><code>kind</code></td><td><code>&#x27;pointcloud&#x27;</code></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `from_description` — from [`vuer_env.spaces.Space`](api-spaces.md#vuer_env.spaces--space)

</div>
</section>

<a id="vuer_env.spaces--pointcloudspace.__init__" />

#### `PointCloudSpace.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.PointCloudSpace.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L498">Source ↗</a>
</div>
<pre className="py-api-signature"><code>PointCloudSpace.&#95;&#95;init&#95;&#95;(<span className="py-api-param">max&#95;points</span>: <span className="py-api-type">int</span>, *, <span className="py-api-param">fields</span>: <span className="py-api-type">Sequence</span>[<span className="py-api-type">str</span>] = <span className="py-api-default">(&#x27;x&#x27;, &#x27;y&#x27;, &#x27;z&#x27;)</span>, <span className="py-api-param">frame</span>: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--frame">Frame</a> = <span className="py-api-default">&#x27;base&#95;link&#x27;</span>, <span className="py-api-param">dtype</span> = <span className="py-api-default">np.float32</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>max&#95;points</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>fields</code></td><td><code><span className="py-api-type">Sequence</span>[<span className="py-api-type">str</span>]</code><br /><span className="py-api-default"> = (&#x27;x&#x27;, &#x27;y&#x27;, &#x27;z&#x27;)</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>frame</code></td><td><code><a className="py-api-type" href="/api/spaces#vuer_env.spaces--frame">Frame</a></code><br /><span className="py-api-default"> = &#x27;base&#95;link&#x27;</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>dtype</code></td><td><code>—</code><br /><span className="py-api-default"> = np.float32</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.spaces--pointcloudspace.contains" />

#### `PointCloudSpace.contains`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.PointCloudSpace.contains</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L509">Source ↗</a>
</div>
<pre className="py-api-signature"><code>PointCloudSpace.contains(<span className="py-api-param">value</span>) → <span className="py-api-type">bool</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>value</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">bool</span></code></p>

</div>
</section>

<a id="vuer_env.spaces--pointcloudspace.sample" />

#### `PointCloudSpace.sample`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.PointCloudSpace.sample</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L523">Source ↗</a>
</div>
<pre className="py-api-signature"><code>PointCloudSpace.sample(<span className="py-api-param">rng</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>rng</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.spaces--pointcloudspace.describe" />

#### `PointCloudSpace.describe`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.PointCloudSpace.describe</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L529">Source ↗</a>
</div>
<pre className="py-api-signature"><code>PointCloudSpace.describe()</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.spaces--pointcloudspace.to_gymnasium" />

#### `PointCloudSpace.to_gymnasium`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.PointCloudSpace.to&#95;gymnasium</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L538">Source ↗</a>
</div>
<pre className="py-api-signature"><code>PointCloudSpace.to&#95;gymnasium()</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.spaces--tensorspace" />

### `TensorSpace`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.spaces.TensorSpace</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L553">Source ↗</a>
</div>
<pre className="py-api-signature"><code>TensorSpace(<span className="py-api-param">shape</span>: <span className="py-api-type">Sequence</span>[<span className="py-api-type">int</span>], *, <span className="py-api-param">low</span> = <span className="py-api-default">-np.inf</span>, <span className="py-api-param">high</span> = <span className="py-api-default">np.inf</span>, <span className="py-api-param">names</span>: <span className="py-api-type">Sequence</span>[<span className="py-api-type">str</span>] | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">unit</span>: <span className="py-api-type">str</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">description</span>: <span className="py-api-type">str</span> = <span className="py-api-default">&#x27;&#x27;</span>, <span className="py-api-param">dtype</span> = <span className="py-api-default">np.float32</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--box">Box</a></p>
<div className="py-api-description">

A labelled tensor: the fallback for data without a dedicated space.

``names`` labels the last axis (for example SMPL ``betas`` or a feature
vector); ``unit`` and ``description`` say what the numbers mean.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>shape</code></td><td><code><span className="py-api-type">Sequence</span>[<span className="py-api-type">int</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>low</code></td><td><code>—</code><br /><span className="py-api-default"> = -np.inf</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>high</code></td><td><code>—</code><br /><span className="py-api-default"> = np.inf</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>names</code></td><td><code><span className="py-api-type">Sequence</span>[<span className="py-api-type">str</span>] | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>unit</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>description</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default"> = &#x27;&#x27;</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>dtype</code></td><td><code>—</code><br /><span className="py-api-default"> = np.float32</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.spaces--tensorspace.kind" /><code>kind</code></td><td><code>&#x27;tensor&#x27;</code></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `contains` — from [`vuer_env.spaces.Box`](api-spaces.md#vuer_env.spaces--box)
- `sample` — from [`vuer_env.spaces.Box`](api-spaces.md#vuer_env.spaces--box)
- `to_gymnasium` — from [`vuer_env.spaces.Box`](api-spaces.md#vuer_env.spaces--box)
- `from_description` — from [`vuer_env.spaces.Space`](api-spaces.md#vuer_env.spaces--space)

</div>
</section>

<a id="vuer_env.spaces--tensorspace.__init__" />

#### `TensorSpace.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.TensorSpace.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L562">Source ↗</a>
</div>
<pre className="py-api-signature"><code>TensorSpace.&#95;&#95;init&#95;&#95;(<span className="py-api-param">shape</span>: <span className="py-api-type">Sequence</span>[<span className="py-api-type">int</span>], *, <span className="py-api-param">low</span> = <span className="py-api-default">-np.inf</span>, <span className="py-api-param">high</span> = <span className="py-api-default">np.inf</span>, <span className="py-api-param">names</span>: <span className="py-api-type">Sequence</span>[<span className="py-api-type">str</span>] | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">unit</span>: <span className="py-api-type">str</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">description</span>: <span className="py-api-type">str</span> = <span className="py-api-default">&#x27;&#x27;</span>, <span className="py-api-param">dtype</span> = <span className="py-api-default">np.float32</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>shape</code></td><td><code><span className="py-api-type">Sequence</span>[<span className="py-api-type">int</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>low</code></td><td><code>—</code><br /><span className="py-api-default"> = -np.inf</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>high</code></td><td><code>—</code><br /><span className="py-api-default"> = np.inf</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>names</code></td><td><code><span className="py-api-type">Sequence</span>[<span className="py-api-type">str</span>] | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>unit</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>description</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default"> = &#x27;&#x27;</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>dtype</code></td><td><code>—</code><br /><span className="py-api-default"> = np.float32</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.spaces--tensorspace.describe" />

#### `TensorSpace.describe`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.TensorSpace.describe</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L579">Source ↗</a>
</div>
<pre className="py-api-signature"><code>TensorSpace.describe()</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.spaces--rotationspace" />

### `RotationSpace`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.spaces.RotationSpace</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L598">Source ↗</a>
</div>
<pre className="py-api-signature"><code>RotationSpace(<span className="py-api-param">count</span>: <span className="py-api-type">int</span> = <span className="py-api-default">1</span>, *, <span className="py-api-param">representation</span>: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--rotation">Rotation</a> = <span className="py-api-default">&#x27;quaternion&#95;xyzw&#x27;</span>, <span className="py-api-param">frame</span>: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--frame">Frame</a> = <span className="py-api-default">&#x27;world&#x27;</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--box">Box</a></p>
<div className="py-api-description">

``count`` rotations in one representation, relative to a frame.

Examples: one IMU orientation (``count=1``, quaternion); SMPL ``body_pose``
(``count=23``, axis-angle); a policy input in the continuous 6D form.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>count</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default"> = 1</span></td><td>—</td></tr>
<tr><td><code>representation</code></td><td><code><a className="py-api-type" href="/api/spaces#vuer_env.spaces--rotation">Rotation</a></code><br /><span className="py-api-default"> = &#x27;quaternion&#95;xyzw&#x27;</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>frame</code></td><td><code><a className="py-api-type" href="/api/spaces#vuer_env.spaces--frame">Frame</a></code><br /><span className="py-api-default"> = &#x27;world&#x27;</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.spaces--rotationspace.kind" /><code>kind</code></td><td><code>&#x27;rotation&#x27;</code></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `to_gymnasium` — from [`vuer_env.spaces.Box`](api-spaces.md#vuer_env.spaces--box)
- `from_description` — from [`vuer_env.spaces.Space`](api-spaces.md#vuer_env.spaces--space)

</div>
</section>

<a id="vuer_env.spaces--rotationspace.__init__" />

#### `RotationSpace.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.RotationSpace.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L607">Source ↗</a>
</div>
<pre className="py-api-signature"><code>RotationSpace.&#95;&#95;init&#95;&#95;(<span className="py-api-param">count</span>: <span className="py-api-type">int</span> = <span className="py-api-default">1</span>, *, <span className="py-api-param">representation</span>: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--rotation">Rotation</a> = <span className="py-api-default">&#x27;quaternion&#95;xyzw&#x27;</span>, <span className="py-api-param">frame</span>: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--frame">Frame</a> = <span className="py-api-default">&#x27;world&#x27;</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>count</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default"> = 1</span></td><td>—</td></tr>
<tr><td><code>representation</code></td><td><code><a className="py-api-type" href="/api/spaces#vuer_env.spaces--rotation">Rotation</a></code><br /><span className="py-api-default"> = &#x27;quaternion&#95;xyzw&#x27;</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>frame</code></td><td><code><a className="py-api-type" href="/api/spaces#vuer_env.spaces--frame">Frame</a></code><br /><span className="py-api-default"> = &#x27;world&#x27;</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.spaces--rotationspace.contains" />

#### `RotationSpace.contains`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.RotationSpace.contains</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L619">Source ↗</a>
</div>
<pre className="py-api-signature"><code>RotationSpace.contains(<span className="py-api-param">value</span>) → <span className="py-api-type">bool</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>value</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">bool</span></code></p>

</div>
</section>

<a id="vuer_env.spaces--rotationspace.sample" />

#### `RotationSpace.sample`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.RotationSpace.sample</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L632">Source ↗</a>
</div>
<pre className="py-api-signature"><code>RotationSpace.sample(<span className="py-api-param">rng</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>rng</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.spaces--rotationspace.describe" />

#### `RotationSpace.describe`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.RotationSpace.describe</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L667">Source ↗</a>
</div>
<pre className="py-api-signature"><code>RotationSpace.describe()</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.spaces--wrenchspace" />

### `WrenchSpace`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.spaces.WrenchSpace</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L676">Source ↗</a>
</div>
<pre className="py-api-signature"><code>WrenchSpace(<span className="py-api-param">frame</span>: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--frame">Frame</a> = <span className="py-api-default">&#x27;base&#95;link&#x27;</span>, *, <span className="py-api-param">low</span> = <span className="py-api-default">-np.inf</span>, <span className="py-api-param">high</span> = <span className="py-api-default">np.inf</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--box">Box</a></p>
<div className="py-api-description">

Force and torque on a body: ``fx fy fz tx ty tz`` (N, N*m) in a frame.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>frame</code></td><td><code><a className="py-api-type" href="/api/spaces#vuer_env.spaces--frame">Frame</a></code><br /><span className="py-api-default"> = &#x27;base&#95;link&#x27;</span></td><td>—</td></tr>
<tr><td><code>low</code></td><td><code>—</code><br /><span className="py-api-default"> = -np.inf</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>high</code></td><td><code>—</code><br /><span className="py-api-default"> = np.inf</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.spaces--wrenchspace.kind" /><code>kind</code></td><td><code>&#x27;wrench&#x27;</code></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `contains` — from [`vuer_env.spaces.Box`](api-spaces.md#vuer_env.spaces--box)
- `sample` — from [`vuer_env.spaces.Box`](api-spaces.md#vuer_env.spaces--box)
- `to_gymnasium` — from [`vuer_env.spaces.Box`](api-spaces.md#vuer_env.spaces--box)
- `from_description` — from [`vuer_env.spaces.Space`](api-spaces.md#vuer_env.spaces--space)

</div>
</section>

<a id="vuer_env.spaces--wrenchspace.__init__" />

#### `WrenchSpace.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.WrenchSpace.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L681">Source ↗</a>
</div>
<pre className="py-api-signature"><code>WrenchSpace.&#95;&#95;init&#95;&#95;(<span className="py-api-param">frame</span>: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--frame">Frame</a> = <span className="py-api-default">&#x27;base&#95;link&#x27;</span>, *, <span className="py-api-param">low</span> = <span className="py-api-default">-np.inf</span>, <span className="py-api-param">high</span> = <span className="py-api-default">np.inf</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>frame</code></td><td><code><a className="py-api-type" href="/api/spaces#vuer_env.spaces--frame">Frame</a></code><br /><span className="py-api-default"> = &#x27;base&#95;link&#x27;</span></td><td>—</td></tr>
<tr><td><code>low</code></td><td><code>—</code><br /><span className="py-api-default"> = -np.inf</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>high</code></td><td><code>—</code><br /><span className="py-api-default"> = np.inf</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.spaces--wrenchspace.describe" />

#### `WrenchSpace.describe`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.WrenchSpace.describe</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L685">Source ↗</a>
</div>
<pre className="py-api-signature"><code>WrenchSpace.describe()</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.spaces--fieldspace" />

### `FieldSpace`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.spaces.FieldSpace</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L694">Source ↗</a>
</div>
<pre className="py-api-signature"><code>FieldSpace(<span className="py-api-param">samples</span>: <span className="py-api-type">Sequence</span>[<span className="py-api-type">int</span>], <span className="py-api-param">components</span>: <span className="py-api-type">Sequence</span>[<span className="py-api-type">str</span>], *, <span className="py-api-param">quantity</span>: <span className="py-api-type">str</span> = <span className="py-api-default">&#x27;displacement&#x27;</span>, <span className="py-api-param">unit</span>: <span className="py-api-type">str</span> = <span className="py-api-default">&#x27;m&#x27;</span>, <span className="py-api-param">frame</span>: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--frame">Frame</a> = <span className="py-api-default">&#x27;sensor&#x27;</span>, <span className="py-api-param">low</span> = <span className="py-api-default">-np.inf</span>, <span className="py-api-param">high</span> = <span className="py-api-default">np.inf</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--box">Box</a></p>
<div className="py-api-description">

A vector field sampled on a grid or at points (tactile force, displacement, flow).

The value has shape ``(*samples, len(components))``: for example a 16 x 16
tactile pad with ``components=("dx", "dy", "dz")`` has shape (16, 16, 3).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>samples</code></td><td><code><span className="py-api-type">Sequence</span>[<span className="py-api-type">int</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>components</code></td><td><code><span className="py-api-type">Sequence</span>[<span className="py-api-type">str</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>quantity</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default"> = &#x27;displacement&#x27;</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>unit</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default"> = &#x27;m&#x27;</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>frame</code></td><td><code><a className="py-api-type" href="/api/spaces#vuer_env.spaces--frame">Frame</a></code><br /><span className="py-api-default"> = &#x27;sensor&#x27;</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>low</code></td><td><code>—</code><br /><span className="py-api-default"> = -np.inf</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>high</code></td><td><code>—</code><br /><span className="py-api-default"> = np.inf</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.spaces--fieldspace.kind" /><code>kind</code></td><td><code>&#x27;field&#x27;</code></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `contains` — from [`vuer_env.spaces.Box`](api-spaces.md#vuer_env.spaces--box)
- `sample` — from [`vuer_env.spaces.Box`](api-spaces.md#vuer_env.spaces--box)
- `to_gymnasium` — from [`vuer_env.spaces.Box`](api-spaces.md#vuer_env.spaces--box)
- `from_description` — from [`vuer_env.spaces.Space`](api-spaces.md#vuer_env.spaces--space)

</div>
</section>

<a id="vuer_env.spaces--fieldspace.__init__" />

#### `FieldSpace.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.FieldSpace.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L703">Source ↗</a>
</div>
<pre className="py-api-signature"><code>FieldSpace.&#95;&#95;init&#95;&#95;(<span className="py-api-param">samples</span>: <span className="py-api-type">Sequence</span>[<span className="py-api-type">int</span>], <span className="py-api-param">components</span>: <span className="py-api-type">Sequence</span>[<span className="py-api-type">str</span>], *, <span className="py-api-param">quantity</span>: <span className="py-api-type">str</span> = <span className="py-api-default">&#x27;displacement&#x27;</span>, <span className="py-api-param">unit</span>: <span className="py-api-type">str</span> = <span className="py-api-default">&#x27;m&#x27;</span>, <span className="py-api-param">frame</span>: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--frame">Frame</a> = <span className="py-api-default">&#x27;sensor&#x27;</span>, <span className="py-api-param">low</span> = <span className="py-api-default">-np.inf</span>, <span className="py-api-param">high</span> = <span className="py-api-default">np.inf</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>samples</code></td><td><code><span className="py-api-type">Sequence</span>[<span className="py-api-type">int</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>components</code></td><td><code><span className="py-api-type">Sequence</span>[<span className="py-api-type">str</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>quantity</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default"> = &#x27;displacement&#x27;</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>unit</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default"> = &#x27;m&#x27;</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>frame</code></td><td><code><a className="py-api-type" href="/api/spaces#vuer_env.spaces--frame">Frame</a></code><br /><span className="py-api-default"> = &#x27;sensor&#x27;</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>low</code></td><td><code>—</code><br /><span className="py-api-default"> = -np.inf</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>high</code></td><td><code>—</code><br /><span className="py-api-default"> = np.inf</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.spaces--fieldspace.describe" />

#### `FieldSpace.describe`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.spaces.FieldSpace.describe</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L718">Source ↗</a>
</div>
<pre className="py-api-signature"><code>FieldSpace.describe()</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.spaces--frame" />

### `Frame`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">vuer&#95;env.spaces.Frame</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L34">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Frame = str</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.spaces--encoding" />

### `Encoding`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">type alias</span>
<code className="py-api-name">vuer&#95;env.spaces.Encoding</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L450">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Encoding = <span className="py-api-type">Literal</span>[&#x27;<span className="py-api-type">rgb8</span>&#x27;, &#x27;<span className="py-api-type">mono8</span>&#x27;, &#x27;<span className="py-api-type">depth16&#95;mm</span>&#x27;, &#x27;<span className="py-api-type">depth32f&#95;m</span>&#x27;]</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.spaces--rotation" />

### `Rotation`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">type alias</span>
<code className="py-api-name">vuer&#95;env.spaces.Rotation</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/spaces.py#L588">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Rotation = <span className="py-api-type">Literal</span>[&#x27;<span className="py-api-type">quaternion&#95;xyzw</span>&#x27;, &#x27;<span className="py-api-type">quaternion&#95;wxyz</span>&#x27;, &#x27;<span className="py-api-type">axis&#95;angle</span>&#x27;, &#x27;<span className="py-api-type">rot6d</span>&#x27;, &#x27;<span className="py-api-type">matrix</span>&#x27;]</code></pre>
<div className="py-api-description">

</div>
</section>
