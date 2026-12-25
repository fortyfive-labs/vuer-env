import "../autodoc.css"

# SLAM

The Slam interface and its two implementations, DummySlam (a given pose and a static or scan grid) and LidarSlam (live LiDAR SLAM); the batched DummySlam for GPU training (BatchedDummySlam, VecDummySlam).

## API index

| Name | Kind | Defined in |
| --- | --- | --- |
| [`slam_class`](api-slam.md#vuer_env.slam--slam_class) | function | `vuer_env.slam` |
| [`slam_config`](api-slam.md#vuer_env.slam--slam_config) | function | `vuer_env.slam` |
| [`unavailable_reason`](api-slam.md#vuer_env.slam--unavailable_reason) | function | `vuer_env.slam` |
| [`make_slam`](api-slam.md#vuer_env.slam--make_slam) | function | `vuer_env.slam` |
| [`SLAMS`](api-slam.md#vuer_env.slam--slams) | attribute | `vuer_env.slam` |
| [`wrap`](api-slam.md#vuer_env.slam.base--wrap) | function | `vuer_env.slam.base` |
| [`compose`](api-slam.md#vuer_env.slam.base--compose) | function | `vuer_env.slam.base` |
| [`between`](api-slam.md#vuer_env.slam.base--between) | function | `vuer_env.slam.base` |
| [`parse_goal`](api-slam.md#vuer_env.slam.base--parse_goal) | function | `vuer_env.slam.base` |
| [`NavStatusSpace`](api-slam.md#vuer_env.slam.base--navstatusspace) | class | `vuer_env.slam.base` |
| [`NavPathSpace`](api-slam.md#vuer_env.slam.base--navpathspace) | class | `vuer_env.slam.base` |
| [`NavGridSpace`](api-slam.md#vuer_env.slam.base--navgridspace) | class | `vuer_env.slam.base` |
| [`NavRouteSpace`](api-slam.md#vuer_env.slam.base--navroutespace) | class | `vuer_env.slam.base` |
| [`NavPlanSpace`](api-slam.md#vuer_env.slam.base--navplanspace) | class | `vuer_env.slam.base` |
| [`NavGoalActionSpace`](api-slam.md#vuer_env.slam.base--navgoalactionspace) | class | `vuer_env.slam.base` |
| [`NavFrameSpace`](api-slam.md#vuer_env.slam.base--navframespace) | class | `vuer_env.slam.base` |
| [`nav_space`](api-slam.md#vuer_env.slam.base--nav_space) | function | `vuer_env.slam.base` |
| [`odometry_of`](api-slam.md#vuer_env.slam.base--odometry_of) | function | `vuer_env.slam.base` |
| [`SlamCapabilities`](api-slam.md#vuer_env.slam.base--slamcapabilities) | class | `vuer_env.slam.base` |
| [`SlamConfig`](api-slam.md#vuer_env.slam.base--slamconfig) | class | `vuer_env.slam.base` |
| [`Slam`](api-slam.md#vuer_env.slam.base--slam) | class | `vuer_env.slam.base` |
| [`NAV_STATUSES`](api-slam.md#vuer_env.slam.base--nav_statuses) | attribute | `vuer_env.slam.base` |
| [`TERMINAL`](api-slam.md#vuer_env.slam.base--terminal) | attribute | `vuer_env.slam.base` |
| [`DRIVE_MODES`](api-slam.md#vuer_env.slam.base--drive_modes) | attribute | `vuer_env.slam.base` |
| [`POSITION_TOLERANCE_M`](api-slam.md#vuer_env.slam.base--position_tolerance_m) | attribute | `vuer_env.slam.base` |
| [`YAW_TOLERANCE_RAD`](api-slam.md#vuer_env.slam.base--yaw_tolerance_rad) | attribute | `vuer_env.slam.base` |
| [`DEFAULT_MAX_VELOCITY`](api-slam.md#vuer_env.slam.base--default_max_velocity) | attribute | `vuer_env.slam.base` |
| [`NAV_KEYS`](api-slam.md#vuer_env.slam.base--nav_keys) | attribute | `vuer_env.slam.base` |
| [`SLAM_METHODS`](api-slam.md#vuer_env.slam.base--slam_methods) | attribute | `vuer_env.slam.base` |
| [`SLAM_MUTATING`](api-slam.md#vuer_env.slam.base--slam_mutating) | attribute | `vuer_env.slam.base` |
| [`ground_truth_pose`](api-slam.md#vuer_env.slam.dummy--ground_truth_pose) | function | `vuer_env.slam.dummy` |
| [`odometry_pose`](api-slam.md#vuer_env.slam.dummy--odometry_pose) | function | `vuer_env.slam.dummy` |
| [`chassis_pose`](api-slam.md#vuer_env.slam.dummy--chassis_pose) | function | `vuer_env.slam.dummy` |
| [`auto_pose`](api-slam.md#vuer_env.slam.dummy--auto_pose) | function | `vuer_env.slam.dummy` |
| [`pose_source`](api-slam.md#vuer_env.slam.dummy--pose_source) | function | `vuer_env.slam.dummy` |
| [`StaticGrid`](api-slam.md#vuer_env.slam.dummy--staticgrid) | class | `vuer_env.slam.dummy` |
| [`values_at`](api-slam.md#vuer_env.slam.dummy--values_at) | function | `vuer_env.slam.dummy` |
| [`plan_on_grid`](api-slam.md#vuer_env.slam.dummy--plan_on_grid) | function | `vuer_env.slam.dummy` |
| [`route_waypoints`](api-slam.md#vuer_env.slam.dummy--route_waypoints) | function | `vuer_env.slam.dummy` |
| [`DummySlamConfig`](api-slam.md#vuer_env.slam.dummy--dummyslamconfig) | class | `vuer_env.slam.dummy` |
| [`DummySlam`](api-slam.md#vuer_env.slam.dummy--dummyslam) | class | `vuer_env.slam.dummy` |
| [`MAP_FORMAT`](api-slam.md#vuer_env.slam.dummy--map_format) | attribute | `vuer_env.slam.dummy` |
| [`POSE_SOURCES`](api-slam.md#vuer_env.slam.dummy--pose_sources) | attribute | `vuer_env.slam.dummy` |
| [`unavailable_reason`](api-slam.md#vuer_env.slam.lidar--unavailable_reason) | function | `vuer_env.slam.lidar` |
| [`LidarSlamConfig`](api-slam.md#vuer_env.slam.lidar--lidarslamconfig) | class | `vuer_env.slam.lidar` |
| [`PerLegRoute`](api-slam.md#vuer_env.slam.lidar--perlegroute) | class | `vuer_env.slam.lidar` |
| [`WholeRoute`](api-slam.md#vuer_env.slam.lidar--wholeroute) | class | `vuer_env.slam.lidar` |
| [`takes_routes`](api-slam.md#vuer_env.slam.lidar--takes_routes) | function | `vuer_env.slam.lidar` |
| [`route_adapter`](api-slam.md#vuer_env.slam.lidar--route_adapter) | function | `vuer_env.slam.lidar` |
| [`LidarSlam`](api-slam.md#vuer_env.slam.lidar--lidarslam) | class | `vuer_env.slam.lidar` |
| [`VecDummySlam`](api-slam.md#vuer_env.slam.vec--vecdummyslam) | class | `vuer_env.slam.vec` |

<a id="vuer_env.slam" />

## vuer_env.slam

SLAM as a wrapper: one ``Slam`` interface, two implementations.

=========  ==============================  ==========================================
key        class                           pose / map
=========  ==============================  ==========================================
``dummy``  ``vuer_env.slam.DummySlam``     a pose source (ground truth, odometry) /
                                           a static grid or scans at that pose
``lidar``  ``vuer_env.slam.LidarSlam``     live LiDAR SLAM (lidar-slam) / its grid
=========  ==============================  ==========================================

``make_slam(kind, env, **options)`` builds either one; ``unavailable_reason(kind)``
says why one cannot run here. ``vuer_env.slam.batched`` is the batched
``DummySlam`` core for GPU training (torch; imports nothing else of vuer_env), and
``VecDummySlam`` (``vuer_env.slam.vec``) wraps a ``VecEnv`` with it.

<a id="vuer_env.slam--slam_class" />

### `slam_class`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.slam.slam&#95;class</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/__init__.py#L44">Source ↗</a>
</div>
<pre className="py-api-signature"><code>slam&#95;class(<span className="py-api-param">kind</span>: <span className="py-api-type">str</span>) → <span className="py-api-type">type</span>[<a className="py-api-type" href="/api/slam#vuer_env.slam.base--slam">Slam</a>]</code></pre>
<div className="py-api-description">

The ``Slam`` class of a registry key.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>kind</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">type</span>[<a className="py-api-type" href="/api/slam#vuer_env.slam.base--slam">Slam</a>]</code></p>

</div>
</section>

<a id="vuer_env.slam--slam_config" />

### `slam_config`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.slam.slam&#95;config</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/__init__.py#L52">Source ↗</a>
</div>
<pre className="py-api-signature"><code>slam&#95;config(<span className="py-api-param">kind</span>: <span className="py-api-type">str</span>, <span className="py-api-param">&#42;&#42;fields</span>) → <a className="py-api-type" href="/api/slam#vuer_env.slam.base--slamconfig">SlamConfig</a></code></pre>
<div className="py-api-description">

The config dataclass of a registry key, with ``fields`` set.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>kind</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>&#42;&#42;fields</code></td><td><code>—</code><br /><span className="py-api-default">variadic</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><a className="py-api-type" href="/api/slam#vuer_env.slam.base--slamconfig">SlamConfig</a></code></p>

</div>
</section>

<a id="vuer_env.slam--unavailable_reason" />

### `unavailable_reason`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.slam.unavailable&#95;reason</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/__init__.py#L60">Source ↗</a>
</div>
<pre className="py-api-signature"><code>unavailable&#95;reason(<span className="py-api-param">kind</span>: <span className="py-api-type">str</span>) → <span className="py-api-type">str</span> | <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

None when ``kind`` can run in this process, else the reason.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>kind</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">str</span> | <span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="vuer_env.slam--make_slam" />

### `make_slam`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.slam.make&#95;slam</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/__init__.py#L71">Source ↗</a>
</div>
<pre className="py-api-signature"><code>make&#95;slam(<span className="py-api-param">kind</span>: <span className="py-api-type">str</span>, <span className="py-api-param">env</span>, <span className="py-api-param">config</span>: <a className="py-api-type" href="/api/slam#vuer_env.slam.base--slamconfig">SlamConfig</a> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">&#42;&#42;options</span>) → <a className="py-api-type" href="/api/slam#vuer_env.slam.base--slam">Slam</a></code></pre>
<div className="py-api-description">

``slam_class(kind)(env, config, **options)``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>kind</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>config</code></td><td><code><a className="py-api-type" href="/api/slam#vuer_env.slam.base--slamconfig">SlamConfig</a> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>&#42;&#42;options</code></td><td><code>—</code><br /><span className="py-api-default">variadic</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><a className="py-api-type" href="/api/slam#vuer_env.slam.base--slam">Slam</a></code></p>

</div>
</section>

<a id="vuer_env.slam--slams" />

### `SLAMS`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">vuer&#95;env.slam.SLAMS</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/__init__.py#L38">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SLAMS = &#123;&#x27;dummy&#x27;: (&#x27;vuer&#95;env.slam.dummy&#x27;, &#x27;DummySlam&#x27;, &#x27;DummySlamConfig&#x27;), &#x27;lidar&#x27;: (&#x27;vuer&#95;env.slam.lidar&#x27;, &#x27;LidarSlam&#x27;, &#x27;LidarSlamConfig&#x27;)&#125;</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.slam--public-imports" />

### Public imports

These symbols are available from this module. Their definitions are documented in the linked modules.

- [`DRIVE_MODES`](api-slam.md#vuer_env.slam.base--drive_modes) — `vuer_env.slam.base.DRIVE_MODES`
- [`NAV_KEYS`](api-slam.md#vuer_env.slam.base--nav_keys) — `vuer_env.slam.base.NAV_KEYS`
- [`NAV_STATUSES`](api-slam.md#vuer_env.slam.base--nav_statuses) — `vuer_env.slam.base.NAV_STATUSES`
- [`POSITION_TOLERANCE_M`](api-slam.md#vuer_env.slam.base--position_tolerance_m) — `vuer_env.slam.base.POSITION_TOLERANCE_M`
- [`SLAM_METHODS`](api-slam.md#vuer_env.slam.base--slam_methods) — `vuer_env.slam.base.SLAM_METHODS`
- [`SLAM_MUTATING`](api-slam.md#vuer_env.slam.base--slam_mutating) — `vuer_env.slam.base.SLAM_MUTATING`
- [`TERMINAL`](api-slam.md#vuer_env.slam.base--terminal) — `vuer_env.slam.base.TERMINAL`
- [`YAW_TOLERANCE_RAD`](api-slam.md#vuer_env.slam.base--yaw_tolerance_rad) — `vuer_env.slam.base.YAW_TOLERANCE_RAD`
- [`Slam`](api-slam.md#vuer_env.slam.base--slam) — `vuer_env.slam.base.Slam`
- [`SlamCapabilities`](api-slam.md#vuer_env.slam.base--slamcapabilities) — `vuer_env.slam.base.SlamCapabilities`
- [`SlamConfig`](api-slam.md#vuer_env.slam.base--slamconfig) — `vuer_env.slam.base.SlamConfig`
- [`nav_space`](api-slam.md#vuer_env.slam.base--nav_space) — `vuer_env.slam.base.nav_space`
- [`parse_goal`](api-slam.md#vuer_env.slam.base--parse_goal) — `vuer_env.slam.base.parse_goal`
- [`DummySlam`](api-slam.md#vuer_env.slam.dummy--dummyslam) — `vuer_env.slam.dummy.DummySlam`
- [`DummySlamConfig`](api-slam.md#vuer_env.slam.dummy--dummyslamconfig) — `vuer_env.slam.dummy.DummySlamConfig`
- [`StaticGrid`](api-slam.md#vuer_env.slam.dummy--staticgrid) — `vuer_env.slam.dummy.StaticGrid`
<a id="vuer_env.slam.base" />

## vuer_env.slam.base

The ``Slam`` interface: goal-pose navigation with a localizer and a map, as a wrapper.

Two implementations, peers of this one interface:

* ``DummySlam`` (``vuer_env.slam.dummy``): the pose comes from a source (sim
  ground truth, odometry, a callable; optional drift); the map is a static grid
  (rasterised scene geometry) or a grid integrated from scans with that pose.
  No scan matching, no ray casting.
* ``LidarSlam`` (``vuer_env.slam.lidar``): lidar-slam's ``NavigationWrapper``:
  the pose is estimated from the LiDAR scans and a motion prior; the map is its
  live grid (rebuilt after loop closures).

They differ only in pose estimation and map source. The rest is the same:

Action (``action_space``, through ``env.step``): the inner action without ``chassis``
(the wrapper owns the base velocity), plus the navigation parts (``vuer_env.slam.route``):

* ``goal`` = ``{"x", "y", "yaw", "mode"}`` or ``[x, y, yaw]``: a route of one stop;
* ``route`` = ``[{"x", "y", "yaw", "mode", "stop"}, ...]``: it replaces the current
  route; the base passes every point and brakes only at a ``stop`` point and at the end;
* ``frame`` = ``"map"`` (default) or ``"odom"``: the frame of the goal or route; the
  wrapper moves an ``odom`` pose to the map frame with ``map_to_odom``;
* ``cancel`` = 1: the route ends and the base brakes.

``mode`` is ``holonomic`` or ``heading``. Other parts pass through.

Observation: the inner observation plus ``obs["nav"]``:

===============  =============================================================
``pose``         float64 (3,), the estimated base pose (x, y, yaw), map frame
``goal``         float64 (3,), the current route point, NaN without one
``status``       one of ``NAV_STATUSES`` (of the whole route)
``ready``        1 when the pose is usable
``frame_id``     int, increments when the map frame is replaced (a lost frame)
``map_to_odom``  float64 (3,), map -&gt; odom (x, y, yaw); the odometry is the one
                 odometry stream of the observation (``obs["odometry"]["pose"]``,
                 else ``obs["chassis"]["pose"]``); NaN without both poses
``route``        ``[{"x", "y", "yaw", "mode", "stop"}, ...]``, map frame
``index``        int, the current route point
``plan``         ``{"poses" (N, 3), "t" (N,), "v" (N, 3)}``: the whole route, map frame
``map``          (``include_map``) ``{"cells", "origin", "resolution", "revision"}``
===============  =============================================================

``info["nav"]``: ``status``, ``command`` (the base velocity sent), ``goal_error``
(a refused goal or route), ``reason`` (why a route failed), ``scans_processed``.

Map and history: ``map_tiles(since)`` (the tiles of ``vuer_env.occupancy.GridGeometry``),
``map()``, ``trajectory(since_s)``, ``loop_events(since)``, ``map_status()``,
``save_map()``, ``load_map(data)``. ``methods`` declares the methods that a remote
client may call (``describe_wrapper()``); ``capabilities`` says what an implementation
does (loop closures, scan input, ...), so callers check a capability, never the class.

<a id="vuer_env.slam.base--wrap" />

### `wrap`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.slam.base.wrap</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L78">Source ↗</a>
</div>
<pre className="py-api-signature"><code>wrap(<span className="py-api-param">angle</span>: <span className="py-api-type">float</span>) → <span className="py-api-type">float</span></code></pre>
<div className="py-api-description">

Angle in (-pi, pi].

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>angle</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">float</span></code></p>

</div>
</section>

<a id="vuer_env.slam.base--compose" />

### `compose`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.slam.base.compose</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L83">Source ↗</a>
</div>
<pre className="py-api-signature"><code>compose(<span className="py-api-param">a</span>, <span className="py-api-param">b</span>) → <span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, <span className="py-api-type">float</span>, <span className="py-api-type">float</span>]</code></pre>
<div className="py-api-description">

a * b for planar poses (x, y, yaw).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>a</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>b</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, <span className="py-api-type">float</span>, <span className="py-api-type">float</span>]</code></p>

</div>
</section>

<a id="vuer_env.slam.base--between" />

### `between`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.slam.base.between</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L94">Source ↗</a>
</div>
<pre className="py-api-signature"><code>between(<span className="py-api-param">a</span>, <span className="py-api-param">b</span>) → <span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, <span className="py-api-type">float</span>, <span className="py-api-type">float</span>]</code></pre>
<div className="py-api-description">

The planar pose of b in the frame of a: inverse(a) * b.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>a</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>b</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, <span className="py-api-type">float</span>, <span className="py-api-type">float</span>]</code></p>

</div>
</section>

<a id="vuer_env.slam.base--parse_goal" />

### `parse_goal`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.slam.base.parse&#95;goal</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L101">Source ↗</a>
</div>
<pre className="py-api-signature"><code>parse&#95;goal(<span className="py-api-param">goal</span>) → <span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, <span className="py-api-type">float</span>, <span className="py-api-type">float</span>, <span className="py-api-type">str</span> | <span className="py-api-type">None</span>]</code></pre>
<div className="py-api-description">

``(x, y, yaw, mode)`` of a goal action; ``ValueError`` for a bad goal.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>goal</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, <span className="py-api-type">float</span>, <span className="py-api-type">float</span>, <span className="py-api-type">str</span> | <span className="py-api-type">None</span>]</code></p>

</div>
</section>

<a id="vuer_env.slam.base--navstatusspace" />

### `NavStatusSpace`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.slam.base.NavStatusSpace</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L120">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NavStatusSpace(<span className="py-api-param">values</span>: <span className="py-api-type">Sequence</span>[<span className="py-api-type">str</span>] = <span className="py-api-default">NAV&#95;STATUSES</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--space">Space</a></p>
<div className="py-api-description">

One status string of ``NAV_STATUSES``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>values</code></td><td><code><span className="py-api-type">Sequence</span>[<span className="py-api-type">str</span>]</code><br /><span className="py-api-default"> = NAV&#95;STATUSES</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.slam.base--navstatusspace.kind" /><code>kind</code></td><td><code>&#x27;vuer&#95;env.nav&#95;status&#x27;</code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.slam.base--navstatusspace.__init__" />

#### `NavStatusSpace.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.base.NavStatusSpace.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L125">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NavStatusSpace.&#95;&#95;init&#95;&#95;(<span className="py-api-param">values</span>: <span className="py-api-type">Sequence</span>[<span className="py-api-type">str</span>] = <span className="py-api-default">NAV&#95;STATUSES</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>values</code></td><td><code><span className="py-api-type">Sequence</span>[<span className="py-api-type">str</span>]</code><br /><span className="py-api-default"> = NAV&#95;STATUSES</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.slam.base--navstatusspace.contains" />

#### `NavStatusSpace.contains`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.base.NavStatusSpace.contains</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L128">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NavStatusSpace.contains(<span className="py-api-param">value</span>) → <span className="py-api-type">bool</span></code></pre>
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

<a id="vuer_env.slam.base--navstatusspace.sample" />

#### `NavStatusSpace.sample`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.base.NavStatusSpace.sample</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L131">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NavStatusSpace.sample(<span className="py-api-param">rng</span> = <span className="py-api-default">None</span>)</code></pre>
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

<a id="vuer_env.slam.base--navstatusspace.describe" />

#### `NavStatusSpace.describe`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.base.NavStatusSpace.describe</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L135">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NavStatusSpace.describe()</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.slam.base--navstatusspace.from_description" />

#### `NavStatusSpace.from_description`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class method</span>
<code className="py-api-name">vuer&#95;env.slam.base.NavStatusSpace.from&#95;description</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L139">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NavStatusSpace.from&#95;description(<span className="py-api-param">data</span>)</code></pre>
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

<a id="vuer_env.slam.base--navstatusspace.to_gymnasium" />

#### `NavStatusSpace.to_gymnasium`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.base.NavStatusSpace.to&#95;gymnasium</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L142">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NavStatusSpace.to&#95;gymnasium()</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.slam.base--navpathspace" />

### `NavPathSpace`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.slam.base.NavPathSpace</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L148">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NavPathSpace(<span className="py-api-param">frame</span>: <span className="py-api-type">str</span> = <span className="py-api-default">&#x27;map&#x27;</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--space">Space</a></p>
<div className="py-api-description">

A variable-length planar path: float array (n, 2) of x, y in ``frame``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>frame</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default"> = &#x27;map&#x27;</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.slam.base--navpathspace.kind" /><code>kind</code></td><td><code>&#x27;vuer&#95;env.nav&#95;path&#x27;</code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.slam.base--navpathspace.__init__" />

#### `NavPathSpace.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.base.NavPathSpace.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L153">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NavPathSpace.&#95;&#95;init&#95;&#95;(<span className="py-api-param">frame</span>: <span className="py-api-type">str</span> = <span className="py-api-default">&#x27;map&#x27;</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>frame</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default"> = &#x27;map&#x27;</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.slam.base--navpathspace.contains" />

#### `NavPathSpace.contains`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.base.NavPathSpace.contains</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L156">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NavPathSpace.contains(<span className="py-api-param">value</span>) → <span className="py-api-type">bool</span></code></pre>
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

<a id="vuer_env.slam.base--navpathspace.sample" />

#### `NavPathSpace.sample`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.base.NavPathSpace.sample</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L160">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NavPathSpace.sample(<span className="py-api-param">rng</span> = <span className="py-api-default">None</span>)</code></pre>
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

<a id="vuer_env.slam.base--navpathspace.describe" />

#### `NavPathSpace.describe`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.base.NavPathSpace.describe</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L163">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NavPathSpace.describe()</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.slam.base--navpathspace.from_description" />

#### `NavPathSpace.from_description`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class method</span>
<code className="py-api-name">vuer&#95;env.slam.base.NavPathSpace.from&#95;description</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L167">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NavPathSpace.from&#95;description(<span className="py-api-param">data</span>)</code></pre>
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

<a id="vuer_env.slam.base--navpathspace.to_gymnasium" />

#### `NavPathSpace.to_gymnasium`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.base.NavPathSpace.to&#95;gymnasium</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L170">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NavPathSpace.to&#95;gymnasium()</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.slam.base--navgridspace" />

### `NavGridSpace`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.slam.base.NavGridSpace</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L174">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NavGridSpace(<span className="py-api-param">frame</span>: <span className="py-api-type">str</span> = <span className="py-api-default">&#x27;map&#x27;</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--space">Space</a></p>
<div className="py-api-description">

A growing 2-D occupancy grid: ``&#123;"cells" uint8 (h, w), "origin" (2,), "resolution",
"revision"&#125;``; 255 unknown, else occupancy percent; row 0 at ``origin[1]``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>frame</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default"> = &#x27;map&#x27;</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.slam.base--navgridspace.kind" /><code>kind</code></td><td><code>&#x27;vuer&#95;env.nav&#95;grid&#x27;</code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.slam.base--navgridspace.__init__" />

#### `NavGridSpace.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.base.NavGridSpace.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L180">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NavGridSpace.&#95;&#95;init&#95;&#95;(<span className="py-api-param">frame</span>: <span className="py-api-type">str</span> = <span className="py-api-default">&#x27;map&#x27;</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>frame</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default"> = &#x27;map&#x27;</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.slam.base--navgridspace.contains" />

#### `NavGridSpace.contains`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.base.NavGridSpace.contains</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L183">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NavGridSpace.contains(<span className="py-api-param">value</span>) → <span className="py-api-type">bool</span></code></pre>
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

<a id="vuer_env.slam.base--navgridspace.sample" />

#### `NavGridSpace.sample`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.base.NavGridSpace.sample</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L194">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NavGridSpace.sample(<span className="py-api-param">rng</span> = <span className="py-api-default">None</span>)</code></pre>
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

<a id="vuer_env.slam.base--navgridspace.describe" />

#### `NavGridSpace.describe`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.base.NavGridSpace.describe</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L202">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NavGridSpace.describe()</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.slam.base--navgridspace.from_description" />

#### `NavGridSpace.from_description`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class method</span>
<code className="py-api-name">vuer&#95;env.slam.base.NavGridSpace.from&#95;description</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L206">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NavGridSpace.from&#95;description(<span className="py-api-param">data</span>)</code></pre>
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

<a id="vuer_env.slam.base--navgridspace.to_gymnasium" />

#### `NavGridSpace.to_gymnasium`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.base.NavGridSpace.to&#95;gymnasium</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L209">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NavGridSpace.to&#95;gymnasium()</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.slam.base--navroutespace" />

### `NavRouteSpace`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.slam.base.NavRouteSpace</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L225">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NavRouteSpace(<span className="py-api-param">frame</span>: <span className="py-api-type">str</span> = <span className="py-api-default">&#x27;map&#x27;</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--space">Space</a></p>
<div className="py-api-description">

A route: a list of up to ``MAX_WAYPOINTS`` points ``{"x", "y", "yaw", "mode", "stop"}``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>frame</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default"> = &#x27;map&#x27;</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.slam.base--navroutespace.kind" /><code>kind</code></td><td><code>&#x27;vuer&#95;env.nav&#95;route&#x27;</code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.slam.base--navroutespace.__init__" />

#### `NavRouteSpace.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.base.NavRouteSpace.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L230">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NavRouteSpace.&#95;&#95;init&#95;&#95;(<span className="py-api-param">frame</span>: <span className="py-api-type">str</span> = <span className="py-api-default">&#x27;map&#x27;</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>frame</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default"> = &#x27;map&#x27;</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.slam.base--navroutespace.contains" />

#### `NavRouteSpace.contains`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.base.NavRouteSpace.contains</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L233">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NavRouteSpace.contains(<span className="py-api-param">value</span>) → <span className="py-api-type">bool</span></code></pre>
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

<a id="vuer_env.slam.base--navroutespace.sample" />

#### `NavRouteSpace.sample`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.base.NavRouteSpace.sample</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L245">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NavRouteSpace.sample(<span className="py-api-param">rng</span> = <span className="py-api-default">None</span>)</code></pre>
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

<a id="vuer_env.slam.base--navroutespace.describe" />

#### `NavRouteSpace.describe`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.base.NavRouteSpace.describe</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L248">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NavRouteSpace.describe()</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.slam.base--navroutespace.from_description" />

#### `NavRouteSpace.from_description`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class method</span>
<code className="py-api-name">vuer&#95;env.slam.base.NavRouteSpace.from&#95;description</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L252">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NavRouteSpace.from&#95;description(<span className="py-api-param">data</span>)</code></pre>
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

<a id="vuer_env.slam.base--navroutespace.to_gymnasium" />

#### `NavRouteSpace.to_gymnasium`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.base.NavRouteSpace.to&#95;gymnasium</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L255">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NavRouteSpace.to&#95;gymnasium()</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.slam.base--navplanspace" />

### `NavPlanSpace`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.slam.base.NavPlanSpace</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L259">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NavPlanSpace(<span className="py-api-param">frame</span>: <span className="py-api-type">str</span> = <span className="py-api-default">&#x27;map&#x27;</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--space">Space</a></p>
<div className="py-api-description">

The plan of a route: ``{"poses" (N, 3), "t" (N,), "v" (N, 3)}``, map frame.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>frame</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default"> = &#x27;map&#x27;</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.slam.base--navplanspace.kind" /><code>kind</code></td><td><code>&#x27;vuer&#95;env.nav&#95;plan&#x27;</code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.slam.base--navplanspace.__init__" />

#### `NavPlanSpace.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.base.NavPlanSpace.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L264">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NavPlanSpace.&#95;&#95;init&#95;&#95;(<span className="py-api-param">frame</span>: <span className="py-api-type">str</span> = <span className="py-api-default">&#x27;map&#x27;</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>frame</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default"> = &#x27;map&#x27;</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.slam.base--navplanspace.contains" />

#### `NavPlanSpace.contains`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.base.NavPlanSpace.contains</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L267">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NavPlanSpace.contains(<span className="py-api-param">value</span>) → <span className="py-api-type">bool</span></code></pre>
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

<a id="vuer_env.slam.base--navplanspace.sample" />

#### `NavPlanSpace.sample`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.base.NavPlanSpace.sample</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L281">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NavPlanSpace.sample(<span className="py-api-param">rng</span> = <span className="py-api-default">None</span>)</code></pre>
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

<a id="vuer_env.slam.base--navplanspace.describe" />

#### `NavPlanSpace.describe`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.base.NavPlanSpace.describe</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L284">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NavPlanSpace.describe()</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.slam.base--navplanspace.from_description" />

#### `NavPlanSpace.from_description`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class method</span>
<code className="py-api-name">vuer&#95;env.slam.base.NavPlanSpace.from&#95;description</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L288">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NavPlanSpace.from&#95;description(<span className="py-api-param">data</span>)</code></pre>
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

<a id="vuer_env.slam.base--navplanspace.to_gymnasium" />

#### `NavPlanSpace.to_gymnasium`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.base.NavPlanSpace.to&#95;gymnasium</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L291">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NavPlanSpace.to&#95;gymnasium()</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.slam.base--navgoalactionspace" />

### `NavGoalActionSpace`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.slam.base.NavGoalActionSpace</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L295">Source ↗</a>
</div>
<pre className="py-api-signature"><code>class NavGoalActionSpace(Space)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--space">Space</a></p>
<div className="py-api-description">

A goal action: ``{"x", "y", "yaw"?, "mode"?, "frame"?}`` or ``[x, y, yaw]``.

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.slam.base--navgoalactionspace.kind" /><code>kind</code></td><td><code>&#x27;vuer&#95;env.nav&#95;goal&#95;action&#x27;</code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.slam.base--navgoalactionspace.contains" />

#### `NavGoalActionSpace.contains`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.base.NavGoalActionSpace.contains</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L300">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NavGoalActionSpace.contains(<span className="py-api-param">value</span>) → <span className="py-api-type">bool</span></code></pre>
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

<a id="vuer_env.slam.base--navgoalactionspace.sample" />

#### `NavGoalActionSpace.sample`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.base.NavGoalActionSpace.sample</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L307">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NavGoalActionSpace.sample(<span className="py-api-param">rng</span> = <span className="py-api-default">None</span>)</code></pre>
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

<a id="vuer_env.slam.base--navgoalactionspace.describe" />

#### `NavGoalActionSpace.describe`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.base.NavGoalActionSpace.describe</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L310">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NavGoalActionSpace.describe()</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.slam.base--navgoalactionspace.from_description" />

#### `NavGoalActionSpace.from_description`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class method</span>
<code className="py-api-name">vuer&#95;env.slam.base.NavGoalActionSpace.from&#95;description</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L314">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NavGoalActionSpace.from&#95;description(<span className="py-api-param">data</span>)</code></pre>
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

<a id="vuer_env.slam.base--navgoalactionspace.to_gymnasium" />

#### `NavGoalActionSpace.to_gymnasium`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.base.NavGoalActionSpace.to&#95;gymnasium</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L317">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NavGoalActionSpace.to&#95;gymnasium()</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.slam.base--navframespace" />

### `NavFrameSpace`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.slam.base.NavFrameSpace</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L321">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NavFrameSpace(<span className="py-api-param">values</span>: <span className="py-api-type">Sequence</span>[<span className="py-api-type">str</span>] = <span className="py-api-default">FRAMES</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/slam#vuer_env.slam.base--navstatusspace">NavStatusSpace</a></p>
<div className="py-api-description">

The frame of a goal or route: ``map`` or ``odom``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>values</code></td><td><code><span className="py-api-type">Sequence</span>[<span className="py-api-type">str</span>]</code><br /><span className="py-api-default"> = FRAMES</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.slam.base--navframespace.kind" /><code>kind</code></td><td><code>&#x27;vuer&#95;env.nav&#95;frame&#x27;</code></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `contains` — from [`vuer_env.slam.base.NavStatusSpace`](api-slam.md#vuer_env.slam.base--navstatusspace)
- `sample` — from [`vuer_env.slam.base.NavStatusSpace`](api-slam.md#vuer_env.slam.base--navstatusspace)
- `describe` — from [`vuer_env.slam.base.NavStatusSpace`](api-slam.md#vuer_env.slam.base--navstatusspace)
- `to_gymnasium` — from [`vuer_env.slam.base.NavStatusSpace`](api-slam.md#vuer_env.slam.base--navstatusspace)

</div>
</section>

<a id="vuer_env.slam.base--navframespace.__init__" />

#### `NavFrameSpace.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.base.NavFrameSpace.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L326">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NavFrameSpace.&#95;&#95;init&#95;&#95;(<span className="py-api-param">values</span>: <span className="py-api-type">Sequence</span>[<span className="py-api-type">str</span>] = <span className="py-api-default">FRAMES</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>values</code></td><td><code><span className="py-api-type">Sequence</span>[<span className="py-api-type">str</span>]</code><br /><span className="py-api-default"> = FRAMES</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.slam.base--navframespace.from_description" />

#### `NavFrameSpace.from_description`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class method</span>
<code className="py-api-name">vuer&#95;env.slam.base.NavFrameSpace.from&#95;description</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L330">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NavFrameSpace.from&#95;description(<span className="py-api-param">data</span>)</code></pre>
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

<a id="vuer_env.slam.base--nav_space" />

### `nav_space`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.slam.base.nav&#95;space</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L334">Source ↗</a>
</div>
<pre className="py-api-signature"><code>nav&#95;space(<span className="py-api-param">include&#95;map</span>: <span className="py-api-type">bool</span>, *, <span className="py-api-param">batched</span>: <span className="py-api-type">bool</span> = <span className="py-api-default">False</span>) → <a className="py-api-type" href="/api/spaces#vuer_env.spaces--dict">Dict</a></code></pre>
<div className="py-api-description">

The ``obs["nav"]`` space of every ``Slam`` implementation.

``batched``: the keys of the batched training core (``VecDummySlam``: one goal,
``path``; no route).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>include&#95;map</code></td><td><code><span className="py-api-type">bool</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>batched</code></td><td><code><span className="py-api-type">bool</span></code><br /><span className="py-api-default"> = False</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><a className="py-api-type" href="/api/spaces#vuer_env.spaces--dict">Dict</a></code></p>

</div>
</section>

<a id="vuer_env.slam.base--odometry_of" />

### `odometry_of`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.slam.base.odometry&#95;of</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L367">Source ↗</a>
</div>
<pre className="py-api-signature"><code>odometry&#95;of(<span className="py-api-param">observation</span>) → <span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, <span className="py-api-type">float</span>, <span className="py-api-type">float</span>] | <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

The one odometry stream of an observation: ``odometry.pose``, else ``chassis.pose``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>observation</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, <span className="py-api-type">float</span>, <span className="py-api-type">float</span>] | <span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="vuer_env.slam.base--slamcapabilities" />

### `SlamCapabilities`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">dataclass</span>
<code className="py-api-name">vuer&#95;env.slam.base.SlamCapabilities</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L386">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SlamCapabilities(<span className="py-api-param">scans</span>: <span className="py-api-type">bool</span>, <span className="py-api-param">loop&#95;closure</span>: <span className="py-api-type">bool</span>, <span className="py-api-param">relocalization</span>: <span className="py-api-type">bool</span>, <span className="py-api-param">ground&#95;truth&#95;pose</span>: <span className="py-api-type">bool</span>)</code></pre>
<div className="py-api-description">

What a ``Slam`` implementation does (callers branch on these, never on the class).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>scans</code></td><td><code><span className="py-api-type">bool</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>loop&#95;closure</code></td><td><code><span className="py-api-type">bool</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>relocalization</code></td><td><code><span className="py-api-type">bool</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>ground&#95;truth&#95;pose</code></td><td><code><span className="py-api-type">bool</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.slam.base--slamcapabilities.scans" /><code>scans</code></td><td><code><span className="py-api-type">bool</span></code></td><td>—</td></tr>
<tr><td><a id="vuer_env.slam.base--slamcapabilities.loop&#95;closure" /><code>loop&#95;closure</code></td><td><code><span className="py-api-type">bool</span></code></td><td>—</td></tr>
<tr><td><a id="vuer_env.slam.base--slamcapabilities.relocalization" /><code>relocalization</code></td><td><code><span className="py-api-type">bool</span></code></td><td>—</td></tr>
<tr><td><a id="vuer_env.slam.base--slamcapabilities.ground&#95;truth&#95;pose" /><code>ground&#95;truth&#95;pose</code></td><td><code><span className="py-api-type">bool</span></code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.slam.base--slamconfig" />

### `SlamConfig`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">dataclass</span>
<code className="py-api-name">vuer&#95;env.slam.base.SlamConfig</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L396">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SlamConfig(<span className="py-api-param">initial&#95;pose</span>: <span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, <span className="py-api-type">float</span>, <span className="py-api-type">float</span>] | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">mode</span>: <span className="py-api-type">str</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">include&#95;map</span>: <span className="py-api-type">bool</span> = <span className="py-api-default">True</span>, <span className="py-api-param">persistent</span>: <span className="py-api-type">bool</span> = <span className="py-api-default">False</span>, <span className="py-api-param">max&#95;velocity</span>: <span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, <span className="py-api-type">float</span>, <span className="py-api-type">float</span>] = <span className="py-api-default">DEFAULT&#95;MAX&#95;VELOCITY</span>, <span className="py-api-param">max&#95;acceleration</span>: <span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, <span className="py-api-type">float</span>, <span className="py-api-type">float</span>] | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">position&#95;tolerance&#95;m</span>: <span className="py-api-type">float</span> = <span className="py-api-default">POSITION&#95;TOLERANCE&#95;M</span>, <span className="py-api-param">yaw&#95;tolerance&#95;rad</span>: <span className="py-api-type">float</span> = <span className="py-api-default">YAW&#95;TOLERANCE&#95;RAD</span>)</code></pre>
<div className="py-api-description">

Settings that every ``Slam`` implementation takes (same names, same meaning).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>initial&#95;pose</code></td><td><code><span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, <span className="py-api-type">float</span>, <span className="py-api-type">float</span>] | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>mode</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>include&#95;map</code></td><td><code><span className="py-api-type">bool</span></code><br /><span className="py-api-default"> = True</span></td><td>—</td></tr>
<tr><td><code>persistent</code></td><td><code><span className="py-api-type">bool</span></code><br /><span className="py-api-default"> = False</span></td><td>—</td></tr>
<tr><td><code>max&#95;velocity</code></td><td><code><span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, <span className="py-api-type">float</span>, <span className="py-api-type">float</span>]</code><br /><span className="py-api-default"> = DEFAULT&#95;MAX&#95;VELOCITY</span></td><td>—</td></tr>
<tr><td><code>max&#95;acceleration</code></td><td><code><span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, <span className="py-api-type">float</span>, <span className="py-api-type">float</span>] | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>position&#95;tolerance&#95;m</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = POSITION&#95;TOLERANCE&#95;M</span></td><td>—</td></tr>
<tr><td><code>yaw&#95;tolerance&#95;rad</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = YAW&#95;TOLERANCE&#95;RAD</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.slam.base--slamconfig.initial&#95;pose" /><code>initial&#95;pose</code></td><td><code><span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, <span className="py-api-type">float</span>, <span className="py-api-type">float</span>] | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.slam.base--slamconfig.mode" /><code>mode</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.slam.base--slamconfig.include&#95;map" /><code>include&#95;map</code></td><td><code><span className="py-api-type">bool</span> = True</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.slam.base--slamconfig.persistent" /><code>persistent</code></td><td><code><span className="py-api-type">bool</span> = False</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.slam.base--slamconfig.max&#95;velocity" /><code>max&#95;velocity</code></td><td><code><span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, <span className="py-api-type">float</span>, <span className="py-api-type">float</span>] = DEFAULT&#95;MAX&#95;VELOCITY</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.slam.base--slamconfig.max&#95;acceleration" /><code>max&#95;acceleration</code></td><td><code><span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, <span className="py-api-type">float</span>, <span className="py-api-type">float</span>] | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.slam.base--slamconfig.position&#95;tolerance&#95;m" /><code>position&#95;tolerance&#95;m</code></td><td><code><span className="py-api-type">float</span> = POSITION&#95;TOLERANCE&#95;M</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.slam.base--slamconfig.yaw&#95;tolerance&#95;rad" /><code>yaw&#95;tolerance&#95;rad</code></td><td><code><span className="py-api-type">float</span> = YAW&#95;TOLERANCE&#95;RAD</code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.slam.base--slam" />

### `Slam`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.slam.base.Slam</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L410">Source ↗</a>
</div>
<pre className="py-api-signature"><code>class Slam(Wrapper)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/wrappers#vuer_env.wrappers--wrapper">Wrapper</a></p>
<div className="py-api-description">

The interface (see the module docs). Subclasses implement the pose and the map.

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.slam.base--slam.kind" /><code>kind</code></td><td><code><span className="py-api-type">str</span> = &#x27;slam&#x27;</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.slam.base--slam.capabilities" /><code>capabilities</code></td><td><code><a className="py-api-type" href="/api/slam#vuer_env.slam.base--slamcapabilities">SlamCapabilities</a></code></td><td>—</td></tr>
<tr><td><a id="vuer_env.slam.base--slam.methods" /><code>methods</code></td><td><code><span className="py-api-type">tuple</span>[<span className="py-api-type">str</span>, ...] = SLAM&#95;METHODS</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.slam.base--slam.mutating" /><code>mutating</code></td><td><code><span className="py-api-type">tuple</span>[<span className="py-api-type">str</span>, ...] = SLAM&#95;MUTATING</code></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `__init__` — from [`vuer_env.wrappers.Wrapper`](api-wrappers.md#vuer_env.wrappers--wrapper)
- `reset` — from [`vuer_env.wrappers.Wrapper`](api-wrappers.md#vuer_env.wrappers--wrapper)
- `step` — from [`vuer_env.wrappers.Wrapper`](api-wrappers.md#vuer_env.wrappers--wrapper)
- `close` — from [`vuer_env.wrappers.Wrapper`](api-wrappers.md#vuer_env.wrappers--wrapper)
- `spec` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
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

<a id="vuer_env.slam.base--slam.action_space" />

#### `Slam.action_space`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.slam.base.Slam.action&#95;space</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L419">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Slam.action&#95;space</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.slam.base--slam.describe_wrapper" />

#### `Slam.describe_wrapper`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class method</span>
<code className="py-api-name">vuer&#95;env.slam.base.Slam.describe&#95;wrapper</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L429">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Slam.describe&#95;wrapper() → <span className="py-api-type">dict</span></code></pre>
<div className="py-api-description">

``{"implementation", "capabilities", "methods", "mutating"}`` for ``describe()``.

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span></code></p>

</div>
</section>

<a id="vuer_env.slam.base--slam.observation_space" />

#### `Slam.observation_space`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.slam.base.Slam.observation&#95;space</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L502">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Slam.observation&#95;space</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.slam.base--slam.level" />

#### `Slam.level`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.base.Slam.level</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L508">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Slam.level(<span className="py-api-param">inner&#95;rate&#95;hz</span>)</code></pre>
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

<a id="vuer_env.slam.base--slam.status" />

#### `Slam.status`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.slam.base.Slam.status</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L517">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Slam.status: <span className="py-api-type">str</span></code></pre>
<div className="py-api-description">

The status of the newest observation.

<p className="py-api-section-label">Type</p>
<p><code><span className="py-api-type">str</span></code></p>

</div>
</section>

<a id="vuer_env.slam.base--slam.stamp_offset_s" />

#### `Slam.stamp_offset_s`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.slam.base.Slam.stamp&#95;offset&#95;s</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L522">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Slam.stamp&#95;offset&#95;s: <span className="py-api-type">float</span></code></pre>
<div className="py-api-description">

Offset of the trajectory stamps from the observation times (0 unless resumed).

<p className="py-api-section-label">Type</p>
<p><code><span className="py-api-type">float</span></code></p>

</div>
</section>

<a id="vuer_env.slam.base--slam.navigate" />

#### `Slam.navigate`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.base.Slam.navigate</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L526">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Slam.navigate(<span className="py-api-param">goal</span>, *, <span className="py-api-param">timeout&#95;s</span>: <span className="py-api-type">float</span> = <span className="py-api-default">120.0</span>, <span className="py-api-param">on&#95;step</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

Step until the goal is arrived, blocked or lost, or ``timeout_s`` of env time passes.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>goal</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>timeout&#95;s</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = 120.0</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>on&#95;step</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.slam.base--slam.map_tiles" />

#### `Slam.map_tiles`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.base.Slam.map&#95;tiles</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L547">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Slam.map&#95;tiles(<span className="py-api-param">since</span>: <span className="py-api-type">int</span> = <span className="py-api-default">0</span>) → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>since</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default"> = 0</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></p>

</div>
</section>

<a id="vuer_env.slam.base--slam.map" />

#### `Slam.map`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.base.Slam.map</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L550">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Slam.map() → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></p>

</div>
</section>

<a id="vuer_env.slam.base--slam.trajectory" />

#### `Slam.trajectory`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.base.Slam.trajectory</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L553">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Slam.trajectory(<span className="py-api-param">since&#95;s</span>: <span className="py-api-type">float</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>) → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>since&#95;s</code></td><td><code><span className="py-api-type">float</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></p>

</div>
</section>

<a id="vuer_env.slam.base--slam.loop_events" />

#### `Slam.loop_events`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.base.Slam.loop&#95;events</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L556">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Slam.loop&#95;events(<span className="py-api-param">since</span>: <span className="py-api-type">int</span> = <span className="py-api-default">0</span>) → <span className="py-api-type">list</span>[<span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]]</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>since</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default"> = 0</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">list</span>[<span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]]</code></p>

</div>
</section>

<a id="vuer_env.slam.base--slam.map_status" />

#### `Slam.map_status`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.base.Slam.map&#95;status</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L559">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Slam.map&#95;status() → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></p>

</div>
</section>

<a id="vuer_env.slam.base--slam.save_map" />

#### `Slam.save_map`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.base.Slam.save&#95;map</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L562">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Slam.save&#95;map(<span className="py-api-param">path</span>: <span className="py-api-type">str</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>) → <span className="py-api-type">bytes</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>path</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">bytes</span></code></p>

</div>
</section>

<a id="vuer_env.slam.base--slam.load_map" />

#### `Slam.load_map`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.base.Slam.load&#95;map</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L565">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Slam.load&#95;map(<span className="py-api-param">data</span>: <span className="py-api-type">bytes</span> | <span className="py-api-type">str</span>) → <span className="py-api-type">int</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>data</code></td><td><code><span className="py-api-type">bytes</span> | <span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">int</span></code></p>

</div>
</section>

<a id="vuer_env.slam.base--nav_statuses" />

### `NAV_STATUSES`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">vuer&#95;env.slam.base.NAV&#95;STATUSES</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L69">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NAV&#95;STATUSES = (&#x27;idle&#x27;, &#x27;planning&#x27;, &#x27;moving&#x27;, &#x27;arrived&#x27;, &#x27;blocked&#x27;, &#x27;lost&#x27;)</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.slam.base--terminal" />

### `TERMINAL`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">vuer&#95;env.slam.base.TERMINAL</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L70">Source ↗</a>
</div>
<pre className="py-api-signature"><code>TERMINAL = (&#x27;arrived&#x27;, &#x27;blocked&#x27;, &#x27;lost&#x27;)</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.slam.base--drive_modes" />

### `DRIVE_MODES`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">vuer&#95;env.slam.base.DRIVE&#95;MODES</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L71">Source ↗</a>
</div>
<pre className="py-api-signature"><code>DRIVE&#95;MODES = (&#x27;holonomic&#x27;, &#x27;heading&#x27;)</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.slam.base--position_tolerance_m" />

### `POSITION_TOLERANCE_M`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">vuer&#95;env.slam.base.POSITION&#95;TOLERANCE&#95;M</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L73">Source ↗</a>
</div>
<pre className="py-api-signature"><code>POSITION&#95;TOLERANCE&#95;M = 0.03</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.slam.base--yaw_tolerance_rad" />

### `YAW_TOLERANCE_RAD`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">vuer&#95;env.slam.base.YAW&#95;TOLERANCE&#95;RAD</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L74">Source ↗</a>
</div>
<pre className="py-api-signature"><code>YAW&#95;TOLERANCE&#95;RAD = 0.03</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.slam.base--default_max_velocity" />

### `DEFAULT_MAX_VELOCITY`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">vuer&#95;env.slam.base.DEFAULT&#95;MAX&#95;VELOCITY</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L75">Source ↗</a>
</div>
<pre className="py-api-signature"><code>DEFAULT&#95;MAX&#95;VELOCITY = (0.5, 0.3, 0.6)</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.slam.base--nav_keys" />

### `NAV_KEYS`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">vuer&#95;env.slam.base.NAV&#95;KEYS</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L360">Source ↗</a>
</div>
<pre className="py-api-signature"><code>NAV&#95;KEYS = (&#x27;pose&#x27;, &#x27;goal&#x27;, &#x27;status&#x27;, &#x27;ready&#x27;, &#x27;frame&#95;id&#x27;, &#x27;map&#95;to&#95;odom&#x27;, &#x27;route&#x27;, &#x27;index&#x27;, &#x27;plan&#x27;)</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.slam.base--slam_methods" />

### `SLAM_METHODS`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">vuer&#95;env.slam.base.SLAM&#95;METHODS</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L362">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SLAM&#95;METHODS = (&#x27;map&#95;tiles&#x27;, &#x27;map&#95;status&#x27;, &#x27;trajectory&#x27;, &#x27;loop&#95;events&#x27;, &#x27;save&#95;map&#x27;, &#x27;load&#95;map&#x27;)</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.slam.base--slam_mutating" />

### `SLAM_MUTATING`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">vuer&#95;env.slam.base.SLAM&#95;MUTATING</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/base.py#L364">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SLAM&#95;MUTATING = (&#x27;load&#95;map&#x27;,)</code></pre>
<div className="py-api-description">

</div>
</section>
<a id="vuer_env.slam.dummy" />

## vuer_env.slam.dummy

``DummySlam``: the ``Slam`` interface with a given pose and a given map.

The pose comes from a source, not from scan matching:

* ``"auto"`` (default): the sim ground truth when the observation has it
  (``obs["ground_truth"]["pose"]``, or the clean pose that ``OdometryDrift``
  keeps in ``obs["ground_truth"][key]``), else the odometry
  (``obs["odometry"]["pose"]``, else ``obs["chassis"]["pose"]``). Replay and
  other backends without ground truth use the odometry.
* ``"ground_truth"``, ``"odometry"``, ``"chassis"``: that entry only.
* a callable ``obs -> (x, y, yaw) | None``.

``drift`` (a ``vuer_env.perturb.OdometryDrift``) adds drift and noise to that pose,
seeded (``seed``), the same model as the odometry perturbation.

The map (``grid``):

* a ``StaticGrid``: occupancy rasterised once from the scene geometry (no
  LiDAR at all; the training and test default where the scene is known);
* ``"scans"``: the LiDAR clouds of the observation integrated at the dummy pose
  (``OccupancyGrid``; needs ``cloud_to_base``);
* ``None``: no map (every cell unknown).

Planning: A* on the map for each leg of the route (``plan_on_grid``: occupied cells
inflated by ``robot_radius_m``, unknown cells free, shortened by line of sight).
Tracking: the shared go-to-pose controller (``vuer_env.base_route.RouteFollower``,
the one of the base options) over the whole route at once: the path's corners and
the route points are pass-through waypoints, and the base brakes only at a ``stop``
point and at the end (one speed profile). A route point in an occupied cell, or one
with no path, makes the route ``blocked`` (with the reason). Without a pose the
status is ``lost``.

``initial_pose``: ``None`` keeps the frame of the pose source as the map frame
(ground truth: the world frame, where a static grid of the scene is); a pose
moves the map frame so that the reset pose is ``initial_pose``.

<a id="vuer_env.slam.dummy--ground_truth_pose" />

### `ground_truth_pose`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.slam.dummy.ground&#95;truth&#95;pose</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/dummy.py#L86">Source ↗</a>
</div>
<pre className="py-api-signature"><code>ground&#95;truth&#95;pose(<span className="py-api-param">obs</span>)</code></pre>
<div className="py-api-description">

The sim ground truth: ``obs["ground_truth"]["pose"]`` or ``OdometryDrift``'s clean pose.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>obs</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.slam.dummy--odometry_pose" />

### `odometry_pose`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.slam.dummy.odometry&#95;pose</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/dummy.py#L99">Source ↗</a>
</div>
<pre className="py-api-signature"><code>odometry&#95;pose(<span className="py-api-param">obs</span>)</code></pre>
<div className="py-api-description">

The odometry: ``obs["odometry"]["pose"]``, else ``obs["chassis"]["pose"]``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>obs</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.slam.dummy--chassis_pose" />

### `chassis_pose`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.slam.dummy.chassis&#95;pose</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/dummy.py#L104">Source ↗</a>
</div>
<pre className="py-api-signature"><code>chassis&#95;pose(<span className="py-api-param">obs</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>obs</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.slam.dummy--auto_pose" />

### `auto_pose`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.slam.dummy.auto&#95;pose</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/dummy.py#L108">Source ↗</a>
</div>
<pre className="py-api-signature"><code>auto&#95;pose(<span className="py-api-param">obs</span>)</code></pre>
<div className="py-api-description">

Ground truth when the observation has it, else the odometry.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>obs</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.slam.dummy--pose_source" />

### `pose_source`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.slam.dummy.pose&#95;source</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/dummy.py#L121">Source ↗</a>
</div>
<pre className="py-api-signature"><code>pose&#95;source(<span className="py-api-param">pose</span>: <span className="py-api-type">str</span> | <span className="py-api-type">PoseSource</span>) → <span className="py-api-type">tuple</span>[<span className="py-api-type">PoseSource</span>, <span className="py-api-type">str</span>]</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>pose</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">PoseSource</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">tuple</span>[<span className="py-api-type">PoseSource</span>, <span className="py-api-type">str</span>]</code></p>

</div>
</section>

<a id="vuer_env.slam.dummy--staticgrid" />

### `StaticGrid`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.slam.dummy.StaticGrid</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/dummy.py#L132">Source ↗</a>
</div>
<pre className="py-api-signature"><code>StaticGrid(<span className="py-api-param">geometry</span>: <a className="py-api-type" href="/api/wrappers#vuer_env.occupancy--gridgeometry">GridGeometry</a> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

A fixed occupancy grid in ``GridGeometry`` tiles: 0 free, 100 occupied, 255 unknown.

Build it from planar shapes in the frame of ``geometry`` (``from_shapes``):
``{"type": "box", "center": (x, y), "half": (hx, hy), "yaw": a}``,
``{"type": "disc", "center": (x, y), "radius": r}`` and
``{"type": "polygon", "points": [(x, y), ...]}``. The cells inside the bounds
of all shapes (plus ``margin_m``) and outside every shape are free; the rest
is unknown.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>geometry</code></td><td><code><a className="py-api-type" href="/api/wrappers#vuer_env.occupancy--gridgeometry">GridGeometry</a> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.slam.dummy--staticgrid.__init__" />

#### `StaticGrid.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.dummy.StaticGrid.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/dummy.py#L143">Source ↗</a>
</div>
<pre className="py-api-signature"><code>StaticGrid.&#95;&#95;init&#95;&#95;(<span className="py-api-param">geometry</span>: <a className="py-api-type" href="/api/wrappers#vuer_env.occupancy--gridgeometry">GridGeometry</a> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>geometry</code></td><td><code><a className="py-api-type" href="/api/wrappers#vuer_env.occupancy--gridgeometry">GridGeometry</a> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.slam.dummy--staticgrid.from_shapes" />

#### `StaticGrid.from_shapes`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class method</span>
<code className="py-api-name">vuer&#95;env.slam.dummy.StaticGrid.from&#95;shapes</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/dummy.py#L149">Source ↗</a>
</div>
<pre className="py-api-signature"><code>StaticGrid.from&#95;shapes(<span className="py-api-param">shapes</span>: <span className="py-api-type">Sequence</span>[<span className="py-api-type">Mapping</span>], <span className="py-api-param">geometry</span>: <a className="py-api-type" href="/api/wrappers#vuer_env.occupancy--gridgeometry">GridGeometry</a> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, *, <span className="py-api-param">margin&#95;m</span> = <span className="py-api-default">0.5</span>) → <a className="py-api-type" href="/api/slam#vuer_env.slam.dummy--staticgrid">StaticGrid</a></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>shapes</code></td><td><code><span className="py-api-type">Sequence</span>[<span className="py-api-type">Mapping</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>geometry</code></td><td><code><a className="py-api-type" href="/api/wrappers#vuer_env.occupancy--gridgeometry">GridGeometry</a> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>margin&#95;m</code></td><td><code>—</code><br /><span className="py-api-default"> = 0.5</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><a className="py-api-type" href="/api/slam#vuer_env.slam.dummy--staticgrid">StaticGrid</a></code></p>

</div>
</section>

<a id="vuer_env.slam.dummy--staticgrid.values" />

#### `StaticGrid.values`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.dummy.StaticGrid.values</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/dummy.py#L192">Source ↗</a>
</div>
<pre className="py-api-signature"><code>StaticGrid.values(<span className="py-api-param">key</span>: <span className="py-api-type">tuple</span>[<span className="py-api-type">int</span>, <span className="py-api-type">int</span>]) → <span className="py-api-type">np.ndarray</span></code></pre>
<div className="py-api-description">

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

<a id="vuer_env.slam.dummy--staticgrid.tiles" />

#### `StaticGrid.tiles`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.dummy.StaticGrid.tiles</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/dummy.py#L195">Source ↗</a>
</div>
<pre className="py-api-signature"><code>StaticGrid.tiles(<span className="py-api-param">since</span>: <span className="py-api-type">int</span> = <span className="py-api-default">0</span>) → <span className="py-api-type">list</span>[<span className="py-api-type">dict</span>]</code></pre>
<div className="py-api-description">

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

<a id="vuer_env.slam.dummy--staticgrid.load_tiles" />

#### `StaticGrid.load_tiles`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.dummy.StaticGrid.load&#95;tiles</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/dummy.py#L203">Source ↗</a>
</div>
<pre className="py-api-signature"><code>StaticGrid.load&#95;tiles(<span className="py-api-param">tiles</span>: <span className="py-api-type">Sequence</span>[<span className="py-api-type">Mapping</span>]) → <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>tiles</code></td><td><code><span className="py-api-type">Sequence</span>[<span className="py-api-type">Mapping</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="vuer_env.slam.dummy--staticgrid.clear" />

#### `StaticGrid.clear`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.dummy.StaticGrid.clear</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/dummy.py#L208">Source ↗</a>
</div>
<pre className="py-api-signature"><code>StaticGrid.clear() → <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="vuer_env.slam.dummy--values_at" />

### `values_at`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.slam.dummy.values&#95;at</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/dummy.py#L247">Source ↗</a>
</div>
<pre className="py-api-signature"><code>values&#95;at(<span className="py-api-param">grid</span>, <span className="py-api-param">xy</span>: <span className="py-api-type">np.ndarray</span>) → <span className="py-api-type">np.ndarray</span></code></pre>
<div className="py-api-description">

Cell values (255 unknown) of a ``StaticGrid`` or ``OccupancyGrid`` at frame points.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>grid</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>xy</code></td><td><code><span className="py-api-type">np.ndarray</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">np.ndarray</span></code></p>

</div>
</section>

<a id="vuer_env.slam.dummy--plan_on_grid" />

### `plan_on_grid`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.slam.dummy.plan&#95;on&#95;grid</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/dummy.py#L277">Source ↗</a>
</div>
<pre className="py-api-signature"><code>plan&#95;on&#95;grid(<span className="py-api-param">grid</span>, <span className="py-api-param">start</span>, <span className="py-api-param">goal</span>, *, <span className="py-api-param">robot&#95;radius&#95;m</span>: <span className="py-api-type">float</span> = <span className="py-api-default">0.3</span>, <span className="py-api-param">resolution&#95;m</span>: <span className="py-api-type">float</span> = <span className="py-api-default">0.1</span>, <span className="py-api-param">margin&#95;m</span>: <span className="py-api-type">float</span> = <span className="py-api-default">1.0</span>)</code></pre>
<div className="py-api-description">

A path ``[(x, y), ...]`` from ``start`` to ``goal`` around the occupied cells, or why not.

8-connected A* on a ``resolution_m`` grid whose cells are occupied when any map
cell in them is (the map's resolution, max-pooled), inflated by ``robot_radius_m``;
unknown cells are free. The path is shortened by line of sight. The start cell is
cleared (the robot is where it is). Returns a reason string when the goal is
occupied or unreachable.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>grid</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>start</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>goal</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>robot&#95;radius&#95;m</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = 0.3</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>resolution&#95;m</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = 0.1</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>margin&#95;m</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = 1.0</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.slam.dummy--route_waypoints" />

### `route_waypoints`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.slam.dummy.route&#95;waypoints</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/dummy.py#L395">Source ↗</a>
</div>
<pre className="py-api-signature"><code>route&#95;waypoints(<span className="py-api-param">path</span>, <span className="py-api-param">start&#95;yaw</span>: <span className="py-api-type">float</span>, <span className="py-api-param">goal&#95;yaw</span>: <span className="py-api-type">float</span>, <span className="py-api-param">mode</span>: <span className="py-api-type">str</span>, *, <span className="py-api-param">position&#95;tolerance</span>, <span className="py-api-param">yaw&#95;tolerance</span>) → <span className="py-api-type">list</span>[<span className="py-api-type">Waypoint</span>]</code></pre>
<div className="py-api-description">

``Waypoint``s of a planned path: pass-through corners, then the goal (the stop).

Holonomic: the yaw blends from ``start_yaw`` to ``goal_yaw`` along the path length.
Heading: each corner faces the next segment. Corners are passed as every
pass-through waypoint (``RouteFollower``: ``pass_radius_m``); the goal needs the
arrival tolerance.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>path</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>start&#95;yaw</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>goal&#95;yaw</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>mode</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>position&#95;tolerance</code></td><td><code>—</code><br /><span className="py-api-default">keyword-only</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>yaw&#95;tolerance</code></td><td><code>—</code><br /><span className="py-api-default">keyword-only</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">list</span>[<span className="py-api-type">Waypoint</span>]</code></p>

</div>
</section>

<a id="vuer_env.slam.dummy--dummyslamconfig" />

### `DummySlamConfig`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">dataclass</span>
<code className="py-api-name">vuer&#95;env.slam.dummy.DummySlamConfig</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/dummy.py#L433">Source ↗</a>
</div>
<pre className="py-api-signature"><code>DummySlamConfig(<span className="py-api-param">pose</span>: <span className="py-api-type">str</span> | <span className="py-api-type">PoseSource</span> = <span className="py-api-default">&#x27;auto&#x27;</span>, <span className="py-api-param">drift</span>: <span className="py-api-type">Any</span> = <span className="py-api-default">None</span>, <span className="py-api-param">seed</span>: <span className="py-api-type">int</span> | <span className="py-api-type">None</span> = <span className="py-api-default">0</span>, <span className="py-api-param">grid</span>: <span className="py-api-type">Any</span> = <span className="py-api-default">None</span>, <span className="py-api-param">geometry</span>: <a className="py-api-type" href="/api/wrappers#vuer_env.occupancy--gridgeometry">GridGeometry</a> = <span className="py-api-default">field(default&#95;factory=GridGeometry)</span>, <span className="py-api-param">cloud&#95;to&#95;base</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>] | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">sensor&#95;in&#95;base</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>] | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">robot&#95;radius&#95;m</span>: <span className="py-api-type">float</span> = <span className="py-api-default">0.3</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/slam#vuer_env.slam.base--slamconfig">SlamConfig</a></p>
<div className="py-api-description">

``SlamConfig`` plus the pose source and the map source of ``DummySlam``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>pose</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">PoseSource</span></code><br /><span className="py-api-default"> = &#x27;auto&#x27;</span></td><td>—</td></tr>
<tr><td><code>drift</code></td><td><code><span className="py-api-type">Any</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>seed</code></td><td><code><span className="py-api-type">int</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = 0</span></td><td>—</td></tr>
<tr><td><code>grid</code></td><td><code><span className="py-api-type">Any</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>geometry</code></td><td><code><a className="py-api-type" href="/api/wrappers#vuer_env.occupancy--gridgeometry">GridGeometry</a></code><br /><span className="py-api-default"> = field(default&#95;factory=GridGeometry)</span></td><td>—</td></tr>
<tr><td><code>cloud&#95;to&#95;base</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>] | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>sensor&#95;in&#95;base</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>] | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>robot&#95;radius&#95;m</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = 0.3</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.slam.dummy--dummyslamconfig.pose" /><code>pose</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">PoseSource</span> = &#x27;auto&#x27;</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.slam.dummy--dummyslamconfig.drift" /><code>drift</code></td><td><code><span className="py-api-type">Any</span> = None</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.slam.dummy--dummyslamconfig.seed" /><code>seed</code></td><td><code><span className="py-api-type">int</span> | <span className="py-api-type">None</span> = 0</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.slam.dummy--dummyslamconfig.grid" /><code>grid</code></td><td><code><span className="py-api-type">Any</span> = None</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.slam.dummy--dummyslamconfig.geometry" /><code>geometry</code></td><td><code><a className="py-api-type" href="/api/wrappers#vuer_env.occupancy--gridgeometry">GridGeometry</a> = field(default&#95;factory=GridGeometry)</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.slam.dummy--dummyslamconfig.cloud&#95;to&#95;base" /><code>cloud&#95;to&#95;base</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>] | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.slam.dummy--dummyslamconfig.sensor&#95;in&#95;base" /><code>sensor&#95;in&#95;base</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>] | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.slam.dummy--dummyslamconfig.robot&#95;radius&#95;m" /><code>robot&#95;radius&#95;m</code></td><td><code><span className="py-api-type">float</span> = 0.3</code></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `initial_pose` — from [`vuer_env.slam.base.SlamConfig`](api-slam.md#vuer_env.slam.base--slamconfig)
- `mode` — from [`vuer_env.slam.base.SlamConfig`](api-slam.md#vuer_env.slam.base--slamconfig)
- `include_map` — from [`vuer_env.slam.base.SlamConfig`](api-slam.md#vuer_env.slam.base--slamconfig)
- `persistent` — from [`vuer_env.slam.base.SlamConfig`](api-slam.md#vuer_env.slam.base--slamconfig)
- `max_velocity` — from [`vuer_env.slam.base.SlamConfig`](api-slam.md#vuer_env.slam.base--slamconfig)
- `max_acceleration` — from [`vuer_env.slam.base.SlamConfig`](api-slam.md#vuer_env.slam.base--slamconfig)
- `position_tolerance_m` — from [`vuer_env.slam.base.SlamConfig`](api-slam.md#vuer_env.slam.base--slamconfig)
- `yaw_tolerance_rad` — from [`vuer_env.slam.base.SlamConfig`](api-slam.md#vuer_env.slam.base--slamconfig)

</div>
</section>

<a id="vuer_env.slam.dummy--dummyslam" />

### `DummySlam`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.slam.dummy.DummySlam</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/dummy.py#L446">Source ↗</a>
</div>
<pre className="py-api-signature"><code>DummySlam(<span className="py-api-param">env</span>, <span className="py-api-param">config</span>: <a className="py-api-type" href="/api/slam#vuer_env.slam.dummy--dummyslamconfig">DummySlamConfig</a> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">&#42;&#42;options</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/slam#vuer_env.slam.base--slam">Slam</a></p>
<div className="py-api-description">

``Slam`` with a given pose and map (see the module docs).

``DummySlam(env, DummySlamConfig(...))`` or ``DummySlam(env, pose=..., grid=...)``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>config</code></td><td><code><a className="py-api-type" href="/api/slam#vuer_env.slam.dummy--dummyslamconfig">DummySlamConfig</a> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>&#42;&#42;options</code></td><td><code>—</code><br /><span className="py-api-default">variadic</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.slam.dummy--dummyslam.kind" /><code>kind</code></td><td><code>&#x27;dummy&#x27;</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.slam.dummy--dummyslam.capabilities" /><code>capabilities</code></td><td><code>SlamCapabilities(scans=False, loop&#95;closure=False, relocalization=False, ground&#95;truth&#95;pose=True)</code></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `methods` — from [`vuer_env.slam.base.Slam`](api-slam.md#vuer_env.slam.base--slam)
- `mutating` — from [`vuer_env.slam.base.Slam`](api-slam.md#vuer_env.slam.base--slam)
- `action_space` — from [`vuer_env.slam.base.Slam`](api-slam.md#vuer_env.slam.base--slam)
- `describe_wrapper` — from [`vuer_env.slam.base.Slam`](api-slam.md#vuer_env.slam.base--slam)
- `observation_space` — from [`vuer_env.slam.base.Slam`](api-slam.md#vuer_env.slam.base--slam)
- `level` — from [`vuer_env.slam.base.Slam`](api-slam.md#vuer_env.slam.base--slam)
- `status` — from [`vuer_env.slam.base.Slam`](api-slam.md#vuer_env.slam.base--slam)
- `stamp_offset_s` — from [`vuer_env.slam.base.Slam`](api-slam.md#vuer_env.slam.base--slam)
- `navigate` — from [`vuer_env.slam.base.Slam`](api-slam.md#vuer_env.slam.base--slam)
- `close` — from [`vuer_env.wrappers.Wrapper`](api-wrappers.md#vuer_env.wrappers--wrapper)
- `spec` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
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

<a id="vuer_env.slam.dummy--dummyslam.__init__" />

#### `DummySlam.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.dummy.DummySlam.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/dummy.py#L457">Source ↗</a>
</div>
<pre className="py-api-signature"><code>DummySlam.&#95;&#95;init&#95;&#95;(<span className="py-api-param">env</span>, <span className="py-api-param">config</span>: <a className="py-api-type" href="/api/slam#vuer_env.slam.dummy--dummyslamconfig">DummySlamConfig</a> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">&#42;&#42;options</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>config</code></td><td><code><a className="py-api-type" href="/api/slam#vuer_env.slam.dummy--dummyslamconfig">DummySlamConfig</a> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>&#42;&#42;options</code></td><td><code>—</code><br /><span className="py-api-default">variadic</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.slam.dummy--dummyslam.grid" />

#### `DummySlam.grid`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.slam.dummy.DummySlam.grid</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/dummy.py#L527">Source ↗</a>
</div>
<pre className="py-api-signature"><code>DummySlam.grid</code></pre>
<div className="py-api-description">

The map: a ``StaticGrid`` or the scan ``OccupancyGrid``.

</div>
</section>

<a id="vuer_env.slam.dummy--dummyslam.reset" />

#### `DummySlam.reset`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.dummy.DummySlam.reset</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/dummy.py#L559">Source ↗</a>
</div>
<pre className="py-api-signature"><code>DummySlam.reset(*, <span className="py-api-param">seed</span> = <span className="py-api-default">None</span>, <span className="py-api-param">options</span> = <span className="py-api-default">None</span>)</code></pre>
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

<a id="vuer_env.slam.dummy--dummyslam.step" />

#### `DummySlam.step`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.dummy.DummySlam.step</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/dummy.py#L578">Source ↗</a>
</div>
<pre className="py-api-signature"><code>DummySlam.step(<span className="py-api-param">action</span> = <span className="py-api-default">None</span>, *, <span className="py-api-param">modes</span> = <span className="py-api-default">None</span>, <span className="py-api-param">dt</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>action</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>modes</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>dt</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.slam.dummy--dummyslam.map_tiles" />

#### `DummySlam.map_tiles`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.dummy.DummySlam.map&#95;tiles</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/dummy.py#L712">Source ↗</a>
</div>
<pre className="py-api-signature"><code>DummySlam.map&#95;tiles(<span className="py-api-param">since</span>: <span className="py-api-type">int</span> = <span className="py-api-default">0</span>) → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>since</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default"> = 0</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></p>

</div>
</section>

<a id="vuer_env.slam.dummy--dummyslam.map" />

#### `DummySlam.map`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.dummy.DummySlam.map</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/dummy.py#L722">Source ↗</a>
</div>
<pre className="py-api-signature"><code>DummySlam.map() → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></pre>
<div className="py-api-description">

The grid as one array (``origin`` of its low corner; axis-aligned geometry only).

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></p>

</div>
</section>

<a id="vuer_env.slam.dummy--dummyslam.trajectory" />

#### `DummySlam.trajectory`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.dummy.DummySlam.trajectory</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/dummy.py#L749">Source ↗</a>
</div>
<pre className="py-api-signature"><code>DummySlam.trajectory(<span className="py-api-param">since&#95;s</span>: <span className="py-api-type">float</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>) → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>since&#95;s</code></td><td><code><span className="py-api-type">float</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></p>

</div>
</section>

<a id="vuer_env.slam.dummy--dummyslam.loop_events" />

#### `DummySlam.loop_events`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.dummy.DummySlam.loop&#95;events</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/dummy.py#L753">Source ↗</a>
</div>
<pre className="py-api-signature"><code>DummySlam.loop&#95;events(<span className="py-api-param">since</span>: <span className="py-api-type">int</span> = <span className="py-api-default">0</span>) → <span className="py-api-type">list</span>[<span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]]</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>since</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default"> = 0</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">list</span>[<span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]]</code></p>

</div>
</section>

<a id="vuer_env.slam.dummy--dummyslam.map_status" />

#### `DummySlam.map_status`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.dummy.DummySlam.map&#95;status</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/dummy.py#L756">Source ↗</a>
</div>
<pre className="py-api-signature"><code>DummySlam.map&#95;status() → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></p>

</div>
</section>

<a id="vuer_env.slam.dummy--dummyslam.save_map" />

#### `DummySlam.save_map`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.dummy.DummySlam.save&#95;map</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/dummy.py#L775">Source ↗</a>
</div>
<pre className="py-api-signature"><code>DummySlam.save&#95;map(<span className="py-api-param">path</span>: <span className="py-api-type">str</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>) → <span className="py-api-type">bytes</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>path</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">bytes</span></code></p>

</div>
</section>

<a id="vuer_env.slam.dummy--dummyslam.load_map" />

#### `DummySlam.load_map`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.dummy.DummySlam.load&#95;map</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/dummy.py#L792">Source ↗</a>
</div>
<pre className="py-api-signature"><code>DummySlam.load&#95;map(<span className="py-api-param">data</span>: <span className="py-api-type">bytes</span> | <span className="py-api-type">str</span>) → <span className="py-api-type">int</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>data</code></td><td><code><span className="py-api-type">bytes</span> | <span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">int</span></code></p>

</div>
</section>

<a id="vuer_env.slam.dummy--map_format" />

### `MAP_FORMAT`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">vuer&#95;env.slam.dummy.MAP&#95;FORMAT</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/dummy.py#L65">Source ↗</a>
</div>
<pre className="py-api-signature"><code>MAP&#95;FORMAT = &#x27;vuer&#95;env.dummy&#95;slam.map/1&#x27;</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.slam.dummy--pose_sources" />

### `POSE_SOURCES`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">vuer&#95;env.slam.dummy.POSE&#95;SOURCES</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/dummy.py#L113">Source ↗</a>
</div>
<pre className="py-api-signature"><code>POSE&#95;SOURCES: <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">PoseSource</span>] = &#123;&#x27;auto&#x27;: auto&#95;pose, &#x27;ground&#95;truth&#x27;: ground&#95;truth&#95;pose, &#x27;odometry&#x27;: odometry&#95;pose, &#x27;chassis&#x27;: chassis&#95;pose&#125;</code></pre>
<div className="py-api-description">

</div>
</section>
<a id="vuer_env.slam.lidar" />

## vuer_env.slam.lidar

``LidarSlam``: the ``Slam`` interface with live LiDAR SLAM (lidar-slam's ``NavigationWrapper``).

The pose is estimated from the LiDAR clouds of the observation (``lidars``,
``stamps``, ``time``) and a motion prior (the ``chassis``/``odometry`` pose,
optional IMU); the map is lidar-slam's live grid, rebuilt after loop closures.
Planning and tracking run in lidar-slam's core. ``lidar_slam`` is imported when
a ``LidarSlam`` is built (``unavailable_reason`` says why it cannot be).

Everything else is the ``Slam`` interface: the action, ``obs["nav"]``,
``info["nav"]``, the map tiles and the history (``vuer_env.slam.base``).

Routes: ``route_adapter(nav)`` is the one seam between a ``Slam`` route and
lidar-slam. A lidar-slam with whole routes (``NavigationWrapper`` takes a ``route``
action: one path and one speed profile, brake only at stops; lidar-slam#9) gets
``WholeRoute``: the route goes to the core at once, and ``index`` and ``plan`` come
from the core. An older lidar-slam (one goal at a time) gets ``PerLegRoute``: the
goal of the current leg, the next one when the base passes a point
(``waypoint_passed``) or stands at a stop, and a plan estimated here.

<a id="vuer_env.slam.lidar--unavailable_reason" />

### `unavailable_reason`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.slam.lidar.unavailable&#95;reason</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/lidar.py#L33">Source ↗</a>
</div>
<pre className="py-api-signature"><code>unavailable&#95;reason() → <span className="py-api-type">str</span> | <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

None when lidar-slam can run here, else the reason.

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">str</span> | <span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="vuer_env.slam.lidar--lidarslamconfig" />

### `LidarSlamConfig`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">dataclass</span>
<code className="py-api-name">vuer&#95;env.slam.lidar.LidarSlamConfig</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/lidar.py#L43">Source ↗</a>
</div>
<pre className="py-api-signature"><code>LidarSlamConfig(<span className="py-api-param">lidars</span>: <span className="py-api-type">tuple</span>[<span className="py-api-type">str</span>, ...] | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">extrinsics</span>: <span className="py-api-type">Any</span> = <span className="py-api-default">None</span>, <span className="py-api-param">prior</span>: <span className="py-api-type">str</span> = <span className="py-api-default">&#x27;auto&#x27;</span>, <span className="py-api-param">imu</span>: <span className="py-api-type">str</span> | <span className="py-api-type">None</span> = <span className="py-api-default">&#x27;auto&#x27;</span>, <span className="py-api-param">live</span>: <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>] = <span className="py-api-default">field(default&#95;factory=dict)</span>, <span className="py-api-param">map</span>: <span className="py-api-type">bytes</span> | <span className="py-api-type">str</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">nav</span>: <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>] = <span className="py-api-default">field(default&#95;factory=dict)</span>, <span className="py-api-param">limits</span>: <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>] | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/slam#vuer_env.slam.base--slamconfig">SlamConfig</a></p>
<div className="py-api-description">

``SlamConfig`` plus the inputs of lidar-slam (``lidar_slam.nav.NavConfig`` fields).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>lidars</code></td><td><code><span className="py-api-type">tuple</span>[<span className="py-api-type">str</span>, ...] | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>extrinsics</code></td><td><code><span className="py-api-type">Any</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>prior</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default"> = &#x27;auto&#x27;</span></td><td>—</td></tr>
<tr><td><code>imu</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = &#x27;auto&#x27;</span></td><td>—</td></tr>
<tr><td><code>live</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code><br /><span className="py-api-default"> = field(default&#95;factory=dict)</span></td><td>—</td></tr>
<tr><td><code>map</code></td><td><code><span className="py-api-type">bytes</span> | <span className="py-api-type">str</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>nav</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code><br /><span className="py-api-default"> = field(default&#95;factory=dict)</span></td><td>—</td></tr>
<tr><td><code>limits</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>] | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.slam.lidar--lidarslamconfig.lidars" /><code>lidars</code></td><td><code><span className="py-api-type">tuple</span>[<span className="py-api-type">str</span>, ...] | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.slam.lidar--lidarslamconfig.extrinsics" /><code>extrinsics</code></td><td><code><span className="py-api-type">Any</span> = None</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.slam.lidar--lidarslamconfig.prior" /><code>prior</code></td><td><code><span className="py-api-type">str</span> = &#x27;auto&#x27;</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.slam.lidar--lidarslamconfig.imu" /><code>imu</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">None</span> = &#x27;auto&#x27;</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.slam.lidar--lidarslamconfig.live" /><code>live</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>] = field(default&#95;factory=dict)</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.slam.lidar--lidarslamconfig.map" /><code>map</code></td><td><code><span className="py-api-type">bytes</span> | <span className="py-api-type">str</span> | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.slam.lidar--lidarslamconfig.nav" /><code>nav</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>] = field(default&#95;factory=dict)</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.slam.lidar--lidarslamconfig.limits" /><code>limits</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>] | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `initial_pose` — from [`vuer_env.slam.base.SlamConfig`](api-slam.md#vuer_env.slam.base--slamconfig)
- `mode` — from [`vuer_env.slam.base.SlamConfig`](api-slam.md#vuer_env.slam.base--slamconfig)
- `include_map` — from [`vuer_env.slam.base.SlamConfig`](api-slam.md#vuer_env.slam.base--slamconfig)
- `persistent` — from [`vuer_env.slam.base.SlamConfig`](api-slam.md#vuer_env.slam.base--slamconfig)
- `max_velocity` — from [`vuer_env.slam.base.SlamConfig`](api-slam.md#vuer_env.slam.base--slamconfig)
- `max_acceleration` — from [`vuer_env.slam.base.SlamConfig`](api-slam.md#vuer_env.slam.base--slamconfig)
- `position_tolerance_m` — from [`vuer_env.slam.base.SlamConfig`](api-slam.md#vuer_env.slam.base--slamconfig)
- `yaw_tolerance_rad` — from [`vuer_env.slam.base.SlamConfig`](api-slam.md#vuer_env.slam.base--slamconfig)

</div>
</section>

<a id="vuer_env.slam.lidar--perlegroute" />

### `PerLegRoute`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.slam.lidar.PerLegRoute</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/lidar.py#L106">Source ↗</a>
</div>
<pre className="py-api-signature"><code>PerLegRoute(<span className="py-api-param">pass&#95;radius&#95;m</span>: <span className="py-api-type">float</span> = <span className="py-api-default">GoToPoseConfig.pass&#95;radius&#95;m</span>)</code></pre>
<div className="py-api-description">

A ``Slam`` route over lidar-slam's single goal (the adapter; see the module docs).

``start(route, pose)``, ``cancel()``; ``action()`` is the core action of this step
(a goal or a cancel, once); ``update(status, pose)`` follows the core status and
advances the leg, and returns the status of the route; ``plan(path, pose, ...)``
is ``obs["nav"]["plan"]``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>pass&#95;radius&#95;m</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = GoToPoseConfig.pass&#95;radius&#95;m</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.slam.lidar--perlegroute.__init__" />

#### `PerLegRoute.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.lidar.PerLegRoute.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/lidar.py#L115">Source ↗</a>
</div>
<pre className="py-api-signature"><code>PerLegRoute.&#95;&#95;init&#95;&#95;(<span className="py-api-param">pass&#95;radius&#95;m</span>: <span className="py-api-type">float</span> = <span className="py-api-default">GoToPoseConfig.pass&#95;radius&#95;m</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>pass&#95;radius&#95;m</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = GoToPoseConfig.pass&#95;radius&#95;m</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.slam.lidar--perlegroute.start" />

#### `PerLegRoute.start`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.lidar.PerLegRoute.start</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/lidar.py#L124">Source ↗</a>
</div>
<pre className="py-api-signature"><code>PerLegRoute.start(<span className="py-api-param">route</span>: <span className="py-api-type">list</span>[<span className="py-api-type">RoutePoint</span>], <span className="py-api-param">pose</span>) → <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>route</code></td><td><code><span className="py-api-type">list</span>[<span className="py-api-type">RoutePoint</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>pose</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="vuer_env.slam.lidar--perlegroute.cancel" />

#### `PerLegRoute.cancel`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.lidar.PerLegRoute.cancel</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/lidar.py#L129">Source ↗</a>
</div>
<pre className="py-api-signature"><code>PerLegRoute.cancel() → <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="vuer_env.slam.lidar--perlegroute.action" />

#### `PerLegRoute.action`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.lidar.PerLegRoute.action</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/lidar.py#L133">Source ↗</a>
</div>
<pre className="py-api-signature"><code>PerLegRoute.action() → <span className="py-api-type">dict</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span></code></p>

</div>
</section>

<a id="vuer_env.slam.lidar--perlegroute.update" />

#### `PerLegRoute.update`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.lidar.PerLegRoute.update</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/lidar.py#L137">Source ↗</a>
</div>
<pre className="py-api-signature"><code>PerLegRoute.update(<span className="py-api-param">nav</span>: <span className="py-api-type">dict</span>, <span className="py-api-param">pose</span>, <span className="py-api-param">command</span> = <span className="py-api-default">None</span>) → <span className="py-api-type">str</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>nav</code></td><td><code><span className="py-api-type">dict</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>pose</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>command</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">str</span></code></p>

</div>
</section>

<a id="vuer_env.slam.lidar--perlegroute.plan" />

#### `PerLegRoute.plan`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.lidar.PerLegRoute.plan</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/lidar.py#L178">Source ↗</a>
</div>
<pre className="py-api-signature"><code>PerLegRoute.plan(<span className="py-api-param">nav</span>: <span className="py-api-type">dict</span>, <span className="py-api-param">pose</span>, <span className="py-api-param">max&#95;velocity</span>, <span className="py-api-param">max&#95;acceleration</span>) → <span className="py-api-type">dict</span></code></pre>
<div className="py-api-description">

The core path of the current leg, then straight legs to the later points.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>nav</code></td><td><code><span className="py-api-type">dict</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>pose</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>max&#95;velocity</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>max&#95;acceleration</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span></code></p>

</div>
</section>

<a id="vuer_env.slam.lidar--wholeroute" />

### `WholeRoute`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.slam.lidar.WholeRoute</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/lidar.py#L203">Source ↗</a>
</div>
<pre className="py-api-signature"><code>WholeRoute()</code></pre>
<div className="py-api-description">

A ``Slam`` route given to lidar-slam at once (``NavigationWrapper`` ``route``).

The core plans one path and one speed profile through every point and brakes only
at the stops; its ``obs["nav"]`` has ``index`` (the next point; ``len(route)``
after the arrival) and ``plan`` (``poses``, ``t``, ``v``, ...), map frame.

</div>
</section>

<a id="vuer_env.slam.lidar--wholeroute.__init__" />

#### `WholeRoute.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.lidar.WholeRoute.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/lidar.py#L211">Source ↗</a>
</div>
<pre className="py-api-signature"><code>WholeRoute.&#95;&#95;init&#95;&#95;()</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.slam.lidar--wholeroute.start" />

#### `WholeRoute.start`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.lidar.WholeRoute.start</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/lidar.py#L217">Source ↗</a>
</div>
<pre className="py-api-signature"><code>WholeRoute.start(<span className="py-api-param">route</span>: <span className="py-api-type">list</span>[<span className="py-api-type">RoutePoint</span>], <span className="py-api-param">pose</span>) → <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>route</code></td><td><code><span className="py-api-type">list</span>[<span className="py-api-type">RoutePoint</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>pose</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="vuer_env.slam.lidar--wholeroute.cancel" />

#### `WholeRoute.cancel`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.lidar.WholeRoute.cancel</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/lidar.py#L221">Source ↗</a>
</div>
<pre className="py-api-signature"><code>WholeRoute.cancel() → <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="vuer_env.slam.lidar--wholeroute.action" />

#### `WholeRoute.action`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.lidar.WholeRoute.action</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/lidar.py#L225">Source ↗</a>
</div>
<pre className="py-api-signature"><code>WholeRoute.action() → <span className="py-api-type">dict</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span></code></p>

</div>
</section>

<a id="vuer_env.slam.lidar--wholeroute.update" />

#### `WholeRoute.update`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.lidar.WholeRoute.update</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/lidar.py#L229">Source ↗</a>
</div>
<pre className="py-api-signature"><code>WholeRoute.update(<span className="py-api-param">nav</span>: <span className="py-api-type">dict</span>, <span className="py-api-param">pose</span>, <span className="py-api-param">command</span> = <span className="py-api-default">None</span>) → <span className="py-api-type">str</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>nav</code></td><td><code><span className="py-api-type">dict</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>pose</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>command</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">str</span></code></p>

</div>
</section>

<a id="vuer_env.slam.lidar--wholeroute.plan" />

#### `WholeRoute.plan`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.lidar.WholeRoute.plan</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/lidar.py#L243">Source ↗</a>
</div>
<pre className="py-api-signature"><code>WholeRoute.plan(<span className="py-api-param">nav</span>: <span className="py-api-type">dict</span>, <span className="py-api-param">pose</span>, <span className="py-api-param">max&#95;velocity</span>, <span className="py-api-param">max&#95;acceleration</span>) → <span className="py-api-type">dict</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>nav</code></td><td><code><span className="py-api-type">dict</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>pose</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>max&#95;velocity</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>max&#95;acceleration</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span></code></p>

</div>
</section>

<a id="vuer_env.slam.lidar--takes_routes" />

### `takes_routes`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.slam.lidar.takes&#95;routes</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/lidar.py#L255">Source ↗</a>
</div>
<pre className="py-api-signature"><code>takes&#95;routes(<span className="py-api-param">nav</span>) → <span className="py-api-type">bool</span></code></pre>
<div className="py-api-description">

True when lidar-slam's ``NavigationWrapper`` takes a whole ``route`` action.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>nav</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">bool</span></code></p>

</div>
</section>

<a id="vuer_env.slam.lidar--route_adapter" />

### `route_adapter`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.slam.lidar.route&#95;adapter</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/lidar.py#L261">Source ↗</a>
</div>
<pre className="py-api-signature"><code>route&#95;adapter(<span className="py-api-param">nav</span>)</code></pre>
<div className="py-api-description">

The one seam to lidar-slam's routes: ``WholeRoute`` or ``PerLegRoute``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>nav</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.slam.lidar--lidarslam" />

### `LidarSlam`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.slam.lidar.LidarSlam</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/lidar.py#L266">Source ↗</a>
</div>
<pre className="py-api-signature"><code>LidarSlam(<span className="py-api-param">env</span>, <span className="py-api-param">config</span>: <a className="py-api-type" href="/api/slam#vuer_env.slam.lidar--lidarslamconfig">LidarSlamConfig</a> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">&#42;&#42;options</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/slam#vuer_env.slam.base--slam">Slam</a></p>
<div className="py-api-description">

``Slam`` with live LiDAR SLAM (see the module docs).

``LidarSlam(env, LidarSlamConfig(...))`` or ``LidarSlam(env, lidars=..., live=...)``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>config</code></td><td><code><a className="py-api-type" href="/api/slam#vuer_env.slam.lidar--lidarslamconfig">LidarSlamConfig</a> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>&#42;&#42;options</code></td><td><code>—</code><br /><span className="py-api-default">variadic</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.slam.lidar--lidarslam.kind" /><code>kind</code></td><td><code>&#x27;lidar&#x27;</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.slam.lidar--lidarslam.capabilities" /><code>capabilities</code></td><td><code>SlamCapabilities(scans=True, loop&#95;closure=True, relocalization=True, ground&#95;truth&#95;pose=False)</code></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `methods` — from [`vuer_env.slam.base.Slam`](api-slam.md#vuer_env.slam.base--slam)
- `mutating` — from [`vuer_env.slam.base.Slam`](api-slam.md#vuer_env.slam.base--slam)
- `action_space` — from [`vuer_env.slam.base.Slam`](api-slam.md#vuer_env.slam.base--slam)
- `describe_wrapper` — from [`vuer_env.slam.base.Slam`](api-slam.md#vuer_env.slam.base--slam)
- `observation_space` — from [`vuer_env.slam.base.Slam`](api-slam.md#vuer_env.slam.base--slam)
- `level` — from [`vuer_env.slam.base.Slam`](api-slam.md#vuer_env.slam.base--slam)
- `status` — from [`vuer_env.slam.base.Slam`](api-slam.md#vuer_env.slam.base--slam)
- `navigate` — from [`vuer_env.slam.base.Slam`](api-slam.md#vuer_env.slam.base--slam)
- `spec` — from [`vuer_env.wrappers._Wrapped`](api-wrappers.md#vuer_env.wrappers--_wrapped)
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

<a id="vuer_env.slam.lidar--lidarslam.__init__" />

#### `LidarSlam.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.lidar.LidarSlam.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/lidar.py#L277">Source ↗</a>
</div>
<pre className="py-api-signature"><code>LidarSlam.&#95;&#95;init&#95;&#95;(<span className="py-api-param">env</span>, <span className="py-api-param">config</span>: <a className="py-api-type" href="/api/slam#vuer_env.slam.lidar--lidarslamconfig">LidarSlamConfig</a> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">&#42;&#42;options</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>config</code></td><td><code><a className="py-api-type" href="/api/slam#vuer_env.slam.lidar--lidarslamconfig">LidarSlamConfig</a> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>&#42;&#42;options</code></td><td><code>—</code><br /><span className="py-api-default">variadic</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.slam.lidar--lidarslam.extrinsics" />

#### `LidarSlam.extrinsics`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.slam.lidar.LidarSlam.extrinsics</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/lidar.py#L335">Source ↗</a>
</div>
<pre className="py-api-signature"><code>LidarSlam.extrinsics</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.slam.lidar--lidarslam.lidars" />

#### `LidarSlam.lidars`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.slam.lidar.LidarSlam.lidars</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/lidar.py#L339">Source ↗</a>
</div>
<pre className="py-api-signature"><code>LidarSlam.lidars: <span className="py-api-type">tuple</span>[<span className="py-api-type">str</span>, ...]</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><span className="py-api-type">tuple</span>[<span className="py-api-type">str</span>, ...]</code></p>

</div>
</section>

<a id="vuer_env.slam.lidar--lidarslam.stamp_offset_s" />

#### `LidarSlam.stamp_offset_s`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.slam.lidar.LidarSlam.stamp&#95;offset&#95;s</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/lidar.py#L343">Source ↗</a>
</div>
<pre className="py-api-signature"><code>LidarSlam.stamp&#95;offset&#95;s: <span className="py-api-type">float</span></code></pre>
<div className="py-api-description">

Offset of the session stamps from the source stamps (it grows at each resume).

<p className="py-api-section-label">Type</p>
<p><code><span className="py-api-type">float</span></code></p>

</div>
</section>

<a id="vuer_env.slam.lidar--lidarslam.reset" />

#### `LidarSlam.reset`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.lidar.LidarSlam.reset</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/lidar.py#L386">Source ↗</a>
</div>
<pre className="py-api-signature"><code>LidarSlam.reset(*, <span className="py-api-param">seed</span> = <span className="py-api-default">None</span>, <span className="py-api-param">options</span> = <span className="py-api-default">None</span>)</code></pre>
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

<a id="vuer_env.slam.lidar--lidarslam.step" />

#### `LidarSlam.step`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.lidar.LidarSlam.step</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/lidar.py#L392">Source ↗</a>
</div>
<pre className="py-api-signature"><code>LidarSlam.step(<span className="py-api-param">action</span> = <span className="py-api-default">None</span>, *, <span className="py-api-param">modes</span> = <span className="py-api-default">None</span>, <span className="py-api-param">dt</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>action</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>modes</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>dt</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.slam.lidar--lidarslam.close" />

#### `LidarSlam.close`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.lidar.LidarSlam.close</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/lidar.py#L398">Source ↗</a>
</div>
<pre className="py-api-signature"><code>LidarSlam.close()</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.slam.lidar--lidarslam.map_tiles" />

#### `LidarSlam.map_tiles`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.lidar.LidarSlam.map&#95;tiles</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/lidar.py#L403">Source ↗</a>
</div>
<pre className="py-api-signature"><code>LidarSlam.map&#95;tiles(<span className="py-api-param">since</span>: <span className="py-api-type">int</span> = <span className="py-api-default">0</span>) → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>since</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default"> = 0</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></p>

</div>
</section>

<a id="vuer_env.slam.lidar--lidarslam.map" />

#### `LidarSlam.map`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.lidar.LidarSlam.map</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/lidar.py#L406">Source ↗</a>
</div>
<pre className="py-api-signature"><code>LidarSlam.map() → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></p>

</div>
</section>

<a id="vuer_env.slam.lidar--lidarslam.trajectory" />

#### `LidarSlam.trajectory`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.lidar.LidarSlam.trajectory</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/lidar.py#L409">Source ↗</a>
</div>
<pre className="py-api-signature"><code>LidarSlam.trajectory(<span className="py-api-param">since&#95;s</span>: <span className="py-api-type">float</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>) → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>since&#95;s</code></td><td><code><span className="py-api-type">float</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></p>

</div>
</section>

<a id="vuer_env.slam.lidar--lidarslam.loop_events" />

#### `LidarSlam.loop_events`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.lidar.LidarSlam.loop&#95;events</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/lidar.py#L412">Source ↗</a>
</div>
<pre className="py-api-signature"><code>LidarSlam.loop&#95;events(<span className="py-api-param">since</span>: <span className="py-api-type">int</span> = <span className="py-api-default">0</span>) → <span className="py-api-type">list</span>[<span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]]</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>since</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default"> = 0</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">list</span>[<span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]]</code></p>

</div>
</section>

<a id="vuer_env.slam.lidar--lidarslam.map_status" />

#### `LidarSlam.map_status`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.lidar.LidarSlam.map&#95;status</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/lidar.py#L415">Source ↗</a>
</div>
<pre className="py-api-signature"><code>LidarSlam.map&#95;status() → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></p>

</div>
</section>

<a id="vuer_env.slam.lidar--lidarslam.save_map" />

#### `LidarSlam.save_map`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.lidar.LidarSlam.save&#95;map</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/lidar.py#L418">Source ↗</a>
</div>
<pre className="py-api-signature"><code>LidarSlam.save&#95;map(<span className="py-api-param">path</span>: <span className="py-api-type">str</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>) → <span className="py-api-type">bytes</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>path</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">bytes</span></code></p>

</div>
</section>

<a id="vuer_env.slam.lidar--lidarslam.load_map" />

#### `LidarSlam.load_map`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.lidar.LidarSlam.load&#95;map</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/lidar.py#L421">Source ↗</a>
</div>
<pre className="py-api-signature"><code>LidarSlam.load&#95;map(<span className="py-api-param">data</span>: <span className="py-api-type">bytes</span> | <span className="py-api-type">str</span>) → <span className="py-api-type">int</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>data</code></td><td><code><span className="py-api-type">bytes</span> | <span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">int</span></code></p>

</div>
</section>
<a id="vuer_env.slam.vec" />

## vuer_env.slam.vec

``VecDummySlam``: a ``VecEnv`` with ``DummySlam`` in every env (``BatchedDummySlam``).

The batched form of ``DummySlam`` for training: the pose is the inner chassis pose
(``obs["chassis"]["pose"]``, the sim ground truth of a sim ``VecEnv``) moved into
the map frame by ``origin`` (the map pose of the chassis-pose frame: the spawn pose
for joint qpos), plus optional ``BatchedDrift``; the map is one static grid shared
by all envs; no LiDAR is needed. Goals go straight to the goal (a goal whose cell
or straight path is occupied is ``blocked``): the batched form has no path planner.

Action (batched): the inner action plus

* ``goal``: ``(N, 3)`` map-frame goals; a row of NaN sets no goal for that env;
* ``goal_mode``: ``(N,)`` 0 holonomic, 1 heading (default: holonomic);
* ``cancel``: ``(N,)`` bool.

In an env with an active goal (``status`` moving, or braking after one) the wrapper
drives the base: its command replaces ``chassis``. In the other envs ``chassis``
passes through, so a policy can drive the base itself and read ``obs["nav"]``.

Observation: the inner observation plus ``obs["nav"]`` with the keys of the
single env (``vuer_env.slam.base``), batched: ``pose`` (N, 3), ``goal`` (N, 3),
``status`` (N,) int8 index into ``NAV_STATUSES``, ``ready`` (N,), ``frame_id``
(N,), ``path`` (N, K, 2) (NaN rows without a goal). Autoreset envs start ``idle``.
On a CUDA device the per-step work is three fused calls (``torch.compile``) and no
device-to-host sync.

<a id="vuer_env.slam.vec--vecdummyslam" />

### `VecDummySlam`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.slam.vec.VecDummySlam</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/vec.py#L44">Source ↗</a>
</div>
<pre className="py-api-signature"><code>VecDummySlam(<span className="py-api-param">env</span>: <a className="py-api-type" href="/api/vector#vuer_env.vector--vecenv">VecEnv</a>, *, <span className="py-api-param">grid</span> = <span className="py-api-default">None</span>, <span className="py-api-param">origin</span> = <span className="py-api-default">(0.0, 0.0, 0.0)</span>, <span className="py-api-param">config</span> = <span className="py-api-default">None</span>, <span className="py-api-param">robot&#95;radius&#95;m</span>: <span className="py-api-type">float</span> = <span className="py-api-default">0.3</span>, <span className="py-api-param">drift</span>: <span className="py-api-type">dict</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">seed</span>: <span className="py-api-type">int</span> | <span className="py-api-type">None</span> = <span className="py-api-default">0</span>, <span className="py-api-param">path&#95;points</span>: <span className="py-api-type">int</span> = <span className="py-api-default">16</span>, <span className="py-api-param">compile</span>: <span className="py-api-type">bool</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/vector#vuer_env.vector--vecenv">VecEnv</a></p>
<div className="py-api-description">

``DummySlam`` over every env of a ``VecEnv`` (see the module docs).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code><a className="py-api-type" href="/api/vector#vuer_env.vector--vecenv">VecEnv</a></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>grid</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>origin</code></td><td><code>—</code><br /><span className="py-api-default"> = (0.0, 0.0, 0.0)</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>config</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>robot&#95;radius&#95;m</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = 0.3</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>drift</code></td><td><code><span className="py-api-type">dict</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>seed</code></td><td><code><span className="py-api-type">int</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = 0</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>path&#95;points</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default"> = 16</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>compile</code></td><td><code><span className="py-api-type">bool</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `num_envs` — from [`vuer_env.vector.VecEnv`](api-vector.md#vuer_env.vector--vecenv)
- `device` — from [`vuer_env.vector.VecEnv`](api-vector.md#vuer_env.vector--vecenv)
- `single_action_space` — from [`vuer_env.vector.VecEnv`](api-vector.md#vuer_env.vector--vecenv)
- `single_observation_space` — from [`vuer_env.vector.VecEnv`](api-vector.md#vuer_env.vector--vecenv)
- `perturb` — from [`vuer_env.vector.VecEnv`](api-vector.md#vuer_env.vector--vecenv)
- `reward_fn` — from [`vuer_env.vector.VecEnv`](api-vector.md#vuer_env.vector--vecenv)
- `terminated_fn` — from [`vuer_env.vector.VecEnv`](api-vector.md#vuer_env.vector--vecenv)
- `action_space` — from [`vuer_env.vector.VecEnv`](api-vector.md#vuer_env.vector--vecenv)
- `observation_space` — from [`vuer_env.vector.VecEnv`](api-vector.md#vuer_env.vector--vecenv)
- `spec` — from [`vuer_env.vector.VecEnv`](api-vector.md#vuer_env.vector--vecenv)

</div>
</section>

<a id="vuer_env.slam.vec--vecdummyslam.__init__" />

#### `VecDummySlam.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.vec.VecDummySlam.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/vec.py#L47">Source ↗</a>
</div>
<pre className="py-api-signature"><code>VecDummySlam.&#95;&#95;init&#95;&#95;(<span className="py-api-param">env</span>: <a className="py-api-type" href="/api/vector#vuer_env.vector--vecenv">VecEnv</a>, *, <span className="py-api-param">grid</span> = <span className="py-api-default">None</span>, <span className="py-api-param">origin</span> = <span className="py-api-default">(0.0, 0.0, 0.0)</span>, <span className="py-api-param">config</span> = <span className="py-api-default">None</span>, <span className="py-api-param">robot&#95;radius&#95;m</span>: <span className="py-api-type">float</span> = <span className="py-api-default">0.3</span>, <span className="py-api-param">drift</span>: <span className="py-api-type">dict</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">seed</span>: <span className="py-api-type">int</span> | <span className="py-api-type">None</span> = <span className="py-api-default">0</span>, <span className="py-api-param">path&#95;points</span>: <span className="py-api-type">int</span> = <span className="py-api-default">16</span>, <span className="py-api-param">compile</span>: <span className="py-api-type">bool</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code><a className="py-api-type" href="/api/vector#vuer_env.vector--vecenv">VecEnv</a></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>grid</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>origin</code></td><td><code>—</code><br /><span className="py-api-default"> = (0.0, 0.0, 0.0)</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>config</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>robot&#95;radius&#95;m</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = 0.3</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>drift</code></td><td><code><span className="py-api-type">dict</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>seed</code></td><td><code><span className="py-api-type">int</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = 0</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>path&#95;points</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default"> = 16</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>compile</code></td><td><code><span className="py-api-type">bool</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.slam.vec--vecdummyslam.origin" />

#### `VecDummySlam.origin`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.slam.vec.VecDummySlam.origin</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/vec.py#L118">Source ↗</a>
</div>
<pre className="py-api-signature"><code>VecDummySlam.origin: <span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, <span className="py-api-type">float</span>, <span className="py-api-type">float</span>]</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, <span className="py-api-type">float</span>, <span className="py-api-type">float</span>]</code></p>

</div>
</section>

<a id="vuer_env.slam.vec--vecdummyslam.reset" />

#### `VecDummySlam.reset`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.vec.VecDummySlam.reset</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/vec.py#L140">Source ↗</a>
</div>
<pre className="py-api-signature"><code>VecDummySlam.reset(*, <span className="py-api-param">seed</span> = <span className="py-api-default">None</span>, <span className="py-api-param">env&#95;ids</span> = <span className="py-api-default">None</span>, <span className="py-api-param">options</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>seed</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>env&#95;ids</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>options</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.slam.vec--vecdummyslam.step" />

#### `VecDummySlam.step`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.vec.VecDummySlam.step</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/vec.py#L149">Source ↗</a>
</div>
<pre className="py-api-signature"><code>VecDummySlam.step(<span className="py-api-param">actions</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>actions</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.slam.vec--vecdummyslam.view" />

#### `VecDummySlam.view`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.vec.VecDummySlam.view</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/vec.py#L174">Source ↗</a>
</div>
<pre className="py-api-signature"><code>VecDummySlam.view(<span className="py-api-param">index</span>: <span className="py-api-type">int</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>index</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.slam.vec--vecdummyslam.close" />

#### `VecDummySlam.close`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.slam.vec.VecDummySlam.close</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/vec.py#L177">Source ↗</a>
</div>
<pre className="py-api-signature"><code>VecDummySlam.close() → <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="vuer_env.slam.vec--vecdummyslam.status_names" />

#### `VecDummySlam.status_names`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">static method</span>
<code className="py-api-name">vuer&#95;env.slam.vec.VecDummySlam.status&#95;names</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/slam/vec.py#L186">Source ↗</a>
</div>
<pre className="py-api-signature"><code>VecDummySlam.status&#95;names(<span className="py-api-param">status</span>) → <span className="py-api-type">list</span>[<span className="py-api-type">str</span>]</code></pre>
<div className="py-api-description">

``NAV_STATUSES`` names of a batched ``status`` array.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>status</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">list</span>[<span className="py-api-type">str</span>]</code></p>

</div>
</section>
