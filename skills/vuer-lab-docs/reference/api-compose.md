import "../autodoc.css"

# Composition

Compose robots and scenes from parts, welds and layers.

## API index

| Name | Kind | Defined in |
| --- | --- | --- |
| [`FkCheck`](api-compose.md#rigs.compose.loader--fkcheck) | class | `rigs.compose.loader` |
| [`LoadReport`](api-compose.md#rigs.compose.loader--loadreport) | class | `rigs.compose.loader` |
| [`quat_angle`](api-compose.md#rigs.compose.loader--quat_angle) | function | `rigs.compose.loader` |
| [`body_pose`](api-compose.md#rigs.compose.loader--body_pose) | function | `rigs.compose.loader` |
| [`body_velocity`](api-compose.md#rigs.compose.loader--body_velocity) | function | `rigs.compose.loader` |
| [`StateLoader`](api-compose.md#rigs.compose.loader--stateloader) | class | `rigs.compose.loader` |
| [`CompiledStage`](api-compose.md#rigs.compose.mjcf--compiledstage) | class | `rigs.compose.mjcf` |
| [`build`](api-compose.md#rigs.compose.mjcf--build) | function | `rigs.compose.mjcf` |
| [`pose`](api-compose.md#rigs.compose.part--pose) | function | `rigs.compose.part` |
| [`as_pose`](api-compose.md#rigs.compose.part--as_pose) | function | `rigs.compose.part` |
| [`check_path`](api-compose.md#rigs.compose.part--check_path) | function | `rigs.compose.part` |
| [`join`](api-compose.md#rigs.compose.part--join) | function | `rigs.compose.part` |
| [`Weld`](api-compose.md#rigs.compose.part--weld) | class | `rigs.compose.part` |
| [`Part`](api-compose.md#rigs.compose.part--part) | class | `rigs.compose.part` |
| [`Assembly`](api-compose.md#rigs.compose.part--assembly) | class | `rigs.compose.part` |
| [`compose`](api-compose.md#rigs.compose.part--compose) | function | `rigs.compose.part` |
| [`flatten`](api-compose.md#rigs.compose.part--flatten) | function | `rigs.compose.part` |
| [`Pose`](api-compose.md#rigs.compose.part--pose) | type alias | `rigs.compose.part` |
| [`IDENTITY`](api-compose.md#rigs.compose.part--identity) | attribute | `rigs.compose.part` |
| [`Linkage`](api-compose.md#rigs.compose.part--linkage) | type alias | `rigs.compose.part` |
| [`Placement`](api-compose.md#rigs.compose.stage--placement) | class | `rigs.compose.stage` |
| [`Override`](api-compose.md#rigs.compose.stage--override) | class | `rigs.compose.stage` |
| [`Layer`](api-compose.md#rigs.compose.stage--layer) | class | `rigs.compose.stage` |
| [`ResolvedPart`](api-compose.md#rigs.compose.stage--resolvedpart) | class | `rigs.compose.stage` |
| [`ResolvedStage`](api-compose.md#rigs.compose.stage--resolvedstage) | class | `rigs.compose.stage` |
| [`owner`](api-compose.md#rigs.compose.stage--owner) | function | `rigs.compose.stage` |
| [`Stage`](api-compose.md#rigs.compose.stage--stage) | class | `rigs.compose.stage` |
| [`OPTION`](api-compose.md#rigs.compose.stage--option) | attribute | `rigs.compose.stage` |
| [`PartEntry`](api-compose.md#rigs.compose.state--partentry) | class | `rigs.compose.state` |
| [`KeySlot`](api-compose.md#rigs.compose.state--keyslot) | class | `rigs.compose.state` |
| [`StateMap`](api-compose.md#rigs.compose.state--statemap) | class | `rigs.compose.state` |
| [`VEL`](api-compose.md#rigs.compose.state--vel) | attribute | `rigs.compose.state` |
| [`STATE_KINDS`](api-compose.md#rigs.compose.state--state_kinds) | attribute | `rigs.compose.state` |
| [`CONVENTIONS`](api-compose.md#rigs.compose.state--conventions) | attribute | `rigs.compose.state` |

<a id="rigs.compose" />

## rigs.compose

Composition of robots and scenes: parts, welds, layer stacks and keyed state.

::

```python
arm = Part.from_file("arm.xml", root="base")
hand = Part.from_file("hand.xml", root="base", groups={"fingers": ("f1", "f2")})
robot = compose(arm, hand, name="robot",
                weld=Weld(parent="/arm/link_7", child="/hand", pose=pose((0, 0, 0.05))))
stage = Stage([
    Layer("override", overrides=[Override("/robot/arm/a1", "kp", 80.0)]),
    Layer("scene", parts={"/objects/mug": Placement(mug, pose((0.4, 0, 0.8)), free=True)}),
    Layer("model", parts={"/robot": robot}),
])  # strongest first
compiled = stage.compile()
frame = compiled.keys.read(compiled.data)  # {"/robot/arm/joints": ..., ...}
```

Concepts follow the agentic-robotics-api composition design (``SceneSpec``
sublayers strongest first, absolute prim paths, ``ResetSpec`` keyed by composed
body paths, wxyz quaternions) with MJCF parts instead of USD layers; see
``rigs.compose.stage`` for the layer semantics.

<a id="rigs.compose--public-imports" />

### Public imports

These symbols are available from this module. Their definitions are documented in the linked modules.

- [`FkCheck`](api-compose.md#rigs.compose.loader--fkcheck) — `rigs.compose.loader.FkCheck`
- [`LoadReport`](api-compose.md#rigs.compose.loader--loadreport) — `rigs.compose.loader.LoadReport`
- [`StateLoader`](api-compose.md#rigs.compose.loader--stateloader) — `rigs.compose.loader.StateLoader`
- [`CompiledStage`](api-compose.md#rigs.compose.mjcf--compiledstage) — `rigs.compose.mjcf.CompiledStage`
- [`build`](api-compose.md#rigs.compose.mjcf--build) — `rigs.compose.mjcf.build`
- [`IDENTITY`](api-compose.md#rigs.compose.part--identity) — `rigs.compose.part.IDENTITY`
- [`Assembly`](api-compose.md#rigs.compose.part--assembly) — `rigs.compose.part.Assembly`
- [`Part`](api-compose.md#rigs.compose.part--part) — `rigs.compose.part.Part`
- [`Pose`](api-compose.md#rigs.compose.part--pose) — `rigs.compose.part.Pose`
- [`Weld`](api-compose.md#rigs.compose.part--weld) — `rigs.compose.part.Weld`
- [`as_pose`](api-compose.md#rigs.compose.part--as_pose) — `rigs.compose.part.as_pose`
- [`compose`](api-compose.md#rigs.compose.part--compose) — `rigs.compose.part.compose`
- [`pose`](api-compose.md#rigs.compose.part--pose) — `rigs.compose.part.pose`
- [`OPTION`](api-compose.md#rigs.compose.stage--option) — `rigs.compose.stage.OPTION`
- [`Layer`](api-compose.md#rigs.compose.stage--layer) — `rigs.compose.stage.Layer`
- [`Override`](api-compose.md#rigs.compose.stage--override) — `rigs.compose.stage.Override`
- [`Placement`](api-compose.md#rigs.compose.stage--placement) — `rigs.compose.stage.Placement`
- [`ResolvedPart`](api-compose.md#rigs.compose.stage--resolvedpart) — `rigs.compose.stage.ResolvedPart`
- [`ResolvedStage`](api-compose.md#rigs.compose.stage--resolvedstage) — `rigs.compose.stage.ResolvedStage`
- [`Stage`](api-compose.md#rigs.compose.stage--stage) — `rigs.compose.stage.Stage`
- [`VEL`](api-compose.md#rigs.compose.state--vel) — `rigs.compose.state.VEL`
- [`KeySlot`](api-compose.md#rigs.compose.state--keyslot) — `rigs.compose.state.KeySlot`
- [`PartEntry`](api-compose.md#rigs.compose.state--partentry) — `rigs.compose.state.PartEntry`
- [`StateMap`](api-compose.md#rigs.compose.state--statemap) — `rigs.compose.state.StateMap`
<a id="rigs.compose.loader" />

## rigs.compose.loader

State reload by key, across compositions, with a report of what happened.

``StateLoader(source).apply(target, frame)`` writes a keyed frame into a
compiled stage and calls ``mj_forward``. Keys map by name:

* a key the target can set is written (with its ``:vel`` velocity if present);
* a key the target has without degrees of freedom (the root pose of a welded
  hand) is only checked against the target's forward kinematics, and the error
  is reported;
* a root pose the target needs but the frame lacks (a free hand loading a
  recording of a welded hand) is computed by forward kinematics of the
  *source* composition (the recording's model), matched by body name; without
  a source it is reported missing and keeps its current value;
* anything else is reported as unused or missing, never silently truncated
  (unlike lucidxr's ``set_mujoco_data(strict=False)``).

<a id="rigs.compose.loader--fkcheck" />

### `FkCheck`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">dataclass</span>
<code className="py-api-name">rigs.compose.loader.FkCheck</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/loader.py#L31">Source ↗</a>
</div>
<pre className="py-api-signature"><code>FkCheck(<span className="py-api-param">position&#95;m</span>: <span className="py-api-type">float</span>, <span className="py-api-param">rotation&#95;rad</span>: <span className="py-api-type">float</span>)</code></pre>
<div className="py-api-description">

Recorded pose vs. forward kinematics of the target.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>position&#95;m</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>rotation&#95;rad</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="rigs.compose.loader--fkcheck.position&#95;m" /><code>position&#95;m</code></td><td><code><span className="py-api-type">float</span></code></td><td>—</td></tr>
<tr><td><a id="rigs.compose.loader--fkcheck.rotation&#95;rad" /><code>rotation&#95;rad</code></td><td><code><span className="py-api-type">float</span></code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="rigs.compose.loader--loadreport" />

### `LoadReport`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">dataclass</span>
<code className="py-api-name">rigs.compose.loader.LoadReport</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/loader.py#L39">Source ↗</a>
</div>
<pre className="py-api-signature"><code>LoadReport(<span className="py-api-param">applied</span>: <span className="py-api-type">list</span>[<span className="py-api-type">str</span>] = <span className="py-api-default">field(default&#95;factory=list)</span>, <span className="py-api-param">checked</span>: <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <a className="py-api-type" href="/api/compose#rigs.compose.loader--fkcheck">FkCheck</a>] = <span className="py-api-default">field(default&#95;factory=dict)</span>, <span className="py-api-param">computed</span>: <span className="py-api-type">list</span>[<span className="py-api-type">str</span>] = <span className="py-api-default">field(default&#95;factory=list)</span>, <span className="py-api-param">missing</span>: <span className="py-api-type">list</span>[<span className="py-api-type">str</span>] = <span className="py-api-default">field(default&#95;factory=list)</span>, <span className="py-api-param">unused</span>: <span className="py-api-type">list</span>[<span className="py-api-type">str</span>] = <span className="py-api-default">field(default&#95;factory=list)</span>, <span className="py-api-param">mismatched</span>: <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">str</span>] = <span className="py-api-default">field(default&#95;factory=dict)</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>applied</code></td><td><code><span className="py-api-type">list</span>[<span className="py-api-type">str</span>]</code><br /><span className="py-api-default"> = field(default&#95;factory=list)</span></td><td>—</td></tr>
<tr><td><code>checked</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <a className="py-api-type" href="/api/compose#rigs.compose.loader--fkcheck">FkCheck</a>]</code><br /><span className="py-api-default"> = field(default&#95;factory=dict)</span></td><td>—</td></tr>
<tr><td><code>computed</code></td><td><code><span className="py-api-type">list</span>[<span className="py-api-type">str</span>]</code><br /><span className="py-api-default"> = field(default&#95;factory=list)</span></td><td>—</td></tr>
<tr><td><code>missing</code></td><td><code><span className="py-api-type">list</span>[<span className="py-api-type">str</span>]</code><br /><span className="py-api-default"> = field(default&#95;factory=list)</span></td><td>—</td></tr>
<tr><td><code>unused</code></td><td><code><span className="py-api-type">list</span>[<span className="py-api-type">str</span>]</code><br /><span className="py-api-default"> = field(default&#95;factory=list)</span></td><td>—</td></tr>
<tr><td><code>mismatched</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">str</span>]</code><br /><span className="py-api-default"> = field(default&#95;factory=dict)</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="rigs.compose.loader--loadreport.applied" /><code>applied</code></td><td><code><span className="py-api-type">list</span>[<span className="py-api-type">str</span>] = field(default&#95;factory=list)</code></td><td>—</td></tr>
<tr><td><a id="rigs.compose.loader--loadreport.checked" /><code>checked</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <a className="py-api-type" href="/api/compose#rigs.compose.loader--fkcheck">FkCheck</a>] = field(default&#95;factory=dict)</code></td><td>—</td></tr>
<tr><td><a id="rigs.compose.loader--loadreport.computed" /><code>computed</code></td><td><code><span className="py-api-type">list</span>[<span className="py-api-type">str</span>] = field(default&#95;factory=list)</code></td><td>—</td></tr>
<tr><td><a id="rigs.compose.loader--loadreport.missing" /><code>missing</code></td><td><code><span className="py-api-type">list</span>[<span className="py-api-type">str</span>] = field(default&#95;factory=list)</code></td><td>—</td></tr>
<tr><td><a id="rigs.compose.loader--loadreport.unused" /><code>unused</code></td><td><code><span className="py-api-type">list</span>[<span className="py-api-type">str</span>] = field(default&#95;factory=list)</code></td><td>—</td></tr>
<tr><td><a id="rigs.compose.loader--loadreport.mismatched" /><code>mismatched</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">str</span>] = field(default&#95;factory=dict)</code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="rigs.compose.loader--loadreport.max_position_error" />

#### `LoadReport.max_position_error`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">rigs.compose.loader.LoadReport.max&#95;position&#95;error</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/loader.py#L48">Source ↗</a>
</div>
<pre className="py-api-signature"><code>LoadReport.max&#95;position&#95;error: <span className="py-api-type">float</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><span className="py-api-type">float</span></code></p>

</div>
</section>

<a id="rigs.compose.loader--loadreport.max_rotation_error" />

#### `LoadReport.max_rotation_error`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">rigs.compose.loader.LoadReport.max&#95;rotation&#95;error</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/loader.py#L52">Source ↗</a>
</div>
<pre className="py-api-signature"><code>LoadReport.max&#95;rotation&#95;error: <span className="py-api-type">float</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><span className="py-api-type">float</span></code></p>

</div>
</section>

<a id="rigs.compose.loader--quat_angle" />

### `quat_angle`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">rigs.compose.loader.quat&#95;angle</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/loader.py#L56">Source ↗</a>
</div>
<pre className="py-api-signature"><code>quat&#95;angle(<span className="py-api-param">a</span>, <span className="py-api-param">b</span>) → <span className="py-api-type">float</span></code></pre>
<div className="py-api-description">

Rotation angle between two unit quaternions (sign-invariant).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>a</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>b</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">float</span></code></p>

</div>
</section>

<a id="rigs.compose.loader--body_pose" />

### `body_pose`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">rigs.compose.loader.body&#95;pose</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/loader.py#L63">Source ↗</a>
</div>
<pre className="py-api-signature"><code>body&#95;pose(<span className="py-api-param">compiled</span>: <a className="py-api-type" href="/api/compose#rigs.compose.mjcf--compiledstage">CompiledStage</a>, <span className="py-api-param">body</span>: <span className="py-api-type">str</span>) → <span className="py-api-type">np.ndarray</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>compiled</code></td><td><code><a className="py-api-type" href="/api/compose#rigs.compose.mjcf--compiledstage">CompiledStage</a></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>body</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">np.ndarray</span></code></p>

</div>
</section>

<a id="rigs.compose.loader--body_velocity" />

### `body_velocity`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">rigs.compose.loader.body&#95;velocity</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/loader.py#L68">Source ↗</a>
</div>
<pre className="py-api-signature"><code>body&#95;velocity(<span className="py-api-param">compiled</span>: <a className="py-api-type" href="/api/compose#rigs.compose.mjcf--compiledstage">CompiledStage</a>, <span className="py-api-param">body</span>: <span className="py-api-type">str</span>) → <span className="py-api-type">np.ndarray</span></code></pre>
<div className="py-api-description">

Free-joint velocity convention: linear world, angular body frame.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>compiled</code></td><td><code><a className="py-api-type" href="/api/compose#rigs.compose.mjcf--compiledstage">CompiledStage</a></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>body</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">np.ndarray</span></code></p>

</div>
</section>

<a id="rigs.compose.loader--stateloader" />

### `StateLoader`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">rigs.compose.loader.StateLoader</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/loader.py#L77">Source ↗</a>
</div>
<pre className="py-api-signature"><code>StateLoader(<span className="py-api-param">source</span>: <a className="py-api-type" href="/api/compose#rigs.compose.mjcf--compiledstage">CompiledStage</a> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

Apply keyed frames to a compiled stage; ``source`` is the recording's composition.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>source</code></td><td><code><a className="py-api-type" href="/api/compose#rigs.compose.mjcf--compiledstage">CompiledStage</a> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="rigs.compose.loader--stateloader.__init__" />

#### `StateLoader.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.compose.loader.StateLoader.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/loader.py#L80">Source ↗</a>
</div>
<pre className="py-api-signature"><code>StateLoader.&#95;&#95;init&#95;&#95;(<span className="py-api-param">source</span>: <a className="py-api-type" href="/api/compose#rigs.compose.mjcf--compiledstage">CompiledStage</a> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>source</code></td><td><code><a className="py-api-type" href="/api/compose#rigs.compose.mjcf--compiledstage">CompiledStage</a> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="rigs.compose.loader--stateloader.apply" />

#### `StateLoader.apply`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.compose.loader.StateLoader.apply</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/loader.py#L83">Source ↗</a>
</div>
<pre className="py-api-signature"><code>StateLoader.apply(<span className="py-api-param">target</span>: <a className="py-api-type" href="/api/compose#rigs.compose.mjcf--compiledstage">CompiledStage</a>, <span className="py-api-param">frame</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">np.ndarray</span>], *, <span className="py-api-param">velocities</span>: <span className="py-api-type">bool</span> = <span className="py-api-default">True</span>, <span className="py-api-param">ctrl</span>: <span className="py-api-type">bool</span> = <span className="py-api-default">True</span>) → <a className="py-api-type" href="/api/compose#rigs.compose.loader--loadreport">LoadReport</a></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>target</code></td><td><code><a className="py-api-type" href="/api/compose#rigs.compose.mjcf--compiledstage">CompiledStage</a></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>frame</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">np.ndarray</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>velocities</code></td><td><code><span className="py-api-type">bool</span></code><br /><span className="py-api-default"> = True</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>ctrl</code></td><td><code><span className="py-api-type">bool</span></code><br /><span className="py-api-default"> = True</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><a className="py-api-type" href="/api/compose#rigs.compose.loader--loadreport">LoadReport</a></code></p>

</div>
</section>

<a id="rigs.compose.loader--public-imports" />

### Public imports

These symbols are available from this module. Their definitions are documented in the linked modules.

- [`CompiledStage`](api-compose.md#rigs.compose.mjcf--compiledstage) — `rigs.compose.mjcf.CompiledStage`
- [`VEL`](api-compose.md#rigs.compose.state--vel) — `rigs.compose.state.VEL`
<a id="rigs.compose.mjcf" />

## rigs.compose.mjcf

MuJoCo backend: build one ``MjSpec`` from a resolved stage and compile it.

Every part is loaded as its own ``MjSpec`` and attached with
``MjsFrame.attach_body(root, prefix=<part path> + "/")``. The prefix makes
every element name a stage path (``/robot/arm_left/link_7``), as
``MujocoEnvironment.prim_body_map`` of agentic-robotics-api expects body names
to be composed prim paths. A welded part goes into a frame on its parent body
at the weld pose, and loses any free joint on its root; an unwelded part goes
into a frame on the world body at its placement pose.

Source MJCF files are never edited. Mesh, texture and height-field file names
of a part loaded from a file are made absolute before attaching.

<a id="rigs.compose.mjcf--compiledstage" />

### `CompiledStage`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">rigs.compose.mjcf.CompiledStage</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/mjcf.py#L30">Source ↗</a>
</div>
<pre className="py-api-signature"><code>CompiledStage(<span className="py-api-param">model</span>: <span className="py-api-type">mujoco.MjModel</span>, <span className="py-api-param">keys</span>: <a className="py-api-type" href="/api/compose#rigs.compose.state--statemap">StateMap</a>, *, <span className="py-api-param">xml</span>: <span className="py-api-type">str</span>, <span className="py-api-param">stage</span>: <a className="py-api-type" href="/api/compose#rigs.compose.stage--stage">Stage</a> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">resolved</span>: <a className="py-api-type" href="/api/compose#rigs.compose.stage--resolvedstage">ResolvedStage</a> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">spec</span>: <span className="py-api-type">mujoco.MjSpec</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">description</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>] | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

A compiled model with its keyed state map.

``model`` / ``data`` are the MuJoCo objects; ``keys`` is the ``StateMap``;
``xml`` is the composed MJCF (``MjSpec.to_xml``) that a recording stores so
that it can be recompiled without the source parts.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>model</code></td><td><code><span className="py-api-type">mujoco.MjModel</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>keys</code></td><td><code><a className="py-api-type" href="/api/compose#rigs.compose.state--statemap">StateMap</a></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>xml</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">keyword-only</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>stage</code></td><td><code><a className="py-api-type" href="/api/compose#rigs.compose.stage--stage">Stage</a> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>resolved</code></td><td><code><a className="py-api-type" href="/api/compose#rigs.compose.stage--resolvedstage">ResolvedStage</a> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>spec</code></td><td><code><span className="py-api-type">mujoco.MjSpec</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>description</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>] | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="rigs.compose.mjcf--compiledstage.__init__" />

#### `CompiledStage.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.compose.mjcf.CompiledStage.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/mjcf.py#L38">Source ↗</a>
</div>
<pre className="py-api-signature"><code>CompiledStage.&#95;&#95;init&#95;&#95;(<span className="py-api-param">model</span>: <span className="py-api-type">mujoco.MjModel</span>, <span className="py-api-param">keys</span>: <a className="py-api-type" href="/api/compose#rigs.compose.state--statemap">StateMap</a>, *, <span className="py-api-param">xml</span>: <span className="py-api-type">str</span>, <span className="py-api-param">stage</span>: <a className="py-api-type" href="/api/compose#rigs.compose.stage--stage">Stage</a> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">resolved</span>: <a className="py-api-type" href="/api/compose#rigs.compose.stage--resolvedstage">ResolvedStage</a> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">spec</span>: <span className="py-api-type">mujoco.MjSpec</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">description</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>] | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>model</code></td><td><code><span className="py-api-type">mujoco.MjModel</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>keys</code></td><td><code><a className="py-api-type" href="/api/compose#rigs.compose.state--statemap">StateMap</a></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>xml</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">keyword-only</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>stage</code></td><td><code><a className="py-api-type" href="/api/compose#rigs.compose.stage--stage">Stage</a> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>resolved</code></td><td><code><a className="py-api-type" href="/api/compose#rigs.compose.stage--resolvedstage">ResolvedStage</a> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>spec</code></td><td><code><span className="py-api-type">mujoco.MjSpec</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>description</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>] | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="rigs.compose.mjcf--compiledstage.from_xml" />

#### `CompiledStage.from_xml`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class method</span>
<code className="py-api-name">rigs.compose.mjcf.CompiledStage.from&#95;xml</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/mjcf.py#L60">Source ↗</a>
</div>
<pre className="py-api-signature"><code>CompiledStage.from&#95;xml(<span className="py-api-param">xml</span>: <span className="py-api-type">str</span>, *, <span className="py-api-param">entries</span>: <span className="py-api-type">Sequence</span>[<a className="py-api-type" href="/api/compose#rigs.compose.state--partentry">PartEntry</a>] | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">keys</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Mapping</span>] | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">description</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>] | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>) → <a className="py-api-type" href="/api/compose#rigs.compose.mjcf--compiledstage">CompiledStage</a></code></pre>
<div className="py-api-description">

Compile composed or flat MJCF; key it from ``entries`` or a ``keys`` description.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>xml</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>entries</code></td><td><code><span className="py-api-type">Sequence</span>[<a className="py-api-type" href="/api/compose#rigs.compose.state--partentry">PartEntry</a>] | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>keys</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Mapping</span>] | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>description</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>] | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><a className="py-api-type" href="/api/compose#rigs.compose.mjcf--compiledstage">CompiledStage</a></code></p>

</div>
</section>

<a id="rigs.compose.mjcf--compiledstage.reset" />

#### `CompiledStage.reset`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.compose.mjcf.CompiledStage.reset</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/mjcf.py#L80">Source ↗</a>
</div>
<pre className="py-api-signature"><code>CompiledStage.reset() → <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

Compiled defaults, then the stage's authored initial state, then ``mj_forward``.

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="rigs.compose.mjcf--compiledstage.description" />

#### `CompiledStage.description`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.compose.mjcf.CompiledStage.description</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/mjcf.py#L87">Source ↗</a>
</div>
<pre className="py-api-signature"><code>CompiledStage.description() → <span className="py-api-type">dict</span></code></pre>
<div className="py-api-description">

The composition graph for the recording sidecar.

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span></code></p>

</div>
</section>

<a id="rigs.compose.mjcf--build" />

### `build`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">rigs.compose.mjcf.build</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/mjcf.py#L94">Source ↗</a>
</div>
<pre className="py-api-signature"><code>build(<span className="py-api-param">stage</span>: <a className="py-api-type" href="/api/compose#rigs.compose.stage--stage">Stage</a>) → <a className="py-api-type" href="/api/compose#rigs.compose.mjcf--compiledstage">CompiledStage</a></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>stage</code></td><td><code><a className="py-api-type" href="/api/compose#rigs.compose.stage--stage">Stage</a></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><a className="py-api-type" href="/api/compose#rigs.compose.mjcf--compiledstage">CompiledStage</a></code></p>

</div>
</section>

<a id="rigs.compose.mjcf--public-imports" />

### Public imports

These symbols are available from this module. Their definitions are documented in the linked modules.

- [`OPTION`](api-compose.md#rigs.compose.stage--option) — `rigs.compose.stage.OPTION`
- [`ResolvedStage`](api-compose.md#rigs.compose.stage--resolvedstage) — `rigs.compose.stage.ResolvedStage`
- [`Stage`](api-compose.md#rigs.compose.stage--stage) — `rigs.compose.stage.Stage`
- [`PartEntry`](api-compose.md#rigs.compose.state--partentry) — `rigs.compose.state.PartEntry`
- [`StateMap`](api-compose.md#rigs.compose.state--statemap) — `rigs.compose.state.StateMap`
<a id="rigs.compose.part" />

## rigs.compose.part

Parts, welds and assemblies: the linkages that a stage composes.

Paths follow the USD prim-path convention of the agentic-robotics-api
(``robot_harness/usd/identity.py``): absolute, ``/``-separated, no leaf-name
lookup. A part placed at ``/robot/arm_left`` owns every element of its MJCF,
renamed ``/robot/arm_left/<mjcf name>``. Its body ``link_7`` is therefore
``/robot/arm_left/link_7``, its joint ``j1`` is ``/robot/arm_left/j1``.

Poses are 7 floats ``(x, y, z, qw, qx, qy, qz)``: metres and a unit quaternion in
MuJoCo's scalar-first order (``quaternion_wxyz`` in ``robot_harness.usd.runtime``).

<a id="rigs.compose.part--pose" />

### `pose`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">rigs.compose.part.pose</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/part.py#L25">Source ↗</a>
</div>
<pre className="py-api-signature"><code>pose(<span className="py-api-param">xyz</span>: <span className="py-api-type">Sequence</span>[<span className="py-api-type">float</span>] = <span className="py-api-default">(0.0, 0.0, 0.0)</span>, <span className="py-api-param">wxyz</span>: <span className="py-api-type">Sequence</span>[<span className="py-api-type">float</span>] = <span className="py-api-default">(1.0, 0.0, 0.0, 0.0)</span>) → <a className="py-api-type" href="/api/compose#rigs.compose.part--pose">Pose</a></code></pre>
<div className="py-api-description">

Build a validated pose from a position and a scalar-first quaternion.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>xyz</code></td><td><code><span className="py-api-type">Sequence</span>[<span className="py-api-type">float</span>]</code><br /><span className="py-api-default"> = (0.0, 0.0, 0.0)</span></td><td>—</td></tr>
<tr><td><code>wxyz</code></td><td><code><span className="py-api-type">Sequence</span>[<span className="py-api-type">float</span>]</code><br /><span className="py-api-default"> = (1.0, 0.0, 0.0, 0.0)</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><a className="py-api-type" href="/api/compose#rigs.compose.part--pose">Pose</a></code></p>

</div>
</section>

<a id="rigs.compose.part--as_pose" />

### `as_pose`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">rigs.compose.part.as&#95;pose</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/part.py#L32">Source ↗</a>
</div>
<pre className="py-api-signature"><code>as&#95;pose(<span className="py-api-param">value</span>: <span className="py-api-type">Sequence</span>[<span className="py-api-type">float</span>]) → <a className="py-api-type" href="/api/compose#rigs.compose.part--pose">Pose</a></code></pre>
<div className="py-api-description">

Validate and normalize a 7-float pose; the quaternion is normalized.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>value</code></td><td><code><span className="py-api-type">Sequence</span>[<span className="py-api-type">float</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><a className="py-api-type" href="/api/compose#rigs.compose.part--pose">Pose</a></code></p>

</div>
</section>

<a id="rigs.compose.part--check_path" />

### `check_path`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">rigs.compose.part.check&#95;path</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/part.py#L43">Source ↗</a>
</div>
<pre className="py-api-signature"><code>check&#95;path(<span className="py-api-param">value</span>: <span className="py-api-type">str</span>, *, <span className="py-api-param">what</span>: <span className="py-api-type">str</span> = <span className="py-api-default">&#x27;path&#x27;</span>) → <span className="py-api-type">str</span></code></pre>
<div className="py-api-description">

Return ``value`` if it is an absolute ``/a/b`` path without empty segments.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>value</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>what</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default"> = &#x27;path&#x27;</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">str</span></code></p>

</div>
</section>

<a id="rigs.compose.part--join" />

### `join`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">rigs.compose.part.join</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/part.py#L52">Source ↗</a>
</div>
<pre className="py-api-signature"><code>join(<span className="py-api-param">prefix</span>: <span className="py-api-type">str</span>, <span className="py-api-param">path</span>: <span className="py-api-type">str</span>) → <span className="py-api-type">str</span></code></pre>
<div className="py-api-description">

Join a container path and a container-relative absolute path.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>prefix</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>path</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">str</span></code></p>

</div>
</section>

<a id="rigs.compose.part--weld" />

### `Weld`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">dataclass</span>
<code className="py-api-name">rigs.compose.part.Weld</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/part.py#L59">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Weld(<span className="py-api-param">parent</span>: <span className="py-api-type">str</span>, <span className="py-api-param">child</span>: <span className="py-api-type">str</span>, <span className="py-api-param">pose</span>: <a className="py-api-type" href="/api/compose#rigs.compose.part--pose">Pose</a> = <span className="py-api-default">IDENTITY</span>)</code></pre>
<div className="py-api-description">

A rigid connection: ``child``'s root frame sits at ``pose`` in ``parent``'s frame.

``parent`` is a body path (``/arm/link_7``). ``child`` is a part path
(``/hand``) or that part's root body path (``/hand/base``). Paths are
relative to the container that holds the weld: the assembly for a weld in
``compose`` or ``Part.mount``, the stage for a weld in a layer.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>parent</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>child</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>pose</code></td><td><code><a className="py-api-type" href="/api/compose#rigs.compose.part--pose">Pose</a></code><br /><span className="py-api-default"> = IDENTITY</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="rigs.compose.part--weld.parent" /><code>parent</code></td><td><code><span className="py-api-type">str</span></code></td><td>—</td></tr>
<tr><td><a id="rigs.compose.part--weld.child" /><code>child</code></td><td><code><span className="py-api-type">str</span></code></td><td>—</td></tr>
<tr><td><a id="rigs.compose.part--weld.pose" /><code>pose</code></td><td><code><a className="py-api-type" href="/api/compose#rigs.compose.part--pose">Pose</a> = IDENTITY</code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="rigs.compose.part--weld.under" />

#### `Weld.under`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.compose.part.Weld.under</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/part.py#L77">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Weld.under(<span className="py-api-param">prefix</span>: <span className="py-api-type">str</span>) → <a className="py-api-type" href="/api/compose#rigs.compose.part--weld">Weld</a></code></pre>
<div className="py-api-description">

The same weld with both paths moved under ``prefix``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>prefix</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><a className="py-api-type" href="/api/compose#rigs.compose.part--weld">Weld</a></code></p>

</div>
</section>

<a id="rigs.compose.part--weld.describe" />

#### `Weld.describe`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.compose.part.Weld.describe</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/part.py#L81">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Weld.describe() → <span className="py-api-type">dict</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span></code></p>

</div>
</section>

<a id="rigs.compose.part--weld.from_description" />

#### `Weld.from_description`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class method</span>
<code className="py-api-name">rigs.compose.part.Weld.from&#95;description</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/part.py#L85">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Weld.from&#95;description(<span className="py-api-param">data</span>: <span className="py-api-type">Mapping</span>) → <a className="py-api-type" href="/api/compose#rigs.compose.part--weld">Weld</a></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>data</code></td><td><code><span className="py-api-type">Mapping</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><a className="py-api-type" href="/api/compose#rigs.compose.part--weld">Weld</a></code></p>

</div>
</section>

<a id="rigs.compose.part--part" />

### `Part`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">dataclass</span>
<code className="py-api-name">rigs.compose.part.Part</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/part.py#L90">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Part(<span className="py-api-param">name</span>: <span className="py-api-type">str</span>, <span className="py-api-param">mjcf</span>: <span className="py-api-type">str</span> = <span className="py-api-default">field(repr=False)</span>, <span className="py-api-param">root</span>: <span className="py-api-type">str</span>, <span className="py-api-param">groups</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">tuple</span>[<span className="py-api-type">str</span>, ...]] | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">root&#95;key</span>: <span className="py-api-type">str</span> = <span className="py-api-default">&#x27;root&#x27;</span>, <span className="py-api-param">mount</span>: <a className="py-api-type" href="/api/compose#rigs.compose.part--weld">Weld</a> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">source</span>: <span className="py-api-type">str</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

One MJCF linkage with one root body.

``groups`` maps a state-key name to MJCF-local joint names, for example
``{"joints": ("j1", ..., "j7")}``; the composed key is
``<part path>/<group>``. ``None`` puts every hinge/slide/ball joint in a
single ``joints`` group. ``root_key`` names the key of the root pose when
the part is free (``/robot/hand_left/root``, ``/objects/mug/pose``).
``mount`` is a weld the part declares for itself, with paths relative to the
assembly it is composed into; a weld in ``compose`` for the same child wins.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>name</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>mjcf</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default"> = field(repr=False)</span></td><td>—</td></tr>
<tr><td><code>root</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>groups</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">tuple</span>[<span className="py-api-type">str</span>, ...]] | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>root&#95;key</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default"> = &#x27;root&#x27;</span></td><td>—</td></tr>
<tr><td><code>mount</code></td><td><code><a className="py-api-type" href="/api/compose#rigs.compose.part--weld">Weld</a> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>source</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="rigs.compose.part--part.name" /><code>name</code></td><td><code><span className="py-api-type">str</span></code></td><td>—</td></tr>
<tr><td><a id="rigs.compose.part--part.mjcf" /><code>mjcf</code></td><td><code><span className="py-api-type">str</span> = field(repr=False)</code></td><td>—</td></tr>
<tr><td><a id="rigs.compose.part--part.root" /><code>root</code></td><td><code><span className="py-api-type">str</span></code></td><td>—</td></tr>
<tr><td><a id="rigs.compose.part--part.groups" /><code>groups</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">tuple</span>[<span className="py-api-type">str</span>, ...]] | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
<tr><td><a id="rigs.compose.part--part.root&#95;key" /><code>root&#95;key</code></td><td><code><span className="py-api-type">str</span> = &#x27;root&#x27;</code></td><td>—</td></tr>
<tr><td><a id="rigs.compose.part--part.mount" /><code>mount</code></td><td><code><a className="py-api-type" href="/api/compose#rigs.compose.part--weld">Weld</a> | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
<tr><td><a id="rigs.compose.part--part.source" /><code>source</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="rigs.compose.part--part.from_file" />

#### `Part.from_file`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class method</span>
<code className="py-api-name">rigs.compose.part.Part.from&#95;file</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/part.py#L117">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Part.from&#95;file(<span className="py-api-param">path</span>: <span className="py-api-type">str</span> | <span className="py-api-type">Path</span>, <span className="py-api-param">&#42;&#42;kwargs</span>) → <a className="py-api-type" href="/api/compose#rigs.compose.part--part">Part</a></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>path</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">Path</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>&#42;&#42;kwargs</code></td><td><code>—</code><br /><span className="py-api-default">variadic</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><a className="py-api-type" href="/api/compose#rigs.compose.part--part">Part</a></code></p>

</div>
</section>

<a id="rigs.compose.part--part.digest" />

#### `Part.digest`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">rigs.compose.part.Part.digest</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/part.py#L123">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Part.digest: <span className="py-api-type">str</span></code></pre>
<div className="py-api-description">

sha256 of the MJCF text: the model digest recorded with every recording.

<p className="py-api-section-label">Type</p>
<p><code><span className="py-api-type">str</span></code></p>

</div>
</section>

<a id="rigs.compose.part--part.describe" />

#### `Part.describe`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.compose.part.Part.describe</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/part.py#L127">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Part.describe() → <span className="py-api-type">dict</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span></code></p>

</div>
</section>

<a id="rigs.compose.part--assembly" />

### `Assembly`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">dataclass</span>
<code className="py-api-name">rigs.compose.part.Assembly</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/part.py#L140">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Assembly(<span className="py-api-param">name</span>: <span className="py-api-type">str</span>, <span className="py-api-param">parts</span>: <span className="py-api-type">tuple</span>[<a className="py-api-type" href="/api/compose#rigs.compose.part--part">Part</a> | <a className="py-api-type" href="/api/compose#rigs.compose.part--assembly">Assembly</a>, ...], <span className="py-api-param">welds</span>: <span className="py-api-type">tuple</span>[<a className="py-api-type" href="/api/compose#rigs.compose.part--weld">Weld</a>, ...] = <span className="py-api-default">()</span>)</code></pre>
<div className="py-api-description">

Parts and welds composed into one linkage (``compose`` builds it).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>name</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>parts</code></td><td><code><span className="py-api-type">tuple</span>[<a className="py-api-type" href="/api/compose#rigs.compose.part--part">Part</a> | <a className="py-api-type" href="/api/compose#rigs.compose.part--assembly">Assembly</a>, ...]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>welds</code></td><td><code><span className="py-api-type">tuple</span>[<a className="py-api-type" href="/api/compose#rigs.compose.part--weld">Weld</a>, ...]</code><br /><span className="py-api-default"> = ()</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="rigs.compose.part--assembly.name" /><code>name</code></td><td><code><span className="py-api-type">str</span></code></td><td>—</td></tr>
<tr><td><a id="rigs.compose.part--assembly.parts" /><code>parts</code></td><td><code><span className="py-api-type">tuple</span>[<a className="py-api-type" href="/api/compose#rigs.compose.part--part">Part</a> | <a className="py-api-type" href="/api/compose#rigs.compose.part--assembly">Assembly</a>, ...]</code></td><td>—</td></tr>
<tr><td><a id="rigs.compose.part--assembly.welds" /><code>welds</code></td><td><code><span className="py-api-type">tuple</span>[<a className="py-api-type" href="/api/compose#rigs.compose.part--weld">Weld</a>, ...] = ()</code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="rigs.compose.part--assembly.describe" />

#### `Assembly.describe`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.compose.part.Assembly.describe</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/part.py#L155">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Assembly.describe() → <span className="py-api-type">dict</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span></code></p>

</div>
</section>

<a id="rigs.compose.part--compose" />

### `compose`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">rigs.compose.part.compose</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/part.py#L166">Source ↗</a>
</div>
<pre className="py-api-signature"><code>compose(<span className="py-api-param">&#42;parts</span>: <a className="py-api-type" href="/api/compose#rigs.compose.part--linkage">Linkage</a>, <span className="py-api-param">name</span>: <span className="py-api-type">str</span>, <span className="py-api-param">weld</span>: <a className="py-api-type" href="/api/compose#rigs.compose.part--weld">Weld</a> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">welds</span>: <span className="py-api-type">Sequence</span>[<a className="py-api-type" href="/api/compose#rigs.compose.part--weld">Weld</a>] = <span className="py-api-default">()</span>) → <a className="py-api-type" href="/api/compose#rigs.compose.part--assembly">Assembly</a></code></pre>
<div className="py-api-description">

Compose linkages into one: ``robot = compose(arm, hand, weld=Weld(...), name="robot")``.

Weld paths are relative to the new assembly: ``/arm/link_7`` is body
``link_7`` of the part named ``arm``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>&#42;parts</code></td><td><code><a className="py-api-type" href="/api/compose#rigs.compose.part--linkage">Linkage</a></code><br /><span className="py-api-default">variadic</span></td><td>—</td></tr>
<tr><td><code>name</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">keyword-only</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>weld</code></td><td><code><a className="py-api-type" href="/api/compose#rigs.compose.part--weld">Weld</a> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>welds</code></td><td><code><span className="py-api-type">Sequence</span>[<a className="py-api-type" href="/api/compose#rigs.compose.part--weld">Weld</a>]</code><br /><span className="py-api-default"> = ()</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><a className="py-api-type" href="/api/compose#rigs.compose.part--assembly">Assembly</a></code></p>

</div>
</section>

<a id="rigs.compose.part--flatten" />

### `flatten`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">rigs.compose.part.flatten</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/part.py#L181">Source ↗</a>
</div>
<pre className="py-api-signature"><code>flatten(<span className="py-api-param">linkage</span>: <a className="py-api-type" href="/api/compose#rigs.compose.part--linkage">Linkage</a>, <span className="py-api-param">path</span>: <span className="py-api-type">str</span>, *, <span className="py-api-param">depth</span>: <span className="py-api-type">int</span> = <span className="py-api-default">0</span>) → <span className="py-api-type">tuple</span>[<span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <a className="py-api-type" href="/api/compose#rigs.compose.part--part">Part</a>], <span className="py-api-type">list</span>[<span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, <a className="py-api-type" href="/api/compose#rigs.compose.part--weld">Weld</a>]]]</code></pre>
<div className="py-api-description">

Expand a linkage placed at ``path`` into ``{part path: Part}`` and absolute welds.

Each weld comes with a strength rank, higher is stronger. As with USD
references, the outer (referencing) definition is stronger than the inner
one: an outer ``compose`` weld beats an inner one, and a ``compose`` weld
beats the child part's own ``mount``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>linkage</code></td><td><code><a className="py-api-type" href="/api/compose#rigs.compose.part--linkage">Linkage</a></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>path</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>depth</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default"> = 0</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">tuple</span>[<span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <a className="py-api-type" href="/api/compose#rigs.compose.part--part">Part</a>], <span className="py-api-type">list</span>[<span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, <a className="py-api-type" href="/api/compose#rigs.compose.part--weld">Weld</a>]]]</code></p>

</div>
</section>

<a id="rigs.compose.part--pose-1" />

### `Pose`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">type alias</span>
<code className="py-api-name">rigs.compose.part.Pose</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/part.py#L21">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Pose = <span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, <span className="py-api-type">float</span>, <span className="py-api-type">float</span>, <span className="py-api-type">float</span>, <span className="py-api-type">float</span>, <span className="py-api-type">float</span>, <span className="py-api-type">float</span>]</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="rigs.compose.part--identity" />

### `IDENTITY`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">rigs.compose.part.IDENTITY</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/part.py#L22">Source ↗</a>
</div>
<pre className="py-api-signature"><code>IDENTITY: <a className="py-api-type" href="/api/compose#rigs.compose.part--pose">Pose</a> = (0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0)</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="rigs.compose.part--linkage" />

### `Linkage`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">type alias</span>
<code className="py-api-name">rigs.compose.part.Linkage</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/part.py#L163">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Linkage = <a className="py-api-type" href="/api/compose#rigs.compose.part--part">Part</a> | <a className="py-api-type" href="/api/compose#rigs.compose.part--assembly">Assembly</a></code></pre>
<div className="py-api-description">

</div>
</section>
<a id="rigs.compose.stage" />

## rigs.compose.stage

Stages: an ordered layer stack, strongest first, resolved like USD sublayers.

Layer order follows ``SceneSpec.sublayers`` in agentic-robotics-api
(``robot_harness/usd/composition.py``): earlier layers are stronger. The
conventional stack, strongest first, is::

```python
session   -- this run only (a viewer tweak, a debugging gain)
override  -- calibration and tuning: weld poses, gains, camera poses
scene     -- objects and their placements for one task
model     -- the robot: parts and welds
```

Each opinion is resolved independently: a placement by its path, a weld by its
child, an override by ``(path, attr)``, an initial state by its key. The
strongest layer that has an opinion wins and ``Stage.explain`` says which.
Recordings are time-sampled state layers on top of a compiled stage (see
``rigs.record``); they are applied explicitly, never silently composed in.

<a id="rigs.compose.stage--placement" />

### `Placement`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">dataclass</span>
<code className="py-api-name">rigs.compose.stage.Placement</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/stage.py#L45">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Placement(<span className="py-api-param">linkage</span>: <a className="py-api-type" href="/api/compose#rigs.compose.part--linkage">Linkage</a>, <span className="py-api-param">pose</span>: <a className="py-api-type" href="/api/compose#rigs.compose.part--pose">Pose</a> = <span className="py-api-default">IDENTITY</span>, <span className="py-api-param">free</span>: <span className="py-api-type">bool</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

A linkage placed at a path of the stage.

``pose`` places every unwelded part of the linkage in the world.
``free`` adds (True) or removes (False) a free joint on each unwelded root;
``None`` keeps what the MJCF authored. A welded part is never free.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>linkage</code></td><td><code><a className="py-api-type" href="/api/compose#rigs.compose.part--linkage">Linkage</a></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>pose</code></td><td><code><a className="py-api-type" href="/api/compose#rigs.compose.part--pose">Pose</a></code><br /><span className="py-api-default"> = IDENTITY</span></td><td>—</td></tr>
<tr><td><code>free</code></td><td><code><span className="py-api-type">bool</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="rigs.compose.stage--placement.linkage" /><code>linkage</code></td><td><code><a className="py-api-type" href="/api/compose#rigs.compose.part--linkage">Linkage</a></code></td><td>—</td></tr>
<tr><td><a id="rigs.compose.stage--placement.pose" /><code>pose</code></td><td><code><a className="py-api-type" href="/api/compose#rigs.compose.part--pose">Pose</a> = IDENTITY</code></td><td>—</td></tr>
<tr><td><a id="rigs.compose.stage--placement.free" /><code>free</code></td><td><code><span className="py-api-type">bool</span> | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="rigs.compose.stage--placement.describe" />

#### `Placement.describe`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.compose.stage.Placement.describe</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/stage.py#L60">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Placement.describe() → <span className="py-api-type">dict</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span></code></p>

</div>
</section>

<a id="rigs.compose.stage--override" />

### `Override`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">dataclass</span>
<code className="py-api-name">rigs.compose.stage.Override</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/stage.py#L65">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Override(<span className="py-api-param">path</span>: <span className="py-api-type">str</span>, <span className="py-api-param">attr</span>: <span className="py-api-type">str</span>, <span className="py-api-param">value</span>: <span className="py-api-type">Any</span>)</code></pre>
<div className="py-api-description">

Set one attribute of one compiled element, without editing the source MJCF.

``path`` is an element path (``/robot/arm_left/a1``, a body, joint, geom,
site, camera, light or actuator) or ``"/"`` for ``MjSpec.option`` fields.
``attr`` is the ``MjSpec`` attribute (``pos``, ``quat``, ``damping``,
``gainprm``...). Actuators also take ``kp`` and ``kv`` (position servo gains).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>path</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>attr</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>value</code></td><td><code><span className="py-api-type">Any</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="rigs.compose.stage--override.path" /><code>path</code></td><td><code><span className="py-api-type">str</span></code></td><td>—</td></tr>
<tr><td><a id="rigs.compose.stage--override.attr" /><code>attr</code></td><td><code><span className="py-api-type">str</span></code></td><td>—</td></tr>
<tr><td><a id="rigs.compose.stage--override.value" /><code>value</code></td><td><code><span className="py-api-type">Any</span></code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="rigs.compose.stage--override.describe" />

#### `Override.describe`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.compose.stage.Override.describe</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/stage.py#L88">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Override.describe() → <span className="py-api-type">dict</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span></code></p>

</div>
</section>

<a id="rigs.compose.stage--layer" />

### `Layer`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">dataclass</span>
<code className="py-api-name">rigs.compose.stage.Layer</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/stage.py#L94">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Layer(<span className="py-api-param">name</span>: <span className="py-api-type">str</span>, <span className="py-api-param">parts</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <a className="py-api-type" href="/api/compose#rigs.compose.stage--placement">Placement</a> | <a className="py-api-type" href="/api/compose#rigs.compose.part--linkage">Linkage</a>] = <span className="py-api-default">field(default&#95;factory=dict)</span>, <span className="py-api-param">welds</span>: <span className="py-api-type">Sequence</span>[<a className="py-api-type" href="/api/compose#rigs.compose.part--weld">Weld</a>] = <span className="py-api-default">()</span>, <span className="py-api-param">overrides</span>: <span className="py-api-type">Sequence</span>[<a className="py-api-type" href="/api/compose#rigs.compose.stage--override">Override</a>] = <span className="py-api-default">()</span>, <span className="py-api-param">active</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">bool</span>] = <span className="py-api-default">field(default&#95;factory=dict)</span>, <span className="py-api-param">state</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Sequence</span>[<span className="py-api-type">float</span>]] = <span className="py-api-default">field(default&#95;factory=dict)</span>)</code></pre>
<div className="py-api-description">

One layer of opinions. Every field is optional.

``state`` holds authored initial values by state key (positions only), for
example ``{"/objects/mug/pose": (0.4, 0, 0.8, 1, 0, 0, 0)}``. It is the
authored default; sampled reset state stays out of layers (Ge's
"Properties and initial poses" row).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>name</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>parts</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <a className="py-api-type" href="/api/compose#rigs.compose.stage--placement">Placement</a> | <a className="py-api-type" href="/api/compose#rigs.compose.part--linkage">Linkage</a>]</code><br /><span className="py-api-default"> = field(default&#95;factory=dict)</span></td><td>—</td></tr>
<tr><td><code>welds</code></td><td><code><span className="py-api-type">Sequence</span>[<a className="py-api-type" href="/api/compose#rigs.compose.part--weld">Weld</a>]</code><br /><span className="py-api-default"> = ()</span></td><td>—</td></tr>
<tr><td><code>overrides</code></td><td><code><span className="py-api-type">Sequence</span>[<a className="py-api-type" href="/api/compose#rigs.compose.stage--override">Override</a>]</code><br /><span className="py-api-default"> = ()</span></td><td>—</td></tr>
<tr><td><code>active</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">bool</span>]</code><br /><span className="py-api-default"> = field(default&#95;factory=dict)</span></td><td>—</td></tr>
<tr><td><code>state</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Sequence</span>[<span className="py-api-type">float</span>]]</code><br /><span className="py-api-default"> = field(default&#95;factory=dict)</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="rigs.compose.stage--layer.name" /><code>name</code></td><td><code><span className="py-api-type">str</span></code></td><td>—</td></tr>
<tr><td><a id="rigs.compose.stage--layer.parts" /><code>parts</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <a className="py-api-type" href="/api/compose#rigs.compose.stage--placement">Placement</a> | <a className="py-api-type" href="/api/compose#rigs.compose.part--linkage">Linkage</a>] = field(default&#95;factory=dict)</code></td><td>—</td></tr>
<tr><td><a id="rigs.compose.stage--layer.welds" /><code>welds</code></td><td><code><span className="py-api-type">Sequence</span>[<a className="py-api-type" href="/api/compose#rigs.compose.part--weld">Weld</a>] = ()</code></td><td>—</td></tr>
<tr><td><a id="rigs.compose.stage--layer.overrides" /><code>overrides</code></td><td><code><span className="py-api-type">Sequence</span>[<a className="py-api-type" href="/api/compose#rigs.compose.stage--override">Override</a>] = ()</code></td><td>—</td></tr>
<tr><td><a id="rigs.compose.stage--layer.active" /><code>active</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">bool</span>] = field(default&#95;factory=dict)</code></td><td>—</td></tr>
<tr><td><a id="rigs.compose.stage--layer.state" /><code>state</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Sequence</span>[<span className="py-api-type">float</span>]] = field(default&#95;factory=dict)</code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="rigs.compose.stage--layer.describe" />

#### `Layer.describe`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.compose.stage.Layer.describe</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/stage.py#L123">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Layer.describe() → <span className="py-api-type">dict</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span></code></p>

</div>
</section>

<a id="rigs.compose.stage--resolvedpart" />

### `ResolvedPart`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">dataclass</span>
<code className="py-api-name">rigs.compose.stage.ResolvedPart</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/stage.py#L135">Source ↗</a>
</div>
<pre className="py-api-signature"><code>ResolvedPart(<span className="py-api-param">path</span>: <span className="py-api-type">str</span>, <span className="py-api-param">part</span>: <a className="py-api-type" href="/api/compose#rigs.compose.part--part">Part</a>, <span className="py-api-param">pose</span>: <a className="py-api-type" href="/api/compose#rigs.compose.part--pose">Pose</a>, <span className="py-api-param">free</span>: <span className="py-api-type">bool</span> | <span className="py-api-type">None</span>, <span className="py-api-param">weld</span>: <a className="py-api-type" href="/api/compose#rigs.compose.part--weld">Weld</a> | <span className="py-api-type">None</span>, <span className="py-api-param">layer</span>: <span className="py-api-type">str</span>)</code></pre>
<div className="py-api-description">

One part after composition: where it is and what holds it.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>path</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>part</code></td><td><code><a className="py-api-type" href="/api/compose#rigs.compose.part--part">Part</a></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>pose</code></td><td><code><a className="py-api-type" href="/api/compose#rigs.compose.part--pose">Pose</a></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>free</code></td><td><code><span className="py-api-type">bool</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>weld</code></td><td><code><a className="py-api-type" href="/api/compose#rigs.compose.part--weld">Weld</a> | <span className="py-api-type">None</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>layer</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="rigs.compose.stage--resolvedpart.path" /><code>path</code></td><td><code><span className="py-api-type">str</span></code></td><td>—</td></tr>
<tr><td><a id="rigs.compose.stage--resolvedpart.part" /><code>part</code></td><td><code><a className="py-api-type" href="/api/compose#rigs.compose.part--part">Part</a></code></td><td>—</td></tr>
<tr><td><a id="rigs.compose.stage--resolvedpart.pose" /><code>pose</code></td><td><code><a className="py-api-type" href="/api/compose#rigs.compose.part--pose">Pose</a></code></td><td>—</td></tr>
<tr><td><a id="rigs.compose.stage--resolvedpart.free" /><code>free</code></td><td><code><span className="py-api-type">bool</span> | <span className="py-api-type">None</span></code></td><td>—</td></tr>
<tr><td><a id="rigs.compose.stage--resolvedpart.weld" /><code>weld</code></td><td><code><a className="py-api-type" href="/api/compose#rigs.compose.part--weld">Weld</a> | <span className="py-api-type">None</span></code></td><td>—</td></tr>
<tr><td><a id="rigs.compose.stage--resolvedpart.layer" /><code>layer</code></td><td><code><span className="py-api-type">str</span></code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="rigs.compose.stage--resolvedstage" />

### `ResolvedStage`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">dataclass</span>
<code className="py-api-name">rigs.compose.stage.ResolvedStage</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/stage.py#L147">Source ↗</a>
</div>
<pre className="py-api-signature"><code>ResolvedStage(<span className="py-api-param">parts</span>: <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <a className="py-api-type" href="/api/compose#rigs.compose.stage--resolvedpart">ResolvedPart</a>], <span className="py-api-param">overrides</span>: <span className="py-api-type">dict</span>[<span className="py-api-type">tuple</span>[<span className="py-api-type">str</span>, <span className="py-api-type">str</span>], <span className="py-api-type">Any</span>], <span className="py-api-param">state</span>: <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, ...]], <span className="py-api-param">opinions</span>: <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">list</span>[<span className="py-api-type">tuple</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]]])</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>parts</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <a className="py-api-type" href="/api/compose#rigs.compose.stage--resolvedpart">ResolvedPart</a>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>overrides</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">tuple</span>[<span className="py-api-type">str</span>, <span className="py-api-type">str</span>], <span className="py-api-type">Any</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>state</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, ...]]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>opinions</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">list</span>[<span className="py-api-type">tuple</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]]]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="rigs.compose.stage--resolvedstage.parts" /><code>parts</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <a className="py-api-type" href="/api/compose#rigs.compose.stage--resolvedpart">ResolvedPart</a>]</code></td><td>—</td></tr>
<tr><td><a id="rigs.compose.stage--resolvedstage.overrides" /><code>overrides</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">tuple</span>[<span className="py-api-type">str</span>, <span className="py-api-type">str</span>], <span className="py-api-type">Any</span>]</code></td><td>—</td></tr>
<tr><td><a id="rigs.compose.stage--resolvedstage.state" /><code>state</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, ...]]</code></td><td>—</td></tr>
<tr><td><a id="rigs.compose.stage--resolvedstage.opinions" /><code>opinions</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">list</span>[<span className="py-api-type">tuple</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]]]</code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="rigs.compose.stage--resolvedstage.order" />

#### `ResolvedStage.order`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.compose.stage.ResolvedStage.order</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/stage.py#L153">Source ↗</a>
</div>
<pre className="py-api-signature"><code>ResolvedStage.order() → <span className="py-api-type">list</span>[<span className="py-api-type">str</span>]</code></pre>
<div className="py-api-description">

Part paths with every weld parent before its child.

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">list</span>[<span className="py-api-type">str</span>]</code></p>

</div>
</section>

<a id="rigs.compose.stage--owner" />

### `owner`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">rigs.compose.stage.owner</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/stage.py#L175">Source ↗</a>
</div>
<pre className="py-api-signature"><code>owner(<span className="py-api-param">body&#95;path</span>: <span className="py-api-type">str</span>, <span className="py-api-param">parts</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]) → <span className="py-api-type">str</span></code></pre>
<div className="py-api-description">

The part path that owns ``body_path`` (longest matching part prefix).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>body&#95;path</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>parts</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">str</span></code></p>

</div>
</section>

<a id="rigs.compose.stage--stage" />

### `Stage`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">rigs.compose.stage.Stage</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/stage.py#L191">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Stage(<span className="py-api-param">layers</span>: <span className="py-api-type">Sequence</span>[<a className="py-api-type" href="/api/compose#rigs.compose.stage--layer">Layer</a>], *, <span className="py-api-param">name</span>: <span className="py-api-type">str</span> = <span className="py-api-default">&#x27;stage&#x27;</span>)</code></pre>
<div className="py-api-description">

An ordered layer stack, strongest first, that compiles to one model.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>layers</code></td><td><code><span className="py-api-type">Sequence</span>[<a className="py-api-type" href="/api/compose#rigs.compose.stage--layer">Layer</a>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>name</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default"> = &#x27;stage&#x27;</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="rigs.compose.stage--stage.__init__" />

#### `Stage.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.compose.stage.Stage.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/stage.py#L194">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Stage.&#95;&#95;init&#95;&#95;(<span className="py-api-param">layers</span>: <span className="py-api-type">Sequence</span>[<a className="py-api-type" href="/api/compose#rigs.compose.stage--layer">Layer</a>], *, <span className="py-api-param">name</span>: <span className="py-api-type">str</span> = <span className="py-api-default">&#x27;stage&#x27;</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>layers</code></td><td><code><span className="py-api-type">Sequence</span>[<a className="py-api-type" href="/api/compose#rigs.compose.stage--layer">Layer</a>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>name</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default"> = &#x27;stage&#x27;</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="rigs.compose.stage--stage.with_layer" />

#### `Stage.with_layer`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.compose.stage.Stage.with&#95;layer</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/stage.py#L201">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Stage.with&#95;layer(<span className="py-api-param">layer</span>: <a className="py-api-type" href="/api/compose#rigs.compose.stage--layer">Layer</a>, <span className="py-api-param">index</span>: <span className="py-api-type">int</span> = <span className="py-api-default">0</span>) → <a className="py-api-type" href="/api/compose#rigs.compose.stage--stage">Stage</a></code></pre>
<div className="py-api-description">

A new stage with ``layer`` inserted (index 0 = strongest).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>layer</code></td><td><code><a className="py-api-type" href="/api/compose#rigs.compose.stage--layer">Layer</a></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>index</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default"> = 0</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><a className="py-api-type" href="/api/compose#rigs.compose.stage--stage">Stage</a></code></p>

</div>
</section>

<a id="rigs.compose.stage--stage.resolve" />

#### `Stage.resolve`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.compose.stage.Stage.resolve</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/stage.py#L209">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Stage.resolve() → <a className="py-api-type" href="/api/compose#rigs.compose.stage--resolvedstage">ResolvedStage</a></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><a className="py-api-type" href="/api/compose#rigs.compose.stage--resolvedstage">ResolvedStage</a></code></p>

</div>
</section>

<a id="rigs.compose.stage--stage.explain" />

#### `Stage.explain`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.compose.stage.Stage.explain</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/stage.py#L277">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Stage.explain(<span className="py-api-param">opinion</span>: <span className="py-api-type">str</span>) → <span className="py-api-type">list</span>[<span className="py-api-type">tuple</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]]</code></pre>
<div className="py-api-description">

Every layer's opinion on one thing, strongest (winning) first.

``opinion`` is ``"placement:<path>"``, ``"weld:<child>"``,
``"override:<path>.<attr>"``, ``"state:<key>"`` or ``"active:<path>"``.
Welds from inside a linkage are not listed; they lose to any layer weld.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>opinion</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">list</span>[<span className="py-api-type">tuple</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]]</code></p>

</div>
</section>

<a id="rigs.compose.stage--stage.compile" />

#### `Stage.compile`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.compose.stage.Stage.compile</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/stage.py#L286">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Stage.compile()</code></pre>
<div className="py-api-description">

Build and compile the MuJoCo model (``rigs.compose.mjcf.build``).

</div>
</section>

<a id="rigs.compose.stage--stage.describe" />

#### `Stage.describe`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.compose.stage.Stage.describe</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/stage.py#L294">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Stage.describe() → <span className="py-api-type">dict</span></code></pre>
<div className="py-api-description">

The composition graph as plain data: layers strongest first, parts by digest.

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span></code></p>

</div>
</section>

<a id="rigs.compose.stage--stage.snapshot" />

#### `Stage.snapshot`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">rigs.compose.stage.Stage.snapshot</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/stage.py#L307">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Stage.snapshot: <span className="py-api-type">str</span></code></pre>
<div className="py-api-description">

Immutable identity of this composition (Ge's "scene snapshot ID").

<p className="py-api-section-label">Type</p>
<p><code><span className="py-api-type">str</span></code></p>

</div>
</section>

<a id="rigs.compose.stage--stage.from_description" />

#### `Stage.from_description`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class method</span>
<code className="py-api-name">rigs.compose.stage.Stage.from&#95;description</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/stage.py#L312">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Stage.from&#95;description(<span className="py-api-param">data</span>: <span className="py-api-type">Mapping</span>, <span className="py-api-param">mjcf</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">str</span>]) → <a className="py-api-type" href="/api/compose#rigs.compose.stage--stage">Stage</a></code></pre>
<div className="py-api-description">

Rebuild a stage from ``describe()``; ``mjcf`` maps part sha256 -&gt; MJCF text.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>data</code></td><td><code><span className="py-api-type">Mapping</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>mjcf</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">str</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><a className="py-api-type" href="/api/compose#rigs.compose.stage--stage">Stage</a></code></p>

</div>
</section>

<a id="rigs.compose.stage--option" />

### `OPTION`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">rigs.compose.stage.OPTION</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/stage.py#L41">Source ↗</a>
</div>
<pre className="py-api-signature"><code>OPTION = &#x27;/&#x27;</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="rigs.compose.stage--public-imports" />

### Public imports

These symbols are available from this module. Their definitions are documented in the linked modules.

- [`IDENTITY`](api-compose.md#rigs.compose.part--identity) — `rigs.compose.part.IDENTITY`
- [`Assembly`](api-compose.md#rigs.compose.part--assembly) — `rigs.compose.part.Assembly`
- [`Linkage`](api-compose.md#rigs.compose.part--linkage) — `rigs.compose.part.Linkage`
- [`Part`](api-compose.md#rigs.compose.part--part) — `rigs.compose.part.Part`
- [`Pose`](api-compose.md#rigs.compose.part--pose) — `rigs.compose.part.Pose`
- [`Weld`](api-compose.md#rigs.compose.part--weld) — `rigs.compose.part.Weld`
- [`as_pose`](api-compose.md#rigs.compose.part--as_pose) — `rigs.compose.part.as_pose`
- [`check_path`](api-compose.md#rigs.compose.part--check_path) — `rigs.compose.part.check_path`
- [`flatten`](api-compose.md#rigs.compose.part--flatten) — `rigs.compose.part.flatten`
<a id="rigs.compose.state" />

## rigs.compose.state

Keyed state: typed arrays by part path, mapped onto one compiled model.

A *key* is a part path plus a state name: ``/robot/arm_left/joints``,
``/robot/hand_left/fingers``, ``/robot/hand_left/root``, ``/objects/mug/pose``.
A *frame* is ``{key: array}``; velocities use ``<key>:vel`` and actuator
commands use ``<part path>/ctrl``. Flat ``qpos`` / ``qvel`` / ``ctrl`` vectors
exist only for one compiled model and are derived from the keys.

Slot kinds and their values:

========  ===========================================  ==========================================
kind      position (``key``)                           velocity (``key:vel``)
========  ===========================================  ==========================================
joints    joint values in group order (rad or m;       joint velocities (ball: 3 angular, body)
          a ball joint is 4 values qw qx qy qz)
free      root pose x y z qw qx qy qz, world frame     vx vy vz (world), wx wy wz (body frame)
mocap     mocap pose x y z qw qx qy qz, world frame    none
fixed     root pose x y z qw qx qy qz (no DoF; only    none
          used to check forward kinematics)
ctrl      actuator commands in actuator order          none
========  ===========================================  ==========================================

The free-joint velocity convention is MuJoCo's, as in ``FreeBodyReset`` of
``robot_harness.usd.runtime``.

<a id="rigs.compose.state--partentry" />

### `PartEntry`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">dataclass</span>
<code className="py-api-name">rigs.compose.state.PartEntry</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/state.py#L62">Source ↗</a>
</div>
<pre className="py-api-signature"><code>PartEntry(<span className="py-api-param">path</span>: <span className="py-api-type">str</span>, <span className="py-api-param">root</span>: <span className="py-api-type">str</span>, <span className="py-api-param">groups</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Sequence</span>[<span className="py-api-type">str</span>]] | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">root&#95;key</span>: <span className="py-api-type">str</span> = <span className="py-api-default">&#x27;root&#x27;</span>)</code></pre>
<div className="py-api-description">

What the state map needs to know about one part of a compiled model.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>path</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>root</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>groups</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Sequence</span>[<span className="py-api-type">str</span>]] | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>root&#95;key</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default"> = &#x27;root&#x27;</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="rigs.compose.state--partentry.path" /><code>path</code></td><td><code><span className="py-api-type">str</span></code></td><td>—</td></tr>
<tr><td><a id="rigs.compose.state--partentry.root" /><code>root</code></td><td><code><span className="py-api-type">str</span></code></td><td>—</td></tr>
<tr><td><a id="rigs.compose.state--partentry.groups" /><code>groups</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Sequence</span>[<span className="py-api-type">str</span>]] | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
<tr><td><a id="rigs.compose.state--partentry.root&#95;key" /><code>root&#95;key</code></td><td><code><span className="py-api-type">str</span> = &#x27;root&#x27;</code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="rigs.compose.state--keyslot" />

### `KeySlot`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">dataclass</span>
<code className="py-api-name">rigs.compose.state.KeySlot</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/state.py#L72">Source ↗</a>
</div>
<pre className="py-api-signature"><code>KeySlot(<span className="py-api-param">key</span>: <span className="py-api-type">str</span>, <span className="py-api-param">kind</span>: <span className="py-api-type">str</span>, <span className="py-api-param">joints</span>: <span className="py-api-type">tuple</span>[<span className="py-api-type">str</span>, ...] = <span className="py-api-default">()</span>, <span className="py-api-param">body</span>: <span className="py-api-type">str</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">actuators</span>: <span className="py-api-type">tuple</span>[<span className="py-api-type">str</span>, ...] = <span className="py-api-default">()</span>, <span className="py-api-param">qpos</span>: <span className="py-api-type">np.ndarray</span> = <span className="py-api-default">field(default&#95;factory=lambda : np.zeros(0, int), repr=False)</span>, <span className="py-api-param">qvel</span>: <span className="py-api-type">np.ndarray</span> = <span className="py-api-default">field(default&#95;factory=lambda : np.zeros(0, int), repr=False)</span>, <span className="py-api-param">ctrl</span>: <span className="py-api-type">np.ndarray</span> = <span className="py-api-default">field(default&#95;factory=lambda : np.zeros(0, int), repr=False)</span>, <span className="py-api-param">mocap</span>: <span className="py-api-type">int</span> = <span className="py-api-default">-1</span>)</code></pre>
<div className="py-api-description">

Where one key lives in a compiled model.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>key</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>kind</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>joints</code></td><td><code><span className="py-api-type">tuple</span>[<span className="py-api-type">str</span>, ...]</code><br /><span className="py-api-default"> = ()</span></td><td>—</td></tr>
<tr><td><code>body</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>actuators</code></td><td><code><span className="py-api-type">tuple</span>[<span className="py-api-type">str</span>, ...]</code><br /><span className="py-api-default"> = ()</span></td><td>—</td></tr>
<tr><td><code>qpos</code></td><td><code><span className="py-api-type">np.ndarray</span></code><br /><span className="py-api-default"> = field(default&#95;factory=lambda : np.zeros(0, int), repr=False)</span></td><td>—</td></tr>
<tr><td><code>qvel</code></td><td><code><span className="py-api-type">np.ndarray</span></code><br /><span className="py-api-default"> = field(default&#95;factory=lambda : np.zeros(0, int), repr=False)</span></td><td>—</td></tr>
<tr><td><code>ctrl</code></td><td><code><span className="py-api-type">np.ndarray</span></code><br /><span className="py-api-default"> = field(default&#95;factory=lambda : np.zeros(0, int), repr=False)</span></td><td>—</td></tr>
<tr><td><code>mocap</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default"> = -1</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="rigs.compose.state--keyslot.key" /><code>key</code></td><td><code><span className="py-api-type">str</span></code></td><td>—</td></tr>
<tr><td><a id="rigs.compose.state--keyslot.kind" /><code>kind</code></td><td><code><span className="py-api-type">str</span></code></td><td>—</td></tr>
<tr><td><a id="rigs.compose.state--keyslot.joints" /><code>joints</code></td><td><code><span className="py-api-type">tuple</span>[<span className="py-api-type">str</span>, ...] = ()</code></td><td>—</td></tr>
<tr><td><a id="rigs.compose.state--keyslot.body" /><code>body</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
<tr><td><a id="rigs.compose.state--keyslot.actuators" /><code>actuators</code></td><td><code><span className="py-api-type">tuple</span>[<span className="py-api-type">str</span>, ...] = ()</code></td><td>—</td></tr>
<tr><td><a id="rigs.compose.state--keyslot.qpos" /><code>qpos</code></td><td><code><span className="py-api-type">np.ndarray</span> = field(default&#95;factory=lambda : np.zeros(0, int), repr=False)</code></td><td>—</td></tr>
<tr><td><a id="rigs.compose.state--keyslot.qvel" /><code>qvel</code></td><td><code><span className="py-api-type">np.ndarray</span> = field(default&#95;factory=lambda : np.zeros(0, int), repr=False)</code></td><td>—</td></tr>
<tr><td><a id="rigs.compose.state--keyslot.ctrl" /><code>ctrl</code></td><td><code><span className="py-api-type">np.ndarray</span> = field(default&#95;factory=lambda : np.zeros(0, int), repr=False)</code></td><td>—</td></tr>
<tr><td><a id="rigs.compose.state--keyslot.mocap" /><code>mocap</code></td><td><code><span className="py-api-type">int</span> = -1</code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="rigs.compose.state--keyslot.size" />

#### `KeySlot.size`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">rigs.compose.state.KeySlot.size</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/state.py#L86">Source ↗</a>
</div>
<pre className="py-api-signature"><code>KeySlot.size: <span className="py-api-type">int</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><span className="py-api-type">int</span></code></p>

</div>
</section>

<a id="rigs.compose.state--keyslot.velocity_size" />

#### `KeySlot.velocity_size`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">rigs.compose.state.KeySlot.velocity&#95;size</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/state.py#L94">Source ↗</a>
</div>
<pre className="py-api-signature"><code>KeySlot.velocity&#95;size: <span className="py-api-type">int</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><span className="py-api-type">int</span></code></p>

</div>
</section>

<a id="rigs.compose.state--keyslot.describe" />

#### `KeySlot.describe`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.compose.state.KeySlot.describe</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/state.py#L97">Source ↗</a>
</div>
<pre className="py-api-signature"><code>KeySlot.describe() → <span className="py-api-type">dict</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span></code></p>

</div>
</section>

<a id="rigs.compose.state--statemap" />

### `StateMap`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">rigs.compose.state.StateMap</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/state.py#L120">Source ↗</a>
</div>
<pre className="py-api-signature"><code>StateMap(<span className="py-api-param">model</span>: <span className="py-api-type">mujoco.MjModel</span>, <span className="py-api-param">slots</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <a className="py-api-type" href="/api/compose#rigs.compose.state--keyslot">KeySlot</a>])</code></pre>
<div className="py-api-description">

Key -&gt; slot table for one compiled model; reads and writes frames.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>model</code></td><td><code><span className="py-api-type">mujoco.MjModel</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>slots</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <a className="py-api-type" href="/api/compose#rigs.compose.state--keyslot">KeySlot</a>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="rigs.compose.state--statemap.__init__" />

#### `StateMap.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.compose.state.StateMap.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/state.py#L123">Source ↗</a>
</div>
<pre className="py-api-signature"><code>StateMap.&#95;&#95;init&#95;&#95;(<span className="py-api-param">model</span>: <span className="py-api-type">mujoco.MjModel</span>, <span className="py-api-param">slots</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <a className="py-api-type" href="/api/compose#rigs.compose.state--keyslot">KeySlot</a>])</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>model</code></td><td><code><span className="py-api-type">mujoco.MjModel</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>slots</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <a className="py-api-type" href="/api/compose#rigs.compose.state--keyslot">KeySlot</a>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="rigs.compose.state--statemap.build" />

#### `StateMap.build`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class method</span>
<code className="py-api-name">rigs.compose.state.StateMap.build</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/state.py#L130">Source ↗</a>
</div>
<pre className="py-api-signature"><code>StateMap.build(<span className="py-api-param">model</span>: <span className="py-api-type">mujoco.MjModel</span>, <span className="py-api-param">entries</span>: <span className="py-api-type">Sequence</span>[<a className="py-api-type" href="/api/compose#rigs.compose.state--partentry">PartEntry</a>]) → <a className="py-api-type" href="/api/compose#rigs.compose.state--statemap">StateMap</a></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>model</code></td><td><code><span className="py-api-type">mujoco.MjModel</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>entries</code></td><td><code><span className="py-api-type">Sequence</span>[<a className="py-api-type" href="/api/compose#rigs.compose.state--partentry">PartEntry</a>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><a className="py-api-type" href="/api/compose#rigs.compose.state--statemap">StateMap</a></code></p>

</div>
</section>

<a id="rigs.compose.state--statemap.from_description" />

#### `StateMap.from_description`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class method</span>
<code className="py-api-name">rigs.compose.state.StateMap.from&#95;description</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/state.py#L229">Source ↗</a>
</div>
<pre className="py-api-signature"><code>StateMap.from&#95;description(<span className="py-api-param">model</span>: <span className="py-api-type">mujoco.MjModel</span>, <span className="py-api-param">data</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Mapping</span>]) → <a className="py-api-type" href="/api/compose#rigs.compose.state--statemap">StateMap</a></code></pre>
<div className="py-api-description">

Rebind a ``describe()`` table to ``model`` by element names.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>model</code></td><td><code><span className="py-api-type">mujoco.MjModel</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>data</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Mapping</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><a className="py-api-type" href="/api/compose#rigs.compose.state--statemap">StateMap</a></code></p>

</div>
</section>

<a id="rigs.compose.state--statemap.describe" />

#### `StateMap.describe`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.compose.state.StateMap.describe</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/state.py#L245">Source ↗</a>
</div>
<pre className="py-api-signature"><code>StateMap.describe() → <span className="py-api-type">dict</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span></code></p>

</div>
</section>

<a id="rigs.compose.state--statemap.keys" />

#### `StateMap.keys`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.compose.state.StateMap.keys</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/state.py#L250">Source ↗</a>
</div>
<pre className="py-api-signature"><code>StateMap.keys(<span className="py-api-param">&#42;kinds</span>: <span className="py-api-type">str</span>) → <span className="py-api-type">list</span>[<span className="py-api-type">str</span>]</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>&#42;kinds</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">variadic</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">list</span>[<span className="py-api-type">str</span>]</code></p>

</div>
</section>

<a id="rigs.compose.state--statemap.read" />

#### `StateMap.read`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.compose.state.StateMap.read</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/state.py#L262">Source ↗</a>
</div>
<pre className="py-api-signature"><code>StateMap.read(<span className="py-api-param">data</span>: <span className="py-api-type">mujoco.MjData</span>, *, <span className="py-api-param">velocities</span>: <span className="py-api-type">bool</span> = <span className="py-api-default">True</span>, <span className="py-api-param">ctrl</span>: <span className="py-api-type">bool</span> = <span className="py-api-default">True</span>) → <span className="py-api-type">dict</span></code></pre>
<div className="py-api-description">

The current keyed state of ``data`` (float64 copies).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>data</code></td><td><code><span className="py-api-type">mujoco.MjData</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>velocities</code></td><td><code><span className="py-api-type">bool</span></code><br /><span className="py-api-default"> = True</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>ctrl</code></td><td><code><span className="py-api-type">bool</span></code><br /><span className="py-api-default"> = True</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span></code></p>

</div>
</section>

<a id="rigs.compose.state--statemap.write_key" />

#### `StateMap.write_key`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.compose.state.StateMap.write&#95;key</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/state.py#L278">Source ↗</a>
</div>
<pre className="py-api-signature"><code>StateMap.write&#95;key(<span className="py-api-param">data</span>: <span className="py-api-type">mujoco.MjData</span>, <span className="py-api-param">key</span>: <span className="py-api-type">str</span>, <span className="py-api-param">value</span>, <span className="py-api-param">velocity</span> = <span className="py-api-default">None</span>) → <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>data</code></td><td><code><span className="py-api-type">mujoco.MjData</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>key</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>value</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>velocity</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="rigs.compose.state--statemap.write" />

#### `StateMap.write`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.compose.state.StateMap.write</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/state.py#L298">Source ↗</a>
</div>
<pre className="py-api-signature"><code>StateMap.write(<span className="py-api-param">data</span>: <span className="py-api-type">mujoco.MjData</span>, <span className="py-api-param">frame</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">np.ndarray</span>], *, <span className="py-api-param">strict</span>: <span className="py-api-type">bool</span> = <span className="py-api-default">True</span>)</code></pre>
<div className="py-api-description">

Write every key of ``frame`` that this map can set; ``strict`` rejects the rest.

Does not call ``mj_forward``; ``StateLoader.apply`` does, and reports.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>data</code></td><td><code><span className="py-api-type">mujoco.MjData</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>frame</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">np.ndarray</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>strict</code></td><td><code><span className="py-api-type">bool</span></code><br /><span className="py-api-default"> = True</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="rigs.compose.state--statemap.flat" />

#### `StateMap.flat`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.compose.state.StateMap.flat</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/state.py#L313">Source ↗</a>
</div>
<pre className="py-api-signature"><code>StateMap.flat(<span className="py-api-param">frame</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">np.ndarray</span>], <span className="py-api-param">data</span>: <span className="py-api-type">mujoco.MjData</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

Derived flat ``(qpos, qvel, ctrl)`` for this model only; unset entries keep defaults.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>frame</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">np.ndarray</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>data</code></td><td><code><span className="py-api-type">mujoco.MjData</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="rigs.compose.state--statemap.from_flat" />

#### `StateMap.from_flat`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.compose.state.StateMap.from&#95;flat</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/state.py#L322">Source ↗</a>
</div>
<pre className="py-api-signature"><code>StateMap.from&#95;flat(<span className="py-api-param">qpos</span> = <span className="py-api-default">None</span>, <span className="py-api-param">qvel</span> = <span className="py-api-default">None</span>, <span className="py-api-param">ctrl</span> = <span className="py-api-default">None</span>, <span className="py-api-param">mocap&#95;pos</span> = <span className="py-api-default">None</span>, <span className="py-api-param">mocap&#95;quat</span> = <span className="py-api-default">None</span>) → <span className="py-api-type">dict</span></code></pre>
<div className="py-api-description">

Keyed frame from flat vectors of this model (for importers).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>qpos</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>qvel</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>ctrl</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>mocap&#95;pos</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>mocap&#95;quat</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span></code></p>

</div>
</section>

<a id="rigs.compose.state--vel" />

### `VEL`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">rigs.compose.state.VEL</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/state.py#L35">Source ↗</a>
</div>
<pre className="py-api-signature"><code>VEL = &#x27;:vel&#x27;</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="rigs.compose.state--state_kinds" />

### `STATE_KINDS`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">rigs.compose.state.STATE&#95;KINDS</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/state.py#L37">Source ↗</a>
</div>
<pre className="py-api-signature"><code>STATE&#95;KINDS = (&#x27;joints&#x27;, &#x27;free&#x27;, &#x27;mocap&#x27;)</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="rigs.compose.state--conventions" />

### `CONVENTIONS`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">rigs.compose.state.CONVENTIONS</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/compose/state.py#L39">Source ↗</a>
</div>
<pre className="py-api-signature"><code>CONVENTIONS = &#123;&#x27;joints&#x27;: &#x27;joint values in group order; hinge rad, slide m, ball qw qx qy qz&#x27;, &#x27;free&#x27;: &#x27;x y z qw qx qy qz world; vel vx vy vz world, wx wy wz body&#x27;, &#x27;mocap&#x27;: &#x27;x y z qw qx qy qz world&#x27;, &#x27;fixed&#x27;: &#x27;x y z qw qx qy qz world; no DoF, forward-kinematics check only&#x27;, &#x27;ctrl&#x27;: &#x27;actuator commands in actuator order&#x27;&#125;</code></pre>
<div className="py-api-description">

</div>
</section>
