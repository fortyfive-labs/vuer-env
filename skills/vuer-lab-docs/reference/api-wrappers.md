import "../autodoc.css"

# Wrappers

Env wrappers, including delta joint and delta pose actions, the perturbation wrappers (noise, mount errors, odometry drift, IMU bias) and the occupancy map wrapper (OccupancyMapWrapper, VecOccupancyMap).

## API index

| Name | Kind | Defined in |
| --- | --- | --- |
| [`compose`](api-wrappers.md#vuer_env.occupancy--compose) | function | `vuer_env.occupancy` |
| [`inverse`](api-wrappers.md#vuer_env.occupancy--inverse) | function | `vuer_env.occupancy` |
| [`GridGeometry`](api-wrappers.md#vuer_env.occupancy--gridgeometry) | class | `vuer_env.occupancy` |
| [`rle_encode`](api-wrappers.md#vuer_env.occupancy--rle_encode) | function | `vuer_env.occupancy` |
| [`rle_decode`](api-wrappers.md#vuer_env.occupancy--rle_decode) | function | `vuer_env.occupancy` |
| [`OccupancyGrid`](api-wrappers.md#vuer_env.occupancy--occupancygrid) | class | `vuer_env.occupancy` |
| [`CellSource`](api-wrappers.md#vuer_env.occupancy--cellsource) | class | `vuer_env.occupancy` |
| [`GridCells`](api-wrappers.md#vuer_env.occupancy--gridcells) | class | `vuer_env.occupancy` |
| [`as_matrix`](api-wrappers.md#vuer_env.occupancy--as_matrix) | function | `vuer_env.occupancy` |
| [`OccupancyMapper`](api-wrappers.md#vuer_env.occupancy--occupancymapper) | class | `vuer_env.occupancy` |
| [`OccupancyMapWrapper`](api-wrappers.md#vuer_env.occupancy--occupancymapwrapper) | class | `vuer_env.occupancy` |
| [`VecOccupancyMap`](api-wrappers.md#vuer_env.occupancy--vecoccupancymap) | class | `vuer_env.occupancy` |
| [`UNKNOWN`](api-wrappers.md#vuer_env.occupancy--unknown) | attribute | `vuer_env.occupancy` |
| [`CONVENTION`](api-wrappers.md#vuer_env.occupancy--convention) | attribute | `vuer_env.occupancy` |
| [`Pose2`](api-wrappers.md#vuer_env.occupancy--pose2) | type alias | `vuer_env.occupancy` |
| [`leaves`](api-wrappers.md#vuer_env.perturb--leaves) | function | `vuer_env.perturb` |
| [`Perturbation`](api-wrappers.md#vuer_env.perturb--perturbation) | class | `vuer_env.perturb` |
| [`Noise`](api-wrappers.md#vuer_env.perturb--noise) | class | `vuer_env.perturb` |
| [`SensorNoise`](api-wrappers.md#vuer_env.perturb--sensornoise) | class | `vuer_env.perturb` |
| [`Mount`](api-wrappers.md#vuer_env.perturb--mount) | class | `vuer_env.perturb` |
| [`SystematicMisalignment`](api-wrappers.md#vuer_env.perturb--systematicmisalignment) | class | `vuer_env.perturb` |
| [`OdometryDrift`](api-wrappers.md#vuer_env.perturb--odometrydrift) | class | `vuer_env.perturb` |
| [`ImuBias`](api-wrappers.md#vuer_env.perturb--imubias) | class | `vuer_env.perturb` |
| [`Perturb`](api-wrappers.md#vuer_env.perturb--perturb) | class | `vuer_env.perturb` |
| [`AsyncPerturb`](api-wrappers.md#vuer_env.perturb--asyncperturb) | class | `vuer_env.perturb` |
| [`wrap`](api-wrappers.md#vuer_env.perturb--wrap) | function | `vuer_env.perturb` |
| [`config_fields`](api-wrappers.md#vuer_env.perturb--config_fields) | function | `vuer_env.perturb` |
| [`PRESETS`](api-wrappers.md#vuer_env.perturb--presets) | attribute | `vuer_env.perturb` |
| [`_PerturbLogic`](api-wrappers.md#vuer_env.perturb--_perturblogic) | class | `vuer_env.perturb` |
| [`Layer`](api-wrappers.md#vuer_env.wrappers--layer) | class | `vuer_env.wrappers` |
| [`base_level`](api-wrappers.md#vuer_env.wrappers--base_level) | function | `vuer_env.wrappers` |
| [`is_async_env`](api-wrappers.md#vuer_env.wrappers--is_async_env) | function | `vuer_env.wrappers` |
| [`Wrapper`](api-wrappers.md#vuer_env.wrappers--wrapper) | class | `vuer_env.wrappers` |
| [`AsyncWrapper`](api-wrappers.md#vuer_env.wrappers--asyncwrapper) | class | `vuer_env.wrappers` |
| [`DeltaJointAction`](api-wrappers.md#vuer_env.wrappers--deltajointaction) | class | `vuer_env.wrappers` |
| [`AsyncDeltaJointAction`](api-wrappers.md#vuer_env.wrappers--asyncdeltajointaction) | class | `vuer_env.wrappers` |
| [`DeltaPoseAction`](api-wrappers.md#vuer_env.wrappers--deltaposeaction) | class | `vuer_env.wrappers` |
| [`AsyncDeltaPoseAction`](api-wrappers.md#vuer_env.wrappers--asyncdeltaposeaction) | class | `vuer_env.wrappers` |
| [`JOINT_POSITION_MODES`](api-wrappers.md#vuer_env.wrappers--joint_position_modes) | attribute | `vuer_env.wrappers` |
| [`POSE_MODES`](api-wrappers.md#vuer_env.wrappers--pose_modes) | attribute | `vuer_env.wrappers` |
| [`_Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped) | class | `vuer_env.wrappers` |
| [`_DeltaJointLogic`](api-wrappers.md#vuer_env.wrappers--_deltajointlogic) | class | `vuer_env.wrappers` |
| [`_DeltaPoseLogic`](api-wrappers.md#vuer_env.wrappers--_deltaposelogic) | class | `vuer_env.wrappers` |

<a id="vuer_env.occupancy" />

## vuer_env.occupancy

Occupancy mapping as an env wrapper: one grid, one geometry convention.

``OccupancyMapWrapper`` wraps any ``Env`` (sim, real or replay) that observes
LiDAR clouds. Each new scan is moved into the map frame with a base pose and
integrated into a tiled log-odds grid. The wrapper adds ``obs["occupancy"]``
(metadata only; the cells are read with ``occupancy_tiles``).

Pose sources (``pose=``):

* ``"slam"``: ``obs["nav"]["pose"]`` of a SLAM wrapper below (lidar-slam).
* ``"odometry"``: the odometry of the observation (``odometry=``).
* a callable ``obs -> (x, y, yaw)``: for example the sim ground truth (tests).

``map_to_odom``: the map pose of the odometry frame, ``pose * inverse(odometry)``
at the same observation. It is computed with the odometry that ``odometry=``
reads, and ``obs["occupancy"]["odometry_topic"]`` names that stream. A renderer
that places the robot with odometry must use this value with that same stream
(two odometries of one robot drift apart).

Grid geometry (``GridGeometry``; the only definition, producer and renderers use it):

* The grid frame is ``origin`` = (x, y, yaw) in ``frame``.
* Tile (tx, ty) covers grid-frame x in [tx S, (tx + 1) S), y in [ty S, (ty + 1) S),
  S = ``tile_cells * resolution_m``.
* Cells are row-major: index = row * tile_cells + col. col grows with +x, row
  with +y; row 0 is the low-y edge. Cell (row, col) has its centre at
  (tx S + (col + 1/2) r, ty S + (row + 1/2) r).
* Values: 255 = unknown, else the occupancy in percent (0 to 100).
* ``rle``: (count, value) byte pairs of the tile_cells^2 values in index order.

Cell sources (``cells=``): ``None`` integrates the scans here (numpy; any
backend, replay and ``VecOccupancyMap``). A callable ``since -&gt; &#123;"resolution_m",
"tile_cells", "revision", "tiles"&#125;`` delegates the cells to a SLAM grid below
that keeps them consistent after loop closures (lidar-slam ``map_tiles``); it
must use this geometry (checked on every read).

``VecOccupancyMap`` keeps one grid per env of a ``VecEnv``.

<a id="vuer_env.occupancy--compose" />

### `compose`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.occupancy.compose</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/occupancy.py#L59">Source ↗</a>
</div>
<pre className="py-api-signature"><code>compose(<span className="py-api-param">a</span>: <a className="py-api-type" href="/api/wrappers#vuer_env.occupancy--pose2">Pose2</a>, <span className="py-api-param">b</span>: <a className="py-api-type" href="/api/wrappers#vuer_env.occupancy--pose2">Pose2</a>) → <a className="py-api-type" href="/api/wrappers#vuer_env.occupancy--pose2">Pose2</a></code></pre>
<div className="py-api-description">

a * b for planar poses (x, y, yaw).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>a</code></td><td><code><a className="py-api-type" href="/api/wrappers#vuer_env.occupancy--pose2">Pose2</a></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>b</code></td><td><code><a className="py-api-type" href="/api/wrappers#vuer_env.occupancy--pose2">Pose2</a></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><a className="py-api-type" href="/api/wrappers#vuer_env.occupancy--pose2">Pose2</a></code></p>

</div>
</section>

<a id="vuer_env.occupancy--inverse" />

### `inverse`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.occupancy.inverse</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/occupancy.py#L65">Source ↗</a>
</div>
<pre className="py-api-signature"><code>inverse(<span className="py-api-param">a</span>: <a className="py-api-type" href="/api/wrappers#vuer_env.occupancy--pose2">Pose2</a>) → <a className="py-api-type" href="/api/wrappers#vuer_env.occupancy--pose2">Pose2</a></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>a</code></td><td><code><a className="py-api-type" href="/api/wrappers#vuer_env.occupancy--pose2">Pose2</a></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><a className="py-api-type" href="/api/wrappers#vuer_env.occupancy--pose2">Pose2</a></code></p>

</div>
</section>

<a id="vuer_env.occupancy--gridgeometry" />

### `GridGeometry`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">dataclass</span>
<code className="py-api-name">vuer&#95;env.occupancy.GridGeometry</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/occupancy.py#L75">Source ↗</a>
</div>
<pre className="py-api-signature"><code>GridGeometry(<span className="py-api-param">frame</span>: <span className="py-api-type">str</span> = <span className="py-api-default">&#x27;map&#x27;</span>, <span className="py-api-param">resolution&#95;m</span>: <span className="py-api-type">float</span> = <span className="py-api-default">0.05</span>, <span className="py-api-param">tile&#95;cells</span>: <span className="py-api-type">int</span> = <span className="py-api-default">64</span>, <span className="py-api-param">origin</span>: <a className="py-api-type" href="/api/wrappers#vuer_env.occupancy--pose2">Pose2</a> = <span className="py-api-default">(0.0, 0.0, 0.0)</span>)</code></pre>
<div className="py-api-description">

Where the cells are (see the module docstring).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>frame</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default"> = &#x27;map&#x27;</span></td><td>—</td></tr>
<tr><td><code>resolution&#95;m</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = 0.05</span></td><td>—</td></tr>
<tr><td><code>tile&#95;cells</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default"> = 64</span></td><td>—</td></tr>
<tr><td><code>origin</code></td><td><code><a className="py-api-type" href="/api/wrappers#vuer_env.occupancy--pose2">Pose2</a></code><br /><span className="py-api-default"> = (0.0, 0.0, 0.0)</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.occupancy--gridgeometry.frame" /><code>frame</code></td><td><code><span className="py-api-type">str</span> = &#x27;map&#x27;</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.occupancy--gridgeometry.resolution&#95;m" /><code>resolution&#95;m</code></td><td><code><span className="py-api-type">float</span> = 0.05</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.occupancy--gridgeometry.tile&#95;cells" /><code>tile&#95;cells</code></td><td><code><span className="py-api-type">int</span> = 64</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.occupancy--gridgeometry.origin" /><code>origin</code></td><td><code><a className="py-api-type" href="/api/wrappers#vuer_env.occupancy--pose2">Pose2</a> = (0.0, 0.0, 0.0)</code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.occupancy--gridgeometry.tile_size_m" />

#### `GridGeometry.tile_size_m`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.occupancy.GridGeometry.tile&#95;size&#95;m</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/occupancy.py#L84">Source ↗</a>
</div>
<pre className="py-api-signature"><code>GridGeometry.tile&#95;size&#95;m: <span className="py-api-type">float</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><span className="py-api-type">float</span></code></p>

</div>
</section>

<a id="vuer_env.occupancy--gridgeometry.describe" />

#### `GridGeometry.describe`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.occupancy.GridGeometry.describe</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/occupancy.py#L87">Source ↗</a>
</div>
<pre className="py-api-signature"><code>GridGeometry.describe() → <span className="py-api-type">dict</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span></code></p>

</div>
</section>

<a id="vuer_env.occupancy--gridgeometry.to_grid" />

#### `GridGeometry.to_grid`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.occupancy.GridGeometry.to&#95;grid</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/occupancy.py#L97">Source ↗</a>
</div>
<pre className="py-api-signature"><code>GridGeometry.to&#95;grid(<span className="py-api-param">xy</span>: <span className="py-api-type">np.ndarray</span>) → <span className="py-api-type">np.ndarray</span></code></pre>
<div className="py-api-description">

Frame xy -&gt; grid-frame xy.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>xy</code></td><td><code><span className="py-api-type">np.ndarray</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">np.ndarray</span></code></p>

</div>
</section>

<a id="vuer_env.occupancy--gridgeometry.to_frame" />

#### `GridGeometry.to_frame`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.occupancy.GridGeometry.to&#95;frame</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/occupancy.py#L104">Source ↗</a>
</div>
<pre className="py-api-signature"><code>GridGeometry.to&#95;frame(<span className="py-api-param">xy</span>: <span className="py-api-type">np.ndarray</span>) → <span className="py-api-type">np.ndarray</span></code></pre>
<div className="py-api-description">

Grid-frame xy -&gt; frame xy.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>xy</code></td><td><code><span className="py-api-type">np.ndarray</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">np.ndarray</span></code></p>

</div>
</section>

<a id="vuer_env.occupancy--gridgeometry.cell_index" />

#### `GridGeometry.cell_index`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.occupancy.GridGeometry.cell&#95;index</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/occupancy.py#L111">Source ↗</a>
</div>
<pre className="py-api-signature"><code>GridGeometry.cell&#95;index(<span className="py-api-param">xy</span>: <span className="py-api-type">np.ndarray</span>) → <span className="py-api-type">np.ndarray</span></code></pre>
<div className="py-api-description">

Global (ix, iy) cell indices of frame points.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>xy</code></td><td><code><span className="py-api-type">np.ndarray</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">np.ndarray</span></code></p>

</div>
</section>

<a id="vuer_env.occupancy--gridgeometry.cell_centres" />

#### `GridGeometry.cell_centres`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.occupancy.GridGeometry.cell&#95;centres</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/occupancy.py#L115">Source ↗</a>
</div>
<pre className="py-api-signature"><code>GridGeometry.cell&#95;centres(<span className="py-api-param">tx</span>: <span className="py-api-type">int</span>, <span className="py-api-param">ty</span>: <span className="py-api-type">int</span>, <span className="py-api-param">rows</span>, <span className="py-api-param">cols</span>) → <span className="py-api-type">np.ndarray</span></code></pre>
<div className="py-api-description">

Frame xy of the centres of cells (rows, cols) of tile (tx, ty).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>tx</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>ty</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>rows</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>cols</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">np.ndarray</span></code></p>

</div>
</section>

<a id="vuer_env.occupancy--rle_encode" />

### `rle_encode`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.occupancy.rle&#95;encode</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/occupancy.py#L124">Source ↗</a>
</div>
<pre className="py-api-signature"><code>rle&#95;encode(<span className="py-api-param">values</span>: <span className="py-api-type">np.ndarray</span>) → <span className="py-api-type">bytes</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>values</code></td><td><code><span className="py-api-type">np.ndarray</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">bytes</span></code></p>

</div>
</section>

<a id="vuer_env.occupancy--rle_decode" />

### `rle_decode`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.occupancy.rle&#95;decode</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/occupancy.py#L141">Source ↗</a>
</div>
<pre className="py-api-signature"><code>rle&#95;decode(<span className="py-api-param">rle</span>: <span className="py-api-type">bytes</span>, <span className="py-api-param">cells</span>: <span className="py-api-type">int</span>) → <span className="py-api-type">np.ndarray</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>rle</code></td><td><code><span className="py-api-type">bytes</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>cells</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">np.ndarray</span></code></p>

</div>
</section>

<a id="vuer_env.occupancy--occupancygrid" />

### `OccupancyGrid`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.occupancy.OccupancyGrid</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/occupancy.py#L146">Source ↗</a>
</div>
<pre className="py-api-signature"><code>OccupancyGrid(<span className="py-api-param">geometry</span>: <a className="py-api-type" href="/api/wrappers#vuer_env.occupancy--gridgeometry">GridGeometry</a> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, *, <span className="py-api-param">hit</span>: <span className="py-api-type">float</span> = <span className="py-api-default">0.85</span>, <span className="py-api-param">miss</span>: <span className="py-api-type">float</span> = <span className="py-api-default">-0.4</span>, <span className="py-api-param">clamp</span>: <span className="py-api-type">float</span> = <span className="py-api-default">4.0</span>, <span className="py-api-param">max&#95;rays</span>: <span className="py-api-type">int</span> = <span className="py-api-default">4000</span>)</code></pre>
<div className="py-api-description">

Tiled log-odds occupancy grid (numpy). ``integrate`` one scan at a time.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>geometry</code></td><td><code><a className="py-api-type" href="/api/wrappers#vuer_env.occupancy--gridgeometry">GridGeometry</a> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>hit</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = 0.85</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>miss</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = -0.4</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>clamp</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = 4.0</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>max&#95;rays</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default"> = 4000</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.occupancy--occupancygrid.__init__" />

#### `OccupancyGrid.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.occupancy.OccupancyGrid.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/occupancy.py#L149">Source ↗</a>
</div>
<pre className="py-api-signature"><code>OccupancyGrid.&#95;&#95;init&#95;&#95;(<span className="py-api-param">geometry</span>: <a className="py-api-type" href="/api/wrappers#vuer_env.occupancy--gridgeometry">GridGeometry</a> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, *, <span className="py-api-param">hit</span>: <span className="py-api-type">float</span> = <span className="py-api-default">0.85</span>, <span className="py-api-param">miss</span>: <span className="py-api-type">float</span> = <span className="py-api-default">-0.4</span>, <span className="py-api-param">clamp</span>: <span className="py-api-type">float</span> = <span className="py-api-default">4.0</span>, <span className="py-api-param">max&#95;rays</span>: <span className="py-api-type">int</span> = <span className="py-api-default">4000</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>geometry</code></td><td><code><a className="py-api-type" href="/api/wrappers#vuer_env.occupancy--gridgeometry">GridGeometry</a> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>hit</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = 0.85</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>miss</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = -0.4</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>clamp</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = 4.0</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>max&#95;rays</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default"> = 4000</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.occupancy--occupancygrid.clear" />

#### `OccupancyGrid.clear`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.occupancy.OccupancyGrid.clear</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/occupancy.py#L165">Source ↗</a>
</div>
<pre className="py-api-signature"><code>OccupancyGrid.clear() → <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="vuer_env.occupancy--occupancygrid.integrate" />

#### `OccupancyGrid.integrate`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.occupancy.OccupancyGrid.integrate</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/occupancy.py#L171">Source ↗</a>
</div>
<pre className="py-api-signature"><code>OccupancyGrid.integrate(<span className="py-api-param">sensor&#95;xy</span>, <span className="py-api-param">points&#95;xy</span>: <span className="py-api-type">np.ndarray</span>, *, <span className="py-api-param">max&#95;range</span>: <span className="py-api-type">float</span> = <span className="py-api-default">15.0</span>) → <span className="py-api-type">int</span></code></pre>
<div className="py-api-description">

One scan in the grid's frame: rays from ``sensor_xy`` to ``points_xy`` (N, 2).

Endpoints within ``max_range`` are hits; the cells before them are free.
Returns the number of rays used.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>sensor&#95;xy</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>points&#95;xy</code></td><td><code><span className="py-api-type">np.ndarray</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>max&#95;range</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = 15.0</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">int</span></code></p>

</div>
</section>

<a id="vuer_env.occupancy--occupancygrid.values" />

#### `OccupancyGrid.values`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.occupancy.OccupancyGrid.values</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/occupancy.py#L238">Source ↗</a>
</div>
<pre className="py-api-signature"><code>OccupancyGrid.values(<span className="py-api-param">key</span>: <span className="py-api-type">tuple</span>[<span className="py-api-type">int</span>, <span className="py-api-type">int</span>]) → <span className="py-api-type">np.ndarray</span></code></pre>
<div className="py-api-description">

Tile values (tile_cells, tile_cells) uint8: 255 unknown, else occupancy %.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>key</code></td><td><code><span className="py-api-type">tuple</span>[<span className="py-api-type">int</span>, <span className="py-api-type">int</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">np.ndarray</span></code></p>

</div>
</section>

<a id="vuer_env.occupancy--occupancygrid.tiles" />

#### `OccupancyGrid.tiles`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.occupancy.OccupancyGrid.tiles</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/occupancy.py#L245">Source ↗</a>
</div>
<pre className="py-api-signature"><code>OccupancyGrid.tiles(<span className="py-api-param">since</span>: <span className="py-api-type">int</span> = <span className="py-api-default">0</span>) → <span className="py-api-type">list</span>[<span className="py-api-type">dict</span>]</code></pre>
<div className="py-api-description">

Tiles changed after revision ``since``: ``{"tx", "ty", "revision", "rle"}``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>since</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default"> = 0</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">list</span>[<span className="py-api-type">dict</span>]</code></p>

</div>
</section>

<a id="vuer_env.occupancy--occupancygrid.occupied" />

#### `OccupancyGrid.occupied`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.occupancy.OccupancyGrid.occupied</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/occupancy.py#L260">Source ↗</a>
</div>
<pre className="py-api-signature"><code>OccupancyGrid.occupied(<span className="py-api-param">threshold</span>: <span className="py-api-type">int</span> = <span className="py-api-default">65</span>) → <span className="py-api-type">np.ndarray</span></code></pre>
<div className="py-api-description">

Frame xy of the centres of cells with occupancy &gt;= ``threshold`` percent.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>threshold</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default"> = 65</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">np.ndarray</span></code></p>

</div>
</section>

<a id="vuer_env.occupancy--cellsource" />

### `CellSource`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.occupancy.CellSource</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/occupancy.py#L271">Source ↗</a>
</div>
<pre className="py-api-signature"><code>class CellSource(Protocol)</code></pre>
<p className="py-api-meta">Bases: <span className="py-api-type">Protocol</span></p>
<div className="py-api-description">

Where the occupancy cells come from: ``since -&gt; &#123;"resolution_m", "tile_cells",
"revision", "tiles": [&#123;"tx", "ty", "revision", "rle"&#125;]&#125;`` in the ``GridGeometry``
convention. Implementations: ``GridCells`` (scans integrated by the wrapper) and
the SLAM grid (lidar-slam ``map_tiles``, rebuilt after loop closures). One
conformance suite runs both (``tests/conformance/test_stack_interfaces.py``).

</div>
</section>

<a id="vuer_env.occupancy--gridcells" />

### `GridCells`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.occupancy.GridCells</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/occupancy.py#L281">Source ↗</a>
</div>
<pre className="py-api-signature"><code>GridCells(<span className="py-api-param">grid</span>: <a className="py-api-type" href="/api/wrappers#vuer_env.occupancy--occupancygrid">OccupancyGrid</a>)</code></pre>
<div className="py-api-description">

``CellSource`` of an ``OccupancyGrid`` that integrates the scans here.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>grid</code></td><td><code><a className="py-api-type" href="/api/wrappers#vuer_env.occupancy--occupancygrid">OccupancyGrid</a></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.occupancy--gridcells.__init__" />

#### `GridCells.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.occupancy.GridCells.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/occupancy.py#L284">Source ↗</a>
</div>
<pre className="py-api-signature"><code>GridCells.&#95;&#95;init&#95;&#95;(<span className="py-api-param">grid</span>: <a className="py-api-type" href="/api/wrappers#vuer_env.occupancy--occupancygrid">OccupancyGrid</a>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>grid</code></td><td><code><a className="py-api-type" href="/api/wrappers#vuer_env.occupancy--occupancygrid">OccupancyGrid</a></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.occupancy--as_matrix" />

### `as_matrix`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.occupancy.as&#95;matrix</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/occupancy.py#L304">Source ↗</a>
</div>
<pre className="py-api-signature"><code>as&#95;matrix(<span className="py-api-param">rt</span>) → <span className="py-api-type">np.ndarray</span></code></pre>
<div className="py-api-description">

A 4 x 4 transform from a 4 x 4 matrix or (rotation 3 x 3, translation 3).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>rt</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">np.ndarray</span></code></p>

</div>
</section>

<a id="vuer_env.occupancy--occupancymapper" />

### `OccupancyMapper`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.occupancy.OccupancyMapper</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/occupancy.py#L339">Source ↗</a>
</div>
<pre className="py-api-signature"><code>OccupancyMapper(<span className="py-api-param">cloud&#95;to&#95;base</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">object</span>], <span className="py-api-param">sensor&#95;in&#95;base</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">object</span>] | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, *, <span className="py-api-param">pose</span>: <span className="py-api-type">str</span> | <span className="py-api-type">Callable</span> = <span className="py-api-default">&#x27;slam&#x27;</span>, <span className="py-api-param">odometry</span>: <span className="py-api-type">Callable</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">odometry&#95;topic</span>: <span className="py-api-type">str</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">geometry</span>: <a className="py-api-type" href="/api/wrappers#vuer_env.occupancy--gridgeometry">GridGeometry</a> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">z&#95;band</span>: <span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, <span className="py-api-type">float</span>] = <span className="py-api-default">(0.15, 2.0)</span>, <span className="py-api-param">max&#95;range</span>: <span className="py-api-type">float</span> = <span className="py-api-default">15.0</span>, <span className="py-api-param">lidars&#95;key</span>: <span className="py-api-type">str</span> = <span className="py-api-default">&#x27;lidars&#x27;</span>, <span className="py-api-param">cells</span>: <span className="py-api-type">Callable</span>[[<span className="py-api-type">int</span>], <span className="py-api-type">dict</span>] | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

The mapping logic of one env (shared by the wrapper and ``VecOccupancyMap``).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>cloud&#95;to&#95;base</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">object</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>sensor&#95;in&#95;base</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">object</span>] | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>pose</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">Callable</span></code><br /><span className="py-api-default"> = &#x27;slam&#x27;</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>odometry</code></td><td><code><span className="py-api-type">Callable</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>odometry&#95;topic</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>geometry</code></td><td><code><a className="py-api-type" href="/api/wrappers#vuer_env.occupancy--gridgeometry">GridGeometry</a> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>z&#95;band</code></td><td><code><span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, <span className="py-api-type">float</span>]</code><br /><span className="py-api-default"> = (0.15, 2.0)</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>max&#95;range</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = 15.0</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>lidars&#95;key</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default"> = &#x27;lidars&#x27;</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>cells</code></td><td><code><span className="py-api-type">Callable</span>[[<span className="py-api-type">int</span>], <span className="py-api-type">dict</span>] | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.occupancy--occupancymapper.__init__" />

#### `OccupancyMapper.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.occupancy.OccupancyMapper.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/occupancy.py#L342">Source ↗</a>
</div>
<pre className="py-api-signature"><code>OccupancyMapper.&#95;&#95;init&#95;&#95;(<span className="py-api-param">cloud&#95;to&#95;base</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">object</span>], <span className="py-api-param">sensor&#95;in&#95;base</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">object</span>] | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, *, <span className="py-api-param">pose</span>: <span className="py-api-type">str</span> | <span className="py-api-type">Callable</span> = <span className="py-api-default">&#x27;slam&#x27;</span>, <span className="py-api-param">odometry</span>: <span className="py-api-type">Callable</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">odometry&#95;topic</span>: <span className="py-api-type">str</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">geometry</span>: <a className="py-api-type" href="/api/wrappers#vuer_env.occupancy--gridgeometry">GridGeometry</a> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">z&#95;band</span>: <span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, <span className="py-api-type">float</span>] = <span className="py-api-default">(0.15, 2.0)</span>, <span className="py-api-param">max&#95;range</span>: <span className="py-api-type">float</span> = <span className="py-api-default">15.0</span>, <span className="py-api-param">lidars&#95;key</span>: <span className="py-api-type">str</span> = <span className="py-api-default">&#x27;lidars&#x27;</span>, <span className="py-api-param">cells</span>: <span className="py-api-type">Callable</span>[[<span className="py-api-type">int</span>], <span className="py-api-type">dict</span>] | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>cloud&#95;to&#95;base</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">object</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>sensor&#95;in&#95;base</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">object</span>] | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>pose</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">Callable</span></code><br /><span className="py-api-default"> = &#x27;slam&#x27;</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>odometry</code></td><td><code><span className="py-api-type">Callable</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>odometry&#95;topic</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>geometry</code></td><td><code><a className="py-api-type" href="/api/wrappers#vuer_env.occupancy--gridgeometry">GridGeometry</a> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>z&#95;band</code></td><td><code><span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, <span className="py-api-type">float</span>]</code><br /><span className="py-api-default"> = (0.15, 2.0)</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>max&#95;range</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = 15.0</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>lidars&#95;key</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default"> = &#x27;lidars&#x27;</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>cells</code></td><td><code><span className="py-api-type">Callable</span>[[<span className="py-api-type">int</span>], <span className="py-api-type">dict</span>] | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.occupancy--occupancymapper.reset" />

#### `OccupancyMapper.reset`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.occupancy.OccupancyMapper.reset</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/occupancy.py#L382">Source ↗</a>
</div>
<pre className="py-api-signature"><code>OccupancyMapper.reset() → <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="vuer_env.occupancy--occupancymapper.update" />

#### `OccupancyMapper.update`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.occupancy.OccupancyMapper.update</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/occupancy.py#L385">Source ↗</a>
</div>
<pre className="py-api-signature"><code>OccupancyMapper.update(<span className="py-api-param">obs</span>) → <span className="py-api-type">dict</span></code></pre>
<div className="py-api-description">

Integrate the new scans of ``obs``; return the ``obs["occupancy"]`` metadata.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>obs</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span></code></p>

</div>
</section>

<a id="vuer_env.occupancy--occupancymapper.tiles" />

#### `OccupancyMapper.tiles`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.occupancy.OccupancyMapper.tiles</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/occupancy.py#L418">Source ↗</a>
</div>
<pre className="py-api-signature"><code>OccupancyMapper.tiles(<span className="py-api-param">since</span>: <span className="py-api-type">int</span> = <span className="py-api-default">0</span>) → <span className="py-api-type">dict</span></code></pre>
<div className="py-api-description">

``{**geometry, "revision", "tiles"}``: the tiles changed after ``since``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>since</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default"> = 0</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span></code></p>

</div>
</section>

<a id="vuer_env.occupancy--occupancymapper.occupied" />

#### `OccupancyMapper.occupied`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.occupancy.OccupancyMapper.occupied</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/occupancy.py#L438">Source ↗</a>
</div>
<pre className="py-api-signature"><code>OccupancyMapper.occupied(<span className="py-api-param">threshold</span>: <span className="py-api-type">int</span> = <span className="py-api-default">65</span>) → <span className="py-api-type">np.ndarray</span></code></pre>
<div className="py-api-description">

Frame xy of the occupied cell centres, from the tiles as served (either source).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>threshold</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default"> = 65</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">np.ndarray</span></code></p>

</div>
</section>

<a id="vuer_env.occupancy--occupancymapwrapper" />

### `OccupancyMapWrapper`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.occupancy.OccupancyMapWrapper</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/occupancy.py#L470">Source ↗</a>
</div>
<pre className="py-api-signature"><code>OccupancyMapWrapper(<span className="py-api-param">env</span>, <span className="py-api-param">cloud&#95;to&#95;base</span>, <span className="py-api-param">sensor&#95;in&#95;base</span> = <span className="py-api-default">None</span>, <span className="py-api-param">&#42;&#42;options</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/wrappers#vuer_env.wrappers--wrapper">Wrapper</a></p>
<div className="py-api-description">

Adds ``obs["occupancy"]`` and keeps the grid (see the module docstring).

``cloud_to_base[name]``: the transform of LiDAR ``name``'s cloud frame into the
base frame, a 4 x 4 matrix or (rotation 3 x 3, translation 3).
``sensor_in_base[name]``: the ray origin in the base frame (xyz or a transform).
``methods``: the methods that a remote client may call (the server ``call`` op).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>cloud&#95;to&#95;base</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>sensor&#95;in&#95;base</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>&#42;&#42;options</code></td><td><code>—</code><br /><span className="py-api-default">variadic</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.occupancy--occupancymapwrapper.methods" /><code>methods</code></td><td><code>(&#x27;occupancy&#95;tiles&#x27;, &#x27;occupancy&#x27;)</code></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `reset` — from [`vuer_env.wrappers.Wrapper`](api-wrappers.md#vuer_env.wrappers--wrapper)
- `step` — from [`vuer_env.wrappers.Wrapper`](api-wrappers.md#vuer_env.wrappers--wrapper)
- `close` — from [`vuer_env.wrappers.Wrapper`](api-wrappers.md#vuer_env.wrappers--wrapper)
- `spec` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `action_space` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `observation_space` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `level` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `action` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `on_modes` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `on_step` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `env` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `unwrapped` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `layers` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `levels` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)

</div>
</section>

<a id="vuer_env.occupancy--occupancymapwrapper.__init__" />

#### `OccupancyMapWrapper.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.occupancy.OccupancyMapWrapper.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/occupancy.py#L481">Source ↗</a>
</div>
<pre className="py-api-signature"><code>OccupancyMapWrapper.&#95;&#95;init&#95;&#95;(<span className="py-api-param">env</span>, <span className="py-api-param">cloud&#95;to&#95;base</span>, <span className="py-api-param">sensor&#95;in&#95;base</span> = <span className="py-api-default">None</span>, <span className="py-api-param">&#42;&#42;options</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>cloud&#95;to&#95;base</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>sensor&#95;in&#95;base</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>&#42;&#42;options</code></td><td><code>—</code><br /><span className="py-api-default">variadic</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.occupancy--occupancymapwrapper.grid" />

#### `OccupancyMapWrapper.grid`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.occupancy.OccupancyMapWrapper.grid</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/occupancy.py#L486">Source ↗</a>
</div>
<pre className="py-api-signature"><code>OccupancyMapWrapper.grid: <a className="py-api-type" href="/api/wrappers#vuer_env.occupancy--occupancygrid">OccupancyGrid</a></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><a className="py-api-type" href="/api/wrappers#vuer_env.occupancy--occupancygrid">OccupancyGrid</a></code></p>

</div>
</section>

<a id="vuer_env.occupancy--occupancymapwrapper.on_reset" />

#### `OccupancyMapWrapper.on_reset`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.occupancy.OccupancyMapWrapper.on&#95;reset</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/occupancy.py#L489">Source ↗</a>
</div>
<pre className="py-api-signature"><code>OccupancyMapWrapper.on&#95;reset(<span className="py-api-param">observation</span>, <span className="py-api-param">info</span>) → <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>observation</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>info</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="vuer_env.occupancy--occupancymapwrapper.observation" />

#### `OccupancyMapWrapper.observation`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.occupancy.OccupancyMapWrapper.observation</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/occupancy.py#L492">Source ↗</a>
</div>
<pre className="py-api-signature"><code>OccupancyMapWrapper.observation(<span className="py-api-param">observation</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>observation</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.occupancy--occupancymapwrapper.occupancy_tiles" />

#### `OccupancyMapWrapper.occupancy_tiles`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.occupancy.OccupancyMapWrapper.occupancy&#95;tiles</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/occupancy.py#L497">Source ↗</a>
</div>
<pre className="py-api-signature"><code>OccupancyMapWrapper.occupancy&#95;tiles(<span className="py-api-param">since</span>: <span className="py-api-type">int</span> = <span className="py-api-default">0</span>) → <span className="py-api-type">dict</span></code></pre>
<div className="py-api-description">

``{**geometry, "revision", "tiles"}``: the tiles changed after ``since``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>since</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default"> = 0</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span></code></p>

</div>
</section>

<a id="vuer_env.occupancy--occupancymapwrapper.occupancy" />

#### `OccupancyMapWrapper.occupancy`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.occupancy.OccupancyMapWrapper.occupancy</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/occupancy.py#L501">Source ↗</a>
</div>
<pre className="py-api-signature"><code>OccupancyMapWrapper.occupancy() → <span className="py-api-type">dict</span></code></pre>
<div className="py-api-description">

The newest ``obs["occupancy"]`` metadata.

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span></code></p>

</div>
</section>

<a id="vuer_env.occupancy--vecoccupancymap" />

### `VecOccupancyMap`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.occupancy.VecOccupancyMap</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/occupancy.py#L506">Source ↗</a>
</div>
<pre className="py-api-signature"><code>VecOccupancyMap(<span className="py-api-param">num&#95;envs</span>: <span className="py-api-type">int</span>, <span className="py-api-param">cloud&#95;to&#95;base</span>, <span className="py-api-param">sensor&#95;in&#95;base</span> = <span className="py-api-default">None</span>, <span className="py-api-param">&#42;&#42;options</span>)</code></pre>
<div className="py-api-description">

One ``OccupancyMapper`` per env of a ``VecEnv`` (vectorised numpy per scan).

``observe(batch)`` takes the per-env observations (a list of dicts, or a dict of
batched arrays with ``index(batch, i)``) and returns the per-env metadata.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>num&#95;envs</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>cloud&#95;to&#95;base</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>sensor&#95;in&#95;base</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>&#42;&#42;options</code></td><td><code>—</code><br /><span className="py-api-default">variadic</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.occupancy--vecoccupancymap.__init__" />

#### `VecOccupancyMap.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.occupancy.VecOccupancyMap.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/occupancy.py#L513">Source ↗</a>
</div>
<pre className="py-api-signature"><code>VecOccupancyMap.&#95;&#95;init&#95;&#95;(<span className="py-api-param">num&#95;envs</span>: <span className="py-api-type">int</span>, <span className="py-api-param">cloud&#95;to&#95;base</span>, <span className="py-api-param">sensor&#95;in&#95;base</span> = <span className="py-api-default">None</span>, <span className="py-api-param">&#42;&#42;options</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>num&#95;envs</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>cloud&#95;to&#95;base</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>sensor&#95;in&#95;base</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>&#42;&#42;options</code></td><td><code>—</code><br /><span className="py-api-default">variadic</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.occupancy--vecoccupancymap.reset" />

#### `VecOccupancyMap.reset`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.occupancy.VecOccupancyMap.reset</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/occupancy.py#L521">Source ↗</a>
</div>
<pre className="py-api-signature"><code>VecOccupancyMap.reset(<span className="py-api-param">env&#95;ids</span> = <span className="py-api-default">None</span>) → <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env&#95;ids</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="vuer_env.occupancy--vecoccupancymap.observe" />

#### `VecOccupancyMap.observe`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.occupancy.VecOccupancyMap.observe</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/occupancy.py#L526">Source ↗</a>
</div>
<pre className="py-api-signature"><code>VecOccupancyMap.observe(<span className="py-api-param">observations</span>, <span className="py-api-param">index</span>: <span className="py-api-type">Callable</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>) → <span className="py-api-type">list</span>[<span className="py-api-type">dict</span>]</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>observations</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>index</code></td><td><code><span className="py-api-type">Callable</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">list</span>[<span className="py-api-type">dict</span>]</code></p>

</div>
</section>

<a id="vuer_env.occupancy--vecoccupancymap.grids" />

#### `VecOccupancyMap.grids`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.occupancy.VecOccupancyMap.grids</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/occupancy.py#L530">Source ↗</a>
</div>
<pre className="py-api-signature"><code>VecOccupancyMap.grids() → <span className="py-api-type">list</span>[<a className="py-api-type" href="/api/wrappers#vuer_env.occupancy--occupancygrid">OccupancyGrid</a>]</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">list</span>[<a className="py-api-type" href="/api/wrappers#vuer_env.occupancy--occupancygrid">OccupancyGrid</a>]</code></p>

</div>
</section>

<a id="vuer_env.occupancy--unknown" />

### `UNKNOWN`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">vuer&#95;env.occupancy.UNKNOWN</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/occupancy.py#L51">Source ↗</a>
</div>
<pre className="py-api-signature"><code>UNKNOWN = 255</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.occupancy--convention" />

### `CONVENTION`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">vuer&#95;env.occupancy.CONVENTION</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/occupancy.py#L52">Source ↗</a>
</div>
<pre className="py-api-signature"><code>CONVENTION = &#x27;row-major; col +x; row +y; row 0 at the low-y edge; cell centre at (col+0.5, row+0.5)&#42;resolution&#x27;</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.occupancy--pose2" />

### `Pose2`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">type alias</span>
<code className="py-api-name">vuer&#95;env.occupancy.Pose2</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/occupancy.py#L56">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Pose2 = <span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, <span className="py-api-type">float</span>, <span className="py-api-type">float</span>]</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.occupancy--public-imports" />

### Public imports

These symbols are available from this module. Their definitions are documented in the linked modules.

- [`Wrapper`](api-wrappers.md#vuer_env.wrappers--wrapper) — `vuer_env.wrappers.Wrapper`
<a id="vuer_env.perturb" />

## vuer_env.perturb

Perturbation wrappers: seeded sensor noise, mount errors, odometry drift and IMU bias.

Simulators give clean ground truth. Noise, drift and systematic errors are env
wrappers, so the same code adds them to a simulator, to the real robot (for
robustness tests on real data) and to the remote client. They change only
observations, never actions.

Four perturbations, each a config object:

* ``SensorNoise``: additive and multiplicative noise and dropout per stream
  (joints, IMU vectors, LiDAR ranges, depth images, odometry, any float leaf);
* ``SystematicMisalignment``: a fixed mount error per sensor (SE(3) for LiDARs
  and camera point clouds, a rotation for IMUs), a clock offset and a latency;
* ``OdometryDrift``: translation and yaw scale errors, a yaw-rate bias and a random
  walk on the chassis odometry; the clean values stay in ``obs["ground_truth"]``;
* ``ImuBias``: gyro and accelerometer bias (initial draw and random walk) and scale.

Use one wrapper with a list (applied in list order)::

```python
env = Perturb(env, [SensorNoise(...), OdometryDrift(...)], seed=0)
env = Perturb.from_preset(env, "s1-measured", seed=0)
env = Perturb.from_config(env, {"seed": 0, "items": [{"kind": "ImuBias", ...}]})
```

or each perturbation on its own: called with an env first, a perturbation class
returns the wrapper, so ``OdometryDrift(SensorNoise(env, ..., seed=0), ..., seed=0,
index=1)`` gives the same values as ``Perturb(env, [SensorNoise(...),
OdometryDrift(...)], seed=0)``. Item ``i`` of a list draws from
``SeedSequence(seed, spawn_key=(i,))``; ``index`` sets ``i`` for a single wrapper.

The wrappers pick the sync (``Perturb``) or async (``AsyncPerturb``) form from the
inner env. ``describe()`` and ``info["perturb"]`` report every item and its
current state (for example the drawn biases).

Streams are addressed by the ``/``-joined path of an observation leaf, with
``fnmatch`` patterns: ``joints/*/position``, ``imus/chassis_imu/angular_velocity``,
``lidars/lidar_front``, ``images/head_rgbd_depth``, ``odometry/pose``. A point
cloud (``{"points", "valid"}``) is one leaf.

<a id="vuer_env.perturb--leaves" />

### `leaves`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.perturb.leaves</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/perturb.py#L80">Source ↗</a>
</div>
<pre className="py-api-signature"><code>leaves(<span className="py-api-param">obs</span>: <span className="py-api-type">Mapping</span>, <span className="py-api-param">prefix</span>: <span className="py-api-type">str</span> = <span className="py-api-default">&#x27;&#x27;</span>)</code></pre>
<div className="py-api-description">

``(path, value)`` of each leaf; a point cloud is one leaf.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>obs</code></td><td><code><span className="py-api-type">Mapping</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>prefix</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default"> = &#x27;&#x27;</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.perturb--perturbation" />

### `Perturbation`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.perturb.Perturbation</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/perturb.py#L195">Source ↗</a>
</div>
<pre className="py-api-signature"><code>class Perturbation</code></pre>
<div className="py-api-description">

Base of the perturbation configs. Called with an env first, it returns the wrapper.

Subclasses are dataclasses and implement ``reset`` and ``apply``. ``notes``
says where each value comes from (``"measured: ..."`` or ``"assumed"``).

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.perturb--perturbation.kind" /><code>kind</code></td><td><code><span className="py-api-type">ClassVar</span>[<span className="py-api-type">str</span>] = &#x27;perturbation&#x27;</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.perturb--perturbation.registry" /><code>registry</code></td><td><code><span className="py-api-type">ClassVar</span>[<span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">type</span>[<a className="py-api-type" href="/api/wrappers#vuer_env.perturb--perturbation">Perturbation</a>]]] = &#123;&#125;</code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.perturb--perturbation.observation_space" />

#### `Perturbation.observation_space`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.perturb.Perturbation.observation&#95;space</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/perturb.py#L219">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Perturbation.observation&#95;space(<span className="py-api-param">space</span>)</code></pre>
<div className="py-api-description">

The observation space after this perturbation (most leave it unchanged).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>space</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.perturb--perturbation.reset" />

#### `Perturbation.reset`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.perturb.Perturbation.reset</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/perturb.py#L223">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Perturbation.reset(<span className="py-api-param">obs</span>: <span className="py-api-type">dict</span>, <span className="py-api-param">rng</span>: <span className="py-api-type">np.random.Generator</span>) → <span className="py-api-type">dict</span></code></pre>
<div className="py-api-description">

Per-episode state (for example drawn biases).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>obs</code></td><td><code><span className="py-api-type">dict</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>rng</code></td><td><code><span className="py-api-type">np.random.Generator</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span></code></p>

</div>
</section>

<a id="vuer_env.perturb--perturbation.apply" />

#### `Perturbation.apply`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.perturb.Perturbation.apply</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/perturb.py#L227">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Perturbation.apply(<span className="py-api-param">obs</span>: <span className="py-api-type">dict</span>, <span className="py-api-param">state</span>: <span className="py-api-type">dict</span>, <span className="py-api-param">rng</span>: <span className="py-api-type">np.random.Generator</span>, <span className="py-api-param">dt</span>: <span className="py-api-type">float</span>) → <span className="py-api-type">dict</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>obs</code></td><td><code><span className="py-api-type">dict</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>state</code></td><td><code><span className="py-api-type">dict</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>rng</code></td><td><code><span className="py-api-type">np.random.Generator</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>dt</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span></code></p>

</div>
</section>

<a id="vuer_env.perturb--perturbation.state_info" />

#### `Perturbation.state_info`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.perturb.Perturbation.state&#95;info</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/perturb.py#L230">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Perturbation.state&#95;info(<span className="py-api-param">state</span>: <span className="py-api-type">dict</span>) → <span className="py-api-type">dict</span></code></pre>
<div className="py-api-description">

The part of the state that ``info["perturb"]`` reports.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>state</code></td><td><code><span className="py-api-type">dict</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span></code></p>

</div>
</section>

<a id="vuer_env.perturb--perturbation.params" />

#### `Perturbation.params`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.perturb.Perturbation.params</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/perturb.py#L234">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Perturbation.params() → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></p>

</div>
</section>

<a id="vuer_env.perturb--perturbation.from_dict" />

#### `Perturbation.from_dict`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class method</span>
<code className="py-api-name">vuer&#95;env.perturb.Perturbation.from&#95;dict</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/perturb.py#L238">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Perturbation.from&#95;dict(<span className="py-api-param">data</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]) → <a className="py-api-type" href="/api/wrappers#vuer_env.perturb--perturbation">Perturbation</a></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>data</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><a className="py-api-type" href="/api/wrappers#vuer_env.perturb--perturbation">Perturbation</a></code></p>

</div>
</section>

<a id="vuer_env.perturb--noise" />

### `Noise`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">dataclass</span>
<code className="py-api-name">vuer&#95;env.perturb.Noise</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/perturb.py#L252">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Noise(<span className="py-api-param">additive&#95;std</span>: <span className="py-api-type">float</span> | <span className="py-api-type">Sequence</span>[<span className="py-api-type">float</span>] = <span className="py-api-default">0.0</span>, <span className="py-api-param">multiplicative&#95;std</span>: <span className="py-api-type">float</span> = <span className="py-api-default">0.0</span>, <span className="py-api-param">dropout</span>: <span className="py-api-type">float</span> = <span className="py-api-default">0.0</span>, <span className="py-api-param">point&#95;dropout</span>: <span className="py-api-type">float</span> = <span className="py-api-default">0.0</span>, <span className="py-api-param">origin</span>: <span className="py-api-type">Sequence</span>[<span className="py-api-type">float</span>] = <span className="py-api-default">(0.0, 0.0, 0.0)</span>)</code></pre>
<div className="py-api-description">

Noise of one stream: ``x * (1 + m) + a`` per element, plus dropout.

LiDAR clouds: noise on the range from ``origin`` (in the cloud frame);
depth images (uint16 mm): the std values are in metres, zero pixels stay zero.
``dropout``: probability that the whole sample repeats the previous one (with its
stamp). ``point_dropout``: fraction of cloud points marked invalid or depth
pixels set to 0 (no return).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>additive&#95;std</code></td><td><code><span className="py-api-type">float</span> | <span className="py-api-type">Sequence</span>[<span className="py-api-type">float</span>]</code><br /><span className="py-api-default"> = 0.0</span></td><td>—</td></tr>
<tr><td><code>multiplicative&#95;std</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = 0.0</span></td><td>—</td></tr>
<tr><td><code>dropout</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = 0.0</span></td><td>—</td></tr>
<tr><td><code>point&#95;dropout</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = 0.0</span></td><td>—</td></tr>
<tr><td><code>origin</code></td><td><code><span className="py-api-type">Sequence</span>[<span className="py-api-type">float</span>]</code><br /><span className="py-api-default"> = (0.0, 0.0, 0.0)</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.perturb--noise.additive&#95;std" /><code>additive&#95;std</code></td><td><code><span className="py-api-type">float</span> | <span className="py-api-type">Sequence</span>[<span className="py-api-type">float</span>] = 0.0</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.perturb--noise.multiplicative&#95;std" /><code>multiplicative&#95;std</code></td><td><code><span className="py-api-type">float</span> = 0.0</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.perturb--noise.dropout" /><code>dropout</code></td><td><code><span className="py-api-type">float</span> = 0.0</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.perturb--noise.point&#95;dropout" /><code>point&#95;dropout</code></td><td><code><span className="py-api-type">float</span> = 0.0</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.perturb--noise.origin" /><code>origin</code></td><td><code><span className="py-api-type">Sequence</span>[<span className="py-api-type">float</span>] = (0.0, 0.0, 0.0)</code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.perturb--sensornoise" />

### `SensorNoise`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">dataclass</span>
<code className="py-api-name">vuer&#95;env.perturb.SensorNoise</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/perturb.py#L270">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SensorNoise(<span className="py-api-param">streams</span>: <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <a className="py-api-type" href="/api/wrappers#vuer_env.perturb--noise">Noise</a>] = <span className="py-api-default">field(default&#95;factory=dict)</span>, <span className="py-api-param">notes</span>: <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">str</span>] = <span className="py-api-default">field(default&#95;factory=dict)</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/wrappers#vuer_env.perturb--perturbation">Perturbation</a></p>
<div className="py-api-description">

Per-stream noise and dropout; ``streams`` maps a path pattern to a ``Noise``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>streams</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <a className="py-api-type" href="/api/wrappers#vuer_env.perturb--noise">Noise</a>]</code><br /><span className="py-api-default"> = field(default&#95;factory=dict)</span></td><td>—</td></tr>
<tr><td><code>notes</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">str</span>]</code><br /><span className="py-api-default"> = field(default&#95;factory=dict)</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.perturb--sensornoise.streams" /><code>streams</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <a className="py-api-type" href="/api/wrappers#vuer_env.perturb--noise">Noise</a>] = field(default&#95;factory=dict)</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.perturb--sensornoise.notes" /><code>notes</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">str</span>] = field(default&#95;factory=dict)</code></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `kind` — from [`vuer_env.perturb.Perturbation`](api-wrappers.md#vuer_env.perturb--perturbation)
- `registry` — from [`vuer_env.perturb.Perturbation`](api-wrappers.md#vuer_env.perturb--perturbation)
- `observation_space` — from [`vuer_env.perturb.Perturbation`](api-wrappers.md#vuer_env.perturb--perturbation)
- `state_info` — from [`vuer_env.perturb.Perturbation`](api-wrappers.md#vuer_env.perturb--perturbation)
- `params` — from [`vuer_env.perturb.Perturbation`](api-wrappers.md#vuer_env.perturb--perturbation)
- `from_dict` — from [`vuer_env.perturb.Perturbation`](api-wrappers.md#vuer_env.perturb--perturbation)

</div>
</section>

<a id="vuer_env.perturb--sensornoise.reset" />

#### `SensorNoise.reset`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.perturb.SensorNoise.reset</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/perturb.py#L285">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SensorNoise.reset(<span className="py-api-param">obs</span>, <span className="py-api-param">rng</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>obs</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>rng</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.perturb--sensornoise.apply" />

#### `SensorNoise.apply`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.perturb.SensorNoise.apply</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/perturb.py#L288">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SensorNoise.apply(<span className="py-api-param">obs</span>, <span className="py-api-param">state</span>, <span className="py-api-param">rng</span>, <span className="py-api-param">dt</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>obs</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>state</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>rng</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>dt</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.perturb--mount" />

### `Mount`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">dataclass</span>
<code className="py-api-name">vuer&#95;env.perturb.Mount</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/perturb.py#L353">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Mount(<span className="py-api-param">rpy&#95;deg</span>: <span className="py-api-type">Sequence</span>[<span className="py-api-type">float</span>] = <span className="py-api-default">(0.0, 0.0, 0.0)</span>, <span className="py-api-param">rotvec&#95;deg</span>: <span className="py-api-type">Sequence</span>[<span className="py-api-type">float</span>] | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">xyz&#95;m</span>: <span className="py-api-type">Sequence</span>[<span className="py-api-type">float</span>] = <span className="py-api-default">(0.0, 0.0, 0.0)</span>, <span className="py-api-param">origin</span>: <span className="py-api-type">Sequence</span>[<span className="py-api-type">float</span>] = <span className="py-api-default">(0.0, 0.0, 0.0)</span>, <span className="py-api-param">time&#95;offset&#95;s</span>: <span className="py-api-type">float</span> = <span className="py-api-default">0.0</span>, <span className="py-api-param">latency&#95;s</span>: <span className="py-api-type">float</span> = <span className="py-api-default">0.0</span>)</code></pre>
<div className="py-api-description">

A fixed mount error of one sensor, as seen in the observation frame.

``rpy_deg`` (or ``rotvec_deg``) and ``xyz_m``: points ``p`` of the sensor become
``R (p - origin) + origin + t``; IMU vectors become ``R^T v`` and the orientation
``q * R``. ``time_offset_s`` shifts the sensor stamp; ``latency_s`` delays the
data and its stamp.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>rpy&#95;deg</code></td><td><code><span className="py-api-type">Sequence</span>[<span className="py-api-type">float</span>]</code><br /><span className="py-api-default"> = (0.0, 0.0, 0.0)</span></td><td>—</td></tr>
<tr><td><code>rotvec&#95;deg</code></td><td><code><span className="py-api-type">Sequence</span>[<span className="py-api-type">float</span>] | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>xyz&#95;m</code></td><td><code><span className="py-api-type">Sequence</span>[<span className="py-api-type">float</span>]</code><br /><span className="py-api-default"> = (0.0, 0.0, 0.0)</span></td><td>—</td></tr>
<tr><td><code>origin</code></td><td><code><span className="py-api-type">Sequence</span>[<span className="py-api-type">float</span>]</code><br /><span className="py-api-default"> = (0.0, 0.0, 0.0)</span></td><td>—</td></tr>
<tr><td><code>time&#95;offset&#95;s</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = 0.0</span></td><td>—</td></tr>
<tr><td><code>latency&#95;s</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = 0.0</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.perturb--mount.rpy&#95;deg" /><code>rpy&#95;deg</code></td><td><code><span className="py-api-type">Sequence</span>[<span className="py-api-type">float</span>] = (0.0, 0.0, 0.0)</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.perturb--mount.rotvec&#95;deg" /><code>rotvec&#95;deg</code></td><td><code><span className="py-api-type">Sequence</span>[<span className="py-api-type">float</span>] | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.perturb--mount.xyz&#95;m" /><code>xyz&#95;m</code></td><td><code><span className="py-api-type">Sequence</span>[<span className="py-api-type">float</span>] = (0.0, 0.0, 0.0)</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.perturb--mount.origin" /><code>origin</code></td><td><code><span className="py-api-type">Sequence</span>[<span className="py-api-type">float</span>] = (0.0, 0.0, 0.0)</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.perturb--mount.time&#95;offset&#95;s" /><code>time&#95;offset&#95;s</code></td><td><code><span className="py-api-type">float</span> = 0.0</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.perturb--mount.latency&#95;s" /><code>latency&#95;s</code></td><td><code><span className="py-api-type">float</span> = 0.0</code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.perturb--mount.matrix" />

#### `Mount.matrix`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.perturb.Mount.matrix</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/perturb.py#L369">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Mount.matrix() → <span className="py-api-type">np.ndarray</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">np.ndarray</span></code></p>

</div>
</section>

<a id="vuer_env.perturb--systematicmisalignment" />

### `SystematicMisalignment`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">dataclass</span>
<code className="py-api-name">vuer&#95;env.perturb.SystematicMisalignment</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/perturb.py#L374">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SystematicMisalignment(<span className="py-api-param">sensors</span>: <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <a className="py-api-type" href="/api/wrappers#vuer_env.perturb--mount">Mount</a>] = <span className="py-api-default">field(default&#95;factory=dict)</span>, <span className="py-api-param">notes</span>: <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">str</span>] = <span className="py-api-default">field(default&#95;factory=dict)</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/wrappers#vuer_env.perturb--perturbation">Perturbation</a></p>
<div className="py-api-description">

Fixed extrinsic error, clock offset and latency per sensor (``sensors``: name -&gt; Mount).

The sensor name selects ``lidars/<name>``, ``images/<name>_pointcloud`` and
``imus/<name>/*``. RGB and depth images are not re-rendered: their mount error is
reported in ``info["perturb"]`` only; their time offset and latency apply.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>sensors</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <a className="py-api-type" href="/api/wrappers#vuer_env.perturb--mount">Mount</a>]</code><br /><span className="py-api-default"> = field(default&#95;factory=dict)</span></td><td>—</td></tr>
<tr><td><code>notes</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">str</span>]</code><br /><span className="py-api-default"> = field(default&#95;factory=dict)</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.perturb--systematicmisalignment.sensors" /><code>sensors</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <a className="py-api-type" href="/api/wrappers#vuer_env.perturb--mount">Mount</a>] = field(default&#95;factory=dict)</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.perturb--systematicmisalignment.notes" /><code>notes</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">str</span>] = field(default&#95;factory=dict)</code></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `kind` — from [`vuer_env.perturb.Perturbation`](api-wrappers.md#vuer_env.perturb--perturbation)
- `registry` — from [`vuer_env.perturb.Perturbation`](api-wrappers.md#vuer_env.perturb--perturbation)
- `observation_space` — from [`vuer_env.perturb.Perturbation`](api-wrappers.md#vuer_env.perturb--perturbation)
- `state_info` — from [`vuer_env.perturb.Perturbation`](api-wrappers.md#vuer_env.perturb--perturbation)
- `params` — from [`vuer_env.perturb.Perturbation`](api-wrappers.md#vuer_env.perturb--perturbation)
- `from_dict` — from [`vuer_env.perturb.Perturbation`](api-wrappers.md#vuer_env.perturb--perturbation)

</div>
</section>

<a id="vuer_env.perturb--systematicmisalignment.reset" />

#### `SystematicMisalignment.reset`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.perturb.SystematicMisalignment.reset</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/perturb.py#L405">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SystematicMisalignment.reset(<span className="py-api-param">obs</span>, <span className="py-api-param">rng</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>obs</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>rng</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.perturb--systematicmisalignment.apply" />

#### `SystematicMisalignment.apply`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.perturb.SystematicMisalignment.apply</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/perturb.py#L408">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SystematicMisalignment.apply(<span className="py-api-param">obs</span>, <span className="py-api-param">state</span>, <span className="py-api-param">rng</span>, <span className="py-api-param">dt</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>obs</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>state</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>rng</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>dt</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.perturb--odometrydrift" />

### `OdometryDrift`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">dataclass</span>
<code className="py-api-name">vuer&#95;env.perturb.OdometryDrift</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/perturb.py#L466">Source ↗</a>
</div>
<pre className="py-api-signature"><code>OdometryDrift(<span className="py-api-param">scale</span>: <span className="py-api-type">float</span> = <span className="py-api-default">0.0</span>, <span className="py-api-param">yaw&#95;scale</span>: <span className="py-api-type">float</span> = <span className="py-api-default">0.0</span>, <span className="py-api-param">yaw&#95;rate&#95;bias</span>: <span className="py-api-type">float</span> = <span className="py-api-default">0.0</span>, <span className="py-api-param">position&#95;walk</span>: <span className="py-api-type">float</span> = <span className="py-api-default">0.0</span>, <span className="py-api-param">yaw&#95;walk</span>: <span className="py-api-type">float</span> = <span className="py-api-default">0.0</span>, <span className="py-api-param">key</span>: <span className="py-api-type">str</span> = <span className="py-api-default">&#x27;odometry&#x27;</span>, <span className="py-api-param">notes</span>: <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">str</span>] = <span className="py-api-default">field(default&#95;factory=dict)</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/wrappers#vuer_env.perturb--perturbation">Perturbation</a></p>
<div className="py-api-description">

Drift of the planar odometry ``obs[key]`` (``pose`` [x, y, yaw], ``velocity`` [vx, vy, wz]).

Each step integrates the clean increments with ``(1 + scale)`` on translation,
``(1 + yaw_scale)`` and ``yaw_rate_bias`` (rad/s) on yaw, plus random walks of
``position_walk`` (m/sqrt(s)) and ``yaw_walk`` (rad/sqrt(s)). With no
``odometry`` entry it drifts ``chassis`` (the real robot's chassis joint state).
The clean values go to ``obs["ground_truth"][key]`` (first wrapper wins).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>scale</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = 0.0</span></td><td>—</td></tr>
<tr><td><code>yaw&#95;scale</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = 0.0</span></td><td>—</td></tr>
<tr><td><code>yaw&#95;rate&#95;bias</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = 0.0</span></td><td>—</td></tr>
<tr><td><code>position&#95;walk</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = 0.0</span></td><td>—</td></tr>
<tr><td><code>yaw&#95;walk</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = 0.0</span></td><td>—</td></tr>
<tr><td><code>key</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default"> = &#x27;odometry&#x27;</span></td><td>—</td></tr>
<tr><td><code>notes</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">str</span>]</code><br /><span className="py-api-default"> = field(default&#95;factory=dict)</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.perturb--odometrydrift.scale" /><code>scale</code></td><td><code><span className="py-api-type">float</span> = 0.0</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.perturb--odometrydrift.yaw&#95;scale" /><code>yaw&#95;scale</code></td><td><code><span className="py-api-type">float</span> = 0.0</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.perturb--odometrydrift.yaw&#95;rate&#95;bias" /><code>yaw&#95;rate&#95;bias</code></td><td><code><span className="py-api-type">float</span> = 0.0</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.perturb--odometrydrift.position&#95;walk" /><code>position&#95;walk</code></td><td><code><span className="py-api-type">float</span> = 0.0</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.perturb--odometrydrift.yaw&#95;walk" /><code>yaw&#95;walk</code></td><td><code><span className="py-api-type">float</span> = 0.0</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.perturb--odometrydrift.key" /><code>key</code></td><td><code><span className="py-api-type">str</span> = &#x27;odometry&#x27;</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.perturb--odometrydrift.notes" /><code>notes</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">str</span>] = field(default&#95;factory=dict)</code></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `kind` — from [`vuer_env.perturb.Perturbation`](api-wrappers.md#vuer_env.perturb--perturbation)
- `registry` — from [`vuer_env.perturb.Perturbation`](api-wrappers.md#vuer_env.perturb--perturbation)
- `params` — from [`vuer_env.perturb.Perturbation`](api-wrappers.md#vuer_env.perturb--perturbation)
- `from_dict` — from [`vuer_env.perturb.Perturbation`](api-wrappers.md#vuer_env.perturb--perturbation)

</div>
</section>

<a id="vuer_env.perturb--odometrydrift.observation_space" />

#### `OdometryDrift.observation_space`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.perturb.OdometryDrift.observation&#95;space</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/perturb.py#L490">Source ↗</a>
</div>
<pre className="py-api-signature"><code>OdometryDrift.observation&#95;space(<span className="py-api-param">space</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>space</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.perturb--odometrydrift.reset" />

#### `OdometryDrift.reset`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.perturb.OdometryDrift.reset</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/perturb.py#L501">Source ↗</a>
</div>
<pre className="py-api-signature"><code>OdometryDrift.reset(<span className="py-api-param">obs</span>, <span className="py-api-param">rng</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>obs</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>rng</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.perturb--odometrydrift.apply" />

#### `OdometryDrift.apply`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.perturb.OdometryDrift.apply</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/perturb.py#L506">Source ↗</a>
</div>
<pre className="py-api-signature"><code>OdometryDrift.apply(<span className="py-api-param">obs</span>, <span className="py-api-param">state</span>, <span className="py-api-param">rng</span>, <span className="py-api-param">dt</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>obs</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>state</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>rng</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>dt</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.perturb--odometrydrift.state_info" />

#### `OdometryDrift.state_info`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.perturb.OdometryDrift.state&#95;info</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/perturb.py#L543">Source ↗</a>
</div>
<pre className="py-api-signature"><code>OdometryDrift.state&#95;info(<span className="py-api-param">state</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>state</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.perturb--imubias" />

### `ImuBias`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">dataclass</span>
<code className="py-api-name">vuer&#95;env.perturb.ImuBias</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/perturb.py#L551">Source ↗</a>
</div>
<pre className="py-api-signature"><code>ImuBias(<span className="py-api-param">imus</span>: <span className="py-api-type">str</span> = <span className="py-api-default">&#x27;&#42;&#x27;</span>, <span className="py-api-param">gyro&#95;bias</span>: <span className="py-api-type">float</span> | <span className="py-api-type">Sequence</span>[<span className="py-api-type">float</span>] = <span className="py-api-default">0.0</span>, <span className="py-api-param">gyro&#95;bias&#95;std</span>: <span className="py-api-type">float</span> = <span className="py-api-default">0.0</span>, <span className="py-api-param">gyro&#95;walk</span>: <span className="py-api-type">float</span> = <span className="py-api-default">0.0</span>, <span className="py-api-param">gyro&#95;scale</span>: <span className="py-api-type">float</span> = <span className="py-api-default">0.0</span>, <span className="py-api-param">accel&#95;bias</span>: <span className="py-api-type">float</span> | <span className="py-api-type">Sequence</span>[<span className="py-api-type">float</span>] = <span className="py-api-default">0.0</span>, <span className="py-api-param">accel&#95;bias&#95;std</span>: <span className="py-api-type">float</span> = <span className="py-api-default">0.0</span>, <span className="py-api-param">accel&#95;walk</span>: <span className="py-api-type">float</span> = <span className="py-api-default">0.0</span>, <span className="py-api-param">accel&#95;scale</span>: <span className="py-api-type">float</span> = <span className="py-api-default">0.0</span>, <span className="py-api-param">notes</span>: <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">str</span>] = <span className="py-api-default">field(default&#95;factory=dict)</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/wrappers#vuer_env.perturb--perturbation">Perturbation</a></p>
<div className="py-api-description">

Gyro (rad/s) and accelerometer (g) bias and scale per IMU (``imus``: name pattern).

At reset each IMU draws a bias ``gyro_bias + N(0, gyro_bias_std)``; then the bias
walks by ``gyro_walk`` (rad/s/sqrt(s)) per step. The reading is
``(1 + scale) * v + bias``. The same fields with ``accel_`` act on the accelerometer.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>imus</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default"> = &#x27;&#42;&#x27;</span></td><td>—</td></tr>
<tr><td><code>gyro&#95;bias</code></td><td><code><span className="py-api-type">float</span> | <span className="py-api-type">Sequence</span>[<span className="py-api-type">float</span>]</code><br /><span className="py-api-default"> = 0.0</span></td><td>—</td></tr>
<tr><td><code>gyro&#95;bias&#95;std</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = 0.0</span></td><td>—</td></tr>
<tr><td><code>gyro&#95;walk</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = 0.0</span></td><td>—</td></tr>
<tr><td><code>gyro&#95;scale</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = 0.0</span></td><td>—</td></tr>
<tr><td><code>accel&#95;bias</code></td><td><code><span className="py-api-type">float</span> | <span className="py-api-type">Sequence</span>[<span className="py-api-type">float</span>]</code><br /><span className="py-api-default"> = 0.0</span></td><td>—</td></tr>
<tr><td><code>accel&#95;bias&#95;std</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = 0.0</span></td><td>—</td></tr>
<tr><td><code>accel&#95;walk</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = 0.0</span></td><td>—</td></tr>
<tr><td><code>accel&#95;scale</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = 0.0</span></td><td>—</td></tr>
<tr><td><code>notes</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">str</span>]</code><br /><span className="py-api-default"> = field(default&#95;factory=dict)</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.perturb--imubias.imus" /><code>imus</code></td><td><code><span className="py-api-type">str</span> = &#x27;&#42;&#x27;</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.perturb--imubias.gyro&#95;bias" /><code>gyro&#95;bias</code></td><td><code><span className="py-api-type">float</span> | <span className="py-api-type">Sequence</span>[<span className="py-api-type">float</span>] = 0.0</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.perturb--imubias.gyro&#95;bias&#95;std" /><code>gyro&#95;bias&#95;std</code></td><td><code><span className="py-api-type">float</span> = 0.0</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.perturb--imubias.gyro&#95;walk" /><code>gyro&#95;walk</code></td><td><code><span className="py-api-type">float</span> = 0.0</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.perturb--imubias.gyro&#95;scale" /><code>gyro&#95;scale</code></td><td><code><span className="py-api-type">float</span> = 0.0</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.perturb--imubias.accel&#95;bias" /><code>accel&#95;bias</code></td><td><code><span className="py-api-type">float</span> | <span className="py-api-type">Sequence</span>[<span className="py-api-type">float</span>] = 0.0</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.perturb--imubias.accel&#95;bias&#95;std" /><code>accel&#95;bias&#95;std</code></td><td><code><span className="py-api-type">float</span> = 0.0</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.perturb--imubias.accel&#95;walk" /><code>accel&#95;walk</code></td><td><code><span className="py-api-type">float</span> = 0.0</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.perturb--imubias.accel&#95;scale" /><code>accel&#95;scale</code></td><td><code><span className="py-api-type">float</span> = 0.0</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.perturb--imubias.notes" /><code>notes</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">str</span>] = field(default&#95;factory=dict)</code></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `kind` — from [`vuer_env.perturb.Perturbation`](api-wrappers.md#vuer_env.perturb--perturbation)
- `registry` — from [`vuer_env.perturb.Perturbation`](api-wrappers.md#vuer_env.perturb--perturbation)
- `observation_space` — from [`vuer_env.perturb.Perturbation`](api-wrappers.md#vuer_env.perturb--perturbation)
- `params` — from [`vuer_env.perturb.Perturbation`](api-wrappers.md#vuer_env.perturb--perturbation)
- `from_dict` — from [`vuer_env.perturb.Perturbation`](api-wrappers.md#vuer_env.perturb--perturbation)

</div>
</section>

<a id="vuer_env.perturb--imubias.reset" />

#### `ImuBias.reset`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.perturb.ImuBias.reset</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/perturb.py#L576">Source ↗</a>
</div>
<pre className="py-api-signature"><code>ImuBias.reset(<span className="py-api-param">obs</span>, <span className="py-api-param">rng</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>obs</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>rng</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.perturb--imubias.apply" />

#### `ImuBias.apply`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.perturb.ImuBias.apply</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/perturb.py#L585">Source ↗</a>
</div>
<pre className="py-api-signature"><code>ImuBias.apply(<span className="py-api-param">obs</span>, <span className="py-api-param">state</span>, <span className="py-api-param">rng</span>, <span className="py-api-param">dt</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>obs</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>state</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>rng</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>dt</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.perturb--imubias.state_info" />

#### `ImuBias.state_info`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.perturb.ImuBias.state&#95;info</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/perturb.py#L604">Source ↗</a>
</div>
<pre className="py-api-signature"><code>ImuBias.state&#95;info(<span className="py-api-param">state</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>state</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.perturb--perturb" />

### `Perturb`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.perturb.Perturb</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/perturb.py#L766">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Perturb(<span className="py-api-param">env</span>, <span className="py-api-param">items</span>: <span className="py-api-type">Sequence</span>[<a className="py-api-type" href="/api/wrappers#vuer_env.perturb--perturbation">Perturbation</a> | <span className="py-api-type">Mapping</span>], *, <span className="py-api-param">seed</span>: <span className="py-api-type">int</span> = <span className="py-api-default">0</span>, <span className="py-api-param">index</span>: <span className="py-api-type">int</span> = <span className="py-api-default">0</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/wrappers#vuer_env.perturb--_perturblogic">&#95;PerturbLogic</a>, <a className="py-api-type" href="/api/wrappers#vuer_env.wrappers--wrapper">Wrapper</a></p>
<div className="py-api-description">

Apply a list of perturbations, in order, to the observations of a sync env.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>items</code></td><td><code><span className="py-api-type">Sequence</span>[<a className="py-api-type" href="/api/wrappers#vuer_env.perturb--perturbation">Perturbation</a> | <span className="py-api-type">Mapping</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>seed</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default"> = 0</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>index</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default"> = 0</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `observation_space` — from [`vuer_env.perturb._PerturbLogic`](api-wrappers.md#vuer_env.perturb--_perturblogic)
- `describe` — from [`vuer_env.perturb._PerturbLogic`](api-wrappers.md#vuer_env.perturb--_perturblogic)
- `level` — from [`vuer_env.perturb._PerturbLogic`](api-wrappers.md#vuer_env.perturb--_perturblogic)
- `on_reset` — from [`vuer_env.perturb._PerturbLogic`](api-wrappers.md#vuer_env.perturb--_perturblogic)
- `on_step` — from [`vuer_env.perturb._PerturbLogic`](api-wrappers.md#vuer_env.perturb--_perturblogic)
- `observation` — from [`vuer_env.perturb._PerturbLogic`](api-wrappers.md#vuer_env.perturb--_perturblogic)
- `from_preset` — from [`vuer_env.perturb._PerturbLogic`](api-wrappers.md#vuer_env.perturb--_perturblogic)
- `from_config` — from [`vuer_env.perturb._PerturbLogic`](api-wrappers.md#vuer_env.perturb--_perturblogic)
- `reset` — from [`vuer_env.wrappers.Wrapper`](api-wrappers.md#vuer_env.wrappers--wrapper)
- `step` — from [`vuer_env.wrappers.Wrapper`](api-wrappers.md#vuer_env.wrappers--wrapper)
- `close` — from [`vuer_env.wrappers.Wrapper`](api-wrappers.md#vuer_env.wrappers--wrapper)
- `spec` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `action_space` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `action` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `on_modes` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `env` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `unwrapped` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `layers` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `levels` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)

</div>
</section>

<a id="vuer_env.perturb--perturb.__init__" />

#### `Perturb.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.perturb.Perturb.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/perturb.py#L769">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Perturb.&#95;&#95;init&#95;&#95;(<span className="py-api-param">env</span>, <span className="py-api-param">items</span>: <span className="py-api-type">Sequence</span>[<a className="py-api-type" href="/api/wrappers#vuer_env.perturb--perturbation">Perturbation</a> | <span className="py-api-type">Mapping</span>], *, <span className="py-api-param">seed</span>: <span className="py-api-type">int</span> = <span className="py-api-default">0</span>, <span className="py-api-param">index</span>: <span className="py-api-type">int</span> = <span className="py-api-default">0</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>items</code></td><td><code><span className="py-api-type">Sequence</span>[<a className="py-api-type" href="/api/wrappers#vuer_env.perturb--perturbation">Perturbation</a> | <span className="py-api-type">Mapping</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>seed</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default"> = 0</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>index</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default"> = 0</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.perturb--asyncperturb" />

### `AsyncPerturb`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.perturb.AsyncPerturb</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/perturb.py#L776">Source ↗</a>
</div>
<pre className="py-api-signature"><code>AsyncPerturb(<span className="py-api-param">env</span>, <span className="py-api-param">items</span>: <span className="py-api-type">Sequence</span>[<a className="py-api-type" href="/api/wrappers#vuer_env.perturb--perturbation">Perturbation</a> | <span className="py-api-type">Mapping</span>], *, <span className="py-api-param">seed</span>: <span className="py-api-type">int</span> = <span className="py-api-default">0</span>, <span className="py-api-param">index</span>: <span className="py-api-type">int</span> = <span className="py-api-default">0</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/wrappers#vuer_env.perturb--_perturblogic">&#95;PerturbLogic</a>, <a className="py-api-type" href="/api/wrappers#vuer_env.wrappers--asyncwrapper">AsyncWrapper</a></p>
<div className="py-api-description">

Async twin of ``Perturb``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>items</code></td><td><code><span className="py-api-type">Sequence</span>[<a className="py-api-type" href="/api/wrappers#vuer_env.perturb--perturbation">Perturbation</a> | <span className="py-api-type">Mapping</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>seed</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default"> = 0</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>index</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default"> = 0</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `observation_space` — from [`vuer_env.perturb._PerturbLogic`](api-wrappers.md#vuer_env.perturb--_perturblogic)
- `describe` — from [`vuer_env.perturb._PerturbLogic`](api-wrappers.md#vuer_env.perturb--_perturblogic)
- `level` — from [`vuer_env.perturb._PerturbLogic`](api-wrappers.md#vuer_env.perturb--_perturblogic)
- `on_reset` — from [`vuer_env.perturb._PerturbLogic`](api-wrappers.md#vuer_env.perturb--_perturblogic)
- `on_step` — from [`vuer_env.perturb._PerturbLogic`](api-wrappers.md#vuer_env.perturb--_perturblogic)
- `observation` — from [`vuer_env.perturb._PerturbLogic`](api-wrappers.md#vuer_env.perturb--_perturblogic)
- `from_preset` — from [`vuer_env.perturb._PerturbLogic`](api-wrappers.md#vuer_env.perturb--_perturblogic)
- `from_config` — from [`vuer_env.perturb._PerturbLogic`](api-wrappers.md#vuer_env.perturb--_perturblogic)
- `reset` — from [`vuer_env.wrappers.AsyncWrapper`](api-wrappers.md#vuer_env.wrappers--asyncwrapper)
- `step` — from [`vuer_env.wrappers.AsyncWrapper`](api-wrappers.md#vuer_env.wrappers--asyncwrapper)
- `close` — from [`vuer_env.wrappers.AsyncWrapper`](api-wrappers.md#vuer_env.wrappers--asyncwrapper)
- `spec` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `action_space` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `action` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `on_modes` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `env` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `unwrapped` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `layers` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `levels` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)

</div>
</section>

<a id="vuer_env.perturb--asyncperturb.__init__" />

#### `AsyncPerturb.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.perturb.AsyncPerturb.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/perturb.py#L779">Source ↗</a>
</div>
<pre className="py-api-signature"><code>AsyncPerturb.&#95;&#95;init&#95;&#95;(<span className="py-api-param">env</span>, <span className="py-api-param">items</span>: <span className="py-api-type">Sequence</span>[<a className="py-api-type" href="/api/wrappers#vuer_env.perturb--perturbation">Perturbation</a> | <span className="py-api-type">Mapping</span>], *, <span className="py-api-param">seed</span>: <span className="py-api-type">int</span> = <span className="py-api-default">0</span>, <span className="py-api-param">index</span>: <span className="py-api-type">int</span> = <span className="py-api-default">0</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>items</code></td><td><code><span className="py-api-type">Sequence</span>[<a className="py-api-type" href="/api/wrappers#vuer_env.perturb--perturbation">Perturbation</a> | <span className="py-api-type">Mapping</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>seed</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default"> = 0</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>index</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default"> = 0</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.perturb--wrap" />

### `wrap`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.perturb.wrap</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/perturb.py#L786">Source ↗</a>
</div>
<pre className="py-api-signature"><code>wrap(<span className="py-api-param">env</span>, <span className="py-api-param">items</span>, *, <span className="py-api-param">seed</span>: <span className="py-api-type">int</span> = <span className="py-api-default">0</span>, <span className="py-api-param">index</span>: <span className="py-api-type">int</span> = <span className="py-api-default">0</span>)</code></pre>
<div className="py-api-description">

``Perturb`` or ``AsyncPerturb``, whichever fits ``env``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>items</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>seed</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default"> = 0</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>index</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default"> = 0</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.perturb--config_fields" />

### `config_fields`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.perturb.config&#95;fields</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/perturb.py#L792">Source ↗</a>
</div>
<pre className="py-api-signature"><code>config&#95;fields(<span className="py-api-param">kind</span>: <span className="py-api-type">str</span>) → <span className="py-api-type">list</span>[<span className="py-api-type">str</span>]</code></pre>
<div className="py-api-description">

Field names of one perturbation kind (for UIs and JSON configs).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>kind</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">list</span>[<span className="py-api-type">str</span>]</code></p>

</div>
</section>

<a id="vuer_env.perturb--presets" />

### `PRESETS`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">vuer&#95;env.perturb.PRESETS</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/perturb.py#L611">Source ↗</a>
</div>
<pre className="py-api-signature"><code>PRESETS: <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">list</span>[<span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]]] = &#123;&#x27;s1-measured&#x27;: [&#123;&#x27;kind&#x27;: &#x27;SensorNoise&#x27;, &#x27;streams&#x27;: &#123;&#x27;joints/&#42;/position&#x27;: &#123;&#x27;additive&#95;std&#x27;: 7e-06&#125;, &#x27;joints/&#42;/velocity&#x27;: &#123;&#x27;additive&#95;std&#x27;: 0.0005&#125;, &#x27;imus/chassis&#95;imu/angular&#95;velocity&#x27;: &#123;&#x27;additive&#95;std&#x27;: [0.00143, 0.00125, 0.00117]&#125;, &#x27;imus/chassis&#95;imu/linear&#95;acceleration&#x27;: &#123;&#x27;additive&#95;std&#x27;: [0.00042, 0.00043, 0.00051]&#125;, &#x27;imus/lidar&#95;&#42;&#95;imu/angular&#95;velocity&#x27;: &#123;&#x27;additive&#95;std&#x27;: [0.00136, 0.00085, 0.00097]&#125;, &#x27;imus/lidar&#95;&#42;&#95;imu/linear&#95;acceleration&#x27;: &#123;&#x27;additive&#95;std&#x27;: 0.0005&#125;, &#x27;lidars/&#42;&#x27;: &#123;&#x27;additive&#95;std&#x27;: 0.02&#125;, &#x27;images/&#42;&#95;depth&#x27;: &#123;&#x27;multiplicative&#95;std&#x27;: 0.01&#125;&#125;, &#x27;notes&#x27;: &#123;&#x27;joints&#x27;: &#x27;measured: std at rest of /astribot&#95;whole&#95;body/joint&#95;states, 400 samples, 2026-11-22 (position 2e-6..1e-5 rad, velocity 2e-4..9e-4 rad/s)&#x27;, &#x27;chassis&#95;imu&#x27;: &#x27;measured: std at rest, 830 samples, 2026-11-22 (docs/evidence/imu-real-samples.json)&#x27;, &#x27;lidar imu gyro&#x27;: &#x27;measured: /livox/imu&#95;front std at rest, 663 samples&#x27;, &#x27;lidar imu accel&#x27;: &#x27;assumed&#x27;, &#x27;lidars&#x27;: &#x27;assumed: Livox Mid-360 range accuracy class (2 cm)&#x27;, &#x27;depth&#x27;: &#x27;assumed: 1 % of range&#x27;&#125;&#125;, &#123;&#x27;kind&#x27;: &#x27;SystematicMisalignment&#x27;, &#x27;sensors&#x27;: &#123;&#x27;lidar&#95;rear&#x27;: &#123;&#x27;rotvec&#95;deg&#x27;: [0.2658, -0.4136, -1.5487], &#x27;xyz&#95;m&#x27;: [-0.0007, 0.0044, -0.0007]&#125;&#125;, &#x27;notes&#x27;: &#123;&#x27;lidar&#95;rear&#x27;: &#x27;measured: rear LiDAR residual against the front, 1.62 deg, 2026-11-20 (studio/src/lidar-alignment.json); the error is applied, not removed&#x27;&#125;&#125;, &#123;&#x27;kind&#x27;: &#x27;ImuBias&#x27;, &#x27;imus&#x27;: &#x27;lidar&#95;front&#95;imu&#x27;, &#x27;gyro&#95;bias&#x27;: [-0.0331, 0.00411, -0.0067], &#x27;gyro&#95;walk&#x27;: 1e-05, &#x27;notes&#x27;: &#123;&#x27;gyro&#95;bias&#x27;: &#x27;measured: /livox/imu&#95;front mean at rest, 2026-11-22&#x27;, &#x27;gyro&#95;walk&#x27;: &#x27;assumed&#x27;&#125;&#125;, &#123;&#x27;kind&#x27;: &#x27;OdometryDrift&#x27;, &#x27;scale&#x27;: 0.01, &#x27;yaw&#95;scale&#x27;: 0.01, &#x27;yaw&#95;rate&#95;bias&#x27;: 0.001, &#x27;position&#95;walk&#x27;: 0.002, &#x27;yaw&#95;walk&#x27;: 0.001, &#x27;notes&#x27;: &#123;&#x27;all&#x27;: &#x27;assumed: S1 odometry drift is not measured yet&#x27;&#125;&#125;]&#125;</code></pre>
<div className="py-api-description">

</div>
</section>
<a id="vuer_env.perturb--_perturblogic" />

### `_PerturbLogic`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.perturb.&#95;PerturbLogic</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/perturb.py#L687">Source ↗</a>
</div>
<pre className="py-api-signature"><code>class &#95;PerturbLogic</code></pre>
<div className="py-api-description">

Item states, seeds and ``info["perturb"]``, shared by ``Perturb`` and ``AsyncPerturb``.

</div>
</section>

<a id="vuer_env.perturb--_perturblogic.observation_space" />

#### `_PerturbLogic.observation_space`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.perturb.&#95;PerturbLogic.observation&#95;space</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/perturb.py#L703">Source ↗</a>
</div>
<pre className="py-api-signature"><code>&#95;PerturbLogic.observation&#95;space</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.perturb--_perturblogic.describe" />

#### `_PerturbLogic.describe`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.perturb.&#95;PerturbLogic.describe</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/perturb.py#L709">Source ↗</a>
</div>
<pre className="py-api-signature"><code>&#95;PerturbLogic.describe() → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></pre>
<div className="py-api-description">

Seed, first index and every item with its parameters.

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></p>

</div>
</section>

<a id="vuer_env.perturb--_perturblogic.level" />

#### `_PerturbLogic.level`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.perturb.&#95;PerturbLogic.level</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/perturb.py#L717">Source ↗</a>
</div>
<pre className="py-api-signature"><code>&#95;PerturbLogic.level(<span className="py-api-param">inner&#95;rate&#95;hz</span>)</code></pre>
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

<a id="vuer_env.perturb--_perturblogic.on_reset" />

#### `_PerturbLogic.on_reset`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.perturb.&#95;PerturbLogic.on&#95;reset</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/perturb.py#L720">Source ↗</a>
</div>
<pre className="py-api-signature"><code>&#95;PerturbLogic.on&#95;reset(<span className="py-api-param">observation</span>, <span className="py-api-param">info</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>observation</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>info</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.perturb--_perturblogic.on_step" />

#### `_PerturbLogic.on_step`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.perturb.&#95;PerturbLogic.on&#95;step</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/perturb.py#L723">Source ↗</a>
</div>
<pre className="py-api-signature"><code>&#95;PerturbLogic.on&#95;step(<span className="py-api-param">observation</span>, <span className="py-api-param">info</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>observation</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>info</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.perturb--_perturblogic.observation" />

#### `_PerturbLogic.observation`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.perturb.&#95;PerturbLogic.observation</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/perturb.py#L726">Source ↗</a>
</div>
<pre className="py-api-signature"><code>&#95;PerturbLogic.observation(<span className="py-api-param">observation</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>observation</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.perturb--_perturblogic.from_preset" />

#### `_PerturbLogic.from_preset`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class method</span>
<code className="py-api-name">vuer&#95;env.perturb.&#95;PerturbLogic.from&#95;preset</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/perturb.py#L751">Source ↗</a>
</div>
<pre className="py-api-signature"><code>&#95;PerturbLogic.from&#95;preset(<span className="py-api-param">env</span>, <span className="py-api-param">name</span>: <span className="py-api-type">str</span>, *, <span className="py-api-param">seed</span>: <span className="py-api-type">int</span> = <span className="py-api-default">0</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>name</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>seed</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default"> = 0</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.perturb--_perturblogic.from_config" />

#### `_PerturbLogic.from_config`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class method</span>
<code className="py-api-name">vuer&#95;env.perturb.&#95;PerturbLogic.from&#95;config</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/perturb.py#L757">Source ↗</a>
</div>
<pre className="py-api-signature"><code>&#95;PerturbLogic.from&#95;config(<span className="py-api-param">env</span>, <span className="py-api-param">config</span>)</code></pre>
<div className="py-api-description">

``{"seed": int, "items": [{"kind": ..., ...}], "preset": name}`` or its JSON text.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>config</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.perturb--public-imports" />

### Public imports

These symbols are available from this module. Their definitions are documented in the linked modules.

- [`Dict`](api-spaces.md#vuer_env.spaces--dict) — `vuer_env.spaces.Dict`
- [`AsyncWrapper`](api-wrappers.md#vuer_env.wrappers--asyncwrapper) — `vuer_env.wrappers.AsyncWrapper`
- [`Wrapper`](api-wrappers.md#vuer_env.wrappers--wrapper) — `vuer_env.wrappers.Wrapper`
- [`is_async_env`](api-wrappers.md#vuer_env.wrappers--is_async_env) — `vuer_env.wrappers.is_async_env`
<a id="vuer_env.wrappers" />

## vuer_env.wrappers

Env wrappers: change actions or observations without changing the backend.

A wrapper is an env that contains a different env (``self.env``). It has the
same interface (``Env`` or ``AsyncEnv``) and passes every call to the inner env,
except the calls that it changes. Wrappers stack: ``DeltaJointAction(Wrapper(env))``.
The inner env can be any ``Env`` (``Wrapper``) or ``AsyncEnv`` (``AsyncWrapper``):
a simulator, a robot backend, a controller or the remote client.

Each wrapper has one sync class and one async class. The transformation logic
is written once as plain methods (``action``, ``observation``, ``on_reset``,
``on_step``, ``on_modes``), so the two classes always behave the same.

Wrappers and controllers (``vuer_env.controller``) are both ``Layer`` objects:
``unwrapped`` is the innermost env, ``layers`` is the chain from the outside in,
and ``levels`` describes the stack from the inside out.

Included wrappers:

* ``DeltaJointAction``: relative joint targets, per part.
* ``DeltaPoseAction``: relative end-effector poses, in the base frame or the
  tool frame.

Delta actions are relative to the last *commanded* target (``reference="target"``,
the default) or to the last *measured* value (``reference="measured"``). A delta
wrapper changes only the parts whose current mode (from ``step(..., modes=)``) is
position-like; it passes the other parts through unchanged.

<a id="vuer_env.wrappers--layer" />

### `Layer`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.wrappers.Layer</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L49">Source ↗</a>
</div>
<pre className="py-api-signature"><code>class Layer</code></pre>
<div className="py-api-description">

An env that contains an inner env, ``self.env``. Wrappers and controllers are layers.

Subclasses give ``level`` (their own entry in ``levels``).

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.wrappers--layer.env" /><code>env</code></td><td><code><span className="py-api-type">Any</span></code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.wrappers--layer.unwrapped" />

#### `Layer.unwrapped`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.wrappers.Layer.unwrapped</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L58">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Layer.unwrapped</code></pre>
<div className="py-api-description">

The innermost env, below every wrapper and controller.

</div>
</section>

<a id="vuer_env.wrappers--layer.layers" />

#### `Layer.layers`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.wrappers.Layer.layers</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L66">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Layer.layers: <span className="py-api-type">list</span></code></pre>
<div className="py-api-description">

This stack from the outside in: this layer first, the innermost env last.

<p className="py-api-section-label">Type</p>
<p><code><span className="py-api-type">list</span></code></p>

</div>
</section>

<a id="vuer_env.wrappers--layer.levels" />

#### `Layer.levels`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.wrappers.Layer.levels</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L75">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Layer.levels: <span className="py-api-type">list</span>[<span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]]</code></pre>
<div className="py-api-description">

This stack from the inside out: one entry per env, with name, kind and rate.

<p className="py-api-section-label">Type</p>
<p><code><span className="py-api-type">list</span>[<span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]]</code></p>

</div>
</section>

<a id="vuer_env.wrappers--layer.level" />

#### `Layer.level`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.wrappers.Layer.level</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L83">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Layer.level(<span className="py-api-param">inner&#95;rate&#95;hz</span>: <span className="py-api-type">float</span> | <span className="py-api-type">None</span>) → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></pre>
<div className="py-api-description">

This layer's entry in ``levels``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>inner&#95;rate&#95;hz</code></td><td><code><span className="py-api-type">float</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></p>

</div>
</section>

<a id="vuer_env.wrappers--base_level" />

### `base_level`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.wrappers.base&#95;level</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L91">Source ↗</a>
</div>
<pre className="py-api-signature"><code>base&#95;level(<span className="py-api-param">env</span>, <span className="py-api-param">rate&#95;hz</span>: <span className="py-api-type">float</span> | <span className="py-api-type">None</span>) → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></pre>
<div className="py-api-description">

The ``levels`` entry of an env that is not a layer (the backend or the client).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>rate&#95;hz</code></td><td><code><span className="py-api-type">float</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></p>

</div>
</section>

<a id="vuer_env.wrappers--is_async_env" />

### `is_async_env`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.wrappers.is&#95;async&#95;env</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L101">Source ↗</a>
</div>
<pre className="py-api-signature"><code>is&#95;async&#95;env(<span className="py-api-param">env</span>) → <span className="py-api-type">bool</span></code></pre>
<div className="py-api-description">

True for an ``AsyncEnv`` or any env whose ``step`` is a coroutine function.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">bool</span></code></p>

</div>
</section>

<a id="vuer_env.wrappers--wrapper" />

### `Wrapper`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.wrappers.Wrapper</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L175">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Wrapper(<span className="py-api-param">env</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/wrappers#vuer_env.wrappers--_wrapped">&#95;Wrapped</a>, <a className="py-api-type" href="/api/interface#vuer_env.interface--env">Env</a></p>
<div className="py-api-description">

Sync wrapper over any ``Env``: override ``action`` and/or ``observation``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `spec` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `action_space` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `observation_space` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `level` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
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

<a id="vuer_env.wrappers--wrapper.__init__" />

#### `Wrapper.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.wrappers.Wrapper.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L178">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Wrapper.&#95;&#95;init&#95;&#95;(<span className="py-api-param">env</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.wrappers--wrapper.reset" />

#### `Wrapper.reset`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.wrappers.Wrapper.reset</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L182">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Wrapper.reset(*, <span className="py-api-param">seed</span> = <span className="py-api-default">None</span>, <span className="py-api-param">options</span> = <span className="py-api-default">None</span>)</code></pre>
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

<a id="vuer_env.wrappers--wrapper.step" />

#### `Wrapper.step`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.wrappers.Wrapper.step</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L187">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Wrapper.step(<span className="py-api-param">action</span>, *, <span className="py-api-param">modes</span> = <span className="py-api-default">None</span>, <span className="py-api-param">dt</span> = <span className="py-api-default">None</span>)</code></pre>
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

<a id="vuer_env.wrappers--wrapper.close" />

#### `Wrapper.close`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.wrappers.Wrapper.close</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L195">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Wrapper.close()</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.wrappers--asyncwrapper" />

### `AsyncWrapper`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.wrappers.AsyncWrapper</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L199">Source ↗</a>
</div>
<pre className="py-api-signature"><code>AsyncWrapper(<span className="py-api-param">env</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/wrappers#vuer_env.wrappers--_wrapped">&#95;Wrapped</a>, <a className="py-api-type" href="/api/interface#vuer_env.interface--asyncenv">AsyncEnv</a></p>
<div className="py-api-description">

Async wrapper over any ``AsyncEnv``: same hooks as ``Wrapper``; env calls are awaited.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `spec` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `action_space` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `observation_space` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `level` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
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

<a id="vuer_env.wrappers--asyncwrapper.__init__" />

#### `AsyncWrapper.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.wrappers.AsyncWrapper.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L202">Source ↗</a>
</div>
<pre className="py-api-signature"><code>AsyncWrapper.&#95;&#95;init&#95;&#95;(<span className="py-api-param">env</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.wrappers--asyncwrapper.reset" />

#### `AsyncWrapper.reset`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async method</span>
<code className="py-api-name">vuer&#95;env.wrappers.AsyncWrapper.reset</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L206">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async AsyncWrapper.reset(*, <span className="py-api-param">seed</span> = <span className="py-api-default">None</span>, <span className="py-api-param">options</span> = <span className="py-api-default">None</span>)</code></pre>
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

<a id="vuer_env.wrappers--asyncwrapper.step" />

#### `AsyncWrapper.step`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async method</span>
<code className="py-api-name">vuer&#95;env.wrappers.AsyncWrapper.step</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L211">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async AsyncWrapper.step(<span className="py-api-param">action</span>, *, <span className="py-api-param">modes</span> = <span className="py-api-default">None</span>, <span className="py-api-param">dt</span> = <span className="py-api-default">None</span>)</code></pre>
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

<a id="vuer_env.wrappers--asyncwrapper.close" />

#### `AsyncWrapper.close`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">async method</span>
<code className="py-api-name">vuer&#95;env.wrappers.AsyncWrapper.close</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L219">Source ↗</a>
</div>
<pre className="py-api-signature"><code>async AsyncWrapper.close()</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.wrappers--deltajointaction" />

### `DeltaJointAction`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.wrappers.DeltaJointAction</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L363">Source ↗</a>
</div>
<pre className="py-api-signature"><code>DeltaJointAction(<span className="py-api-param">env</span>, <span className="py-api-param">parts</span> = <span className="py-api-default">None</span>, *, <span className="py-api-param">reference</span>: <span className="py-api-type">Reference</span> = <span className="py-api-default">&#x27;target&#x27;</span>, <span className="py-api-param">max&#95;delta</span> = <span className="py-api-default">None</span>, <span className="py-api-param">position&#95;modes</span>: <span className="py-api-type">Collection</span>[<span className="py-api-type">str</span>] = <span className="py-api-default">JOINT&#95;POSITION&#95;MODES</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/wrappers#vuer_env.wrappers--_deltajointlogic">&#95;DeltaJointLogic</a>, <a className="py-api-type" href="/api/wrappers#vuer_env.wrappers--wrapper">Wrapper</a></p>
<div className="py-api-description">

Relative joint-position actions for the selected parts (default: every joint part).

``max_delta`` (rad) sets the bounds of the delta action space; ``None`` leaves it open.
Parts whose mode is not in ``position_modes`` pass through unchanged. The wrapper
needs observations with ``joints/<part>/position``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>parts</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>reference</code></td><td><code><span className="py-api-type">Reference</span></code><br /><span className="py-api-default"> = &#x27;target&#x27;</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>max&#95;delta</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>position&#95;modes</code></td><td><code><span className="py-api-type">Collection</span>[<span className="py-api-type">str</span>]</code><br /><span className="py-api-default"> = JOINT&#95;POSITION&#95;MODES</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `action_space` — from [`vuer_env.wrappers._DeltaJointLogic`](api-wrappers.md#vuer_env.wrappers--_deltajointlogic)
- `parts` — from [`vuer_env.wrappers._DeltaLogic`](api-wrappers.md#vuer_env.wrappers--_deltalogic)
- `reference` — from [`vuer_env.wrappers._DeltaLogic`](api-wrappers.md#vuer_env.wrappers--_deltalogic)
- `active` — from [`vuer_env.wrappers._DeltaLogic`](api-wrappers.md#vuer_env.wrappers--_deltalogic)
- `on_modes` — from [`vuer_env.wrappers._DeltaLogic`](api-wrappers.md#vuer_env.wrappers--_deltalogic)
- `on_reset` — from [`vuer_env.wrappers._DeltaLogic`](api-wrappers.md#vuer_env.wrappers--_deltalogic)
- `on_step` — from [`vuer_env.wrappers._DeltaLogic`](api-wrappers.md#vuer_env.wrappers--_deltalogic)
- `action` — from [`vuer_env.wrappers._DeltaLogic`](api-wrappers.md#vuer_env.wrappers--_deltalogic)
- `reset` — from [`vuer_env.wrappers.Wrapper`](api-wrappers.md#vuer_env.wrappers--wrapper)
- `step` — from [`vuer_env.wrappers.Wrapper`](api-wrappers.md#vuer_env.wrappers--wrapper)
- `close` — from [`vuer_env.wrappers.Wrapper`](api-wrappers.md#vuer_env.wrappers--wrapper)
- `spec` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `observation_space` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `level` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `observation` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `env` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `unwrapped` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `layers` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `levels` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)

</div>
</section>

<a id="vuer_env.wrappers--deltajointaction.__init__" />

#### `DeltaJointAction.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.wrappers.DeltaJointAction.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L371">Source ↗</a>
</div>
<pre className="py-api-signature"><code>DeltaJointAction.&#95;&#95;init&#95;&#95;(<span className="py-api-param">env</span>, <span className="py-api-param">parts</span> = <span className="py-api-default">None</span>, *, <span className="py-api-param">reference</span>: <span className="py-api-type">Reference</span> = <span className="py-api-default">&#x27;target&#x27;</span>, <span className="py-api-param">max&#95;delta</span> = <span className="py-api-default">None</span>, <span className="py-api-param">position&#95;modes</span>: <span className="py-api-type">Collection</span>[<span className="py-api-type">str</span>] = <span className="py-api-default">JOINT&#95;POSITION&#95;MODES</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>parts</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>reference</code></td><td><code><span className="py-api-type">Reference</span></code><br /><span className="py-api-default"> = &#x27;target&#x27;</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>max&#95;delta</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>position&#95;modes</code></td><td><code><span className="py-api-type">Collection</span>[<span className="py-api-type">str</span>]</code><br /><span className="py-api-default"> = JOINT&#95;POSITION&#95;MODES</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.wrappers--asyncdeltajointaction" />

### `AsyncDeltaJointAction`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.wrappers.AsyncDeltaJointAction</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L384">Source ↗</a>
</div>
<pre className="py-api-signature"><code>AsyncDeltaJointAction(<span className="py-api-param">env</span>, <span className="py-api-param">parts</span> = <span className="py-api-default">None</span>, *, <span className="py-api-param">reference</span>: <span className="py-api-type">Reference</span> = <span className="py-api-default">&#x27;target&#x27;</span>, <span className="py-api-param">max&#95;delta</span> = <span className="py-api-default">None</span>, <span className="py-api-param">position&#95;modes</span>: <span className="py-api-type">Collection</span>[<span className="py-api-type">str</span>] = <span className="py-api-default">JOINT&#95;POSITION&#95;MODES</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/wrappers#vuer_env.wrappers--_deltajointlogic">&#95;DeltaJointLogic</a>, <a className="py-api-type" href="/api/wrappers#vuer_env.wrappers--asyncwrapper">AsyncWrapper</a></p>
<div className="py-api-description">

Async twin of ``DeltaJointAction``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>parts</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>reference</code></td><td><code><span className="py-api-type">Reference</span></code><br /><span className="py-api-default"> = &#x27;target&#x27;</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>max&#95;delta</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>position&#95;modes</code></td><td><code><span className="py-api-type">Collection</span>[<span className="py-api-type">str</span>]</code><br /><span className="py-api-default"> = JOINT&#95;POSITION&#95;MODES</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `action_space` — from [`vuer_env.wrappers._DeltaJointLogic`](api-wrappers.md#vuer_env.wrappers--_deltajointlogic)
- `parts` — from [`vuer_env.wrappers._DeltaLogic`](api-wrappers.md#vuer_env.wrappers--_deltalogic)
- `reference` — from [`vuer_env.wrappers._DeltaLogic`](api-wrappers.md#vuer_env.wrappers--_deltalogic)
- `active` — from [`vuer_env.wrappers._DeltaLogic`](api-wrappers.md#vuer_env.wrappers--_deltalogic)
- `on_modes` — from [`vuer_env.wrappers._DeltaLogic`](api-wrappers.md#vuer_env.wrappers--_deltalogic)
- `on_reset` — from [`vuer_env.wrappers._DeltaLogic`](api-wrappers.md#vuer_env.wrappers--_deltalogic)
- `on_step` — from [`vuer_env.wrappers._DeltaLogic`](api-wrappers.md#vuer_env.wrappers--_deltalogic)
- `action` — from [`vuer_env.wrappers._DeltaLogic`](api-wrappers.md#vuer_env.wrappers--_deltalogic)
- `reset` — from [`vuer_env.wrappers.AsyncWrapper`](api-wrappers.md#vuer_env.wrappers--asyncwrapper)
- `step` — from [`vuer_env.wrappers.AsyncWrapper`](api-wrappers.md#vuer_env.wrappers--asyncwrapper)
- `close` — from [`vuer_env.wrappers.AsyncWrapper`](api-wrappers.md#vuer_env.wrappers--asyncwrapper)
- `spec` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `observation_space` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `level` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `observation` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `env` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `unwrapped` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `layers` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `levels` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)

</div>
</section>

<a id="vuer_env.wrappers--asyncdeltajointaction.__init__" />

#### `AsyncDeltaJointAction.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.wrappers.AsyncDeltaJointAction.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L387">Source ↗</a>
</div>
<pre className="py-api-signature"><code>AsyncDeltaJointAction.&#95;&#95;init&#95;&#95;(<span className="py-api-param">env</span>, <span className="py-api-param">parts</span> = <span className="py-api-default">None</span>, *, <span className="py-api-param">reference</span>: <span className="py-api-type">Reference</span> = <span className="py-api-default">&#x27;target&#x27;</span>, <span className="py-api-param">max&#95;delta</span> = <span className="py-api-default">None</span>, <span className="py-api-param">position&#95;modes</span>: <span className="py-api-type">Collection</span>[<span className="py-api-type">str</span>] = <span className="py-api-default">JOINT&#95;POSITION&#95;MODES</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>parts</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>reference</code></td><td><code><span className="py-api-type">Reference</span></code><br /><span className="py-api-default"> = &#x27;target&#x27;</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>max&#95;delta</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>position&#95;modes</code></td><td><code><span className="py-api-type">Collection</span>[<span className="py-api-type">str</span>]</code><br /><span className="py-api-default"> = JOINT&#95;POSITION&#95;MODES</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.wrappers--deltaposeaction" />

### `DeltaPoseAction`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.wrappers.DeltaPoseAction</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L451">Source ↗</a>
</div>
<pre className="py-api-signature"><code>DeltaPoseAction(<span className="py-api-param">env</span>, <span className="py-api-param">parts</span> = <span className="py-api-default">None</span>, *, <span className="py-api-param">frame</span> = <span className="py-api-default">&#x27;base&#x27;</span>, <span className="py-api-param">reference</span>: <span className="py-api-type">Reference</span> = <span className="py-api-default">&#x27;target&#x27;</span>, <span className="py-api-param">position&#95;modes</span>: <span className="py-api-type">Collection</span>[<span className="py-api-type">str</span>] = <span className="py-api-default">POSE&#95;MODES</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/wrappers#vuer_env.wrappers--_deltaposelogic">&#95;DeltaPoseLogic</a>, <a className="py-api-type" href="/api/wrappers#vuer_env.wrappers--wrapper">Wrapper</a></p>
<div className="py-api-description">

Relative end-effector poses: ``[dx, dy, dz, rx, ry, rz]`` (m, axis-angle rad).

``frame="base"`` applies the delta in the robot base frame; ``frame="tool"`` in the
current end-effector frame. Parts whose mode is not in ``position_modes`` pass
through unchanged. Needs observations with ``poses/<part>`` as ``x y z qx qy qz qw``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>parts</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>frame</code></td><td><code>—</code><br /><span className="py-api-default"> = &#x27;base&#x27;</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>reference</code></td><td><code><span className="py-api-type">Reference</span></code><br /><span className="py-api-default"> = &#x27;target&#x27;</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>position&#95;modes</code></td><td><code><span className="py-api-type">Collection</span>[<span className="py-api-type">str</span>]</code><br /><span className="py-api-default"> = POSE&#95;MODES</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `action_space` — from [`vuer_env.wrappers._DeltaPoseLogic`](api-wrappers.md#vuer_env.wrappers--_deltaposelogic)
- `parts` — from [`vuer_env.wrappers._DeltaLogic`](api-wrappers.md#vuer_env.wrappers--_deltalogic)
- `reference` — from [`vuer_env.wrappers._DeltaLogic`](api-wrappers.md#vuer_env.wrappers--_deltalogic)
- `active` — from [`vuer_env.wrappers._DeltaLogic`](api-wrappers.md#vuer_env.wrappers--_deltalogic)
- `on_modes` — from [`vuer_env.wrappers._DeltaLogic`](api-wrappers.md#vuer_env.wrappers--_deltalogic)
- `on_reset` — from [`vuer_env.wrappers._DeltaLogic`](api-wrappers.md#vuer_env.wrappers--_deltalogic)
- `on_step` — from [`vuer_env.wrappers._DeltaLogic`](api-wrappers.md#vuer_env.wrappers--_deltalogic)
- `action` — from [`vuer_env.wrappers._DeltaLogic`](api-wrappers.md#vuer_env.wrappers--_deltalogic)
- `reset` — from [`vuer_env.wrappers.Wrapper`](api-wrappers.md#vuer_env.wrappers--wrapper)
- `step` — from [`vuer_env.wrappers.Wrapper`](api-wrappers.md#vuer_env.wrappers--wrapper)
- `close` — from [`vuer_env.wrappers.Wrapper`](api-wrappers.md#vuer_env.wrappers--wrapper)
- `spec` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `observation_space` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `level` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `observation` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `env` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `unwrapped` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `layers` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `levels` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)

</div>
</section>

<a id="vuer_env.wrappers--deltaposeaction.__init__" />

#### `DeltaPoseAction.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.wrappers.DeltaPoseAction.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L459">Source ↗</a>
</div>
<pre className="py-api-signature"><code>DeltaPoseAction.&#95;&#95;init&#95;&#95;(<span className="py-api-param">env</span>, <span className="py-api-param">parts</span> = <span className="py-api-default">None</span>, *, <span className="py-api-param">frame</span> = <span className="py-api-default">&#x27;base&#x27;</span>, <span className="py-api-param">reference</span>: <span className="py-api-type">Reference</span> = <span className="py-api-default">&#x27;target&#x27;</span>, <span className="py-api-param">position&#95;modes</span>: <span className="py-api-type">Collection</span>[<span className="py-api-type">str</span>] = <span className="py-api-default">POSE&#95;MODES</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>parts</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>frame</code></td><td><code>—</code><br /><span className="py-api-default"> = &#x27;base&#x27;</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>reference</code></td><td><code><span className="py-api-type">Reference</span></code><br /><span className="py-api-default"> = &#x27;target&#x27;</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>position&#95;modes</code></td><td><code><span className="py-api-type">Collection</span>[<span className="py-api-type">str</span>]</code><br /><span className="py-api-default"> = POSE&#95;MODES</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.wrappers--asyncdeltaposeaction" />

### `AsyncDeltaPoseAction`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.wrappers.AsyncDeltaPoseAction</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L472">Source ↗</a>
</div>
<pre className="py-api-signature"><code>AsyncDeltaPoseAction(<span className="py-api-param">env</span>, <span className="py-api-param">parts</span> = <span className="py-api-default">None</span>, *, <span className="py-api-param">frame</span> = <span className="py-api-default">&#x27;base&#x27;</span>, <span className="py-api-param">reference</span>: <span className="py-api-type">Reference</span> = <span className="py-api-default">&#x27;target&#x27;</span>, <span className="py-api-param">position&#95;modes</span>: <span className="py-api-type">Collection</span>[<span className="py-api-type">str</span>] = <span className="py-api-default">POSE&#95;MODES</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/wrappers#vuer_env.wrappers--_deltaposelogic">&#95;DeltaPoseLogic</a>, <a className="py-api-type" href="/api/wrappers#vuer_env.wrappers--asyncwrapper">AsyncWrapper</a></p>
<div className="py-api-description">

Async twin of ``DeltaPoseAction``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>parts</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>frame</code></td><td><code>—</code><br /><span className="py-api-default"> = &#x27;base&#x27;</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>reference</code></td><td><code><span className="py-api-type">Reference</span></code><br /><span className="py-api-default"> = &#x27;target&#x27;</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>position&#95;modes</code></td><td><code><span className="py-api-type">Collection</span>[<span className="py-api-type">str</span>]</code><br /><span className="py-api-default"> = POSE&#95;MODES</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `action_space` — from [`vuer_env.wrappers._DeltaPoseLogic`](api-wrappers.md#vuer_env.wrappers--_deltaposelogic)
- `parts` — from [`vuer_env.wrappers._DeltaLogic`](api-wrappers.md#vuer_env.wrappers--_deltalogic)
- `reference` — from [`vuer_env.wrappers._DeltaLogic`](api-wrappers.md#vuer_env.wrappers--_deltalogic)
- `active` — from [`vuer_env.wrappers._DeltaLogic`](api-wrappers.md#vuer_env.wrappers--_deltalogic)
- `on_modes` — from [`vuer_env.wrappers._DeltaLogic`](api-wrappers.md#vuer_env.wrappers--_deltalogic)
- `on_reset` — from [`vuer_env.wrappers._DeltaLogic`](api-wrappers.md#vuer_env.wrappers--_deltalogic)
- `on_step` — from [`vuer_env.wrappers._DeltaLogic`](api-wrappers.md#vuer_env.wrappers--_deltalogic)
- `action` — from [`vuer_env.wrappers._DeltaLogic`](api-wrappers.md#vuer_env.wrappers--_deltalogic)
- `reset` — from [`vuer_env.wrappers.AsyncWrapper`](api-wrappers.md#vuer_env.wrappers--asyncwrapper)
- `step` — from [`vuer_env.wrappers.AsyncWrapper`](api-wrappers.md#vuer_env.wrappers--asyncwrapper)
- `close` — from [`vuer_env.wrappers.AsyncWrapper`](api-wrappers.md#vuer_env.wrappers--asyncwrapper)
- `spec` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `observation_space` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `level` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `observation` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
- `env` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `unwrapped` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `layers` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `levels` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)

</div>
</section>

<a id="vuer_env.wrappers--asyncdeltaposeaction.__init__" />

#### `AsyncDeltaPoseAction.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.wrappers.AsyncDeltaPoseAction.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L475">Source ↗</a>
</div>
<pre className="py-api-signature"><code>AsyncDeltaPoseAction.&#95;&#95;init&#95;&#95;(<span className="py-api-param">env</span>, <span className="py-api-param">parts</span> = <span className="py-api-default">None</span>, *, <span className="py-api-param">frame</span> = <span className="py-api-default">&#x27;base&#x27;</span>, <span className="py-api-param">reference</span>: <span className="py-api-type">Reference</span> = <span className="py-api-default">&#x27;target&#x27;</span>, <span className="py-api-param">position&#95;modes</span>: <span className="py-api-type">Collection</span>[<span className="py-api-type">str</span>] = <span className="py-api-default">POSE&#95;MODES</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>parts</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>frame</code></td><td><code>—</code><br /><span className="py-api-default"> = &#x27;base&#x27;</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>reference</code></td><td><code><span className="py-api-type">Reference</span></code><br /><span className="py-api-default"> = &#x27;target&#x27;</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>position&#95;modes</code></td><td><code><span className="py-api-type">Collection</span>[<span className="py-api-type">str</span>]</code><br /><span className="py-api-default"> = POSE&#95;MODES</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.wrappers--joint_position_modes" />

### `JOINT_POSITION_MODES`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">vuer&#95;env.wrappers.JOINT&#95;POSITION&#95;MODES</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L42">Source ↗</a>
</div>
<pre className="py-api-signature"><code>JOINT&#95;POSITION&#95;MODES = (&#x27;joint&#95;position&#x27;,)</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.wrappers--pose_modes" />

### `POSE_MODES`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">vuer&#95;env.wrappers.POSE&#95;MODES</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L43">Source ↗</a>
</div>
<pre className="py-api-signature"><code>POSE&#95;MODES = (&#x27;ee&#95;pose&#x27;,)</code></pre>
<div className="py-api-description">

</div>
</section>
<a id="vuer_env.wrappers--_wrapped" />

### `_Wrapped`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.wrappers.&#95;Wrapped</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L125">Source ↗</a>
</div>
<pre className="py-api-signature"><code>&#95;Wrapped(<span className="py-api-param">env</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/wrappers#vuer_env.wrappers--layer">Layer</a></p>
<div className="py-api-description">

Delegation shared by the sync and async wrappers.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `env` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `unwrapped` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `layers` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `levels` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)

</div>
</section>

<a id="vuer_env.wrappers--_wrapped.__init__" />

#### `_Wrapped.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.wrappers.&#95;Wrapped.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L128">Source ↗</a>
</div>
<pre className="py-api-signature"><code>&#95;Wrapped.&#95;&#95;init&#95;&#95;(<span className="py-api-param">env</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.wrappers--_wrapped.spec" />

#### `_Wrapped.spec`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.wrappers.&#95;Wrapped.spec</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L132">Source ↗</a>
</div>
<pre className="py-api-signature"><code>&#95;Wrapped.spec</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.wrappers--_wrapped.action_space" />

#### `_Wrapped.action_space`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.wrappers.&#95;Wrapped.action&#95;space</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L136">Source ↗</a>
</div>
<pre className="py-api-signature"><code>&#95;Wrapped.action&#95;space: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--space">Space</a></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><a className="py-api-type" href="/api/spaces#vuer_env.spaces--space">Space</a></code></p>

</div>
</section>

<a id="vuer_env.wrappers--_wrapped.observation_space" />

#### `_Wrapped.observation_space`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.wrappers.&#95;Wrapped.observation&#95;space</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L140">Source ↗</a>
</div>
<pre className="py-api-signature"><code>&#95;Wrapped.observation&#95;space: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--space">Space</a></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><a className="py-api-type" href="/api/spaces#vuer_env.spaces--space">Space</a></code></p>

</div>
</section>

<a id="vuer_env.wrappers--_wrapped.level" />

#### `_Wrapped.level`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.wrappers.&#95;Wrapped.level</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L143">Source ↗</a>
</div>
<pre className="py-api-signature"><code>&#95;Wrapped.level(<span className="py-api-param">inner&#95;rate&#95;hz</span>)</code></pre>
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

<a id="vuer_env.wrappers--_wrapped.action" />

#### `_Wrapped.action`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.wrappers.&#95;Wrapped.action</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L159">Source ↗</a>
</div>
<pre className="py-api-signature"><code>&#95;Wrapped.action(<span className="py-api-param">action</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>action</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.wrappers--_wrapped.observation" />

#### `_Wrapped.observation`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.wrappers.&#95;Wrapped.observation</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L162">Source ↗</a>
</div>
<pre className="py-api-signature"><code>&#95;Wrapped.observation(<span className="py-api-param">observation</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>observation</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.wrappers--_wrapped.on_modes" />

#### `_Wrapped.on_modes`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.wrappers.&#95;Wrapped.on&#95;modes</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L165">Source ↗</a>
</div>
<pre className="py-api-signature"><code>&#95;Wrapped.on&#95;modes(<span className="py-api-param">modes</span>: <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">str</span>] | <span className="py-api-type">None</span>) → <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

Called with the ``modes`` of each ``step`` before ``action`` maps the action.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>modes</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">str</span>] | <span className="py-api-type">None</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="vuer_env.wrappers--_wrapped.on_reset" />

#### `_Wrapped.on_reset`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.wrappers.&#95;Wrapped.on&#95;reset</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L168">Source ↗</a>
</div>
<pre className="py-api-signature"><code>&#95;Wrapped.on&#95;reset(<span className="py-api-param">observation</span>, <span className="py-api-param">info</span>) → <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

Called with the inner reset result before ``observation`` maps it.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>observation</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>info</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="vuer_env.wrappers--_wrapped.on_step" />

#### `_Wrapped.on_step`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.wrappers.&#95;Wrapped.on&#95;step</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L171">Source ↗</a>
</div>
<pre className="py-api-signature"><code>&#95;Wrapped.on&#95;step(<span className="py-api-param">observation</span>, <span className="py-api-param">info</span>) → <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

Called with the inner step result before ``observation`` maps it.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>observation</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>info</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="vuer_env.wrappers--_deltajointlogic" />

### `_DeltaJointLogic`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.wrappers.&#95;DeltaJointLogic</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L319">Source ↗</a>
</div>
<pre className="py-api-signature"><code>class &#95;DeltaJointLogic(&#95;DeltaLogic)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/wrappers#vuer_env.wrappers--_deltalogic">&#95;DeltaLogic</a></p>
<div className="py-api-description">

<p className="py-api-section-label">Inherited members</p>

- `parts` — from [`vuer_env.wrappers._DeltaLogic`](api-wrappers.md#vuer_env.wrappers--_deltalogic)
- `reference` — from [`vuer_env.wrappers._DeltaLogic`](api-wrappers.md#vuer_env.wrappers--_deltalogic)
- `active` — from [`vuer_env.wrappers._DeltaLogic`](api-wrappers.md#vuer_env.wrappers--_deltalogic)
- `on_modes` — from [`vuer_env.wrappers._DeltaLogic`](api-wrappers.md#vuer_env.wrappers--_deltalogic)
- `on_reset` — from [`vuer_env.wrappers._DeltaLogic`](api-wrappers.md#vuer_env.wrappers--_deltalogic)
- `on_step` — from [`vuer_env.wrappers._DeltaLogic`](api-wrappers.md#vuer_env.wrappers--_deltalogic)
- `action` — from [`vuer_env.wrappers._DeltaLogic`](api-wrappers.md#vuer_env.wrappers--_deltalogic)

</div>
</section>

<a id="vuer_env.wrappers--_deltajointlogic.action_space" />

#### `_DeltaJointLogic.action_space`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.wrappers.&#95;DeltaJointLogic.action&#95;space</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L334">Source ↗</a>
</div>
<pre className="py-api-signature"><code>&#95;DeltaJointLogic.action&#95;space</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.wrappers--_deltaposelogic" />

### `_DeltaPoseLogic`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.wrappers.&#95;DeltaPoseLogic</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L400">Source ↗</a>
</div>
<pre className="py-api-signature"><code>class &#95;DeltaPoseLogic(&#95;DeltaLogic)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/wrappers#vuer_env.wrappers--_deltalogic">&#95;DeltaLogic</a></p>
<div className="py-api-description">

<p className="py-api-section-label">Inherited members</p>

- `parts` — from [`vuer_env.wrappers._DeltaLogic`](api-wrappers.md#vuer_env.wrappers--_deltalogic)
- `reference` — from [`vuer_env.wrappers._DeltaLogic`](api-wrappers.md#vuer_env.wrappers--_deltalogic)
- `active` — from [`vuer_env.wrappers._DeltaLogic`](api-wrappers.md#vuer_env.wrappers--_deltalogic)
- `on_modes` — from [`vuer_env.wrappers._DeltaLogic`](api-wrappers.md#vuer_env.wrappers--_deltalogic)
- `on_reset` — from [`vuer_env.wrappers._DeltaLogic`](api-wrappers.md#vuer_env.wrappers--_deltalogic)
- `on_step` — from [`vuer_env.wrappers._DeltaLogic`](api-wrappers.md#vuer_env.wrappers--_deltalogic)
- `action` — from [`vuer_env.wrappers._DeltaLogic`](api-wrappers.md#vuer_env.wrappers--_deltalogic)

</div>
</section>

<a id="vuer_env.wrappers--_deltaposelogic.action_space" />

#### `_DeltaPoseLogic.action_space`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.wrappers.&#95;DeltaPoseLogic.action&#95;space</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L414">Source ↗</a>
</div>
<pre className="py-api-signature"><code>&#95;DeltaPoseLogic.action&#95;space</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.wrappers--_deltalogic" />

### `_DeltaLogic`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.wrappers.&#95;DeltaLogic</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L257">Source ↗</a>
</div>
<pre className="py-api-signature"><code>class &#95;DeltaLogic</code></pre>
<div className="py-api-description">

Mode tracking and target bookkeeping shared by the delta wrappers.

A part is *active* while its current mode is one of ``position_modes``. A part
whose mode was never set is active: the constructor checked its space. Modes
persist across steps (and across ``reset``), as they do in the inner env.

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.wrappers--&#95;deltalogic.parts" /><code>parts</code></td><td><code><span className="py-api-type">tuple</span>[<span className="py-api-type">str</span>, ...]</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.wrappers--&#95;deltalogic.reference" /><code>reference</code></td><td><code><span className="py-api-type">Reference</span></code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.wrappers--_deltalogic.active" />

#### `_DeltaLogic.active`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.wrappers.&#95;DeltaLogic.active</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L275">Source ↗</a>
</div>
<pre className="py-api-signature"><code>&#95;DeltaLogic.active(<span className="py-api-param">part</span>: <span className="py-api-type">str</span>) → <span className="py-api-type">bool</span></code></pre>
<div className="py-api-description">

True when this wrapper changes the action of ``part`` (its mode is position-like).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>part</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">bool</span></code></p>

</div>
</section>

<a id="vuer_env.wrappers--_deltalogic.on_modes" />

#### `_DeltaLogic.on_modes`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.wrappers.&#95;DeltaLogic.on&#95;modes</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L280">Source ↗</a>
</div>
<pre className="py-api-signature"><code>&#95;DeltaLogic.on&#95;modes(<span className="py-api-param">modes</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>modes</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.wrappers--_deltalogic.on_reset" />

#### `_DeltaLogic.on_reset`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.wrappers.&#95;DeltaLogic.on&#95;reset</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L287">Source ↗</a>
</div>
<pre className="py-api-signature"><code>&#95;DeltaLogic.on&#95;reset(<span className="py-api-param">observation</span>, <span className="py-api-param">info</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>observation</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>info</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.wrappers--_deltalogic.on_step" />

#### `_DeltaLogic.on_step`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.wrappers.&#95;DeltaLogic.on&#95;step</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L296">Source ↗</a>
</div>
<pre className="py-api-signature"><code>&#95;DeltaLogic.on&#95;step(<span className="py-api-param">observation</span>, <span className="py-api-param">info</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>observation</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>info</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.wrappers--_deltalogic.action" />

#### `_DeltaLogic.action`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.wrappers.&#95;DeltaLogic.action</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/wrappers.py#L299">Source ↗</a>
</div>
<pre className="py-api-signature"><code>&#95;DeltaLogic.action(<span className="py-api-param">action</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>action</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>
