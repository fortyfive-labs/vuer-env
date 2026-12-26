import "../autodoc.css"

# Recording

Record, save and play back keyed state.

## API index

| Name | Kind | Defined in |
| --- | --- | --- |
| [`ImportReport`](api-record.md#rigs.record.lucidxr--importreport) | class | `rigs.record.lucidxr` |
| [`load_frames`](api-record.md#rigs.record.lucidxr--load_frames) | function | `rigs.record.lucidxr` |
| [`lucidxr_entries`](api-record.md#rigs.record.lucidxr--lucidxr_entries) | function | `rigs.record.lucidxr` |
| [`import_lucidxr`](api-record.md#rigs.record.lucidxr--import_lucidxr) | function | `rigs.record.lucidxr` |
| [`TIME_KEYS`](api-record.md#rigs.record.lucidxr--time_keys) | attribute | `rigs.record.lucidxr` |
| [`NOT_IMPORTED`](api-record.md#rigs.record.lucidxr--not_imported) | attribute | `rigs.record.lucidxr` |
| [`Playback`](api-record.md#rigs.record.playback--playback) | class | `rigs.record.playback` |
| [`Recorder`](api-record.md#rigs.record.recording--recorder) | class | `rigs.record.recording` |
| [`Recording`](api-record.md#rigs.record.recording--recording) | class | `rigs.record.recording` |
| [`FORMAT`](api-record.md#rigs.record.recording--format) | attribute | `rigs.record.recording` |
| [`DATA_FILE`](api-record.md#rigs.record.recording--data_file) | attribute | `rigs.record.recording` |
| [`SIDECAR`](api-record.md#rigs.record.recording--sidecar) | attribute | `rigs.record.recording` |
| [`MODEL_FILE`](api-record.md#rigs.record.recording--model_file) | attribute | `rigs.record.recording` |
| [`PARTS_DIR`](api-record.md#rigs.record.recording--parts_dir) | attribute | `rigs.record.recording` |
| [`TIME`](api-record.md#rigs.record.recording--time) | attribute | `rigs.record.recording` |
| [`ALIGNMENT`](api-record.md#rigs.record.recording--alignment) | attribute | `rigs.record.recording` |
| [`LAYOUT`](api-record.md#rigs.record.recording--layout) | attribute | `rigs.record.recording` |

<a id="rigs.record" />

## rigs.record

Demonstration recording, state reload and playback on composed stages.

A recording is a time-sampled state layer of one composed stage (like USD
time samples). It is a directory::

```python
episode.parquet    one row per frame
composition.yaml   composition graph, model digest, key table, column table
model.xml          the composed MJCF the frames were recorded on
parts/<sha256>.xml MJCF of every part, so the stage can be rebuilt
```

``episode.parquet`` columns: ``time`` (float64 seconds), then one
``fixed_size_list<float32>[n]`` column per key: ``<key>`` positions (for
example ``/robot/arm_left/joints``), ``<key>:vel`` velocities, ``<part>/ctrl``
actuator commands. No flat qpos is stored; ``StateMap.flat`` derives it for one
model. Pose data is never written as JSON. The schema metadata repeats the
format, model digest and stage snapshot.

``composition.yaml`` fields: ``format`` (``rigs.recording/1``), ``created``,
``data`` (file, rows, time column, layout, row/ctrl alignment), ``model``
(file, sha256, MuJoCo version, timestep, nq/nv/nu/nmocap), ``composition``
(stage snapshot, name, layers strongest first with placements, welds,
overrides, active flags and authored state; parts by sha256 with their saved
file), ``keys`` (kind, sizes, joint/body/actuator names, convention per key),
``columns`` (key, quantity, size, dtype per column) and ``metadata``.

<a id="rigs.record--public-imports" />

### Public imports

These symbols are available from this module. Their definitions are documented in the linked modules.

- [`ImportReport`](api-record.md#rigs.record.lucidxr--importreport) — `rigs.record.lucidxr.ImportReport`
- [`import_lucidxr`](api-record.md#rigs.record.lucidxr--import_lucidxr) — `rigs.record.lucidxr.import_lucidxr`
- [`load_frames`](api-record.md#rigs.record.lucidxr--load_frames) — `rigs.record.lucidxr.load_frames`
- [`Playback`](api-record.md#rigs.record.playback--playback) — `rigs.record.playback.Playback`
- [`FORMAT`](api-record.md#rigs.record.recording--format) — `rigs.record.recording.FORMAT`
- [`Recorder`](api-record.md#rigs.record.recording--recorder) — `rigs.record.recording.Recorder`
- [`Recording`](api-record.md#rigs.record.recording--recording) — `rigs.record.recording.Recording`
<a id="rigs.record.lucidxr" />

## rigs.record.lucidxr

Import lucidxr demonstrations (``frames/ep_*.pkl`` + exported MJCF) into keyed recordings.

lucidxr's ``vuer_mujoco/scripts/collect_demo.py`` saves each episode with
ml-logger ``save_pkl`` as a list of frame dicts of flat positional arrays
(``mocap_pos mocap_quat qpos qvel site_xpos site_xmat ctrl sensordata``), and
``build_fn`` exports the scene to ``<name>_export/<name>.mjcf.xml``. This module
converts both into the keyed format of ``rigs.record``.

Best effort, with these limits:

* The exported XML is one flat model, not a composition. Keys come from a
  *partition*: ``{key path: world-child body name}``, for example
  ``{"/robot/arm": "ur5e_base", "/objects/mug": "mug"}``. Every other
  world-child body with joints or a mocap becomes ``/<body name>``.
  Unnamed bodies, joints and actuators get generated names
  (``body_<i>``, ``joint_<i>``, ``actuator_<i>``) in spec order.
* A frame whose ``qpos``/``qvel``/``ctrl``/mocap sizes do not match the XML is
  rejected and reported; lucidxr's ``set_mujoco_data(strict=False)`` would
  have truncated it silently. The XML must be the one the episode used; the
  importer cannot verify that beyond the sizes. Its sha256 is recorded.
* Frames carry no timestamps in the inspected code. ``time``, ``ts`` or
  ``timestamp`` are used when present; otherwise ``index / fps`` with the
  vuer MuJoCo component's ``fps=50``. ``collect_demo`` already dropped the
  first ``clip_head`` (10) frames, so time 0 is not the reset.
* ``site_xpos``, ``site_xmat`` and ``sensordata`` are derived by
  ``mj_forward`` and are not imported; ``camera_matrix`` is not imported.
* The recorded ``ctrl`` is the browser's command at that frame; whether it was
  applied before or after the state sample is not known, and the browser's
  physics rate is not the XML timestep, so re-simulation is approximate.
* Pickle files execute code when loaded. Only import files you trust.

<a id="rigs.record.lucidxr--importreport" />

### `ImportReport`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">dataclass</span>
<code className="py-api-name">rigs.record.lucidxr.ImportReport</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/record/lucidxr.py#L54">Source ↗</a>
</div>
<pre className="py-api-signature"><code>ImportReport(<span className="py-api-param">frames&#95;in</span>: <span className="py-api-type">int</span> = <span className="py-api-default">0</span>, <span className="py-api-param">frames&#95;written</span>: <span className="py-api-type">int</span> = <span className="py-api-default">0</span>, <span className="py-api-param">rejected</span>: <span className="py-api-type">list</span>[<span className="py-api-type">tuple</span>[<span className="py-api-type">int</span>, <span className="py-api-type">str</span>]] = <span className="py-api-default">field(default&#95;factory=list)</span>, <span className="py-api-param">time&#95;source</span>: <span className="py-api-type">str</span> = <span className="py-api-default">&#x27;&#x27;</span>, <span className="py-api-param">not&#95;imported</span>: <span className="py-api-type">list</span>[<span className="py-api-type">str</span>] = <span className="py-api-default">field(default&#95;factory=list)</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>frames&#95;in</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default"> = 0</span></td><td>—</td></tr>
<tr><td><code>frames&#95;written</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default"> = 0</span></td><td>—</td></tr>
<tr><td><code>rejected</code></td><td><code><span className="py-api-type">list</span>[<span className="py-api-type">tuple</span>[<span className="py-api-type">int</span>, <span className="py-api-type">str</span>]]</code><br /><span className="py-api-default"> = field(default&#95;factory=list)</span></td><td>—</td></tr>
<tr><td><code>time&#95;source</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default"> = &#x27;&#x27;</span></td><td>—</td></tr>
<tr><td><code>not&#95;imported</code></td><td><code><span className="py-api-type">list</span>[<span className="py-api-type">str</span>]</code><br /><span className="py-api-default"> = field(default&#95;factory=list)</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="rigs.record.lucidxr--importreport.frames&#95;in" /><code>frames&#95;in</code></td><td><code><span className="py-api-type">int</span> = 0</code></td><td>—</td></tr>
<tr><td><a id="rigs.record.lucidxr--importreport.frames&#95;written" /><code>frames&#95;written</code></td><td><code><span className="py-api-type">int</span> = 0</code></td><td>—</td></tr>
<tr><td><a id="rigs.record.lucidxr--importreport.rejected" /><code>rejected</code></td><td><code><span className="py-api-type">list</span>[<span className="py-api-type">tuple</span>[<span className="py-api-type">int</span>, <span className="py-api-type">str</span>]] = field(default&#95;factory=list)</code></td><td>—</td></tr>
<tr><td><a id="rigs.record.lucidxr--importreport.time&#95;source" /><code>time&#95;source</code></td><td><code><span className="py-api-type">str</span> = &#x27;&#x27;</code></td><td>—</td></tr>
<tr><td><a id="rigs.record.lucidxr--importreport.not&#95;imported" /><code>not&#95;imported</code></td><td><code><span className="py-api-type">list</span>[<span className="py-api-type">str</span>] = field(default&#95;factory=list)</code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="rigs.record.lucidxr--load_frames" />

### `load_frames`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">rigs.record.lucidxr.load&#95;frames</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/record/lucidxr.py#L62">Source ↗</a>
</div>
<pre className="py-api-signature"><code>load&#95;frames(<span className="py-api-param">path</span>: <span className="py-api-type">str</span> | <span className="py-api-type">Path</span>) → <span className="py-api-type">list</span>[<span className="py-api-type">dict</span>]</code></pre>
<div className="py-api-description">

Read an ml-logger pkl: concatenated pickles; the first holds the frame list.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>path</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">Path</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">list</span>[<span className="py-api-type">dict</span>]</code></p>

</div>
</section>

<a id="rigs.record.lucidxr--lucidxr_entries" />

### `lucidxr_entries`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">rigs.record.lucidxr.lucidxr&#95;entries</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/record/lucidxr.py#L88">Source ↗</a>
</div>
<pre className="py-api-signature"><code>lucidxr&#95;entries(<span className="py-api-param">model</span>: <span className="py-api-type">mujoco.MjModel</span>, <span className="py-api-param">partition</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">str</span>] | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>) → <span className="py-api-type">list</span>[<a className="py-api-type" href="/api/compose#rigs.compose.state--partentry">PartEntry</a>]</code></pre>
<div className="py-api-description">

Partition a flat model into keyed parts by world-child bodies.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>model</code></td><td><code><span className="py-api-type">mujoco.MjModel</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>partition</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">str</span>] | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">list</span>[<a className="py-api-type" href="/api/compose#rigs.compose.state--partentry">PartEntry</a>]</code></p>

</div>
</section>

<a id="rigs.record.lucidxr--import_lucidxr" />

### `import_lucidxr`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">rigs.record.lucidxr.import&#95;lucidxr</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/record/lucidxr.py#L123">Source ↗</a>
</div>
<pre className="py-api-signature"><code>import&#95;lucidxr(<span className="py-api-param">frames</span>: <span className="py-api-type">str</span> | <span className="py-api-type">Path</span> | <span className="py-api-type">Sequence</span>[<span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]], <span className="py-api-param">xml</span>: <span className="py-api-type">str</span> | <span className="py-api-type">Path</span>, <span className="py-api-param">out</span>: <span className="py-api-type">str</span> | <span className="py-api-type">Path</span>, *, <span className="py-api-param">partition</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">str</span>] | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">fps</span>: <span className="py-api-type">float</span> = <span className="py-api-default">50.0</span>, <span className="py-api-param">dtype</span> = <span className="py-api-default">np.float32</span>) → <span className="py-api-type">tuple</span>[<a className="py-api-type" href="/api/record#rigs.record.recording--recording">Recording</a>, <a className="py-api-type" href="/api/record#rigs.record.lucidxr--importreport">ImportReport</a>]</code></pre>
<div className="py-api-description">

Convert one lucidxr episode into a keyed recording saved at ``out``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>frames</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">Path</span> | <span className="py-api-type">Sequence</span>[<span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>xml</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">Path</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>out</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">Path</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>partition</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">str</span>] | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>fps</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = 50.0</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>dtype</code></td><td><code>—</code><br /><span className="py-api-default"> = np.float32</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">tuple</span>[<a className="py-api-type" href="/api/record#rigs.record.recording--recording">Recording</a>, <a className="py-api-type" href="/api/record#rigs.record.lucidxr--importreport">ImportReport</a>]</code></p>

</div>
</section>

<a id="rigs.record.lucidxr--time_keys" />

### `TIME_KEYS`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">rigs.record.lucidxr.TIME&#95;KEYS</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/record/lucidxr.py#L49">Source ↗</a>
</div>
<pre className="py-api-signature"><code>TIME&#95;KEYS = (&#x27;time&#x27;, &#x27;ts&#x27;, &#x27;timestamp&#x27;)</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="rigs.record.lucidxr--not_imported" />

### `NOT_IMPORTED`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">rigs.record.lucidxr.NOT&#95;IMPORTED</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/record/lucidxr.py#L50">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NOT&#95;IMPORTED = (&#x27;site&#95;xpos&#x27;, &#x27;site&#95;xmat&#x27;, &#x27;sensordata&#x27;, &#x27;camera&#95;matrix&#x27;)</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="rigs.record.lucidxr--public-imports" />

### Public imports

These symbols are available from this module. Their definitions are documented in the linked modules.

- [`CompiledStage`](api-compose.md#rigs.compose.mjcf--compiledstage) — `rigs.compose.mjcf.CompiledStage`
- [`PartEntry`](api-compose.md#rigs.compose.state--partentry) — `rigs.compose.state.PartEntry`
- [`Recorder`](api-record.md#rigs.record.recording--recorder) — `rigs.record.recording.Recorder`
- [`Recording`](api-record.md#rigs.record.recording--recording) — `rigs.record.recording.Recording`
<a id="rigs.record.playback" />

## rigs.record.playback

Playback of a recording: kinematic replay and re-simulation from recorded actions.

<a id="rigs.record.playback--playback" />

### `Playback`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">rigs.record.playback.Playback</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/record/playback.py#L15">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Playback(<span className="py-api-param">recording</span>: <a className="py-api-type" href="/api/record#rigs.record.recording--recording">Recording</a>, <span className="py-api-param">target</span>: <a className="py-api-type" href="/api/compose#rigs.compose.mjcf--compiledstage">CompiledStage</a> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

Replay a recording on its own model or on another composition.

``target`` defaults to the recording's own model. On another composition,
keys map by name and missing roots come from forward kinematics of the
recording's model (see ``StateLoader``).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>recording</code></td><td><code><a className="py-api-type" href="/api/record#rigs.record.recording--recording">Recording</a></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>target</code></td><td><code><a className="py-api-type" href="/api/compose#rigs.compose.mjcf--compiledstage">CompiledStage</a> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="rigs.record.playback--playback.__init__" />

#### `Playback.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.record.playback.Playback.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/record/playback.py#L23">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Playback.&#95;&#95;init&#95;&#95;(<span className="py-api-param">recording</span>: <a className="py-api-type" href="/api/record#rigs.record.recording--recording">Recording</a>, <span className="py-api-param">target</span>: <a className="py-api-type" href="/api/compose#rigs.compose.mjcf--compiledstage">CompiledStage</a> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>recording</code></td><td><code><a className="py-api-type" href="/api/record#rigs.record.recording--recording">Recording</a></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>target</code></td><td><code><a className="py-api-type" href="/api/compose#rigs.compose.mjcf--compiledstage">CompiledStage</a> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="rigs.record.playback--playback.apply" />

#### `Playback.apply`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.record.playback.Playback.apply</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/record/playback.py#L29">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Playback.apply(<span className="py-api-param">index</span>: <span className="py-api-type">int</span>, *, <span className="py-api-param">ctrl</span>: <span className="py-api-type">bool</span> = <span className="py-api-default">True</span>) → <a className="py-api-type" href="/api/compose#rigs.compose.loader--loadreport">LoadReport</a></code></pre>
<div className="py-api-description">

Load frame ``index`` (positions, recorded velocities, ctrl) and run ``mj_forward``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>index</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>ctrl</code></td><td><code><span className="py-api-type">bool</span></code><br /><span className="py-api-default"> = True</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><a className="py-api-type" href="/api/compose#rigs.compose.loader--loadreport">LoadReport</a></code></p>

</div>
</section>

<a id="rigs.record.playback--playback.kinematic" />

#### `Playback.kinematic`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.record.playback.Playback.kinematic</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/record/playback.py#L35">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Playback.kinematic() → <span className="py-api-type">Iterator</span>[<span className="py-api-type">tuple</span>[<span className="py-api-type">int</span>, <a className="py-api-type" href="/api/compose#rigs.compose.loader--loadreport">LoadReport</a>]]</code></pre>
<div className="py-api-description">

Set every frame in turn with its recorded velocities (not zeroed, unlike lucidxr).

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">Iterator</span>[<span className="py-api-type">tuple</span>[<span className="py-api-type">int</span>, <a className="py-api-type" href="/api/compose#rigs.compose.loader--loadreport">LoadReport</a>]]</code></p>

</div>
</section>

<a id="rigs.record.playback--playback.resimulate" />

#### `Playback.resimulate`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.record.playback.Playback.resimulate</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/record/playback.py#L40">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Playback.resimulate(*, <span className="py-api-param">start</span>: <span className="py-api-type">int</span> = <span className="py-api-default">0</span>, <span className="py-api-param">stop</span>: <span className="py-api-type">int</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>) → <span className="py-api-type">Iterator</span>[<span className="py-api-type">tuple</span>[<span className="py-api-type">int</span>, <span className="py-api-type">dict</span>]]</code></pre>
<div className="py-api-description">

Start from frame ``start`` and step physics with the recorded ctrl.

Between rows i and i+1 the ctrl of row i is held for
``round((t[i+1] - t[i]) / timestep)`` physics steps. Yields
``(i + 1, keyed state)`` after each interval. Actuator activations
(``act``) and warm-start buffers are not recorded, so stateful actuators
and solver warm starts can make the replay drift.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>start</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default"> = 0</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>stop</code></td><td><code><span className="py-api-type">int</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">Iterator</span>[<span className="py-api-type">tuple</span>[<span className="py-api-type">int</span>, <span className="py-api-type">dict</span>]]</code></p>

</div>
</section>

<a id="rigs.record.playback--public-imports" />

### Public imports

These symbols are available from this module. Their definitions are documented in the linked modules.

- [`LoadReport`](api-compose.md#rigs.compose.loader--loadreport) — `rigs.compose.loader.LoadReport`
- [`StateLoader`](api-compose.md#rigs.compose.loader--stateloader) — `rigs.compose.loader.StateLoader`
- [`CompiledStage`](api-compose.md#rigs.compose.mjcf--compiledstage) — `rigs.compose.mjcf.CompiledStage`
- [`Recording`](api-record.md#rigs.record.recording--recording) — `rigs.record.recording.Recording`
<a id="rigs.record.recording" />

## rigs.record.recording

Write and read demonstration recordings: Parquet frames + a YAML composition sidecar.

<a id="rigs.record.recording--recorder" />

### `Recorder`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">rigs.record.recording.Recorder</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/record/recording.py#L53">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Recorder(<span className="py-api-param">compiled</span>: <a className="py-api-type" href="/api/compose#rigs.compose.mjcf--compiledstage">CompiledStage</a>, *, <span className="py-api-param">dtype</span> = <span className="py-api-default">np.float32</span>, <span className="py-api-param">velocities</span>: <span className="py-api-type">bool</span> = <span className="py-api-default">True</span>, <span className="py-api-param">ctrl</span>: <span className="py-api-type">bool</span> = <span className="py-api-default">True</span>, <span className="py-api-param">metadata</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>] | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

Accumulate keyed frames of one compiled stage and save them as a recording.

``record()`` reads ``compiled.data``; ``add(frame, time)`` takes a frame
that is already keyed (importers). Every frame must have the same columns.
``dtype`` is float32 by default; pass ``np.float64`` for bit-exact state.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>compiled</code></td><td><code><a className="py-api-type" href="/api/compose#rigs.compose.mjcf--compiledstage">CompiledStage</a></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>dtype</code></td><td><code>—</code><br /><span className="py-api-default"> = np.float32</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>velocities</code></td><td><code><span className="py-api-type">bool</span></code><br /><span className="py-api-default"> = True</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>ctrl</code></td><td><code><span className="py-api-type">bool</span></code><br /><span className="py-api-default"> = True</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>metadata</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>] | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="rigs.record.recording--recorder.__init__" />

#### `Recorder.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.record.recording.Recorder.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/record/recording.py#L61">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Recorder.&#95;&#95;init&#95;&#95;(<span className="py-api-param">compiled</span>: <a className="py-api-type" href="/api/compose#rigs.compose.mjcf--compiledstage">CompiledStage</a>, *, <span className="py-api-param">dtype</span> = <span className="py-api-default">np.float32</span>, <span className="py-api-param">velocities</span>: <span className="py-api-type">bool</span> = <span className="py-api-default">True</span>, <span className="py-api-param">ctrl</span>: <span className="py-api-type">bool</span> = <span className="py-api-default">True</span>, <span className="py-api-param">metadata</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>] | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>compiled</code></td><td><code><a className="py-api-type" href="/api/compose#rigs.compose.mjcf--compiledstage">CompiledStage</a></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>dtype</code></td><td><code>—</code><br /><span className="py-api-default"> = np.float32</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>velocities</code></td><td><code><span className="py-api-type">bool</span></code><br /><span className="py-api-default"> = True</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>ctrl</code></td><td><code><span className="py-api-type">bool</span></code><br /><span className="py-api-default"> = True</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>metadata</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>] | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="rigs.record.recording--recorder.record" />

#### `Recorder.record`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.record.recording.Recorder.record</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/record/recording.py#L82">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Recorder.record(<span className="py-api-param">time</span>: <span className="py-api-type">float</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">extra</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>] | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>) → <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>time</code></td><td><code><span className="py-api-type">float</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>extra</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>] | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="rigs.record.recording--recorder.add" />

#### `Recorder.add`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.record.recording.Recorder.add</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/record/recording.py#L87">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Recorder.add(<span className="py-api-param">frame</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>], <span className="py-api-param">time</span>: <span className="py-api-type">float</span>) → <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>frame</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>time</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="rigs.record.recording--recorder.table" />

#### `Recorder.table`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.record.recording.Recorder.table</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/record/recording.py#L104">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Recorder.table() → <span className="py-api-type">pa.Table</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">pa.Table</span></code></p>

</div>
</section>

<a id="rigs.record.recording--recorder.sidecar" />

#### `Recorder.sidecar`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.record.recording.Recorder.sidecar</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/record/recording.py#L118">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Recorder.sidecar() → <span className="py-api-type">dict</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span></code></p>

</div>
</section>

<a id="rigs.record.recording--recorder.save" />

#### `Recorder.save`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.record.recording.Recorder.save</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/record/recording.py#L163">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Recorder.save(<span className="py-api-param">directory</span>: <span className="py-api-type">str</span> | <span className="py-api-type">Path</span>) → <span className="py-api-type">Path</span></code></pre>
<div className="py-api-description">

Write ``episode.parquet``, ``composition.yaml``, ``model.xml`` and ``parts/``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>directory</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">Path</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">Path</span></code></p>

</div>
</section>

<a id="rigs.record.recording--recording" />

### `Recording`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">rigs.record.recording.Recording</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/record/recording.py#L206">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Recording(<span className="py-api-param">times</span>: <span className="py-api-type">np.ndarray</span>, <span className="py-api-param">columns</span>: <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">np.ndarray</span>], <span className="py-api-param">meta</span>: <span className="py-api-type">dict</span>, <span className="py-api-param">directory</span>: <span className="py-api-type">Path</span>)</code></pre>
<div className="py-api-description">

A saved recording: frames as keyed arrays plus the composition they belong to.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>times</code></td><td><code><span className="py-api-type">np.ndarray</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>columns</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">np.ndarray</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>meta</code></td><td><code><span className="py-api-type">dict</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>directory</code></td><td><code><span className="py-api-type">Path</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="rigs.record.recording--recording.__init__" />

#### `Recording.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.record.recording.Recording.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/record/recording.py#L209">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Recording.&#95;&#95;init&#95;&#95;(<span className="py-api-param">times</span>: <span className="py-api-type">np.ndarray</span>, <span className="py-api-param">columns</span>: <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">np.ndarray</span>], <span className="py-api-param">meta</span>: <span className="py-api-type">dict</span>, <span className="py-api-param">directory</span>: <span className="py-api-type">Path</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>times</code></td><td><code><span className="py-api-type">np.ndarray</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>columns</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">np.ndarray</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>meta</code></td><td><code><span className="py-api-type">dict</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>directory</code></td><td><code><span className="py-api-type">Path</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="rigs.record.recording--recording.open" />

#### `Recording.open`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class method</span>
<code className="py-api-name">rigs.record.recording.Recording.open</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/record/recording.py#L219">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Recording.open(<span className="py-api-param">directory</span>: <span className="py-api-type">str</span> | <span className="py-api-type">Path</span>) → <a className="py-api-type" href="/api/record#rigs.record.recording--recording">Recording</a></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>directory</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">Path</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><a className="py-api-type" href="/api/record#rigs.record.recording--recording">Recording</a></code></p>

</div>
</section>

<a id="rigs.record.recording--recording.keys" />

#### `Recording.keys`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">rigs.record.recording.Recording.keys</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/record/recording.py#L240">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Recording.keys: <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">dict</span>]</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">dict</span>]</code></p>

</div>
</section>

<a id="rigs.record.recording--recording.frame" />

#### `Recording.frame`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.record.recording.Recording.frame</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/record/recording.py#L243">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Recording.frame(<span className="py-api-param">index</span>: <span className="py-api-type">int</span>) → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">np.ndarray</span>]</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>index</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">np.ndarray</span>]</code></p>

</div>
</section>

<a id="rigs.record.recording--recording.sample" />

#### `Recording.sample`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.record.recording.Recording.sample</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/record/recording.py#L246">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Recording.sample(<span className="py-api-param">time</span>: <span className="py-api-type">float</span>) → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">np.ndarray</span>]</code></pre>
<div className="py-api-description">

Held (step) interpolation: the last frame at or before ``time``.

USD interpolates time samples linearly by default; that is wrong for
quaternions and for discrete commands, so recordings hold instead.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>time</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">np.ndarray</span>]</code></p>

</div>
</section>

<a id="rigs.record.recording--recording.source" />

#### `Recording.source`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.record.recording.Recording.source</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/record/recording.py#L255">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Recording.source() → <a className="py-api-type" href="/api/compose#rigs.compose.mjcf--compiledstage">CompiledStage</a></code></pre>
<div className="py-api-description">

The recording's own model, recompiled from ``model.xml`` and keyed by the sidecar.

<p className="py-api-section-label">Returns</p>
<p><code><a className="py-api-type" href="/api/compose#rigs.compose.mjcf--compiledstage">CompiledStage</a></code></p>

</div>
</section>

<a id="rigs.record.recording--recording.stage" />

#### `Recording.stage`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.record.recording.Recording.stage</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/record/recording.py#L266">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Recording.stage() → <a className="py-api-type" href="/api/compose#rigs.compose.stage--stage">Stage</a></code></pre>
<div className="py-api-description">

Rebuild the composed stage from the sidecar and the saved part MJCF.

<p className="py-api-section-label">Returns</p>
<p><code><a className="py-api-type" href="/api/compose#rigs.compose.stage--stage">Stage</a></code></p>

</div>
</section>

<a id="rigs.record.recording--format" />

### `FORMAT`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">rigs.record.recording.FORMAT</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/record/recording.py#L22">Source ↗</a>
</div>
<pre className="py-api-signature"><code>FORMAT = &#x27;rigs.recording/1&#x27;</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="rigs.record.recording--data_file" />

### `DATA_FILE`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">rigs.record.recording.DATA&#95;FILE</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/record/recording.py#L23">Source ↗</a>
</div>
<pre className="py-api-signature"><code>DATA&#95;FILE = &#x27;episode.parquet&#x27;</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="rigs.record.recording--sidecar" />

### `SIDECAR`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">rigs.record.recording.SIDECAR</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/record/recording.py#L24">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SIDECAR = &#x27;composition.yaml&#x27;</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="rigs.record.recording--model_file" />

### `MODEL_FILE`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">rigs.record.recording.MODEL&#95;FILE</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/record/recording.py#L25">Source ↗</a>
</div>
<pre className="py-api-signature"><code>MODEL&#95;FILE = &#x27;model.xml&#x27;</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="rigs.record.recording--parts_dir" />

### `PARTS_DIR`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">rigs.record.recording.PARTS&#95;DIR</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/record/recording.py#L26">Source ↗</a>
</div>
<pre className="py-api-signature"><code>PARTS&#95;DIR = &#x27;parts&#x27;</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="rigs.record.recording--time" />

### `TIME`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">rigs.record.recording.TIME</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/record/recording.py#L27">Source ↗</a>
</div>
<pre className="py-api-signature"><code>TIME = &#x27;time&#x27;</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="rigs.record.recording--alignment" />

### `ALIGNMENT`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">rigs.record.recording.ALIGNMENT</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/record/recording.py#L29">Source ↗</a>
</div>
<pre className="py-api-signature"><code>ALIGNMENT = &#x27;Row i holds the state at time[i] and the actuator commands (ctrl) applied from time[i] until time[i+1]. Record after setting ctrl and before stepping.&#x27;</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="rigs.record.recording--layout" />

### `LAYOUT`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">rigs.record.recording.LAYOUT</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/record/recording.py#L33">Source ↗</a>
</div>
<pre className="py-api-signature"><code>LAYOUT = &quot;Wide: one row per frame; column &#x27;time&#x27; (float64, seconds of simulation or capture time); one fixed&#95;size&#95;list&lt;dtype&gt;[n] column per key: &#x27;&lt;key&gt;&#x27; positions, &#x27;&lt;key&gt;:vel&#x27; velocities, &#x27;&lt;part&gt;/ctrl&#x27; actuator commands, other names are extras.&quot;</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="rigs.record.recording--public-imports" />

### Public imports

These symbols are available from this module. Their definitions are documented in the linked modules.

- [`CompiledStage`](api-compose.md#rigs.compose.mjcf--compiledstage) — `rigs.compose.mjcf.CompiledStage`
- [`Stage`](api-compose.md#rigs.compose.stage--stage) — `rigs.compose.stage.Stage`
- [`VEL`](api-compose.md#rigs.compose.state--vel) — `rigs.compose.state.VEL`
