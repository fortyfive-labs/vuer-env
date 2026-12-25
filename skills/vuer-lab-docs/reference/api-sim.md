import "../autodoc.css"

# Simulation backends

MuJoCo, MuJoCo Warp, Newton and Isaac Sim envs with the same interface; the sim-s1 server backend.

## API index

| Name | Kind | Defined in |
| --- | --- | --- |
| [`default_model_path`](api-sim.md#rigs.sim.s1_mujoco--default_model_path) | function | `rigs.sim.s1_mujoco` |
| [`S1MujocoJointEnv`](api-sim.md#rigs.sim.s1_mujoco--s1mujocojointenv) | class | `rigs.sim.s1_mujoco` |
| [`PARTS`](api-sim.md#rigs.sim.s1_mujoco--parts) | attribute | `rigs.sim.s1_mujoco` |
| [`TOOL_BODIES`](api-sim.md#rigs.sim.s1_mujoco--tool_bodies) | attribute | `rigs.sim.s1_mujoco` |
| [`MODEL_ENV`](api-sim.md#rigs.sim.s1_mujoco--model_env) | attribute | `rigs.sim.s1_mujoco` |
| [`sim_cameras`](api-sim.md#rigs.sim.tabletop--sim_cameras) | function | `rigs.sim.tabletop` |
| [`sim_observations`](api-sim.md#rigs.sim.tabletop--sim_observations) | function | `rigs.sim.tabletop` |
| [`S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop) | class | `rigs.sim.tabletop` |
| [`S1TabletopMujoco`](api-sim.md#rigs.sim.tabletop--s1tabletopmujoco) | class | `rigs.sim.tabletop` |
| [`S1TabletopMjfitMujoco`](api-sim.md#rigs.sim.tabletop--s1tabletopmjfitmujoco) | class | `rigs.sim.tabletop` |
| [`S1TabletopWarp`](api-sim.md#rigs.sim.tabletop--s1tabletopwarp) | class | `rigs.sim.tabletop` |
| [`S1TabletopNewton`](api-sim.md#rigs.sim.tabletop--s1tabletopnewton) | class | `rigs.sim.tabletop` |
| [`S1TabletopIsaac`](api-sim.md#rigs.sim.tabletop--s1tabletopisaac) | class | `rigs.sim.tabletop` |
| [`ASSETS`](api-sim.md#rigs.sim.tabletop--assets) | attribute | `rigs.sim.tabletop` |
| [`MJCF`](api-sim.md#rigs.sim.tabletop--mjcf) | attribute | `rigs.sim.tabletop` |
| [`MJCF_MJFIT`](api-sim.md#rigs.sim.tabletop--mjcf_mjfit) | attribute | `rigs.sim.tabletop` |
| [`USD`](api-sim.md#rigs.sim.tabletop--usd) | attribute | `rigs.sim.tabletop` |
| [`CAMERAS`](api-sim.md#rigs.sim.tabletop--cameras) | attribute | `rigs.sim.tabletop` |
| [`MujocoConfig`](api-sim.md#vuer_env.sim--mujococonfig) | class | `vuer_env.sim` |
| [`render_camera`](api-sim.md#vuer_env.sim.mujoco--render_camera) | function | `vuer_env.sim.mujoco` |
| [`MujocoEnv`](api-sim.md#vuer_env.sim.mujoco--mujocoenv) | class | `vuer_env.sim.mujoco` |
| [`OBS_LIMIT_MARGIN`](api-sim.md#vuer_env.sim.mujoco--obs_limit_margin) | attribute | `vuer_env.sim.mujoco` |

<a id="rigs.sim" />

## rigs.sim

Registered rigs simulation environments.
<a id="rigs.sim.s1_mujoco" />

## rigs.sim.s1_mujoco

Minimal S1 joint env on MuJoCo (CPU): level 0 of a controller stack in simulation.

The model is the parked S1 used to train ``Rigs-S1-Servo`` (calibrated arm
servos, effort limits, gravity compensation, 4 ms step), exported by
``train/s1_servo/export_model.py`` to ``~/.cache/rigs/models``. The chassis
is fixed; the env commands the upper body only.

Each ``step`` applies absolute joint position targets for any of ``torso``,
``head``, ``arm_left`` and ``arm_right`` (omitted parts hold their last
target) and advances the physics by one control period (``1 / rate_hz``,
250 Hz by default, i.e. one 4 ms physics step). Targets are clamped to the
authored joint range. Arm targets reach the servos ``arm_delay_ticks`` control
ticks late (12 ms by default, the calibrated delay); torso and head have none.
The env never sleeps: timing is ``"free"`` (simulation time advances by one
period per step). ``step(action, dt=x)`` holds the action for the ticks in
``x`` seconds (the remainder carries); ``info["ticks"]`` gives the count.

<a id="rigs.sim.s1_mujoco--default_model_path" />

### `default_model_path`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">rigs.sim.s1&#95;mujoco.default&#95;model&#95;path</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/sim/s1_mujoco.py#L44">Source ↗</a>
</div>
<pre className="py-api-signature"><code>default&#95;model&#95;path() → <span className="py-api-type">Path</span></code></pre>
<div className="py-api-description">

``$RIGS_S1_MODEL`` or ``~/.cache/rigs/models/astribot_s1_servo/s1_servo.xml``.

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">Path</span></code></p>

</div>
</section>

<a id="rigs.sim.s1_mujoco--s1mujocojointenv" />

### `S1MujocoJointEnv`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">rigs.sim.s1&#95;mujoco.S1MujocoJointEnv</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/sim/s1_mujoco.py#L52">Source ↗</a>
</div>
<pre className="py-api-signature"><code>S1MujocoJointEnv(<span className="py-api-param">model&#95;path</span>: <span className="py-api-type">str</span> | <span className="py-api-type">Path</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, *, <span className="py-api-param">rate&#95;hz</span>: <span className="py-api-type">float</span> = <span className="py-api-default">250.0</span>, <span className="py-api-param">arm&#95;delay&#95;ticks</span>: <span className="py-api-type">int</span> = <span className="py-api-default">3</span>, <span className="py-api-param">render&#95;size</span>: <span className="py-api-type">tuple</span>[<span className="py-api-type">int</span>, <span className="py-api-type">int</span>] = <span className="py-api-default">(640, 480)</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/interface#vuer_env.interface--env">Env</a></p>
<div className="py-api-description">

Parked S1 upper body on MuJoCo with joint-position actions at ``rate_hz``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>model&#95;path</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">Path</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>rate&#95;hz</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = 250.0</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>arm&#95;delay&#95;ticks</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default"> = 3</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>render&#95;size</code></td><td><code><span className="py-api-type">tuple</span>[<span className="py-api-type">int</span>, <span className="py-api-type">int</span>]</code><br /><span className="py-api-default"> = (640, 480)</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `unwrapped` — from [`vuer_env.interface.Env`](api-interface.md#vuer_env.interface--env)

</div>
</section>

<a id="rigs.sim.s1_mujoco--s1mujocojointenv.__init__" />

#### `S1MujocoJointEnv.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.sim.s1&#95;mujoco.S1MujocoJointEnv.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/sim/s1_mujoco.py#L55">Source ↗</a>
</div>
<pre className="py-api-signature"><code>S1MujocoJointEnv.&#95;&#95;init&#95;&#95;(<span className="py-api-param">model&#95;path</span>: <span className="py-api-type">str</span> | <span className="py-api-type">Path</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, *, <span className="py-api-param">rate&#95;hz</span>: <span className="py-api-type">float</span> = <span className="py-api-default">250.0</span>, <span className="py-api-param">arm&#95;delay&#95;ticks</span>: <span className="py-api-type">int</span> = <span className="py-api-default">3</span>, <span className="py-api-param">render&#95;size</span>: <span className="py-api-type">tuple</span>[<span className="py-api-type">int</span>, <span className="py-api-type">int</span>] = <span className="py-api-default">(640, 480)</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>model&#95;path</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">Path</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>rate&#95;hz</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = 250.0</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>arm&#95;delay&#95;ticks</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default"> = 3</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>render&#95;size</code></td><td><code><span className="py-api-type">tuple</span>[<span className="py-api-type">int</span>, <span className="py-api-type">int</span>]</code><br /><span className="py-api-default"> = (640, 480)</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="rigs.sim.s1_mujoco--s1mujocojointenv.spec" />

#### `S1MujocoJointEnv.spec`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">rigs.sim.s1&#95;mujoco.S1MujocoJointEnv.spec</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/sim/s1_mujoco.py#L116">Source ↗</a>
</div>
<pre className="py-api-signature"><code>S1MujocoJointEnv.spec: <a className="py-api-type" href="/api/interface#vuer_env.interface--envspec">EnvSpec</a></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><a className="py-api-type" href="/api/interface#vuer_env.interface--envspec">EnvSpec</a></code></p>

</div>
</section>

<a id="rigs.sim.s1_mujoco--s1mujocojointenv.action_space" />

#### `S1MujocoJointEnv.action_space`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">rigs.sim.s1&#95;mujoco.S1MujocoJointEnv.action&#95;space</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/sim/s1_mujoco.py#L120">Source ↗</a>
</div>
<pre className="py-api-signature"><code>S1MujocoJointEnv.action&#95;space: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--dict">Dict</a></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><a className="py-api-type" href="/api/spaces#vuer_env.spaces--dict">Dict</a></code></p>

</div>
</section>

<a id="rigs.sim.s1_mujoco--s1mujocojointenv.observation_space" />

#### `S1MujocoJointEnv.observation_space`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">rigs.sim.s1&#95;mujoco.S1MujocoJointEnv.observation&#95;space</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/sim/s1_mujoco.py#L124">Source ↗</a>
</div>
<pre className="py-api-signature"><code>S1MujocoJointEnv.observation&#95;space: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--dict">Dict</a></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><a className="py-api-type" href="/api/spaces#vuer_env.spaces--dict">Dict</a></code></p>

</div>
</section>

<a id="rigs.sim.s1_mujoco--s1mujocojointenv.reset" />

#### `S1MujocoJointEnv.reset`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.sim.s1&#95;mujoco.S1MujocoJointEnv.reset</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/sim/s1_mujoco.py#L137">Source ↗</a>
</div>
<pre className="py-api-signature"><code>S1MujocoJointEnv.reset(*, <span className="py-api-param">seed</span> = <span className="py-api-default">None</span>, <span className="py-api-param">options</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

Reset to the home keyframe, or to ``options["pose"] = {part: [targets]}``.

``options["payload_kg"] = (left, right)`` sets hand payloads (they persist).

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

<a id="rigs.sim.s1_mujoco--s1mujocojointenv.step" />

#### `S1MujocoJointEnv.step`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.sim.s1&#95;mujoco.S1MujocoJointEnv.step</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/sim/s1_mujoco.py#L166">Source ↗</a>
</div>
<pre className="py-api-signature"><code>S1MujocoJointEnv.step(<span className="py-api-param">action</span>, *, <span className="py-api-param">modes</span> = <span className="py-api-default">None</span>, <span className="py-api-param">dt</span> = <span className="py-api-default">None</span>)</code></pre>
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

<a id="rigs.sim.s1_mujoco--s1mujocojointenv.close" />

#### `S1MujocoJointEnv.close`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.sim.s1&#95;mujoco.S1MujocoJointEnv.close</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/sim/s1_mujoco.py#L189">Source ↗</a>
</div>
<pre className="py-api-signature"><code>S1MujocoJointEnv.close() → <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="rigs.sim.s1_mujoco--s1mujocojointenv.set_payload" />

#### `S1MujocoJointEnv.set_payload`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.sim.s1&#95;mujoco.S1MujocoJointEnv.set&#95;payload</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/sim/s1_mujoco.py#L196">Source ↗</a>
</div>
<pre className="py-api-signature"><code>S1MujocoJointEnv.set&#95;payload(<span className="py-api-param">left&#95;kg</span>: <span className="py-api-type">float</span>, <span className="py-api-param">right&#95;kg</span>: <span className="py-api-type">float</span>) → <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

Point masses at the tool bodies; their weight is not gravity-compensated.

Same model as the training payload randomization: the tool body mass grows
by the payload (dynamics, COM) and an equal downward force cancels the
model's gravity compensation of it, so the servos carry the weight.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>left&#95;kg</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>right&#95;kg</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="rigs.sim.s1_mujoco--s1mujocojointenv.com" />

#### `S1MujocoJointEnv.com`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.sim.s1&#95;mujoco.S1MujocoJointEnv.com</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/sim/s1_mujoco.py#L216">Source ↗</a>
</div>
<pre className="py-api-signature"><code>S1MujocoJointEnv.com() → <span className="py-api-type">np.ndarray</span></code></pre>
<div className="py-api-description">

Whole-robot COM (subtree of chassis_base) in the chassis frame, m.

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">np.ndarray</span></code></p>

</div>
</section>

<a id="rigs.sim.s1_mujoco--s1mujocojointenv.targets" />

#### `S1MujocoJointEnv.targets`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">rigs.sim.s1&#95;mujoco.S1MujocoJointEnv.targets</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/sim/s1_mujoco.py#L225">Source ↗</a>
</div>
<pre className="py-api-signature"><code>S1MujocoJointEnv.targets: <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">np.ndarray</span>]</code></pre>
<div className="py-api-description">

The last commanded (clamped) target of each part.

<p className="py-api-section-label">Type</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">np.ndarray</span>]</code></p>

</div>
</section>

<a id="rigs.sim.s1_mujoco--s1mujocojointenv.joint_limits" />

#### `S1MujocoJointEnv.joint_limits`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.sim.s1&#95;mujoco.S1MujocoJointEnv.joint&#95;limits</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/sim/s1_mujoco.py#L229">Source ↗</a>
</div>
<pre className="py-api-signature"><code>S1MujocoJointEnv.joint&#95;limits(<span className="py-api-param">part</span>: <span className="py-api-type">str</span>) → <span className="py-api-type">np.ndarray</span></code></pre>
<div className="py-api-description">

Authored (lower, upper) per joint of ``part``: shape (n, 2).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>part</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">np.ndarray</span></code></p>

</div>
</section>

<a id="rigs.sim.s1_mujoco--s1mujocojointenv.render" />

#### `S1MujocoJointEnv.render`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">rigs.sim.s1&#95;mujoco.S1MujocoJointEnv.render</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/sim/s1_mujoco.py#L233">Source ↗</a>
</div>
<pre className="py-api-signature"><code>S1MujocoJointEnv.render(<span className="py-api-param">camera</span>: <span className="py-api-type">str</span> | <span className="py-api-type">int</span> | <span className="py-api-type">mujoco.MjvCamera</span> = <span className="py-api-default">-1</span>, *, <span className="py-api-param">markers</span>: <span className="py-api-type">list</span>[<span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]] | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>) → <span className="py-api-type">np.ndarray</span></code></pre>
<div className="py-api-description">

RGB frame. ``markers``: [&#123;"pos": world xyz, "rgba": ..., "size": r&#125;] spheres.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>camera</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">int</span> | <span className="py-api-type">mujoco.MjvCamera</span></code><br /><span className="py-api-default"> = -1</span></td><td>—</td></tr>
<tr><td><code>markers</code></td><td><code><span className="py-api-type">list</span>[<span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]] | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">np.ndarray</span></code></p>

</div>
</section>

<a id="rigs.sim.s1_mujoco--parts" />

### `PARTS`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">rigs.sim.s1&#95;mujoco.PARTS</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/sim/s1_mujoco.py#L39">Source ↗</a>
</div>
<pre className="py-api-signature"><code>PARTS = (&#x27;torso&#x27;, &#x27;head&#x27;, &#x27;arm&#95;left&#x27;, &#x27;arm&#95;right&#x27;)</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="rigs.sim.s1_mujoco--tool_bodies" />

### `TOOL_BODIES`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">rigs.sim.s1&#95;mujoco.TOOL&#95;BODIES</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/sim/s1_mujoco.py#L40">Source ↗</a>
</div>
<pre className="py-api-signature"><code>TOOL&#95;BODIES = (&#x27;astribot&#95;arm&#95;left&#95;tool&#95;link&#x27;, &#x27;astribot&#95;arm&#95;right&#95;tool&#95;link&#x27;)</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="rigs.sim.s1_mujoco--model_env" />

### `MODEL_ENV`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">rigs.sim.s1&#95;mujoco.MODEL&#95;ENV</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/sim/s1_mujoco.py#L41">Source ↗</a>
</div>
<pre className="py-api-signature"><code>MODEL&#95;ENV = &#x27;RIGS&#95;S1&#95;MODEL&#x27;</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="rigs.sim.s1_mujoco--public-imports" />

### Public imports

These symbols are available from this module. Their definitions are documented in the linked modules.

- [`Env`](api-interface.md#vuer_env.interface--env) — `vuer_env.interface.Env`
- [`EnvSpec`](api-interface.md#vuer_env.interface--envspec) — `vuer_env.interface.EnvSpec`
- [`Box`](api-spaces.md#vuer_env.spaces--box) — `vuer_env.spaces.Box`
- [`Dict`](api-spaces.md#vuer_env.spaces--dict) — `vuer_env.spaces.Dict`
<a id="rigs.sim.tabletop" />

## rigs.sim.tabletop

The S1 tabletop setup, registered once per simulator.

The ids differ only in ``simulator`` and the entry point; the robot,
scene, cameras, rates and spaces are the same::

```python
fortyfive/s1-tabletop-mujoco-v0     MuJoCo (CPU)
fortyfive/s1-tabletop-warp-v0       MuJoCo Warp (GPU)
fortyfive/s1-tabletop-newton-v0     NVIDIA Newton (GPU; MuJoCo solver, Newton cameras)
fortyfive/s1-tabletop-isaacsim-v0   Isaac Sim (RTX GPU, Python 3.11)
```

``fortyfive/s1-tabletop-mjfit-mujoco-v0`` is the MuJoCo id with the S1 collision
pieces (``collision="mjfit"``): convex prisms that cover the visual meshes, built by
``scripts/build_s1_mjfit_collision.py``. In the default model the robot has no
collision geoms.

Importing this module imports no simulator.

<a id="rigs.sim.tabletop--sim_cameras" />

### `sim_cameras`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">rigs.sim.tabletop.sim&#95;cameras</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/sim/tabletop.py#L36">Source ↗</a>
</div>
<pre className="py-api-signature"><code>sim&#95;cameras() → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <a className="py-api-type" href="/api/interface#vuer_env.interface--camera">Camera</a>]</code></pre>
<div className="py-api-description">

S1 cameras at half the calibrated resolution (same aspect, scaled intrinsics).

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <a className="py-api-type" href="/api/interface#vuer_env.interface--camera">Camera</a>]</code></p>

</div>
</section>

<a id="rigs.sim.tabletop--sim_observations" />

### `sim_observations`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">rigs.sim.tabletop.sim&#95;observations</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/sim/tabletop.py#L48">Source ↗</a>
</div>
<pre className="py-api-signature"><code>sim&#95;observations(<span className="py-api-param">&#42;&#42;overrides</span>) → <span className="py-api-type">S1Observations</span></code></pre>
<div className="py-api-description">

S1 observations the simulators support: calibrated cameras, no lidar.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>&#42;&#42;overrides</code></td><td><code>—</code><br /><span className="py-api-default">variadic</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">S1Observations</span></code></p>

</div>
</section>

<a id="rigs.sim.tabletop--s1tabletop" />

### `S1Tabletop`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">rigs.sim.tabletop.S1Tabletop</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/sim/tabletop.py#L58">Source ↗</a>
</div>
<pre className="py-api-signature"><code>class S1Tabletop(EnvConfig)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/interface#vuer_env.interface--envconfig">EnvConfig</a></p>
<div className="py-api-description">

S1 in front of a table with a mug and a block. Fixed chassis by default.

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="rigs.sim.tabletop--s1tabletop.robot" /><code>robot</code></td><td><code><span className="py-api-type">str</span> = &#x27;astribot-s1&#x27;</code></td><td>—</td></tr>
<tr><td><a id="rigs.sim.tabletop--s1tabletop.backend" /><code>backend</code></td><td><code><span className="py-api-type">Literal</span>[&#x27;<span className="py-api-type">sim</span>&#x27;, &#x27;<span className="py-api-type">robot</span>&#x27;] | <span className="py-api-type">None</span> = &#x27;sim&#x27;</code></td><td>—</td></tr>
<tr><td><a id="rigs.sim.tabletop--s1tabletop.simulator" /><code>simulator</code></td><td><code><span className="py-api-type">Literal</span>[&#x27;<span className="py-api-type">mujoco</span>&#x27;, &#x27;<span className="py-api-type">mujoco&#95;warp</span>&#x27;, &#x27;<span className="py-api-type">newton</span>&#x27;, &#x27;<span className="py-api-type">isaacsim</span>&#x27;] = &#x27;mujoco&#x27;</code></td><td>—</td></tr>
<tr><td><a id="rigs.sim.tabletop--s1tabletop.model" /><code>model</code></td><td><code><span className="py-api-type">str</span> = str(MJCF)</code></td><td>—</td></tr>
<tr><td><a id="rigs.sim.tabletop--s1tabletop.collision" /><code>collision</code></td><td><code><span className="py-api-type">Literal</span>[&#x27;<span className="py-api-type">none</span>&#x27;, &#x27;<span className="py-api-type">mjfit</span>&#x27;] = &#x27;none&#x27;</code></td><td>—</td></tr>
<tr><td><a id="rigs.sim.tabletop--s1tabletop.usd" /><code>usd</code></td><td><code><span className="py-api-type">str</span> = str(USD)</code></td><td>—</td></tr>
<tr><td><a id="rigs.sim.tabletop--s1tabletop.rate&#95;hz" /><code>rate&#95;hz</code></td><td><code><span className="py-api-type">float</span> = 250.0</code></td><td>—</td></tr>
<tr><td><a id="rigs.sim.tabletop--s1tabletop.physics&#95;hz" /><code>physics&#95;hz</code></td><td><code><span className="py-api-type">float</span> = 250.0</code></td><td>—</td></tr>
<tr><td><a id="rigs.sim.tabletop--s1tabletop.timing" /><code>timing</code></td><td><code><span className="py-api-type">Literal</span>[&#x27;<span className="py-api-type">fixed&#95;rate</span>&#x27;, &#x27;<span className="py-api-type">free</span>&#x27;, &#x27;<span className="py-api-type">manual</span>&#x27;] = &#x27;free&#x27;</code></td><td>—</td></tr>
<tr><td><a id="rigs.sim.tabletop--s1tabletop.max&#95;episode&#95;s" /><code>max&#95;episode&#95;s</code></td><td><code><span className="py-api-type">float</span> = 20.0</code></td><td>—</td></tr>
<tr><td><a id="rigs.sim.tabletop--s1tabletop.velocity&#95;scale" /><code>velocity&#95;scale</code></td><td><code><span className="py-api-type">float</span> = 1.0</code></td><td>—</td></tr>
<tr><td><a id="rigs.sim.tabletop--s1tabletop.base&#95;velocity&#95;scale" /><code>base&#95;velocity&#95;scale</code></td><td><code><span className="py-api-type">float</span> = BASE&#95;VELOCITY&#95;SCALE</code></td><td>—</td></tr>
<tr><td><a id="rigs.sim.tabletop--s1tabletop.actions" /><code>actions</code></td><td><code><span className="py-api-type">S1Actions</span> | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
<tr><td><a id="rigs.sim.tabletop--s1tabletop.observations" /><code>observations</code></td><td><code><span className="py-api-type">S1Observations</span> | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
<tr><td><a id="rigs.sim.tabletop--s1tabletop.reset" /><code>reset</code></td><td><code><span className="py-api-type">S1Reset</span> | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
<tr><td><a id="rigs.sim.tabletop--s1tabletop.headless" /><code>headless</code></td><td><code><span className="py-api-type">bool</span> = True</code></td><td>—</td></tr>
<tr><td><a id="rigs.sim.tabletop--s1tabletop.battery&#95;soc&#95;pct" /><code>battery&#95;soc&#95;pct</code></td><td><code><span className="py-api-type">float</span> = 77.0</code></td><td>—</td></tr>
<tr><td><a id="rigs.sim.tabletop--s1tabletop.battery&#95;discharge&#95;pct&#95;per&#95;h" /><code>battery&#95;discharge&#95;pct&#95;per&#95;h</code></td><td><code><span className="py-api-type">float</span> = 0.0</code></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `url` — from [`vuer_env.interface.EnvConfig`](api-interface.md#vuer_env.interface--envconfig)
- `token` — from [`vuer_env.interface.EnvConfig`](api-interface.md#vuer_env.interface--envconfig)
- `supervised` — from [`vuer_env.interface.EnvConfig`](api-interface.md#vuer_env.interface--envconfig)
- `connection` — from [`vuer_env.interface.EnvConfig`](api-interface.md#vuer_env.interface--envconfig)

</div>
</section>

<a id="rigs.sim.tabletop--s1tabletopmujoco" />

### `S1TabletopMujoco`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">rigs.sim.tabletop.S1TabletopMujoco</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/sim/tabletop.py#L96">Source ↗</a>
</div>
<pre className="py-api-signature"><code>class S1TabletopMujoco(S1Tabletop)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/sim#rigs.sim.tabletop--s1tabletop">S1Tabletop</a></p>
<div className="py-api-description">

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="rigs.sim.tabletop--s1tabletopmujoco.simulator" /><code>simulator</code></td><td><code><span className="py-api-type">Literal</span>[&#x27;<span className="py-api-type">mujoco</span>&#x27;, &#x27;<span className="py-api-type">mujoco&#95;warp</span>&#x27;, &#x27;<span className="py-api-type">newton</span>&#x27;, &#x27;<span className="py-api-type">isaacsim</span>&#x27;] = &#x27;mujoco&#x27;</code></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `robot` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `backend` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `model` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `collision` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `usd` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `rate_hz` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `physics_hz` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `timing` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `max_episode_s` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `velocity_scale` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `base_velocity_scale` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `actions` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `observations` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `reset` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `headless` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `battery_soc_pct` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `battery_discharge_pct_per_h` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `url` — from [`vuer_env.interface.EnvConfig`](api-interface.md#vuer_env.interface--envconfig)
- `token` — from [`vuer_env.interface.EnvConfig`](api-interface.md#vuer_env.interface--envconfig)
- `supervised` — from [`vuer_env.interface.EnvConfig`](api-interface.md#vuer_env.interface--envconfig)
- `connection` — from [`vuer_env.interface.EnvConfig`](api-interface.md#vuer_env.interface--envconfig)

</div>
</section>

<a id="rigs.sim.tabletop--s1tabletopmjfitmujoco" />

### `S1TabletopMjfitMujoco`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">rigs.sim.tabletop.S1TabletopMjfitMujoco</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/sim/tabletop.py#L104">Source ↗</a>
</div>
<pre className="py-api-signature"><code>class S1TabletopMjfitMujoco(S1Tabletop)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/sim#rigs.sim.tabletop--s1tabletop">S1Tabletop</a></p>
<div className="py-api-description">

S1 tabletop on MuJoCo with the mjfit robot collision: the arms stop at the table.

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="rigs.sim.tabletop--s1tabletopmjfitmujoco.simulator" /><code>simulator</code></td><td><code><span className="py-api-type">Literal</span>[&#x27;<span className="py-api-type">mujoco</span>&#x27;, &#x27;<span className="py-api-type">mujoco&#95;warp</span>&#x27;, &#x27;<span className="py-api-type">newton</span>&#x27;, &#x27;<span className="py-api-type">isaacsim</span>&#x27;] = &#x27;mujoco&#x27;</code></td><td>—</td></tr>
<tr><td><a id="rigs.sim.tabletop--s1tabletopmjfitmujoco.collision" /><code>collision</code></td><td><code><span className="py-api-type">Literal</span>[&#x27;<span className="py-api-type">none</span>&#x27;, &#x27;<span className="py-api-type">mjfit</span>&#x27;] = &#x27;mjfit&#x27;</code></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `robot` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `backend` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `model` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `usd` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `rate_hz` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `physics_hz` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `timing` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `max_episode_s` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `velocity_scale` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `base_velocity_scale` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `actions` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `observations` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `reset` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `headless` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `battery_soc_pct` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `battery_discharge_pct_per_h` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `url` — from [`vuer_env.interface.EnvConfig`](api-interface.md#vuer_env.interface--envconfig)
- `token` — from [`vuer_env.interface.EnvConfig`](api-interface.md#vuer_env.interface--envconfig)
- `supervised` — from [`vuer_env.interface.EnvConfig`](api-interface.md#vuer_env.interface--envconfig)
- `connection` — from [`vuer_env.interface.EnvConfig`](api-interface.md#vuer_env.interface--envconfig)

</div>
</section>

<a id="rigs.sim.tabletop--s1tabletopwarp" />

### `S1TabletopWarp`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">rigs.sim.tabletop.S1TabletopWarp</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/sim/tabletop.py#L113">Source ↗</a>
</div>
<pre className="py-api-signature"><code>class S1TabletopWarp(S1Tabletop)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/sim#rigs.sim.tabletop--s1tabletop">S1Tabletop</a></p>
<div className="py-api-description">

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="rigs.sim.tabletop--s1tabletopwarp.simulator" /><code>simulator</code></td><td><code><span className="py-api-type">Literal</span>[&#x27;<span className="py-api-type">mujoco</span>&#x27;, &#x27;<span className="py-api-type">mujoco&#95;warp</span>&#x27;, &#x27;<span className="py-api-type">newton</span>&#x27;, &#x27;<span className="py-api-type">isaacsim</span>&#x27;] = &#x27;mujoco&#95;warp&#x27;</code></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `robot` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `backend` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `model` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `collision` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `usd` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `rate_hz` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `physics_hz` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `timing` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `max_episode_s` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `velocity_scale` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `base_velocity_scale` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `actions` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `observations` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `reset` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `headless` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `battery_soc_pct` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `battery_discharge_pct_per_h` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `url` — from [`vuer_env.interface.EnvConfig`](api-interface.md#vuer_env.interface--envconfig)
- `token` — from [`vuer_env.interface.EnvConfig`](api-interface.md#vuer_env.interface--envconfig)
- `supervised` — from [`vuer_env.interface.EnvConfig`](api-interface.md#vuer_env.interface--envconfig)
- `connection` — from [`vuer_env.interface.EnvConfig`](api-interface.md#vuer_env.interface--envconfig)

</div>
</section>

<a id="rigs.sim.tabletop--s1tabletopnewton" />

### `S1TabletopNewton`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">rigs.sim.tabletop.S1TabletopNewton</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/sim/tabletop.py#L119">Source ↗</a>
</div>
<pre className="py-api-signature"><code>class S1TabletopNewton(S1Tabletop)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/sim#rigs.sim.tabletop--s1tabletop">S1Tabletop</a></p>
<div className="py-api-description">

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="rigs.sim.tabletop--s1tabletopnewton.simulator" /><code>simulator</code></td><td><code><span className="py-api-type">Literal</span>[&#x27;<span className="py-api-type">mujoco</span>&#x27;, &#x27;<span className="py-api-type">mujoco&#95;warp</span>&#x27;, &#x27;<span className="py-api-type">newton</span>&#x27;, &#x27;<span className="py-api-type">isaacsim</span>&#x27;] = &#x27;newton&#x27;</code></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `robot` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `backend` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `model` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `collision` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `usd` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `rate_hz` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `physics_hz` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `timing` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `max_episode_s` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `velocity_scale` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `base_velocity_scale` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `actions` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `observations` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `reset` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `headless` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `battery_soc_pct` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `battery_discharge_pct_per_h` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `url` — from [`vuer_env.interface.EnvConfig`](api-interface.md#vuer_env.interface--envconfig)
- `token` — from [`vuer_env.interface.EnvConfig`](api-interface.md#vuer_env.interface--envconfig)
- `supervised` — from [`vuer_env.interface.EnvConfig`](api-interface.md#vuer_env.interface--envconfig)
- `connection` — from [`vuer_env.interface.EnvConfig`](api-interface.md#vuer_env.interface--envconfig)

</div>
</section>

<a id="rigs.sim.tabletop--s1tabletopisaac" />

### `S1TabletopIsaac`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">rigs.sim.tabletop.S1TabletopIsaac</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/sim/tabletop.py#L125">Source ↗</a>
</div>
<pre className="py-api-signature"><code>class S1TabletopIsaac(S1Tabletop)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/sim#rigs.sim.tabletop--s1tabletop">S1Tabletop</a></p>
<div className="py-api-description">

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="rigs.sim.tabletop--s1tabletopisaac.simulator" /><code>simulator</code></td><td><code><span className="py-api-type">Literal</span>[&#x27;<span className="py-api-type">mujoco</span>&#x27;, &#x27;<span className="py-api-type">mujoco&#95;warp</span>&#x27;, &#x27;<span className="py-api-type">newton</span>&#x27;, &#x27;<span className="py-api-type">isaacsim</span>&#x27;] = &#x27;isaacsim&#x27;</code></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `robot` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `backend` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `model` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `collision` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `usd` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `rate_hz` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `physics_hz` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `timing` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `max_episode_s` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `velocity_scale` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `base_velocity_scale` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `actions` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `observations` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `reset` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `headless` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `battery_soc_pct` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `battery_discharge_pct_per_h` — from [`rigs.sim.tabletop.S1Tabletop`](api-sim.md#rigs.sim.tabletop--s1tabletop)
- `url` — from [`vuer_env.interface.EnvConfig`](api-interface.md#vuer_env.interface--envconfig)
- `token` — from [`vuer_env.interface.EnvConfig`](api-interface.md#vuer_env.interface--envconfig)
- `supervised` — from [`vuer_env.interface.EnvConfig`](api-interface.md#vuer_env.interface--envconfig)
- `connection` — from [`vuer_env.interface.EnvConfig`](api-interface.md#vuer_env.interface--envconfig)

</div>
</section>

<a id="rigs.sim.tabletop--assets" />

### `ASSETS`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">rigs.sim.tabletop.ASSETS</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/sim/tabletop.py#L29">Source ↗</a>
</div>
<pre className="py-api-signature"><code>ASSETS = Path(&#95;&#95;file&#95;&#95;).parent / &#x27;assets&#x27; / &#x27;s1&#95;tabletop&#x27;</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="rigs.sim.tabletop--mjcf" />

### `MJCF`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">rigs.sim.tabletop.MJCF</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/sim/tabletop.py#L30">Source ↗</a>
</div>
<pre className="py-api-signature"><code>MJCF = ASSETS / &#x27;s1&#95;tabletop.xml&#x27;</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="rigs.sim.tabletop--mjcf_mjfit" />

### `MJCF_MJFIT`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">rigs.sim.tabletop.MJCF&#95;MJFIT</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/sim/tabletop.py#L31">Source ↗</a>
</div>
<pre className="py-api-signature"><code>MJCF&#95;MJFIT = ASSETS / &#x27;s1&#95;tabletop&#95;mjfit.xml&#x27;</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="rigs.sim.tabletop--usd" />

### `USD`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">rigs.sim.tabletop.USD</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/sim/tabletop.py#L32">Source ↗</a>
</div>
<pre className="py-api-signature"><code>USD = ASSETS / &#x27;s1&#95;tabletop.usdc&#x27;</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="rigs.sim.tabletop--cameras" />

### `CAMERAS`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">rigs.sim.tabletop.CAMERAS</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/rigs/src/rigs/sim/tabletop.py#L33">Source ↗</a>
</div>
<pre className="py-api-signature"><code>CAMERAS = ASSETS / &#x27;cameras.parquet&#x27;</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="rigs.sim.tabletop--public-imports" />

### Public imports

These symbols are available from this module. Their definitions are documented in the linked modules.

- [`Camera`](api-interface.md#vuer_env.interface--camera) — `vuer_env.interface.Camera`
- [`EnvConfig`](api-interface.md#vuer_env.interface--envconfig) — `vuer_env.interface.EnvConfig`
- [`Lidar`](api-interface.md#vuer_env.interface--lidar) — `vuer_env.interface.Lidar`
- [`register`](api-registry.md#vuer_env.registry--register) — `vuer_env.registry.register`
<a id="vuer_env.sim" />

## vuer_env.sim

Simulator runtime tooling. Import a backend module to use its optional engine.

<a id="vuer_env.sim--mujococonfig" />

### `MujocoConfig`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.sim.MujocoConfig</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/sim/__init__.py#L13">Source ↗</a>
</div>
<pre className="py-api-signature"><code>class MujocoConfig(EnvConfig)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/interface#vuer_env.interface--envconfig">EnvConfig</a></p>
<div className="py-api-description">

Configuration shared by CPU MuJoCo environments.

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.sim--mujococonfig.backend" /><code>backend</code></td><td><code><span className="py-api-type">Literal</span>[&#x27;<span className="py-api-type">sim</span>&#x27;, &#x27;<span className="py-api-type">robot</span>&#x27;] | <span className="py-api-type">None</span> = &#x27;sim&#x27;</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.sim--mujococonfig.simulator" /><code>simulator</code></td><td><code><span className="py-api-type">Literal</span>[&#x27;<span className="py-api-type">mujoco</span>&#x27;] = &#x27;mujoco&#x27;</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.sim--mujococonfig.rate&#95;hz" /><code>rate&#95;hz</code></td><td><code><span className="py-api-type">float</span> = 250.0</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.sim--mujococonfig.physics&#95;hz" /><code>physics&#95;hz</code></td><td><code><span className="py-api-type">float</span> = 500.0</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.sim--mujococonfig.timing" /><code>timing</code></td><td><code><span className="py-api-type">Literal</span>[&#x27;<span className="py-api-type">fixed&#95;rate</span>&#x27;, &#x27;<span className="py-api-type">free</span>&#x27;, &#x27;<span className="py-api-type">manual</span>&#x27;] = &#x27;free&#x27;</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.sim--mujococonfig.max&#95;episode&#95;s" /><code>max&#95;episode&#95;s</code></td><td><code><span className="py-api-type">float</span> | <span className="py-api-type">None</span> = 20.0</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.sim--mujococonfig.velocity&#95;scale" /><code>velocity&#95;scale</code></td><td><code><span className="py-api-type">float</span> = 1.0</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.sim--mujococonfig.max&#95;velocity" /><code>max&#95;velocity</code></td><td><code><span className="py-api-type">float</span> = 2.0</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.sim--mujococonfig.object&#95;jitter&#95;m" /><code>object&#95;jitter&#95;m</code></td><td><code><span className="py-api-type">float</span> = 0.02</code></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `robot` — from [`vuer_env.interface.EnvConfig`](api-interface.md#vuer_env.interface--envconfig)
- `url` — from [`vuer_env.interface.EnvConfig`](api-interface.md#vuer_env.interface--envconfig)
- `token` — from [`vuer_env.interface.EnvConfig`](api-interface.md#vuer_env.interface--envconfig)
- `supervised` — from [`vuer_env.interface.EnvConfig`](api-interface.md#vuer_env.interface--envconfig)
- `actions` — from [`vuer_env.interface.EnvConfig`](api-interface.md#vuer_env.interface--envconfig)
- `observations` — from [`vuer_env.interface.EnvConfig`](api-interface.md#vuer_env.interface--envconfig)
- `reset` — from [`vuer_env.interface.EnvConfig`](api-interface.md#vuer_env.interface--envconfig)
- `connection` — from [`vuer_env.interface.EnvConfig`](api-interface.md#vuer_env.interface--envconfig)

</div>
</section>
<a id="vuer_env.sim.mujoco" />

## vuer_env.sim.mujoco

MuJoCo CPU runtime for composed simulation models.

<a id="vuer_env.sim.mujoco--render_camera" />

### `render_camera`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.sim.mujoco.render&#95;camera</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/sim/mujoco.py#L27">Source ↗</a>
</div>
<pre className="py-api-signature"><code>render&#95;camera(<span className="py-api-param">renderer</span>, <span className="py-api-param">data</span>, <span className="py-api-param">camera</span>, *, <span className="py-api-param">depth</span>, <span className="py-api-param">scene&#95;option</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

Read RGB and optional metric depth from a MuJoCo renderer.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>renderer</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>data</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>camera</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>depth</code></td><td><code>—</code><br /><span className="py-api-default">keyword-only</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>scene&#95;option</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.sim.mujoco--mujocoenv" />

### `MujocoEnv`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.sim.mujoco.MujocoEnv</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/sim/mujoco.py#L41">Source ↗</a>
</div>
<pre className="py-api-signature"><code>MujocoEnv(<span className="py-api-param">config</span>, *, <span className="py-api-param">spec&#95;mj</span>, <span className="py-api-param">robot</span>, <span className="py-api-param">layout</span>, <span className="py-api-param">joint&#95;velocities</span> = <span className="py-api-default">None</span>, <span className="py-api-param">entry</span> = <span className="py-api-default">None</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/interface#vuer_env.interface--env">Env</a></p>
<div className="py-api-description">

Run a composed MuJoCo model with named joint groups and camera observations.

Supply an `MjSpec` or a zero-argument factory, plus its robot and layout descriptions.
The robot provides its name, groups, named poses, camera aliases, and
`describe()` metadata. The
layout provides object positions keyed by free-joint name prefix, cameras,
and the default video camera. Joint groups provide joint/actuator names and
a `ctrl(target)` conversion into actuator units.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>config</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>spec&#95;mj</code></td><td><code>—</code><br /><span className="py-api-default">keyword-only</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>robot</code></td><td><code>—</code><br /><span className="py-api-default">keyword-only</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>layout</code></td><td><code>—</code><br /><span className="py-api-default">keyword-only</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>joint&#95;velocities</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>entry</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.sim.mujoco--mujocoenv.simulator" /><code>simulator</code></td><td><code>&#x27;mujoco&#x27;</code></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `unwrapped` — from [`vuer_env.interface.Env`](api-interface.md#vuer_env.interface--env)

</div>
</section>

<a id="vuer_env.sim.mujoco--mujocoenv.__init__" />

#### `MujocoEnv.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.sim.mujoco.MujocoEnv.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/sim/mujoco.py#L54">Source ↗</a>
</div>
<pre className="py-api-signature"><code>MujocoEnv.&#95;&#95;init&#95;&#95;(<span className="py-api-param">config</span>, *, <span className="py-api-param">spec&#95;mj</span>, <span className="py-api-param">robot</span>, <span className="py-api-param">layout</span>, <span className="py-api-param">joint&#95;velocities</span> = <span className="py-api-default">None</span>, <span className="py-api-param">entry</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>config</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>spec&#95;mj</code></td><td><code>—</code><br /><span className="py-api-default">keyword-only</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>robot</code></td><td><code>—</code><br /><span className="py-api-default">keyword-only</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>layout</code></td><td><code>—</code><br /><span className="py-api-default">keyword-only</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>joint&#95;velocities</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>entry</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.sim.mujoco--mujocoenv.spec" />

#### `MujocoEnv.spec`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.sim.mujoco.MujocoEnv.spec</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/sim/mujoco.py#L223">Source ↗</a>
</div>
<pre className="py-api-signature"><code>MujocoEnv.spec: <a className="py-api-type" href="/api/interface#vuer_env.interface--envspec">EnvSpec</a></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><a className="py-api-type" href="/api/interface#vuer_env.interface--envspec">EnvSpec</a></code></p>

</div>
</section>

<a id="vuer_env.sim.mujoco--mujocoenv.action_space" />

#### `MujocoEnv.action_space`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.sim.mujoco.MujocoEnv.action&#95;space</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/sim/mujoco.py#L227">Source ↗</a>
</div>
<pre className="py-api-signature"><code>MujocoEnv.action&#95;space: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--dict">Dict</a></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><a className="py-api-type" href="/api/spaces#vuer_env.spaces--dict">Dict</a></code></p>

</div>
</section>

<a id="vuer_env.sim.mujoco--mujocoenv.observation_space" />

#### `MujocoEnv.observation_space`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.sim.mujoco.MujocoEnv.observation&#95;space</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/sim/mujoco.py#L231">Source ↗</a>
</div>
<pre className="py-api-signature"><code>MujocoEnv.observation&#95;space: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--dict">Dict</a></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><a className="py-api-type" href="/api/spaces#vuer_env.spaces--dict">Dict</a></code></p>

</div>
</section>

<a id="vuer_env.sim.mujoco--mujocoenv.reset" />

#### `MujocoEnv.reset`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.sim.mujoco.MujocoEnv.reset</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/sim/mujoco.py#L234">Source ↗</a>
</div>
<pre className="py-api-signature"><code>MujocoEnv.reset(*, <span className="py-api-param">seed</span> = <span className="py-api-default">None</span>, <span className="py-api-param">options</span> = <span className="py-api-default">None</span>)</code></pre>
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

<a id="vuer_env.sim.mujoco--mujocoenv.step" />

#### `MujocoEnv.step`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.sim.mujoco.MujocoEnv.step</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/sim/mujoco.py#L295">Source ↗</a>
</div>
<pre className="py-api-signature"><code>MujocoEnv.step(<span className="py-api-param">action</span>, *, <span className="py-api-param">modes</span> = <span className="py-api-default">None</span>, <span className="py-api-param">dt</span> = <span className="py-api-default">None</span>)</code></pre>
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

<a id="vuer_env.sim.mujoco--mujocoenv.close" />

#### `MujocoEnv.close`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.sim.mujoco.MujocoEnv.close</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/sim/mujoco.py#L341">Source ↗</a>
</div>
<pre className="py-api-signature"><code>MujocoEnv.close() → <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="vuer_env.sim.mujoco--mujocoenv.render" />

#### `MujocoEnv.render`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.sim.mujoco.MujocoEnv.render</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/sim/mujoco.py#L348">Source ↗</a>
</div>
<pre className="py-api-signature"><code>MujocoEnv.render(<span className="py-api-param">camera</span>: <span className="py-api-type">str</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">width</span>: <span className="py-api-type">int</span> = <span className="py-api-default">960</span>, <span className="py-api-param">height</span>: <span className="py-api-type">int</span> = <span className="py-api-default">540</span>) → <span className="py-api-type">np.ndarray</span></code></pre>
<div className="py-api-description">

RGB image of any model camera (default: the layout's video camera).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>camera</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>width</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default"> = 960</span></td><td>—</td></tr>
<tr><td><code>height</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default"> = 540</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">np.ndarray</span></code></p>

</div>
</section>

<a id="vuer_env.sim.mujoco--mujocoenv.pose" />

#### `MujocoEnv.pose`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.sim.mujoco.MujocoEnv.pose</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/sim/mujoco.py#L352">Source ↗</a>
</div>
<pre className="py-api-signature"><code>MujocoEnv.pose(<span className="py-api-param">name</span>: <span className="py-api-type">str</span>) → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">np.ndarray</span>]</code></pre>
<div className="py-api-description">

A named pose of the robot (home, reach, gripper_open, ...), parts filled from home.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>name</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">np.ndarray</span>]</code></p>

</div>
</section>

<a id="vuer_env.sim.mujoco--obs_limit_margin" />

### `OBS_LIMIT_MARGIN`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">vuer&#95;env.sim.mujoco.OBS&#95;LIMIT&#95;MARGIN</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/sim/mujoco.py#L24">Source ↗</a>
</div>
<pre className="py-api-signature"><code>OBS&#95;LIMIT&#95;MARGIN = 0.05</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.sim.mujoco--public-imports" />

### Public imports

These symbols are available from this module. Their definitions are documented in the linked modules.

- [`Env`](api-interface.md#vuer_env.interface--env) — `vuer_env.interface.Env`
- [`EnvSpec`](api-interface.md#vuer_env.interface--envspec) — `vuer_env.interface.EnvSpec`
- [`Box`](api-spaces.md#vuer_env.spaces--box) — `vuer_env.spaces.Box`
- [`Dict`](api-spaces.md#vuer_env.spaces--dict) — `vuer_env.spaces.Dict`
- [`ImageSpace`](api-spaces.md#vuer_env.spaces--imagespace) — `vuer_env.spaces.ImageSpace`
- [`JointSpace`](api-spaces.md#vuer_env.spaces--jointspace) — `vuer_env.spaces.JointSpace`
- [`Rate`](api-timing.md#vuer_env.timing--rate) — `vuer_env.timing.Rate`
