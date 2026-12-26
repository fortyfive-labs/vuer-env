import "../autodoc.css"

# Robots

Robot models, parts, welds and model sources at pinned versions; the robot envs.

## API index

| Name | Kind | Defined in |
| --- | --- | --- |
| [`module`](api-robots.md#rigs.robots--module) | function | `rigs.robots` |
| [`get`](api-robots.md#rigs.robots--get) | function | `rigs.robots` |
| [`MODULES`](api-robots.md#rigs.robots--modules) | attribute | `rigs.robots` |
| [`ModelSource`](api-robots.md#rigs.robots.model--modelsource) | class | `rigs.robots.model` |
| [`Part`](api-robots.md#rigs.robots.model--part) | class | `rigs.robots.model` |
| [`Weld`](api-robots.md#rigs.robots.model--weld) | class | `rigs.robots.model` |
| [`Group`](api-robots.md#rigs.robots.model--group) | class | `rigs.robots.model` |
| [`CameraMount`](api-robots.md#rigs.robots.model--cameramount) | class | `rigs.robots.model` |
| [`RobotModel`](api-robots.md#rigs.robots.model--robotmodel) | class | `rigs.robots.model` |
| [`compose`](api-robots.md#rigs.robots.model--compose) | function | `rigs.robots.model` |

<a id="rigs.robots" />

## rigs.robots

Robot models and their tabletop sim envs.

One module per robot. Each module defines its parts and welds, joint groups,
named poses, cameras, model source (pinned), its ``Actions`` / ``Observations`` /
``Reset`` types, a scene ``Layout``, and registers its sim env id.

Robot id, env id, parts:

* ``astribot-s1``: ``fortyfive/s1-grippers-tabletop-mujoco-v0``; head, torso,
  arm_left/right, gripper_left/right (the gripperless S1 env of the sim
  backends is ``fortyfive/s1-tabletop-mujoco-v0``, ``rigs.sim.tabletop``)
* ``aloha``: ``fortyfive/aloha-tabletop-mujoco-v0``; arm_left/right, gripper_left/right
* ``franka-panda``: ``fortyfive/panda-tabletop-mujoco-v0``; arm, gripper
* ``ur5e``: ``fortyfive/ur5e-tabletop-mujoco-v0``; arm, gripper (Robotiq 2F-85)
* ``xarm7``: ``fortyfive/xarm7-tabletop-mujoco-v0``; arm, gripper
* ``rizon4s-claw``: ``fortyfive/rizon4s-claw-desk-mujoco-v0``; arm, gripper (two-finger claw)
* ``rizon4s-wuji-right``: ``fortyfive/rizon4s-wuji-right-mujoco-v0``; arm, hand (Wuji, 20 joints)
* ``unitree-g1``: ``fortyfive/g1-garden-chair-mujoco-v0``; leg_left/right, waist, arm_left/right

Importing this package imports no simulator and downloads nothing; the model
files are fetched when an env is made (see ``rigs.robots.assets``).

<a id="rigs.robots--module" />

### `module`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">rigs.robots.module</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/robots/__init__.py#L39">Source ↗</a>
</div>
<pre className="py-api-signature"><code>module(<span className="py-api-param">robot</span>: <span className="py-api-type">str</span>) → <span className="py-api-type">ModuleType</span></code></pre>
<div className="py-api-description">

The robot module of a robot id (``MODEL``, ``TABLETOP``, ``ACTIONS``, ...).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>robot</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">ModuleType</span></code></p>

</div>
</section>

<a id="rigs.robots--get" />

### `get`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">rigs.robots.get</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/robots/__init__.py#L48">Source ↗</a>
</div>
<pre className="py-api-signature"><code>get(<span className="py-api-param">robot</span>: <span className="py-api-type">str</span>)</code></pre>
<div className="py-api-description">

The ``RobotModel`` of a robot id.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>robot</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="rigs.robots--modules" />

### `MODULES`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">rigs.robots.MODULES</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/robots/__init__.py#L27">Source ↗</a>
</div>
<pre className="py-api-signature"><code>MODULES = &#123;&#x27;astribot-s1&#x27;: &#x27;s1&#x27;, &#x27;aloha&#x27;: &#x27;aloha&#x27;, &#x27;franka-panda&#x27;: &#x27;panda&#x27;, &#x27;ur5e&#x27;: &#x27;ur5e&#x27;, &#x27;xarm7&#x27;: &#x27;xarm7&#x27;, &#x27;rizon4s-claw&#x27;: &#x27;rizon4s&#95;claw&#x27;, &#x27;rizon4s-wuji-right&#x27;: &#x27;rizon4s&#95;wuji&#x27;, &#x27;unitree-g1&#x27;: &#x27;g1&#x27;&#125;</code></pre>
<div className="py-api-description">

</div>
</section>
<a id="rigs.robots.model" />

## rigs.robots.model

Robot definitions: model sources, parts, welds, joint groups and composition.

A robot is a list of ``Part`` objects (an arm, a gripper, a torso, ...) joined by
``Weld`` objects. A weld fixes the root body of one part to a keyed body of an
other part (or of the scene) at a pose, as in the composition conventions of the
env memo (section 14)::

```python
Weld(parent="/arm/attachment", child="/gripper/hand")
```

``compose`` builds one ``mujoco.MjSpec`` from the parts and welds with
``MjsFrame.attach_body``. A welded child has no joint to its parent, so its root
pose follows from the forward kinematics of the parent.

``compose`` is a stand-in for ``rigs.compose`` (``Part`` / ``Weld`` / ``compose``,
built on the branch feat/rigs-compose). Replace it when that module lands; the
robot modules only use ``Part``, ``Weld`` and ``compose``.

Joint groups map each body part of the action and observation to joint names in
the composed model, and to the actuators that command them. An actuator control
is ``ctrl = ctrl_scale * target + ctrl_offset``, so every action is in joint units
(rad or m) even when the source model scales its control (for example the
Robotiq 2F-85: control 0..255 for 0..0.8 rad).

<a id="rigs.robots.model--modelsource" />

### `ModelSource`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">dataclass</span>
<code className="py-api-name">rigs.robots.model.ModelSource</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/robots/model.py#L40">Source ↗</a>
</div>
<pre className="py-api-signature"><code>ModelSource(<span className="py-api-param">name</span>: <span className="py-api-type">str</span>, <span className="py-api-param">url</span>: <span className="py-api-type">str</span>, <span className="py-api-param">version</span>: <span className="py-api-type">str</span>, <span className="py-api-param">license</span>: <span className="py-api-type">str</span>, <span className="py-api-param">subdir</span>: <span className="py-api-type">str</span> = <span className="py-api-default">&#x27;&#x27;</span>, <span className="py-api-param">fetch</span>: <span className="py-api-type">Callable</span>[[<a className="py-api-type" href="/api/robots#rigs.robots.model--modelsource">ModelSource</a>], <span className="py-api-type">Path</span>] | <span className="py-api-type">None</span> = <span className="py-api-default">field(default=None, compare=False, repr=False)</span>)</code></pre>
<div className="py-api-description">

Where model files come from, at a pinned version.

``fetch`` downloads the source into the rigs cache on first use and returns
the directory that holds ``subdir``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>name</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>url</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>version</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>license</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>subdir</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default"> = &#x27;&#x27;</span></td><td>—</td></tr>
<tr><td><code>fetch</code></td><td><code><span className="py-api-type">Callable</span>[[<a className="py-api-type" href="/api/robots#rigs.robots.model--modelsource">ModelSource</a>], <span className="py-api-type">Path</span>] | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = field(default=None, compare=False, repr=False)</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="rigs.robots.model--modelsource.name" /><code>name</code></td><td><code><span className="py-api-type">str</span></code></td><td>—</td></tr>
<tr><td><a id="rigs.robots.model--modelsource.url" /><code>url</code></td><td><code><span className="py-api-type">str</span></code></td><td>—</td></tr>
<tr><td><a id="rigs.robots.model--modelsource.version" /><code>version</code></td><td><code><span className="py-api-type">str</span></code></td><td>—</td></tr>
<tr><td><a id="rigs.robots.model--modelsource.license" /><code>license</code></td><td><code><span className="py-api-type">str</span></code></td><td>—</td></tr>
<tr><td><a id="rigs.robots.model--modelsource.subdir" /><code>subdir</code></td><td><code><span className="py-api-type">str</span> = &#x27;&#x27;</code></td><td>—</td></tr>
<tr><td><a id="rigs.robots.model--modelsource.fetch" /><code>fetch</code></td><td><code><span className="py-api-type">Callable</span>[[<a className="py-api-type" href="/api/robots#rigs.robots.model--modelsource">ModelSource</a>], <span className="py-api-type">Path</span>] | <span className="py-api-type">None</span> = field(default=None, compare=False, repr=False)</code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="rigs.robots.model--modelsource.path" />

#### `ModelSource.path`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.robots.model.ModelSource.path</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/robots/model.py#L54">Source ↗</a>
</div>
<pre className="py-api-signature"><code>ModelSource.path() → <span className="py-api-type">Path</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">Path</span></code></p>

</div>
</section>

<a id="rigs.robots.model--modelsource.describe" />

#### `ModelSource.describe`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.robots.model.ModelSource.describe</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/robots/model.py#L59">Source ↗</a>
</div>
<pre className="py-api-signature"><code>ModelSource.describe() → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">str</span>]</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">str</span>]</code></p>

</div>
</section>

<a id="rigs.robots.model--part" />

### `Part`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">dataclass</span>
<code className="py-api-name">rigs.robots.model.Part</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/robots/model.py#L70">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Part(<span className="py-api-param">name</span>: <span className="py-api-type">str</span>, <span className="py-api-param">source</span>: <a className="py-api-type" href="/api/robots#rigs.robots.model--modelsource">ModelSource</a>, <span className="py-api-param">file</span>: <span className="py-api-type">str</span>, <span className="py-api-param">root</span>: <span className="py-api-type">str</span>, <span className="py-api-param">prefix</span>: <span className="py-api-type">str</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">edit</span>: <span className="py-api-type">Callable</span>[[<span className="py-api-type">Any</span>], <span className="py-api-type">None</span>] | <span className="py-api-type">None</span> = <span className="py-api-default">field(default=None, compare=False, repr=False)</span>)</code></pre>
<div className="py-api-description">

One part of a robot: a subtree of a source model file.

``root`` is the body that the part's weld attaches. ``prefix`` namespaces
every element of the part in the composed model (default ``"<name>/"``).
``edit`` changes the loaded spec before composition (gains, deleted bodies).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>name</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>source</code></td><td><code><a className="py-api-type" href="/api/robots#rigs.robots.model--modelsource">ModelSource</a></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>file</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>root</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>prefix</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>edit</code></td><td><code><span className="py-api-type">Callable</span>[[<span className="py-api-type">Any</span>], <span className="py-api-type">None</span>] | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = field(default=None, compare=False, repr=False)</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="rigs.robots.model--part.name" /><code>name</code></td><td><code><span className="py-api-type">str</span></code></td><td>—</td></tr>
<tr><td><a id="rigs.robots.model--part.source" /><code>source</code></td><td><code><a className="py-api-type" href="/api/robots#rigs.robots.model--modelsource">ModelSource</a></code></td><td>—</td></tr>
<tr><td><a id="rigs.robots.model--part.file" /><code>file</code></td><td><code><span className="py-api-type">str</span></code></td><td>—</td></tr>
<tr><td><a id="rigs.robots.model--part.root" /><code>root</code></td><td><code><span className="py-api-type">str</span></code></td><td>—</td></tr>
<tr><td><a id="rigs.robots.model--part.prefix" /><code>prefix</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
<tr><td><a id="rigs.robots.model--part.edit" /><code>edit</code></td><td><code><span className="py-api-type">Callable</span>[[<span className="py-api-type">Any</span>], <span className="py-api-type">None</span>] | <span className="py-api-type">None</span> = field(default=None, compare=False, repr=False)</code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="rigs.robots.model--part.namespace" />

#### `Part.namespace`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">rigs.robots.model.Part.namespace</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/robots/model.py#L86">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Part.namespace: <span className="py-api-type">str</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><span className="py-api-type">str</span></code></p>

</div>
</section>

<a id="rigs.robots.model--part.spec" />

#### `Part.spec`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.robots.model.Part.spec</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/robots/model.py#L89">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Part.spec()</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="rigs.robots.model--weld" />

### `Weld`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">dataclass</span>
<code className="py-api-name">rigs.robots.model.Weld</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/robots/model.py#L111">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Weld(<span className="py-api-param">parent</span>: <span className="py-api-type">str</span>, <span className="py-api-param">child</span>: <span className="py-api-type">str</span>, <span className="py-api-param">pose</span>: <span className="py-api-type">Pose</span> = <span className="py-api-default">IDENTITY</span>)</code></pre>
<div className="py-api-description">

Fix ``child`` (``/<part>/<root body>``) to ``parent`` at ``pose``.

``parent`` is ``"/world"`` or ``/<part>/<body>``: a body of a part that is
already placed, keyed by the part name and the body name in its source.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>parent</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>child</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>pose</code></td><td><code><span className="py-api-type">Pose</span></code><br /><span className="py-api-default"> = IDENTITY</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="rigs.robots.model--weld.parent" /><code>parent</code></td><td><code><span className="py-api-type">str</span></code></td><td>—</td></tr>
<tr><td><a id="rigs.robots.model--weld.child" /><code>child</code></td><td><code><span className="py-api-type">str</span></code></td><td>—</td></tr>
<tr><td><a id="rigs.robots.model--weld.pose" /><code>pose</code></td><td><code><span className="py-api-type">Pose</span> = IDENTITY</code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="rigs.robots.model--group" />

### `Group`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">dataclass</span>
<code className="py-api-name">rigs.robots.model.Group</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/robots/model.py#L129">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Group(<span className="py-api-param">kind</span>: <span className="py-api-type">str</span>, <span className="py-api-param">joints</span>: <span className="py-api-type">tuple</span>[<span className="py-api-type">str</span>, ...], <span className="py-api-param">actuators</span>: <span className="py-api-type">tuple</span>[<span className="py-api-type">str</span>, ...], <span className="py-api-param">ctrl&#95;scale</span>: <span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, ...] | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">ctrl&#95;offset</span>: <span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, ...] | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

Joints of one body part, in action order, and the actuators that command them.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>kind</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>joints</code></td><td><code><span className="py-api-type">tuple</span>[<span className="py-api-type">str</span>, ...]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>actuators</code></td><td><code><span className="py-api-type">tuple</span>[<span className="py-api-type">str</span>, ...]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>ctrl&#95;scale</code></td><td><code><span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, ...] | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>ctrl&#95;offset</code></td><td><code><span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, ...] | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="rigs.robots.model--group.kind" /><code>kind</code></td><td><code><span className="py-api-type">str</span></code></td><td>—</td></tr>
<tr><td><a id="rigs.robots.model--group.joints" /><code>joints</code></td><td><code><span className="py-api-type">tuple</span>[<span className="py-api-type">str</span>, ...]</code></td><td>—</td></tr>
<tr><td><a id="rigs.robots.model--group.actuators" /><code>actuators</code></td><td><code><span className="py-api-type">tuple</span>[<span className="py-api-type">str</span>, ...]</code></td><td>—</td></tr>
<tr><td><a id="rigs.robots.model--group.ctrl&#95;scale" /><code>ctrl&#95;scale</code></td><td><code><span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, ...] | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
<tr><td><a id="rigs.robots.model--group.ctrl&#95;offset" /><code>ctrl&#95;offset</code></td><td><code><span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, ...] | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="rigs.robots.model--group.ctrl" />

#### `Group.ctrl`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.robots.model.Group.ctrl</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/robots/model.py#L138">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Group.ctrl(<span className="py-api-param">target</span>: <span className="py-api-type">np.ndarray</span>) → <span className="py-api-type">np.ndarray</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>target</code></td><td><code><span className="py-api-type">np.ndarray</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">np.ndarray</span></code></p>

</div>
</section>

<a id="rigs.robots.model--cameramount" />

### `CameraMount`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">dataclass</span>
<code className="py-api-name">rigs.robots.model.CameraMount</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/robots/model.py#L146">Source ↗</a>
</div>
<pre className="py-api-signature"><code>CameraMount(<span className="py-api-param">model&#95;name</span>: <span className="py-api-type">str</span>, <span className="py-api-param">body</span>: <span className="py-api-type">str</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">pos</span>: <span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, <span className="py-api-type">float</span>, <span className="py-api-type">float</span>] = <span className="py-api-default">(0.0, 0.0, 0.0)</span>, <span className="py-api-param">target</span>: <span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, <span className="py-api-type">float</span>, <span className="py-api-type">float</span>] = <span className="py-api-default">(0.0, 0.0, 1.0)</span>, <span className="py-api-param">up</span>: <span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, <span className="py-api-type">float</span>, <span className="py-api-type">float</span>] = <span className="py-api-default">(0.0, 0.0, 1.0)</span>, <span className="py-api-param">fovy</span>: <span className="py-api-type">float</span> = <span className="py-api-default">58.0</span>, <span className="py-api-param">quat</span>: <span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, <span className="py-api-type">float</span>, <span className="py-api-type">float</span>, <span className="py-api-type">float</span>] | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

A camera for the observation: an existing model camera, or a new one on a body.

With ``body`` set, ``compose_robot`` adds a camera named ``model_name`` to that
body, at ``pos`` and looking at ``target`` (both in the body frame).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>model&#95;name</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>body</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>pos</code></td><td><code><span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, <span className="py-api-type">float</span>, <span className="py-api-type">float</span>]</code><br /><span className="py-api-default"> = (0.0, 0.0, 0.0)</span></td><td>—</td></tr>
<tr><td><code>target</code></td><td><code><span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, <span className="py-api-type">float</span>, <span className="py-api-type">float</span>]</code><br /><span className="py-api-default"> = (0.0, 0.0, 1.0)</span></td><td>—</td></tr>
<tr><td><code>up</code></td><td><code><span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, <span className="py-api-type">float</span>, <span className="py-api-type">float</span>]</code><br /><span className="py-api-default"> = (0.0, 0.0, 1.0)</span></td><td>—</td></tr>
<tr><td><code>fovy</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = 58.0</span></td><td>—</td></tr>
<tr><td><code>quat</code></td><td><code><span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, <span className="py-api-type">float</span>, <span className="py-api-type">float</span>, <span className="py-api-type">float</span>] | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="rigs.robots.model--cameramount.model&#95;name" /><code>model&#95;name</code></td><td><code><span className="py-api-type">str</span></code></td><td>—</td></tr>
<tr><td><a id="rigs.robots.model--cameramount.body" /><code>body</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
<tr><td><a id="rigs.robots.model--cameramount.pos" /><code>pos</code></td><td><code><span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, <span className="py-api-type">float</span>, <span className="py-api-type">float</span>] = (0.0, 0.0, 0.0)</code></td><td>—</td></tr>
<tr><td><a id="rigs.robots.model--cameramount.target" /><code>target</code></td><td><code><span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, <span className="py-api-type">float</span>, <span className="py-api-type">float</span>] = (0.0, 0.0, 1.0)</code></td><td>—</td></tr>
<tr><td><a id="rigs.robots.model--cameramount.up" /><code>up</code></td><td><code><span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, <span className="py-api-type">float</span>, <span className="py-api-type">float</span>] = (0.0, 0.0, 1.0)</code></td><td>—</td></tr>
<tr><td><a id="rigs.robots.model--cameramount.fovy" /><code>fovy</code></td><td><code><span className="py-api-type">float</span> = 58.0</code></td><td>—</td></tr>
<tr><td><a id="rigs.robots.model--cameramount.quat" /><code>quat</code></td><td><code><span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, <span className="py-api-type">float</span>, <span className="py-api-type">float</span>, <span className="py-api-type">float</span>] | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="rigs.robots.model--robotmodel" />

### `RobotModel`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">dataclass</span>
<code className="py-api-name">rigs.robots.model.RobotModel</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/robots/model.py#L163">Source ↗</a>
</div>
<pre className="py-api-signature"><code>RobotModel(<span className="py-api-param">name</span>: <span className="py-api-type">str</span>, <span className="py-api-param">parts</span>: <span className="py-api-type">tuple</span>[<a className="py-api-type" href="/api/robots#rigs.robots.model--part">Part</a>, ...], <span className="py-api-param">welds</span>: <span className="py-api-type">tuple</span>[<a className="py-api-type" href="/api/robots#rigs.robots.model--weld">Weld</a>, ...], <span className="py-api-param">groups</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <a className="py-api-type" href="/api/robots#rigs.robots.model--group">Group</a>], <span className="py-api-param">poses</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, ...]]], <span className="py-api-param">cameras</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <a className="py-api-type" href="/api/robots#rigs.robots.model--cameramount">CameraMount</a>] = <span className="py-api-default">field(default&#95;factory=dict)</span>, <span className="py-api-param">tools</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">str</span>] = <span className="py-api-default">field(default&#95;factory=dict)</span>, <span className="py-api-param">mounts</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Pose</span>] = <span className="py-api-default">field(default&#95;factory=lambda : &#123;&#x27;&#x27;: IDENTITY&#125;)</span>, <span className="py-api-param">options</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>] = <span className="py-api-default">field(default&#95;factory=dict)</span>, <span className="py-api-param">floating</span>: <span className="py-api-type">bool</span> = <span className="py-api-default">False</span>)</code></pre>
<div className="py-api-description">

Everything a sim env needs to know about one robot.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>name</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>parts</code></td><td><code><span className="py-api-type">tuple</span>[<a className="py-api-type" href="/api/robots#rigs.robots.model--part">Part</a>, ...]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>welds</code></td><td><code><span className="py-api-type">tuple</span>[<a className="py-api-type" href="/api/robots#rigs.robots.model--weld">Weld</a>, ...]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>groups</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <a className="py-api-type" href="/api/robots#rigs.robots.model--group">Group</a>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>poses</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, ...]]]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>cameras</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <a className="py-api-type" href="/api/robots#rigs.robots.model--cameramount">CameraMount</a>]</code><br /><span className="py-api-default"> = field(default&#95;factory=dict)</span></td><td>—</td></tr>
<tr><td><code>tools</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">str</span>]</code><br /><span className="py-api-default"> = field(default&#95;factory=dict)</span></td><td>—</td></tr>
<tr><td><code>mounts</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Pose</span>]</code><br /><span className="py-api-default"> = field(default&#95;factory=lambda : &#123;&#x27;&#x27;: IDENTITY&#125;)</span></td><td>—</td></tr>
<tr><td><code>options</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code><br /><span className="py-api-default"> = field(default&#95;factory=dict)</span></td><td>—</td></tr>
<tr><td><code>floating</code></td><td><code><span className="py-api-type">bool</span></code><br /><span className="py-api-default"> = False</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="rigs.robots.model--robotmodel.name" /><code>name</code></td><td><code><span className="py-api-type">str</span></code></td><td>—</td></tr>
<tr><td><a id="rigs.robots.model--robotmodel.parts" /><code>parts</code></td><td><code><span className="py-api-type">tuple</span>[<a className="py-api-type" href="/api/robots#rigs.robots.model--part">Part</a>, ...]</code></td><td>—</td></tr>
<tr><td><a id="rigs.robots.model--robotmodel.welds" /><code>welds</code></td><td><code><span className="py-api-type">tuple</span>[<a className="py-api-type" href="/api/robots#rigs.robots.model--weld">Weld</a>, ...]</code></td><td>—</td></tr>
<tr><td><a id="rigs.robots.model--robotmodel.groups" /><code>groups</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <a className="py-api-type" href="/api/robots#rigs.robots.model--group">Group</a>]</code></td><td>—</td></tr>
<tr><td><a id="rigs.robots.model--robotmodel.poses" /><code>poses</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">tuple</span>[<span className="py-api-type">float</span>, ...]]]</code></td><td>—</td></tr>
<tr><td><a id="rigs.robots.model--robotmodel.cameras" /><code>cameras</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <a className="py-api-type" href="/api/robots#rigs.robots.model--cameramount">CameraMount</a>] = field(default&#95;factory=dict)</code></td><td>—</td></tr>
<tr><td><a id="rigs.robots.model--robotmodel.tools" /><code>tools</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">str</span>] = field(default&#95;factory=dict)</code></td><td>—</td></tr>
<tr><td><a id="rigs.robots.model--robotmodel.mounts" /><code>mounts</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Pose</span>] = field(default&#95;factory=lambda : &#123;&#x27;&#x27;: IDENTITY&#125;)</code></td><td>—</td></tr>
<tr><td><a id="rigs.robots.model--robotmodel.options" /><code>options</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>] = field(default&#95;factory=dict)</code></td><td>—</td></tr>
<tr><td><a id="rigs.robots.model--robotmodel.floating" /><code>floating</code></td><td><code><span className="py-api-type">bool</span> = False</code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="rigs.robots.model--robotmodel.sources" />

#### `RobotModel.sources`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">rigs.robots.model.RobotModel.sources</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/robots/model.py#L178">Source ↗</a>
</div>
<pre className="py-api-signature"><code>RobotModel.sources: <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <a className="py-api-type" href="/api/robots#rigs.robots.model--modelsource">ModelSource</a>]</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <a className="py-api-type" href="/api/robots#rigs.robots.model--modelsource">ModelSource</a>]</code></p>

</div>
</section>

<a id="rigs.robots.model--robotmodel.describe" />

#### `RobotModel.describe`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.robots.model.RobotModel.describe</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/robots/model.py#L181">Source ↗</a>
</div>
<pre className="py-api-signature"><code>RobotModel.describe() → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></p>

</div>
</section>

<a id="rigs.robots.model--compose" />

### `compose`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">rigs.robots.model.compose</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/robots/model.py#L217">Source ↗</a>
</div>
<pre className="py-api-signature"><code>compose(<span className="py-api-param">parts</span>: <span className="py-api-type">tuple</span>[<a className="py-api-type" href="/api/robots#rigs.robots.model--part">Part</a>, ...], <span className="py-api-param">welds</span>: <span className="py-api-type">tuple</span>[<a className="py-api-type" href="/api/robots#rigs.robots.model--weld">Weld</a>, ...], *, <span className="py-api-param">world</span> = <span className="py-api-default">None</span>, <span className="py-api-param">mounts</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">tuple</span>[<span className="py-api-type">Any</span>, <span className="py-api-type">Pose</span>]] | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

Attach ``parts`` into ``world`` (a new ``MjSpec`` by default) and return it.

``mounts`` places parts that no weld attaches: ``{part: (parent body, pose)}``
with a parent body of ``world`` (for example the world body or a table).
Every part needs exactly one mount or one weld as a child.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>parts</code></td><td><code><span className="py-api-type">tuple</span>[<a className="py-api-type" href="/api/robots#rigs.robots.model--part">Part</a>, ...]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>welds</code></td><td><code><span className="py-api-type">tuple</span>[<a className="py-api-type" href="/api/robots#rigs.robots.model--weld">Weld</a>, ...]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>world</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>mounts</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">tuple</span>[<span className="py-api-type">Any</span>, <span className="py-api-type">Pose</span>]] | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>
