import "../autodoc.css"

# Vectorized envs

VecEnv, SyncVecEnv, SubprocVecEnv and make_vec; the high-level env JointTargetEnv; OptionEnv for variable-length actions; BatchedPerturb for perturbations on batched high-level data.

## API index

| Name | Kind | Defined in |
| --- | --- | --- |
| [`high_level_spaces`](api-vector.md#vuer_env.highlevel--high_level_spaces) | function | `vuer_env.highlevel` |
| [`JointTargetEnv`](api-vector.md#vuer_env.highlevel--jointtargetenv) | class | `vuer_env.highlevel` |
| [`DEFAULT_OBSERVATION_KEYS`](api-vector.md#vuer_env.highlevel--default_observation_keys) | attribute | `vuer_env.highlevel` |
| [`Probe`](api-vector.md#vuer_env.option--probe) | class | `vuer_env.option` |
| [`Option`](api-vector.md#vuer_env.option--option) | class | `vuer_env.option` |
| [`parse_option`](api-vector.md#vuer_env.option--parse_option) | function | `vuer_env.option` |
| [`parse_options`](api-vector.md#vuer_env.option--parse_options) | function | `vuer_env.option` |
| [`wrap_angle`](api-vector.md#vuer_env.option--wrap_angle) | function | `vuer_env.option` |
| [`goto_velocity`](api-vector.md#vuer_env.option--goto_velocity) | function | `vuer_env.option` |
| [`trajectory_motion`](api-vector.md#vuer_env.option--trajectory_motion) | function | `vuer_env.option` |
| [`OptionEnv`](api-vector.md#vuer_env.option--optionenv) | class | `vuer_env.option` |
| [`reason_names`](api-vector.md#vuer_env.option--reason_names) | function | `vuer_env.option` |
| [`KINDS`](api-vector.md#vuer_env.option--kinds) | attribute | `vuer_env.option` |
| [`KIND_CODES`](api-vector.md#vuer_env.option--kind_codes) | attribute | `vuer_env.option` |
| [`CARTESIAN_KINDS`](api-vector.md#vuer_env.option--cartesian_kinds) | attribute | `vuer_env.option` |
| [`BASE_KINDS`](api-vector.md#vuer_env.option--base_kinds) | attribute | `vuer_env.option` |
| [`REASONS`](api-vector.md#vuer_env.option--reasons) | attribute | `vuer_env.option` |
| [`REASON_CODES`](api-vector.md#vuer_env.option--reason_codes) | attribute | `vuer_env.option` |
| [`EVENTS`](api-vector.md#vuer_env.option--events) | attribute | `vuer_env.option` |
| [`GOTO`](api-vector.md#vuer_env.option--goto) | attribute | `vuer_env.option` |
| [`tree_map`](api-vector.md#vuer_env.vector--tree_map) | function | `vuer_env.vector` |
| [`Batched`](api-vector.md#vuer_env.vector--batched) | class | `vuer_env.vector` |
| [`VecEnv`](api-vector.md#vuer_env.vector--vecenv) | class | `vuer_env.vector` |
| [`VecEnvView`](api-vector.md#vuer_env.vector--vecenvview) | class | `vuer_env.vector` |
| [`SyncVecEnv`](api-vector.md#vuer_env.vector--syncvecenv) | class | `vuer_env.vector` |
| [`SubprocVecEnv`](api-vector.md#vuer_env.vector--subprocvecenv) | class | `vuer_env.vector` |
| [`register_vec`](api-vector.md#vuer_env.vector--register_vec) | function | `vuer_env.vector` |
| [`list_vec`](api-vector.md#vuer_env.vector--list_vec) | function | `vuer_env.vector` |
| [`make_vec`](api-vector.md#vuer_env.vector--make_vec) | function | `vuer_env.vector` |
| [`as_warp`](api-vector.md#vuer_env.vector--as_warp) | function | `vuer_env.vector` |
| [`VEC_ENTRY_POINT_GROUP`](api-vector.md#vuer_env.vector--vec_entry_point_group) | attribute | `vuer_env.vector` |
| [`random_seed`](api-vector.md#vuer_env.vector_perturb--random_seed) | function | `vuer_env.vector_perturb` |
| [`episode_seed`](api-vector.md#vuer_env.vector_perturb--episode_seed) | function | `vuer_env.vector_perturb` |
| [`uniform`](api-vector.md#vuer_env.vector_perturb--uniform) | function | `vuer_env.vector_perturb` |
| [`gaussian`](api-vector.md#vuer_env.vector_perturb--gaussian) | function | `vuer_env.vector_perturb` |
| [`perturb_items`](api-vector.md#vuer_env.vector_perturb--perturb_items) | function | `vuer_env.vector_perturb` |
| [`BatchedPerturb`](api-vector.md#vuer_env.vector_perturb--batchedperturb) | class | `vuer_env.vector_perturb` |

<a id="vuer_env.highlevel" />

## vuer_env.highlevel

``JointTargetEnv``: the high-level env that policies train on and deploy to.

A ``JointTargetEnv`` is a controller level (``vuer_env.controller``) over a base
env that takes ``joint_position`` setpoints at its tick rate (250 Hz on the S1).
Its action is one absolute joint position target per part and, optionally, a
base velocity. On each inner tick it does three things:

1. Clip the target of each joint to the joint limits.
2. Move the setpoint of each joint toward the target by at most
   ``max_velocity * tick_s``.
3. Send the setpoints (and the base velocity) to the inner env.

Step 2 keeps each setpoint inside the jump limit of the executor of the base
env (``vuer_env.executor.check_jump``), so the base env accepts every
setpoint. The base env keeps all low-level checks and all low-level safety.

The observation is the high-level part of the inner observation: by default the
keys ``joints``, ``chassis`` and ``time``. Raw sensor data (images, LiDAR,
stamps, body poses) are not in it.

A ``vuer_env.vector.VecEnv`` of the same robot has the same action and
observation spaces with a leading ``num_envs`` axis, and applies the same rule
with batched arithmetic (the parity contract). Outer rates must divide the
inner rate (lockstep): 25, 50, 125 or 250 Hz over 250 Hz.

<a id="vuer_env.highlevel--high_level_spaces" />

### `high_level_spaces`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.highlevel.high&#95;level&#95;spaces</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/highlevel.py#L40">Source ↗</a>
</div>
<pre className="py-api-signature"><code>high&#95;level&#95;spaces(<span className="py-api-param">inner&#95;action&#95;space</span>, <span className="py-api-param">inner&#95;observation&#95;space</span>, <span className="py-api-param">parts</span>: <span className="py-api-type">Sequence</span>[<span className="py-api-type">str</span>], <span className="py-api-param">base&#95;part</span>: <span className="py-api-type">str</span> | <span className="py-api-type">None</span> = <span className="py-api-default">&#x27;chassis&#x27;</span>, <span className="py-api-param">observation&#95;keys</span>: <span className="py-api-type">Sequence</span>[<span className="py-api-type">str</span>] = <span className="py-api-default">DEFAULT&#95;OBSERVATION&#95;KEYS</span>) → <span className="py-api-type">tuple</span>[<a className="py-api-type" href="/api/spaces#vuer_env.spaces--dict">Dict</a>, <a className="py-api-type" href="/api/spaces#vuer_env.spaces--dict">Dict</a>]</code></pre>
<div className="py-api-description">

The action and observation spaces of a ``JointTargetEnv`` over an inner env.

``VecEnv`` implementations call this with the inner spaces of the robot, so
the two kinds of env have equal spaces.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>inner&#95;action&#95;space</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>inner&#95;observation&#95;space</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>parts</code></td><td><code><span className="py-api-type">Sequence</span>[<span className="py-api-type">str</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>base&#95;part</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = &#x27;chassis&#x27;</span></td><td>—</td></tr>
<tr><td><code>observation&#95;keys</code></td><td><code><span className="py-api-type">Sequence</span>[<span className="py-api-type">str</span>]</code><br /><span className="py-api-default"> = DEFAULT&#95;OBSERVATION&#95;KEYS</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">tuple</span>[<a className="py-api-type" href="/api/spaces#vuer_env.spaces--dict">Dict</a>, <a className="py-api-type" href="/api/spaces#vuer_env.spaces--dict">Dict</a>]</code></p>

</div>
</section>

<a id="vuer_env.highlevel--jointtargetenv" />

### `JointTargetEnv`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.highlevel.JointTargetEnv</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/highlevel.py#L65">Source ↗</a>
</div>
<pre className="py-api-signature"><code>JointTargetEnv(<span className="py-api-param">env</span> = <span className="py-api-default">None</span>, *, <span className="py-api-param">max&#95;velocity</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Sequence</span>[<span className="py-api-type">float</span>]], <span className="py-api-param">rate&#95;hz</span>: <span className="py-api-type">float</span> = <span className="py-api-default">50.0</span>, <span className="py-api-param">base&#95;part</span>: <span className="py-api-type">str</span> | <span className="py-api-type">None</span> = <span className="py-api-default">&#x27;chassis&#x27;</span>, <span className="py-api-param">observation&#95;keys</span>: <span className="py-api-type">Sequence</span>[<span className="py-api-type">str</span>] = <span className="py-api-default">DEFAULT&#95;OBSERVATION&#95;KEYS</span>, <span className="py-api-param">joint&#95;mode</span>: <span className="py-api-type">str</span> = <span className="py-api-default">&#x27;joint&#95;position&#x27;</span>, <span className="py-api-param">inner</span> = <span className="py-api-default">None</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/controllers#vuer_env.controller--controllerenv">ControllerEnv</a></p>
<div className="py-api-description">

Absolute joint targets per part (+ base velocity) at ``rate_hz`` over a fast joint env.

``max_velocity`` gives the velocity limit (rad/s) of each joint, per part.
The parts in it are the joint parts of the action; their position bounds
come from the inner action space. ``base_part`` (default ``"chassis"``) is
passed through when the inner action space has it. Targets outside the
joint limits are clipped, not rejected.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>max&#95;velocity</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Sequence</span>[<span className="py-api-type">float</span>]]</code><br /><span className="py-api-default">keyword-only</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>rate&#95;hz</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = 50.0</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>base&#95;part</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = &#x27;chassis&#x27;</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>observation&#95;keys</code></td><td><code><span className="py-api-type">Sequence</span>[<span className="py-api-type">str</span>]</code><br /><span className="py-api-default"> = DEFAULT&#95;OBSERVATION&#95;KEYS</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>joint&#95;mode</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default"> = &#x27;joint&#95;position&#x27;</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>inner</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `reset` — from [`vuer_env.controller.ControllerEnv`](api-controllers.md#vuer_env.controller--controllerenv)
- `step` — from [`vuer_env.controller.ControllerEnv`](api-controllers.md#vuer_env.controller--controllerenv)
- `close` — from [`vuer_env.controller.ControllerEnv`](api-controllers.md#vuer_env.controller--controllerenv)
- `on_command` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `initial_command` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `safe_command` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `inner` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `spec` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `level` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `command` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `ticks_since_command` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `env` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `unwrapped` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `layers` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `levels` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)

</div>
</section>

<a id="vuer_env.highlevel--jointtargetenv.__init__" />

#### `JointTargetEnv.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.highlevel.JointTargetEnv.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/highlevel.py#L75">Source ↗</a>
</div>
<pre className="py-api-signature"><code>JointTargetEnv.&#95;&#95;init&#95;&#95;(<span className="py-api-param">env</span> = <span className="py-api-default">None</span>, *, <span className="py-api-param">max&#95;velocity</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Sequence</span>[<span className="py-api-type">float</span>]], <span className="py-api-param">rate&#95;hz</span>: <span className="py-api-type">float</span> = <span className="py-api-default">50.0</span>, <span className="py-api-param">base&#95;part</span>: <span className="py-api-type">str</span> | <span className="py-api-type">None</span> = <span className="py-api-default">&#x27;chassis&#x27;</span>, <span className="py-api-param">observation&#95;keys</span>: <span className="py-api-type">Sequence</span>[<span className="py-api-type">str</span>] = <span className="py-api-default">DEFAULT&#95;OBSERVATION&#95;KEYS</span>, <span className="py-api-param">joint&#95;mode</span>: <span className="py-api-type">str</span> = <span className="py-api-default">&#x27;joint&#95;position&#x27;</span>, <span className="py-api-param">inner</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>max&#95;velocity</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Sequence</span>[<span className="py-api-type">float</span>]]</code><br /><span className="py-api-default">keyword-only</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>rate&#95;hz</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = 50.0</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>base&#95;part</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = &#x27;chassis&#x27;</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>observation&#95;keys</code></td><td><code><span className="py-api-type">Sequence</span>[<span className="py-api-type">str</span>]</code><br /><span className="py-api-default"> = DEFAULT&#95;OBSERVATION&#95;KEYS</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>joint&#95;mode</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default"> = &#x27;joint&#95;position&#x27;</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>inner</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.highlevel--jointtargetenv.action_space" />

#### `JointTargetEnv.action_space`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.highlevel.JointTargetEnv.action&#95;space</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/highlevel.py#L115">Source ↗</a>
</div>
<pre className="py-api-signature"><code>JointTargetEnv.action&#95;space: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--dict">Dict</a></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><a className="py-api-type" href="/api/spaces#vuer_env.spaces--dict">Dict</a></code></p>

</div>
</section>

<a id="vuer_env.highlevel--jointtargetenv.observation_space" />

#### `JointTargetEnv.observation_space`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.highlevel.JointTargetEnv.observation&#95;space</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/highlevel.py#L119">Source ↗</a>
</div>
<pre className="py-api-signature"><code>JointTargetEnv.observation&#95;space: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--dict">Dict</a></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><a className="py-api-type" href="/api/spaces#vuer_env.spaces--dict">Dict</a></code></p>

</div>
</section>

<a id="vuer_env.highlevel--jointtargetenv.on_reset" />

#### `JointTargetEnv.on_reset`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.highlevel.JointTargetEnv.on&#95;reset</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/highlevel.py#L124">Source ↗</a>
</div>
<pre className="py-api-signature"><code>JointTargetEnv.on&#95;reset(<span className="py-api-param">inner&#95;obs</span>, <span className="py-api-param">info</span>) → <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

Start the setpoints at the commanded targets of the inner env (else measured).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>inner&#95;obs</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>info</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="vuer_env.highlevel--jointtargetenv.control" />

#### `JointTargetEnv.control`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.highlevel.JointTargetEnv.control</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/highlevel.py#L136">Source ↗</a>
</div>
<pre className="py-api-signature"><code>JointTargetEnv.control(<span className="py-api-param">command</span>, <span className="py-api-param">inner&#95;obs</span>) → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>command</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>inner&#95;obs</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></p>

</div>
</section>

<a id="vuer_env.highlevel--jointtargetenv.observe" />

#### `JointTargetEnv.observe`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.highlevel.JointTargetEnv.observe</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/highlevel.py#L147">Source ↗</a>
</div>
<pre className="py-api-signature"><code>JointTargetEnv.observe(<span className="py-api-param">inner&#95;obs</span>, <span className="py-api-param">window</span>) → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>inner&#95;obs</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>window</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></p>

</div>
</section>

<a id="vuer_env.highlevel--jointtargetenv.tick" />

#### `JointTargetEnv.tick`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.highlevel.JointTargetEnv.tick</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/highlevel.py#L173">Source ↗</a>
</div>
<pre className="py-api-signature"><code>JointTargetEnv.tick()</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.highlevel--default_observation_keys" />

### `DEFAULT_OBSERVATION_KEYS`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">vuer&#95;env.highlevel.DEFAULT&#95;OBSERVATION&#95;KEYS</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/highlevel.py#L37">Source ↗</a>
</div>
<pre className="py-api-signature"><code>DEFAULT&#95;OBSERVATION&#95;KEYS = (&#x27;joints&#x27;, &#x27;chassis&#x27;, &#x27;time&#x27;)</code></pre>
<div className="py-api-description">

</div>
</section>
<a id="vuer_env.option" />

## vuer_env.option

``OptionEnv``: high-level actions of variable length (options).

One ``step`` sends one option, or a list of options for different body groups
(composition). Each option runs on the 250 Hz ticks of the inner env and ends
at the first of these conditions (checked after each tick, in this order):

1. ``done`` / ``reached`` / ``unreachable``: the option is complete, or its
   Cartesian goal has no solution (see the kinds below);
2. an event of ``until``: ``contact``, ``force``, ``reached``;
3. ``limit``: ``max_steps`` high-level periods or ``max_s`` seconds of env time;
4. ``truncated``: the episode time limit of the inner env.

A new option on a group that a running option uses ends the running option
with ``replaced``.

**Body groups.** ``base`` (the chassis), ``head``, ``torso``, ``arm_left``,
``arm_right`` (the joint parts of the env). Each option uses some groups; the
options of one step must use different groups. Options on other groups
continue between steps.

Option kinds (``action["kind"]``):

* ``joint_target``: absolute joint targets per part (+ optional ``chassis``
  base velocity). Done when every joint is within ``tolerance`` (rad) of its
  target and slower than ``settle_velocity`` (rad/s). Groups: the named parts
  (+ ``base`` with ``chassis``).
* ``joint_trajectory``: ``{"t": [s...], "q": {part: [[...], ...]}}`` (cubic, as
  ``vuer_env.executor.CubicTrajectory``); parts not in ``q`` hold. Done when the
  trajectory is at its end and the setpoints are at the last knot.
* ``base_velocity``: ``chassis`` = ``[vx, vy, wz]`` in ``base_link``. Never done;
  only an event or the limit ends it.
* ``base_waypoints``: ``waypoints`` = ``[[x, y, yaw], ...]`` (or
  ``{"pose", "mode", "goal_tolerance", "yaw_tolerance", "stop"}`` per waypoint)
  in ``frame="odom"``; ``mode`` = ``holonomic`` | ``heading`` (as studio
  navigation); ``stop=False`` passes through a waypoint. The controller is
  ``vuer_env.base_route.GoToPose`` (the studio fallback controller) on the
  odometry pose. Ends with ``reached`` after the last waypoint.
  ``info["options"]["base"]["waypoint"]`` is the current waypoint index.
* ``base_goto``: ``goal`` = ``[x, y, yaw]``: a ``base_waypoints`` of one waypoint
  (the same code). Both stop on a contact of the chassis with any body by
  default (``until={"contact": [["chassis_base", "*"]]}``) when the env has a
  probe. There is no obstacle avoidance (that is the LiDAR navigation).
* ``head_look_at``: ``target`` = ``[x, y, z]`` in ``frame`` (``odom`` or
  ``base``): the head camera optical axis points at the target and follows it
  while the base moves. Ends with ``reached`` (angle &lt; ``tolerance``) or
  ``unreachable`` (out of the head range: the head saturates at the limits).
  ``hold=True``: it never ends by itself; it keeps aiming until another head
  option (or a joint option on ``head``) replaces it, also across steps.
* ``head_goto``: ``quaternion`` = ``[qx, qy, qz, qw]`` of the optical frame in
  ``frame``. The 2-DoF head aligns the optical axis; ``residual_rad`` in the
  status is the rotation that it cannot make.
* ``ee_goto``: ``arm_left`` / ``arm_right`` = a pose ``[x, y, z, qx, qy, qz, qw]``
  (or ``[x, y, z]``, position only) of the tool site in ``frame``.
  ``position_tolerance`` (m), ``orientation_tolerance`` (rad), ``duration`` (s)
  or ``speed`` (m/s); ``allow=["torso"]`` lets the IK move the torso.
* ``ee_waypoints``: per arm a list of poses or ``&#123;"pose", "position_tolerance",
  "orientation_tolerance", "duration", "speed", "stop"&#125;``. Ends with
  ``reached`` after the last waypoint of each arm, or ``unreachable``.

The Cartesian kinds (``base_*`` except ``base_velocity``, ``head_*``, ``ee_*``)
call the ``controller`` (``vuer_env.cartesian.CartesianController``) once per
high-level period. The controller gives a chunk of joint knots and base
velocities; the env runs it as a cubic path from the current setpoints, then
plans again. The default controller (``BaseRouteController``) does only the
base kinds; ``rigs.sim.highlevel.make_option_env(controller="ik")`` gives the
S1 IK controller.

An action without ``kind`` is a v1 action: ``joint_target`` with ``max_steps=1``
and ``stop_when_done=False`` (exactly one 50 Hz period); it uses the ``base``
group, and an omitted chassis keeps its last velocity.

The joint setpoints move toward the targets by at most ``max_velocity * tick_s``
per tick (as ``JointTargetEnv``), so the executor of the inner env accepts every
setpoint. A group without a running option holds: the setpoints stay, the base
velocity is zero.

``return_on``: ``"option"`` (default; also ``"any"``) returns when an option of
the step ends; ``"all"`` when all options end; ``"ticks"`` after ``ticks`` inner
ticks (default one period) whether the options ended or not. Options with
``hold=True`` do not count: when only they run, the step returns after one
period. In ``"ticks"`` mode a new action is read only when ``info["ready"]`` was
true (no option runs, ``hold`` options excepted); else it is ignored and the
running options continue. This is the rule of the ``VecEnv``
(``rigs.sim.warp_option_vec``).

Events need a ``probe`` that reads the simulator (``rigs.sim.option_probe``):
``contact(pairs)``, ``effort(part)``, ``body_position(name)``. ``contact`` is
simulation only until the S1 has a contact source.

``info["option"]`` = ``{"kind", "reason", "ticks", "elapsed_s"}`` of the first
option of the action; ``reason`` is ``"done"``, ``"reached"``, ``"unreachable"``,
``"event:contact"``, ``"event:force"``, ``"event:reached"``, ``"limit"``,
``"truncated"`` or ``"replaced"`` (empty while it runs). ``info["options"]``
gives the same record per group (with ``waypoint`` and ``status`` for the
Cartesian kinds).

``observer`` (optional) adds keys to the observation: ``rigs.cartesian.
CartesianObserver`` adds ``ee`` and ``head`` (FK poses).

<a id="vuer_env.option--probe" />

### `Probe`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.option.Probe</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/option.py#L172">Source ↗</a>
</div>
<pre className="py-api-signature"><code>class Probe(Protocol)</code></pre>
<p className="py-api-meta">Bases: <span className="py-api-type">Protocol</span></p>
<div className="py-api-description">

What events read from the simulator (or the robot).

</div>
</section>

<a id="vuer_env.option--probe.contact" />

#### `Probe.contact`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.option.Probe.contact</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/option.py#L175">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Probe.contact(<span className="py-api-param">pairs</span>: <span className="py-api-type">Sequence</span>[<span className="py-api-type">tuple</span>[<span className="py-api-type">str</span>, <span className="py-api-type">str</span>]]) → <span className="py-api-type">bool</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>pairs</code></td><td><code><span className="py-api-type">Sequence</span>[<span className="py-api-type">tuple</span>[<span className="py-api-type">str</span>, <span className="py-api-type">str</span>]]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">bool</span></code></p>

</div>
</section>

<a id="vuer_env.option--probe.effort" />

#### `Probe.effort`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.option.Probe.effort</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/option.py#L177">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Probe.effort(<span className="py-api-param">part</span>: <span className="py-api-type">str</span>) → <span className="py-api-type">np.ndarray</span></code></pre>
<div className="py-api-description">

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

<a id="vuer_env.option--probe.body_position" />

#### `Probe.body_position`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.option.Probe.body&#95;position</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/option.py#L179">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Probe.body&#95;position(<span className="py-api-param">name</span>: <span className="py-api-type">str</span>) → <span className="py-api-type">np.ndarray</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>name</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">np.ndarray</span></code></p>

</div>
</section>

<a id="vuer_env.option--option" />

### `Option`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">dataclass</span>
<code className="py-api-name">vuer&#95;env.option.Option</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/option.py#L183">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Option(<span className="py-api-param">kind</span>: <span className="py-api-type">str</span> = <span className="py-api-default">&#x27;joint&#95;target&#x27;</span>, <span className="py-api-param">targets</span>: <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">np.ndarray</span>] = <span className="py-api-default">field(default&#95;factory=dict)</span>, <span className="py-api-param">chassis</span>: <span className="py-api-type">np.ndarray</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">goal</span>: <span className="py-api-type">np.ndarray</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">trajectory</span>: <span className="py-api-type">dict</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">cartesian</span>: <span className="py-api-type">Any</span> = <span className="py-api-default">None</span>, <span className="py-api-param">contact</span>: <span className="py-api-type">tuple</span>[<span className="py-api-type">tuple</span>[<span className="py-api-type">str</span>, <span className="py-api-type">str</span>], ...] = <span className="py-api-default">()</span>, <span className="py-api-param">default&#95;contact</span>: <span className="py-api-type">bool</span> = <span className="py-api-default">False</span>, <span className="py-api-param">force</span>: <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">float</span>] = <span className="py-api-default">field(default&#95;factory=dict)</span>, <span className="py-api-param">reached</span>: <span className="py-api-type">dict</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">max&#95;steps</span>: <span className="py-api-type">int</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">max&#95;s</span>: <span className="py-api-type">float</span> | <span className="py-api-type">None</span> = <span className="py-api-default">DEFAULT&#95;MAX&#95;S</span>, <span className="py-api-param">tolerance</span>: <span className="py-api-type">float</span> = <span className="py-api-default">DEFAULT&#95;TOLERANCE</span>, <span className="py-api-param">settle&#95;velocity</span>: <span className="py-api-type">float</span> = <span className="py-api-default">DEFAULT&#95;SETTLE&#95;VELOCITY</span>, <span className="py-api-param">goal&#95;tolerance</span>: <span className="py-api-type">float</span> = <span className="py-api-default">DEFAULT&#95;GOAL&#95;TOLERANCE</span>, <span className="py-api-param">yaw&#95;tolerance</span>: <span className="py-api-type">float</span> = <span className="py-api-default">DEFAULT&#95;YAW&#95;TOLERANCE</span>, <span className="py-api-param">stop&#95;when&#95;done</span>: <span className="py-api-type">bool</span> = <span className="py-api-default">True</span>, <span className="py-api-param">keep&#95;base</span>: <span className="py-api-type">bool</span> = <span className="py-api-default">False</span>, <span className="py-api-param">hold</span>: <span className="py-api-type">bool</span> = <span className="py-api-default">False</span>, <span className="py-api-param">groups</span>: <span className="py-api-type">tuple</span>[<span className="py-api-type">str</span>, ...] = <span className="py-api-default">()</span>)</code></pre>
<div className="py-api-description">

One parsed option; see the module docstring.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>kind</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default"> = &#x27;joint&#95;target&#x27;</span></td><td>—</td></tr>
<tr><td><code>targets</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">np.ndarray</span>]</code><br /><span className="py-api-default"> = field(default&#95;factory=dict)</span></td><td>—</td></tr>
<tr><td><code>chassis</code></td><td><code><span className="py-api-type">np.ndarray</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>goal</code></td><td><code><span className="py-api-type">np.ndarray</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>trajectory</code></td><td><code><span className="py-api-type">dict</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>cartesian</code></td><td><code><span className="py-api-type">Any</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>contact</code></td><td><code><span className="py-api-type">tuple</span>[<span className="py-api-type">tuple</span>[<span className="py-api-type">str</span>, <span className="py-api-type">str</span>], ...]</code><br /><span className="py-api-default"> = ()</span></td><td>—</td></tr>
<tr><td><code>default&#95;contact</code></td><td><code><span className="py-api-type">bool</span></code><br /><span className="py-api-default"> = False</span></td><td>—</td></tr>
<tr><td><code>force</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">float</span>]</code><br /><span className="py-api-default"> = field(default&#95;factory=dict)</span></td><td>—</td></tr>
<tr><td><code>reached</code></td><td><code><span className="py-api-type">dict</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>max&#95;steps</code></td><td><code><span className="py-api-type">int</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>max&#95;s</code></td><td><code><span className="py-api-type">float</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = DEFAULT&#95;MAX&#95;S</span></td><td>—</td></tr>
<tr><td><code>tolerance</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = DEFAULT&#95;TOLERANCE</span></td><td>—</td></tr>
<tr><td><code>settle&#95;velocity</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = DEFAULT&#95;SETTLE&#95;VELOCITY</span></td><td>—</td></tr>
<tr><td><code>goal&#95;tolerance</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = DEFAULT&#95;GOAL&#95;TOLERANCE</span></td><td>—</td></tr>
<tr><td><code>yaw&#95;tolerance</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = DEFAULT&#95;YAW&#95;TOLERANCE</span></td><td>—</td></tr>
<tr><td><code>stop&#95;when&#95;done</code></td><td><code><span className="py-api-type">bool</span></code><br /><span className="py-api-default"> = True</span></td><td>—</td></tr>
<tr><td><code>keep&#95;base</code></td><td><code><span className="py-api-type">bool</span></code><br /><span className="py-api-default"> = False</span></td><td>—</td></tr>
<tr><td><code>hold</code></td><td><code><span className="py-api-type">bool</span></code><br /><span className="py-api-default"> = False</span></td><td>—</td></tr>
<tr><td><code>groups</code></td><td><code><span className="py-api-type">tuple</span>[<span className="py-api-type">str</span>, ...]</code><br /><span className="py-api-default"> = ()</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.option--option.kind" /><code>kind</code></td><td><code><span className="py-api-type">str</span> = &#x27;joint&#95;target&#x27;</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.option--option.targets" /><code>targets</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">np.ndarray</span>] = field(default&#95;factory=dict)</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.option--option.chassis" /><code>chassis</code></td><td><code><span className="py-api-type">np.ndarray</span> | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.option--option.goal" /><code>goal</code></td><td><code><span className="py-api-type">np.ndarray</span> | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.option--option.trajectory" /><code>trajectory</code></td><td><code><span className="py-api-type">dict</span> | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.option--option.cartesian" /><code>cartesian</code></td><td><code><span className="py-api-type">Any</span> = None</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.option--option.contact" /><code>contact</code></td><td><code><span className="py-api-type">tuple</span>[<span className="py-api-type">tuple</span>[<span className="py-api-type">str</span>, <span className="py-api-type">str</span>], ...] = ()</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.option--option.default&#95;contact" /><code>default&#95;contact</code></td><td><code><span className="py-api-type">bool</span> = False</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.option--option.force" /><code>force</code></td><td><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">float</span>] = field(default&#95;factory=dict)</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.option--option.reached" /><code>reached</code></td><td><code><span className="py-api-type">dict</span> | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.option--option.max&#95;steps" /><code>max&#95;steps</code></td><td><code><span className="py-api-type">int</span> | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.option--option.max&#95;s" /><code>max&#95;s</code></td><td><code><span className="py-api-type">float</span> | <span className="py-api-type">None</span> = DEFAULT&#95;MAX&#95;S</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.option--option.tolerance" /><code>tolerance</code></td><td><code><span className="py-api-type">float</span> = DEFAULT&#95;TOLERANCE</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.option--option.settle&#95;velocity" /><code>settle&#95;velocity</code></td><td><code><span className="py-api-type">float</span> = DEFAULT&#95;SETTLE&#95;VELOCITY</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.option--option.goal&#95;tolerance" /><code>goal&#95;tolerance</code></td><td><code><span className="py-api-type">float</span> = DEFAULT&#95;GOAL&#95;TOLERANCE</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.option--option.yaw&#95;tolerance" /><code>yaw&#95;tolerance</code></td><td><code><span className="py-api-type">float</span> = DEFAULT&#95;YAW&#95;TOLERANCE</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.option--option.stop&#95;when&#95;done" /><code>stop&#95;when&#95;done</code></td><td><code><span className="py-api-type">bool</span> = True</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.option--option.keep&#95;base" /><code>keep&#95;base</code></td><td><code><span className="py-api-type">bool</span> = False</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.option--option.hold" /><code>hold</code></td><td><code><span className="py-api-type">bool</span> = False</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.option--option.groups" /><code>groups</code></td><td><code><span className="py-api-type">tuple</span>[<span className="py-api-type">str</span>, ...] = ()</code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.option--option.max_ticks" />

#### `Option.max_ticks`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.option.Option.max&#95;ticks</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/option.py#L207">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Option.max&#95;ticks(<span className="py-api-param">ticks&#95;per&#95;step</span>: <span className="py-api-type">int</span>, <span className="py-api-param">tick&#95;s</span>: <span className="py-api-type">float</span>) → <span className="py-api-type">int</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>ticks&#95;per&#95;step</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>tick&#95;s</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">int</span></code></p>

</div>
</section>

<a id="vuer_env.option--parse_option" />

### `parse_option`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.option.parse&#95;option</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/option.py#L216">Source ↗</a>
</div>
<pre className="py-api-signature"><code>parse&#95;option(<span className="py-api-param">action</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>], <span className="py-api-param">joint&#95;parts</span>: <span className="py-api-type">Sequence</span>[<span className="py-api-type">str</span>], <span className="py-api-param">base&#95;part</span>: <span className="py-api-type">str</span> | <span className="py-api-type">None</span> = <span className="py-api-default">&#x27;chassis&#x27;</span>) → <a className="py-api-type" href="/api/vector#vuer_env.option--option">Option</a></code></pre>
<div className="py-api-description">

An ``Option`` from an action dict (a v1 action without ``kind`` too).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>action</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>joint&#95;parts</code></td><td><code><span className="py-api-type">Sequence</span>[<span className="py-api-type">str</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>base&#95;part</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = &#x27;chassis&#x27;</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><a className="py-api-type" href="/api/vector#vuer_env.option--option">Option</a></code></p>

</div>
</section>

<a id="vuer_env.option--parse_options" />

### `parse_options`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.option.parse&#95;options</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/option.py#L317">Source ↗</a>
</div>
<pre className="py-api-signature"><code>parse&#95;options(<span className="py-api-param">action</span>, <span className="py-api-param">joint&#95;parts</span>: <span className="py-api-type">Sequence</span>[<span className="py-api-type">str</span>], <span className="py-api-param">base&#95;part</span>: <span className="py-api-type">str</span> | <span className="py-api-type">None</span> = <span className="py-api-default">&#x27;chassis&#x27;</span>) → <span className="py-api-type">list</span>[<a className="py-api-type" href="/api/vector#vuer_env.option--option">Option</a>]</code></pre>
<div className="py-api-description">

The options of one step: a dict (one option) or a list of option dicts.

The options of a list must use different body groups.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>action</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>joint&#95;parts</code></td><td><code><span className="py-api-type">Sequence</span>[<span className="py-api-type">str</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>base&#95;part</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = &#x27;chassis&#x27;</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">list</span>[<a className="py-api-type" href="/api/vector#vuer_env.option--option">Option</a>]</code></p>

</div>
</section>

<a id="vuer_env.option--wrap_angle" />

### `wrap_angle`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.option.wrap&#95;angle</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/option.py#L340">Source ↗</a>
</div>
<pre className="py-api-signature"><code>wrap&#95;angle(<span className="py-api-param">angle</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>angle</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.option--goto_velocity" />

### `goto_velocity`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.option.goto&#95;velocity</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/option.py#L344">Source ↗</a>
</div>
<pre className="py-api-signature"><code>goto&#95;velocity(<span className="py-api-param">pose</span>, <span className="py-api-param">goal</span>) → <span className="py-api-type">np.ndarray</span></code></pre>
<div className="py-api-description">

Base-frame velocity of the straight move of the VecEnv ``base_goto`` (``GOTO``).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>pose</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>goal</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">np.ndarray</span></code></p>

</div>
</section>

<a id="vuer_env.option--trajectory_motion" />

### `trajectory_motion`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.option.trajectory&#95;motion</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/option.py#L358">Source ↗</a>
</div>
<pre className="py-api-signature"><code>trajectory&#95;motion(<span className="py-api-param">option</span>: <a className="py-api-type" href="/api/vector#vuer_env.option--option">Option</a>, <span className="py-api-param">setpoint</span>: <span className="py-api-type">np.ndarray</span>, <span className="py-api-param">slices</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">slice</span>])</code></pre>
<div className="py-api-description">

The ``CubicTrajectory`` of a ``joint_trajectory`` option over the full joint vector.

Joints of parts that the option does not name hold their setpoint.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>option</code></td><td><code><a className="py-api-type" href="/api/vector#vuer_env.option--option">Option</a></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>setpoint</code></td><td><code><span className="py-api-type">np.ndarray</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>slices</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">slice</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.option--optionenv" />

### `OptionEnv`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.option.OptionEnv</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/option.py#L402">Source ↗</a>
</div>
<pre className="py-api-signature"><code>OptionEnv(<span className="py-api-param">env</span> = <span className="py-api-default">None</span>, *, <span className="py-api-param">max&#95;velocity</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Sequence</span>[<span className="py-api-type">float</span>]], <span className="py-api-param">rate&#95;hz</span>: <span className="py-api-type">float</span> = <span className="py-api-default">50.0</span>, <span className="py-api-param">probe</span>: <a className="py-api-type" href="/api/vector#vuer_env.option--probe">Probe</a> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">return&#95;on</span>: <span className="py-api-type">str</span> = <span className="py-api-default">&#x27;option&#x27;</span>, <span className="py-api-param">ticks</span>: <span className="py-api-type">int</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">controller</span> = <span className="py-api-default">None</span>, <span className="py-api-param">observer</span> = <span className="py-api-default">None</span>, <span className="py-api-param">&#42;&#42;options</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/vector#vuer_env.highlevel--jointtargetenv">JointTargetEnv</a></p>
<div className="py-api-description">

Options (variable-length high-level actions) over a fast joint env; see the module.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>max&#95;velocity</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Sequence</span>[<span className="py-api-type">float</span>]]</code><br /><span className="py-api-default">keyword-only</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>rate&#95;hz</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = 50.0</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>probe</code></td><td><code><a className="py-api-type" href="/api/vector#vuer_env.option--probe">Probe</a> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>return&#95;on</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default"> = &#x27;option&#x27;</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>ticks</code></td><td><code><span className="py-api-type">int</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>controller</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>observer</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>&#42;&#42;options</code></td><td><code>—</code><br /><span className="py-api-default">variadic</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `action_space` — from [`vuer_env.highlevel.JointTargetEnv`](api-vector.md#vuer_env.highlevel--jointtargetenv)
- `observation_space` — from [`vuer_env.highlevel.JointTargetEnv`](api-vector.md#vuer_env.highlevel--jointtargetenv)
- `control` — from [`vuer_env.highlevel.JointTargetEnv`](api-vector.md#vuer_env.highlevel--jointtargetenv)
- `tick` — from [`vuer_env.highlevel.JointTargetEnv`](api-vector.md#vuer_env.highlevel--jointtargetenv)
- `reset` — from [`vuer_env.controller.ControllerEnv`](api-controllers.md#vuer_env.controller--controllerenv)
- `close` — from [`vuer_env.controller.ControllerEnv`](api-controllers.md#vuer_env.controller--controllerenv)
- `on_command` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `initial_command` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `safe_command` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `inner` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `spec` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `level` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `command` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `ticks_since_command` — from [`vuer_env.controller._ControllerLogic`](api-controllers.md#vuer_env.controller--_controllerlogic)
- `env` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `unwrapped` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `layers` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)
- `levels` — from [`vuer_env.wrappers.Layer`](api-wrappers.md#vuer_env.wrappers--layer)

</div>
</section>

<a id="vuer_env.option--optionenv.__init__" />

#### `OptionEnv.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.option.OptionEnv.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/option.py#L405">Source ↗</a>
</div>
<pre className="py-api-signature"><code>OptionEnv.&#95;&#95;init&#95;&#95;(<span className="py-api-param">env</span> = <span className="py-api-default">None</span>, *, <span className="py-api-param">max&#95;velocity</span>: <span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Sequence</span>[<span className="py-api-type">float</span>]], <span className="py-api-param">rate&#95;hz</span>: <span className="py-api-type">float</span> = <span className="py-api-default">50.0</span>, <span className="py-api-param">probe</span>: <a className="py-api-type" href="/api/vector#vuer_env.option--probe">Probe</a> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">return&#95;on</span>: <span className="py-api-type">str</span> = <span className="py-api-default">&#x27;option&#x27;</span>, <span className="py-api-param">ticks</span>: <span className="py-api-type">int</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">controller</span> = <span className="py-api-default">None</span>, <span className="py-api-param">observer</span> = <span className="py-api-default">None</span>, <span className="py-api-param">&#42;&#42;options</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
<tr><td><code>max&#95;velocity</code></td><td><code><span className="py-api-type">Mapping</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Sequence</span>[<span className="py-api-type">float</span>]]</code><br /><span className="py-api-default">keyword-only</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>rate&#95;hz</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default"> = 50.0</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>probe</code></td><td><code><a className="py-api-type" href="/api/vector#vuer_env.option--probe">Probe</a> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>return&#95;on</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default"> = &#x27;option&#x27;</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>ticks</code></td><td><code><span className="py-api-type">int</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>controller</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>observer</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>&#42;&#42;options</code></td><td><code>—</code><br /><span className="py-api-default">variadic</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.option--optionenv.active" />

#### `OptionEnv.active`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.option.OptionEnv.active</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/option.py#L457">Source ↗</a>
</div>
<pre className="py-api-signature"><code>OptionEnv.active: <span className="py-api-type">bool</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><span className="py-api-type">bool</span></code></p>

</div>
</section>

<a id="vuer_env.option--optionenv.reason" />

#### `OptionEnv.reason`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.option.OptionEnv.reason</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/option.py#L461">Source ↗</a>
</div>
<pre className="py-api-signature"><code>OptionEnv.reason: <span className="py-api-type">str</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><span className="py-api-type">str</span></code></p>

</div>
</section>

<a id="vuer_env.option--optionenv.option_ticks" />

#### `OptionEnv.option_ticks`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.option.OptionEnv.option&#95;ticks</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/option.py#L465">Source ↗</a>
</div>
<pre className="py-api-signature"><code>OptionEnv.option&#95;ticks: <span className="py-api-type">int</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><span className="py-api-type">int</span></code></p>

</div>
</section>

<a id="vuer_env.option--optionenv.on_reset" />

#### `OptionEnv.on_reset`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.option.OptionEnv.on&#95;reset</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/option.py#L482">Source ↗</a>
</div>
<pre className="py-api-signature"><code>OptionEnv.on&#95;reset(<span className="py-api-param">inner&#95;obs</span>, <span className="py-api-param">info</span>) → <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>inner&#95;obs</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>info</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="vuer_env.option--optionenv.observe" />

#### `OptionEnv.observe`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.option.OptionEnv.observe</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/option.py#L487">Source ↗</a>
</div>
<pre className="py-api-signature"><code>OptionEnv.observe(<span className="py-api-param">inner&#95;obs</span>, <span className="py-api-param">window</span>) → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>inner&#95;obs</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>window</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></p>

</div>
</section>

<a id="vuer_env.option--optionenv.step" />

#### `OptionEnv.step`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.option.OptionEnv.step</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/option.py#L495">Source ↗</a>
</div>
<pre className="py-api-signature"><code>OptionEnv.step(<span className="py-api-param">action</span>, *, <span className="py-api-param">modes</span> = <span className="py-api-default">None</span>, <span className="py-api-param">dt</span> = <span className="py-api-default">None</span>)</code></pre>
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

<a id="vuer_env.option--reason_names" />

### `reason_names`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.option.reason&#95;names</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/option.py#L763">Source ↗</a>
</div>
<pre className="py-api-signature"><code>reason&#95;names(<span className="py-api-param">codes</span>) → <span className="py-api-type">list</span>[<span className="py-api-type">str</span>]</code></pre>
<div className="py-api-description">

Reason names of integer codes (the ``VecEnv`` gives codes).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>codes</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">list</span>[<span className="py-api-type">str</span>]</code></p>

</div>
</section>

<a id="vuer_env.option--kinds" />

### `KINDS`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">vuer&#95;env.option.KINDS</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/option.py#L123">Source ↗</a>
</div>
<pre className="py-api-signature"><code>KINDS = (&#x27;joint&#95;target&#x27;, &#x27;joint&#95;trajectory&#x27;, &#x27;base&#95;velocity&#x27;, &#x27;base&#95;goto&#x27;, &#x27;base&#95;waypoints&#x27;, &#x27;head&#95;look&#95;at&#x27;, &#x27;head&#95;goto&#x27;, &#x27;ee&#95;goto&#x27;, &#x27;ee&#95;waypoints&#x27;)</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.option--kind_codes" />

### `KIND_CODES`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">vuer&#95;env.option.KIND&#95;CODES</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/option.py#L134">Source ↗</a>
</div>
<pre className="py-api-signature"><code>KIND&#95;CODES = &#123;kind: i + 1 for (i, kind) in enumerate(KINDS)&#125;</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.option--cartesian_kinds" />

### `CARTESIAN_KINDS`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">vuer&#95;env.option.CARTESIAN&#95;KINDS</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/option.py#L136">Source ↗</a>
</div>
<pre className="py-api-signature"><code>CARTESIAN&#95;KINDS = (&#x27;base&#95;goto&#x27;, &#x27;base&#95;waypoints&#x27;, &#x27;head&#95;look&#95;at&#x27;, &#x27;head&#95;goto&#x27;, &#x27;ee&#95;goto&#x27;, &#x27;ee&#95;waypoints&#x27;)</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.option--base_kinds" />

### `BASE_KINDS`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">vuer&#95;env.option.BASE&#95;KINDS</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/option.py#L144">Source ↗</a>
</div>
<pre className="py-api-signature"><code>BASE&#95;KINDS = (&#x27;base&#95;goto&#x27;, &#x27;base&#95;waypoints&#x27;)</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.option--reasons" />

### `REASONS`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">vuer&#95;env.option.REASONS</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/option.py#L146">Source ↗</a>
</div>
<pre className="py-api-signature"><code>REASONS = (&#x27;&#x27;, &#x27;done&#x27;, &#x27;event:contact&#x27;, &#x27;event:force&#x27;, &#x27;event:reached&#x27;, &#x27;limit&#x27;, &#x27;truncated&#x27;, &#x27;reached&#x27;, &#x27;unreachable&#x27;, &#x27;replaced&#x27;)</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.option--reason_codes" />

### `REASON_CODES`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">vuer&#95;env.option.REASON&#95;CODES</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/option.py#L158">Source ↗</a>
</div>
<pre className="py-api-signature"><code>REASON&#95;CODES = &#123;reason: i for (i, reason) in enumerate(REASONS)&#125;</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.option--events" />

### `EVENTS`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">vuer&#95;env.option.EVENTS</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/option.py#L159">Source ↗</a>
</div>
<pre className="py-api-signature"><code>EVENTS = (&#x27;contact&#x27;, &#x27;force&#x27;, &#x27;reached&#x27;, &#x27;timeout&#x27;)</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.option--goto" />

### `GOTO`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">vuer&#95;env.option.GOTO</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/option.py#L168">Source ↗</a>
</div>
<pre className="py-api-signature"><code>GOTO = &#123;&#x27;kp&#x27;: 1.0, &#x27;max&#95;speed&#x27;: 0.5, &#x27;kp&#95;yaw&#x27;: 1.5, &#x27;max&#95;yaw&#95;rate&#x27;: 0.8&#125;</code></pre>
<div className="py-api-description">

</div>
</section>
<a id="vuer_env.vector" />

## vuer_env.vector

Vectorized envs for training and evaluation: ``num_envs`` high-level envs in lockstep.

A ``VecEnv`` works only on high-level data. Its single spaces are the spaces of
one high-level env (for the S1: ``vuer_env.highlevel.JointTargetEnv`` over the
250 Hz base env); ``observation_space`` and ``action_space`` add a leading
``num_envs`` axis (``Batched``). It has no executor, no lease, no timeouts, no
raw sensor streams and no per-tick limit checks; low-level safety stays in the
single env. Thus, a policy trained on a ``VecEnv`` runs without changes on
"high-level env + single ``Env``". ::

```python
envs = vuer_env.make_vec("s1-lab-warp", num_envs=1024, device="cuda:0")
obs, info = envs.reset(seed=0)                 # env i uses the seed 0 + i
obs, reward, terminated, truncated, info = envs.step(actions)
studio_env = envs.view(0)                      # one high-level Env for the viewer
```

Semantics:

* ``reset(seed=s)``: env ``i`` behaves as a single high-level env after
  ``reset(seed=s + i)``. ``reset(env_ids=ids)`` resets only those envs.
  ``reset()`` continues the random stream of each env.
* Autoreset, per env, in the same step: an env that terminates or truncates is
  reset before ``step`` returns; ``obs`` holds its first observation of the new
  episode, ``info["final_obs"]`` the last one of the old episode and
  ``info["_final_obs"]`` (bool, ``(N,)``) the rows that are valid.
* ``reward_fn(obs, actions)`` and ``terminated_fn(obs)`` add the task: they get
  batched values (unperturbed observations) and return ``(N,)`` arrays.
* ``perturb``: ``vuer_env.perturb`` items (a list, a preset name or a config),
  applied with per-env seeds: env ``i`` uses the seed ``s + i``.

Implementations here: ``SyncVecEnv`` (one process, a list of envs) and
``SubprocVecEnv`` (one process per env). Native GPU envs (for example
``rigs.sim.warp_vec``) subclass ``VecEnv``. ``make_vec`` builds either kind by id;
``register_vec`` and the entry-point group ``vuer_env.vec_envs`` add native ids.

<a id="vuer_env.vector--tree_map" />

### `tree_map`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.vector.tree&#95;map</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector.py#L75">Source ↗</a>
</div>
<pre className="py-api-signature"><code>tree&#95;map(<span className="py-api-param">fn</span>: <span className="py-api-type">Callable</span>[..., <span className="py-api-type">Any</span>], <span className="py-api-param">tree</span>, <span className="py-api-param">&#42;rest</span>)</code></pre>
<div className="py-api-description">

Apply ``fn`` to the leaves of nested dicts (the same keys in each tree).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>fn</code></td><td><code><span className="py-api-type">Callable</span>[..., <span className="py-api-type">Any</span>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>tree</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>&#42;rest</code></td><td><code>—</code><br /><span className="py-api-default">variadic</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.vector--batched" />

### `Batched`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.vector.Batched</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector.py#L104">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Batched(<span className="py-api-param">space</span>: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--space">Space</a>, <span className="py-api-param">num&#95;envs</span>: <span className="py-api-type">int</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--space">Space</a></p>
<div className="py-api-description">

A space with a leading ``num_envs`` axis on each leaf of ``space``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>space</code></td><td><code><a className="py-api-type" href="/api/spaces#vuer_env.spaces--space">Space</a></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>num&#95;envs</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.vector--batched.kind" /><code>kind</code></td><td><code>&#x27;batched&#x27;</code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.vector--batched.__init__" />

#### `Batched.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.vector.Batched.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector.py#L109">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Batched.&#95;&#95;init&#95;&#95;(<span className="py-api-param">space</span>: <a className="py-api-type" href="/api/spaces#vuer_env.spaces--space">Space</a>, <span className="py-api-param">num&#95;envs</span>: <span className="py-api-type">int</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>space</code></td><td><code><a className="py-api-type" href="/api/spaces#vuer_env.spaces--space">Space</a></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>num&#95;envs</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.vector--batched.contains" />

#### `Batched.contains`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.vector.Batched.contains</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector.py#L112">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Batched.contains(<span className="py-api-param">value</span>) → <span className="py-api-type">bool</span></code></pre>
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

<a id="vuer_env.vector--batched.sample" />

#### `Batched.sample`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.vector.Batched.sample</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector.py#L115">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Batched.sample(<span className="py-api-param">rng</span> = <span className="py-api-default">None</span>)</code></pre>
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

<a id="vuer_env.vector--batched.describe" />

#### `Batched.describe`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.vector.Batched.describe</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector.py#L119">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Batched.describe()</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.vector--batched.from_description" />

#### `Batched.from_description`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class method</span>
<code className="py-api-name">vuer&#95;env.vector.Batched.from&#95;description</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector.py#L123">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Batched.from&#95;description(<span className="py-api-param">data</span>)</code></pre>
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

<a id="vuer_env.vector--batched.to_gymnasium" />

#### `Batched.to_gymnasium`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.vector.Batched.to&#95;gymnasium</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector.py#L128">Source ↗</a>
</div>
<pre className="py-api-signature"><code>Batched.to&#95;gymnasium()</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.vector--vecenv" />

### `VecEnv`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.vector.VecEnv</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector.py#L153">Source ↗</a>
</div>
<pre className="py-api-signature"><code>class VecEnv(ABC)</code></pre>
<p className="py-api-meta">Bases: <span className="py-api-type">ABC</span></p>
<div className="py-api-description">

``num_envs`` high-level envs stepped together; see the module docstring.

Subclasses implement ``reset``, ``step``, ``view`` and ``close`` and set
``num_envs``, ``device``, ``single_action_space``, ``single_observation_space``
and ``_single_spec``. The seed and episode bookkeeping is shared
(``_begin_episodes``); ``_on_seed`` tells a subclass the seed of an env.

<p className="py-api-section-label">Attributes</p>
<table className="py-api-fields">
<thead><tr><th>Name</th><th>Type / value</th><th>Description</th></tr></thead>
<tbody>
<tr><td><a id="vuer_env.vector--vecenv.num&#95;envs" /><code>num&#95;envs</code></td><td><code><span className="py-api-type">int</span></code></td><td>—</td></tr>
<tr><td><a id="vuer_env.vector--vecenv.device" /><code>device</code></td><td><code><span className="py-api-type">str</span> = &#x27;cpu&#x27;</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.vector--vecenv.single&#95;action&#95;space" /><code>single&#95;action&#95;space</code></td><td><code><a className="py-api-type" href="/api/spaces#vuer_env.spaces--space">Space</a></code></td><td>—</td></tr>
<tr><td><a id="vuer_env.vector--vecenv.single&#95;observation&#95;space" /><code>single&#95;observation&#95;space</code></td><td><code><a className="py-api-type" href="/api/spaces#vuer_env.spaces--space">Space</a></code></td><td>—</td></tr>
<tr><td><a id="vuer_env.vector--vecenv.perturb" /><code>perturb</code></td><td><code><span className="py-api-type">list</span> | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.vector--vecenv.reward&#95;fn" /><code>reward&#95;fn</code></td><td><code><span className="py-api-type">Callable</span> | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
<tr><td><a id="vuer_env.vector--vecenv.terminated&#95;fn" /><code>terminated&#95;fn</code></td><td><code><span className="py-api-type">Callable</span> | <span className="py-api-type">None</span> = None</code></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.vector--vecenv.action_space" />

#### `VecEnv.action_space`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.vector.VecEnv.action&#95;space</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector.py#L174">Source ↗</a>
</div>
<pre className="py-api-signature"><code>VecEnv.action&#95;space: <a className="py-api-type" href="/api/vector#vuer_env.vector--batched">Batched</a></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><a className="py-api-type" href="/api/vector#vuer_env.vector--batched">Batched</a></code></p>

</div>
</section>

<a id="vuer_env.vector--vecenv.observation_space" />

#### `VecEnv.observation_space`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.vector.VecEnv.observation&#95;space</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector.py#L178">Source ↗</a>
</div>
<pre className="py-api-signature"><code>VecEnv.observation&#95;space: <a className="py-api-type" href="/api/vector#vuer_env.vector--batched">Batched</a></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><a className="py-api-type" href="/api/vector#vuer_env.vector--batched">Batched</a></code></p>

</div>
</section>

<a id="vuer_env.vector--vecenv.spec" />

#### `VecEnv.spec`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.vector.VecEnv.spec</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector.py#L182">Source ↗</a>
</div>
<pre className="py-api-signature"><code>VecEnv.spec: <a className="py-api-type" href="/api/interface#vuer_env.interface--envspec">EnvSpec</a> | <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

The spec of the high-level env; ``registry`` adds ``num_envs`` and ``vector``.

<p className="py-api-section-label">Type</p>
<p><code><a className="py-api-type" href="/api/interface#vuer_env.interface--envspec">EnvSpec</a> | <span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="vuer_env.vector--vecenv.reset" />

#### `VecEnv.reset`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.vector.VecEnv.reset</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector.py#L198">Source ↗</a>
</div>
<pre className="py-api-signature"><code>VecEnv.reset(*, <span className="py-api-param">seed</span>: <span className="py-api-type">int</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">env&#95;ids</span> = <span className="py-api-default">None</span>, <span className="py-api-param">options</span>: <span className="py-api-type">dict</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

Reset all envs (or ``env_ids``); return ``(obs, info)`` for all envs.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>seed</code></td><td><code><span className="py-api-type">int</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>env&#95;ids</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>options</code></td><td><code><span className="py-api-type">dict</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.vector--vecenv.step" />

#### `VecEnv.step`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.vector.VecEnv.step</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector.py#L202">Source ↗</a>
</div>
<pre className="py-api-signature"><code>VecEnv.step(<span className="py-api-param">actions</span>)</code></pre>
<div className="py-api-description">

Step all envs once; return ``(obs, reward, terminated, truncated, info)``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>actions</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.vector--vecenv.view" />

#### `VecEnv.view`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.vector.VecEnv.view</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector.py#L206">Source ↗</a>
</div>
<pre className="py-api-signature"><code>VecEnv.view(<span className="py-api-param">index</span>: <span className="py-api-type">int</span>) → <a className="py-api-type" href="/api/vector#vuer_env.vector--vecenvview">VecEnvView</a></code></pre>
<div className="py-api-description">

A single high-level ``Env`` that shows env ``index``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>index</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><a className="py-api-type" href="/api/vector#vuer_env.vector--vecenvview">VecEnvView</a></code></p>

</div>
</section>

<a id="vuer_env.vector--vecenv.close" />

#### `VecEnv.close`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.vector.VecEnv.close</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector.py#L210">Source ↗</a>
</div>
<pre className="py-api-signature"><code>VecEnv.close() → <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="vuer_env.vector--vecenvview" />

### `VecEnvView`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.vector.VecEnvView</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector.py#L259">Source ↗</a>
</div>
<pre className="py-api-signature"><code>VecEnvView(<span className="py-api-param">vec&#95;env</span>: <a className="py-api-type" href="/api/vector#vuer_env.vector--vecenv">VecEnv</a>, <span className="py-api-param">index</span>: <span className="py-api-type">int</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/interface#vuer_env.interface--env">Env</a></p>
<div className="py-api-description">

Env ``index`` of a ``VecEnv`` as a single high-level ``Env`` (viewer, studio).

``observe()`` returns the current observation of the env (NumPy copies);
``reset()`` resets only this env. ``step()`` raises: the owner of the
``VecEnv`` steps all envs together.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>vec&#95;env</code></td><td><code><a className="py-api-type" href="/api/vector#vuer_env.vector--vecenv">VecEnv</a></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>index</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `unwrapped` — from [`vuer_env.interface.Env`](api-interface.md#vuer_env.interface--env)

</div>
</section>

<a id="vuer_env.vector--vecenvview.__init__" />

#### `VecEnvView.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.vector.VecEnvView.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector.py#L267">Source ↗</a>
</div>
<pre className="py-api-signature"><code>VecEnvView.&#95;&#95;init&#95;&#95;(<span className="py-api-param">vec&#95;env</span>: <a className="py-api-type" href="/api/vector#vuer_env.vector--vecenv">VecEnv</a>, <span className="py-api-param">index</span>: <span className="py-api-type">int</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>vec&#95;env</code></td><td><code><a className="py-api-type" href="/api/vector#vuer_env.vector--vecenv">VecEnv</a></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>index</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.vector--vecenvview.spec" />

#### `VecEnvView.spec`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.vector.VecEnvView.spec</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector.py#L273">Source ↗</a>
</div>
<pre className="py-api-signature"><code>VecEnvView.spec</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.vector--vecenvview.action_space" />

#### `VecEnvView.action_space`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.vector.VecEnvView.action&#95;space</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector.py#L277">Source ↗</a>
</div>
<pre className="py-api-signature"><code>VecEnvView.action&#95;space</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.vector--vecenvview.observation_space" />

#### `VecEnvView.observation_space`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.vector.VecEnvView.observation&#95;space</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector.py#L281">Source ↗</a>
</div>
<pre className="py-api-signature"><code>VecEnvView.observation&#95;space</code></pre>
<div className="py-api-description">

</div>
</section>

<a id="vuer_env.vector--vecenvview.observe" />

#### `VecEnvView.observe`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.vector.VecEnvView.observe</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector.py#L284">Source ↗</a>
</div>
<pre className="py-api-signature"><code>VecEnvView.observe() → <span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">dict</span>[<span className="py-api-type">str</span>, <span className="py-api-type">Any</span>]</code></p>

</div>
</section>

<a id="vuer_env.vector--vecenvview.reset" />

#### `VecEnvView.reset`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.vector.VecEnvView.reset</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector.py#L289">Source ↗</a>
</div>
<pre className="py-api-signature"><code>VecEnvView.reset(*, <span className="py-api-param">seed</span> = <span className="py-api-default">None</span>, <span className="py-api-param">options</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

Reset this env only; with ``seed``, this env uses ``seed + index`` (the VecEnv rule).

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

<a id="vuer_env.vector--vecenvview.step" />

#### `VecEnvView.step`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.vector.VecEnvView.step</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector.py#L294">Source ↗</a>
</div>
<pre className="py-api-signature"><code>VecEnvView.step(<span className="py-api-param">action</span>, *, <span className="py-api-param">modes</span> = <span className="py-api-default">None</span>, <span className="py-api-param">dt</span> = <span className="py-api-default">None</span>)</code></pre>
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

<a id="vuer_env.vector--vecenvview.body_poses" />

#### `VecEnvView.body_poses`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.vector.VecEnvView.body&#95;poses</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector.py#L299">Source ↗</a>
</div>
<pre className="py-api-signature"><code>VecEnvView.body&#95;poses()</code></pre>
<div className="py-api-description">

World pose of each body of this env (when the ``VecEnv`` gives it).

</div>
</section>

<a id="vuer_env.vector--vecenvview.close" />

#### `VecEnvView.close`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.vector.VecEnvView.close</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector.py#L306">Source ↗</a>
</div>
<pre className="py-api-signature"><code>VecEnvView.close() → <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="vuer_env.vector--syncvecenv" />

### `SyncVecEnv`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.vector.SyncVecEnv</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector.py#L345">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SyncVecEnv(<span className="py-api-param">env&#95;fns</span>: <span className="py-api-type">Sequence</span>[<span className="py-api-type">Callable</span>[[], <a className="py-api-type" href="/api/interface#vuer_env.interface--env">Env</a>]], *, <span className="py-api-param">array&#95;api</span>: <span className="py-api-type">str</span> = <span className="py-api-default">&#x27;numpy&#x27;</span>, <span className="py-api-param">device</span>: <span className="py-api-type">str</span> = <span className="py-api-default">&#x27;cpu&#x27;</span>, <span className="py-api-param">perturb</span> = <span className="py-api-default">None</span>, <span className="py-api-param">reward&#95;fn</span>: <span className="py-api-type">Callable</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">terminated&#95;fn</span>: <span className="py-api-type">Callable</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/vector#vuer_env.vector--vecenv">VecEnv</a></p>
<div className="py-api-description">

A ``VecEnv`` over a list of single high-level envs, stepped one after the other.

``env_fns`` make the envs (one call each). ``array_api`` is ``"numpy"`` or
``"torch"`` (tensors on ``device``). This is the CPU fallback for any env id.

``perturb`` (items, a preset name or a config of ``vuer_env.perturb``) gives
each env its own ``Perturb`` wrapper: env ``i`` gives exactly the values of
``Perturb(env, items, seed=s + i)`` after ``reset(seed=s)``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env&#95;fns</code></td><td><code><span className="py-api-type">Sequence</span>[<span className="py-api-type">Callable</span>[[], <a className="py-api-type" href="/api/interface#vuer_env.interface--env">Env</a>]]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>array&#95;api</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default"> = &#x27;numpy&#x27;</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>device</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default"> = &#x27;cpu&#x27;</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>perturb</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>reward&#95;fn</code></td><td><code><span className="py-api-type">Callable</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>terminated&#95;fn</code></td><td><code><span className="py-api-type">Callable</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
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

<a id="vuer_env.vector--syncvecenv.__init__" />

#### `SyncVecEnv.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.vector.SyncVecEnv.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector.py#L356">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SyncVecEnv.&#95;&#95;init&#95;&#95;(<span className="py-api-param">env&#95;fns</span>: <span className="py-api-type">Sequence</span>[<span className="py-api-type">Callable</span>[[], <a className="py-api-type" href="/api/interface#vuer_env.interface--env">Env</a>]], *, <span className="py-api-param">array&#95;api</span>: <span className="py-api-type">str</span> = <span className="py-api-default">&#x27;numpy&#x27;</span>, <span className="py-api-param">device</span>: <span className="py-api-type">str</span> = <span className="py-api-default">&#x27;cpu&#x27;</span>, <span className="py-api-param">perturb</span> = <span className="py-api-default">None</span>, <span className="py-api-param">reward&#95;fn</span>: <span className="py-api-type">Callable</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">terminated&#95;fn</span>: <span className="py-api-type">Callable</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env&#95;fns</code></td><td><code><span className="py-api-type">Sequence</span>[<span className="py-api-type">Callable</span>[[], <a className="py-api-type" href="/api/interface#vuer_env.interface--env">Env</a>]]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>array&#95;api</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default"> = &#x27;numpy&#x27;</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>device</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default"> = &#x27;cpu&#x27;</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>perturb</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>reward&#95;fn</code></td><td><code><span className="py-api-type">Callable</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>terminated&#95;fn</code></td><td><code><span className="py-api-type">Callable</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.vector--syncvecenv.reset" />

#### `SyncVecEnv.reset`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.vector.SyncVecEnv.reset</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector.py#L424">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SyncVecEnv.reset(*, <span className="py-api-param">seed</span> = <span className="py-api-default">None</span>, <span className="py-api-param">env&#95;ids</span> = <span className="py-api-default">None</span>, <span className="py-api-param">options</span> = <span className="py-api-default">None</span>)</code></pre>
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

<a id="vuer_env.vector--syncvecenv.step" />

#### `SyncVecEnv.step`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.vector.SyncVecEnv.step</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector.py#L437">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SyncVecEnv.step(<span className="py-api-param">actions</span>)</code></pre>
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

<a id="vuer_env.vector--syncvecenv.view" />

#### `SyncVecEnv.view`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.vector.SyncVecEnv.view</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector.py#L484">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SyncVecEnv.view(<span className="py-api-param">index</span>: <span className="py-api-type">int</span>) → <a className="py-api-type" href="/api/vector#vuer_env.vector--vecenvview">VecEnvView</a></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>index</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><a className="py-api-type" href="/api/vector#vuer_env.vector--vecenvview">VecEnvView</a></code></p>

</div>
</section>

<a id="vuer_env.vector--syncvecenv.close" />

#### `SyncVecEnv.close`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.vector.SyncVecEnv.close</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector.py#L487">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SyncVecEnv.close() → <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="vuer_env.vector--subprocvecenv" />

### `SubprocVecEnv`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.vector.SubprocVecEnv</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector.py#L541">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SubprocVecEnv(<span className="py-api-param">env&#95;fns</span>, *, <span className="py-api-param">context</span>: <span className="py-api-type">str</span> = <span className="py-api-default">&#x27;spawn&#x27;</span>, <span className="py-api-param">&#42;&#42;options</span>)</code></pre>
<p className="py-api-meta">Bases: <a className="py-api-type" href="/api/vector#vuer_env.vector--syncvecenv">SyncVecEnv</a></p>
<div className="py-api-description">

``SyncVecEnv`` with one worker process per env; the envs step in parallel.

``env_fns`` must be picklable for the ``spawn`` start method (module-level
functions or ``functools.partial`` of them).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env&#95;fns</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>context</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default"> = &#x27;spawn&#x27;</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>&#42;&#42;options</code></td><td><code>—</code><br /><span className="py-api-default">variadic</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Inherited members</p>

- `reset` — from [`vuer_env.vector.SyncVecEnv`](api-vector.md#vuer_env.vector--syncvecenv)
- `step` — from [`vuer_env.vector.SyncVecEnv`](api-vector.md#vuer_env.vector--syncvecenv)
- `view` — from [`vuer_env.vector.SyncVecEnv`](api-vector.md#vuer_env.vector--syncvecenv)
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

<a id="vuer_env.vector--subprocvecenv.__init__" />

#### `SubprocVecEnv.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.vector.SubprocVecEnv.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector.py#L548">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SubprocVecEnv.&#95;&#95;init&#95;&#95;(<span className="py-api-param">env&#95;fns</span>, *, <span className="py-api-param">context</span>: <span className="py-api-type">str</span> = <span className="py-api-default">&#x27;spawn&#x27;</span>, <span className="py-api-param">&#42;&#42;options</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env&#95;fns</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>context</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default"> = &#x27;spawn&#x27;</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>&#42;&#42;options</code></td><td><code>—</code><br /><span className="py-api-default">variadic</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.vector--subprocvecenv.close" />

#### `SubprocVecEnv.close`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.vector.SubprocVecEnv.close</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector.py#L586">Source ↗</a>
</div>
<pre className="py-api-signature"><code>SubprocVecEnv.close() → <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="vuer_env.vector--register_vec" />

### `register_vec`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.vector.register&#95;vec</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector.py#L605">Source ↗</a>
</div>
<pre className="py-api-signature"><code>register&#95;vec(<span className="py-api-param">vec&#95;id</span>: <span className="py-api-type">str</span>, <span className="py-api-param">entry&#95;point</span>: <span className="py-api-type">str</span> | <span className="py-api-type">Callable</span>[..., <a className="py-api-type" href="/api/vector#vuer_env.vector--vecenv">VecEnv</a>]) → <span className="py-api-type">None</span></code></pre>
<div className="py-api-description">

Register a native ``VecEnv`` id. ``entry_point(num_envs=N, **kw)`` builds it.

``entry_point`` is a callable or an import string ``"module:attr"`` (lazy).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>vec&#95;id</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>entry&#95;point</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">Callable</span>[..., <a className="py-api-type" href="/api/vector#vuer_env.vector--vecenv">VecEnv</a>]</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">None</span></code></p>

</div>
</section>

<a id="vuer_env.vector--list_vec" />

### `list_vec`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.vector.list&#95;vec</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector.py#L634">Source ↗</a>
</div>
<pre className="py-api-signature"><code>list&#95;vec() → <span className="py-api-type">list</span>[<span className="py-api-type">str</span>]</code></pre>
<div className="py-api-description">

The registered native ``VecEnv`` ids.

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">list</span>[<span className="py-api-type">str</span>]</code></p>

</div>
</section>

<a id="vuer_env.vector--make_vec" />

### `make_vec`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.vector.make&#95;vec</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector.py#L650">Source ↗</a>
</div>
<pre className="py-api-signature"><code>make&#95;vec(<span className="py-api-param">env&#95;id</span>: <span className="py-api-type">str</span>, <span className="py-api-param">num&#95;envs</span>: <span className="py-api-type">int</span>, *, <span className="py-api-param">processes</span>: <span className="py-api-type">bool</span> = <span className="py-api-default">False</span>, <span className="py-api-param">high&#95;level</span>: <span className="py-api-type">Callable</span>[[<a className="py-api-type" href="/api/interface#vuer_env.interface--env">Env</a>], <a className="py-api-type" href="/api/interface#vuer_env.interface--env">Env</a>] | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">array&#95;api</span>: <span className="py-api-type">str</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">device</span>: <span className="py-api-type">str</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">perturb</span> = <span className="py-api-default">None</span>, <span className="py-api-param">reward&#95;fn</span>: <span className="py-api-type">Callable</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">terminated&#95;fn</span>: <span className="py-api-type">Callable</span> | <span className="py-api-type">None</span> = <span className="py-api-default">None</span>, <span className="py-api-param">&#42;&#42;overrides</span>) → <a className="py-api-type" href="/api/vector#vuer_env.vector--vecenv">VecEnv</a></code></pre>
<div className="py-api-description">

Build a ``VecEnv`` of ``num_envs`` envs by id.

A native id (``register_vec``) builds its own ``VecEnv``. Any other id is an id
of ``vuer_env.make``: ``make_vec`` builds a ``SyncVecEnv`` (``SubprocVecEnv``
with ``processes=True``) of ``high_level(vuer_env.make(env_id, **overrides))``.
``high_level`` wraps the single env in its high-level env; ``None`` uses the
env as it is. ``functools.partial`` keeps the factory picklable for processes.
``array_api=None`` is the default of the kind: ``"torch"`` for native GPU envs,
``"numpy"`` for ``SyncVecEnv``. ``device=None`` is the default of the kind
(``"cuda:0"`` for native GPU envs, ``"cpu"`` for ``SyncVecEnv``).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>env&#95;id</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>num&#95;envs</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>processes</code></td><td><code><span className="py-api-type">bool</span></code><br /><span className="py-api-default"> = False</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>high&#95;level</code></td><td><code><span className="py-api-type">Callable</span>[[<a className="py-api-type" href="/api/interface#vuer_env.interface--env">Env</a>], <a className="py-api-type" href="/api/interface#vuer_env.interface--env">Env</a>] | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>array&#95;api</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>device</code></td><td><code><span className="py-api-type">str</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>perturb</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>reward&#95;fn</code></td><td><code><span className="py-api-type">Callable</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>terminated&#95;fn</code></td><td><code><span className="py-api-type">Callable</span> | <span className="py-api-type">None</span></code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>&#42;&#42;overrides</code></td><td><code>—</code><br /><span className="py-api-default">variadic</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><a className="py-api-type" href="/api/vector#vuer_env.vector--vecenv">VecEnv</a></code></p>

</div>
</section>

<a id="vuer_env.vector--as_warp" />

### `as_warp`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.vector.as&#95;warp</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector.py#L707">Source ↗</a>
</div>
<pre className="py-api-signature"><code>as&#95;warp(<span className="py-api-param">tensor</span>)</code></pre>
<div className="py-api-description">

A Warp array that shares the memory of a torch tensor (no copy); needs ``warp``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>tensor</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.vector--vec_entry_point_group" />

### `VEC_ENTRY_POINT_GROUP`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">attribute</span>
<code className="py-api-name">vuer&#95;env.vector.VEC&#95;ENTRY&#95;POINT&#95;GROUP</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector.py#L69">Source ↗</a>
</div>
<pre className="py-api-signature"><code>VEC&#95;ENTRY&#95;POINT&#95;GROUP = &#x27;vuer&#95;env.vec&#95;envs&#x27;</code></pre>
<div className="py-api-description">

</div>
</section>
<a id="vuer_env.vector_perturb" />

## vuer_env.vector_perturb

``vuer_env.perturb`` items on batched high-level observations (NumPy or torch, any device).

A ``VecEnv`` takes the same perturbation items as the ``vuer_env.perturb.Perturb``
wrapper (``SensorNoise``, ``OdometryDrift``, ...; a list, a preset name or a
config). ``SyncVecEnv`` wraps each env in a ``Perturb`` wrapper, so env ``i``
gives exactly the values of ``Perturb(env, items, seed=s + i)``. Native GPU
envs use ``BatchedPerturb`` instead: the same rules on batched tensors.

``BatchedPerturb`` gives the same deterministic changes as the wrapper (for
example the scale errors and the yaw-rate bias of ``OdometryDrift``) and random
changes with the same distributions. The random values come from a
counter-based hash of ``(episode seed, step, item, leaf, element)``: each env
has its own stream (seed ``s + i``), the values do not depend on ``num_envs``,
and NumPy and torch give the same values. They are not the values of the NumPy
generator of the wrapper.

Items on high-level data:

* ``SensorNoise``: additive and multiplicative noise and ``dropout`` (the sample
  repeats the previous one) on float leaves, for example ``joints/*/position``
  and ``chassis/velocity``. ``point_dropout`` acts only on point clouds and
  depth images, which high-level observations do not have.
* ``OdometryDrift``: drift of ``chassis/pose`` and ``chassis/velocity``; the
  clean values go to ``ground_truth/chassis``.
* ``ImuBias`` and ``SystematicMisalignment`` act on IMUs, LiDARs and cameras.
  High-level observations do not have them, so these items change nothing.

<a id="vuer_env.vector_perturb--random_seed" />

### `random_seed`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.vector&#95;perturb.random&#95;seed</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector_perturb.py#L93">Source ↗</a>
</div>
<pre className="py-api-signature"><code>random&#95;seed() → <span className="py-api-type">int</span></code></pre>
<div className="py-api-description">

A fresh seed from the OS, for ``reset()`` without a seed.

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">int</span></code></p>

</div>
</section>

<a id="vuer_env.vector_perturb--episode_seed" />

### `episode_seed`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.vector&#95;perturb.episode&#95;seed</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector_perturb.py#L98">Source ↗</a>
</div>
<pre className="py-api-signature"><code>episode&#95;seed(<span className="py-api-param">seed</span>: <span className="py-api-type">int</span>, <span className="py-api-param">episode</span>: <span className="py-api-type">int</span>) → <span className="py-api-type">int</span></code></pre>
<div className="py-api-description">

The seed of episode ``episode`` (0, 1, ...) after ``reset(seed=seed)``.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>seed</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>episode</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">int</span></code></p>

</div>
</section>

<a id="vuer_env.vector_perturb--uniform" />

### `uniform`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.vector&#95;perturb.uniform</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector_perturb.py#L126">Source ↗</a>
</div>
<pre className="py-api-signature"><code>uniform(<span className="py-api-param">seeds</span>, <span className="py-api-param">step</span>, <span className="py-api-param">key</span>: <span className="py-api-type">str</span>, <span className="py-api-param">size</span>: <span className="py-api-type">int</span>, <span className="py-api-param">xp</span> = <span className="py-api-default">np</span>, <span className="py-api-param">device</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

Uniform values in (0, 1), shape ``(N, size)``, float64.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>seeds</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>step</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>key</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>size</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>xp</code></td><td><code>—</code><br /><span className="py-api-default"> = np</span></td><td>—</td></tr>
<tr><td><code>device</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.vector_perturb--gaussian" />

### `gaussian`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.vector&#95;perturb.gaussian</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector_perturb.py#L131">Source ↗</a>
</div>
<pre className="py-api-signature"><code>gaussian(<span className="py-api-param">seeds</span>, <span className="py-api-param">step</span>, <span className="py-api-param">key</span>: <span className="py-api-type">str</span>, <span className="py-api-param">size</span>: <span className="py-api-type">int</span>, <span className="py-api-param">xp</span> = <span className="py-api-default">np</span>, <span className="py-api-param">device</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

Standard normal values (Box-Muller), shape ``(N, size)``, float64.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>seeds</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>step</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>key</code></td><td><code><span className="py-api-type">str</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>size</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>xp</code></td><td><code>—</code><br /><span className="py-api-default"> = np</span></td><td>—</td></tr>
<tr><td><code>device</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.vector_perturb--perturb_items" />

### `perturb_items`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">function</span>
<code className="py-api-name">vuer&#95;env.vector&#95;perturb.perturb&#95;items</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector_perturb.py#L138">Source ↗</a>
</div>
<pre className="py-api-signature"><code>perturb&#95;items(<span className="py-api-param">perturb</span>) → <span className="py-api-type">list</span>[<a className="py-api-type" href="/api/wrappers#vuer_env.perturb--perturbation">Perturbation</a>]</code></pre>
<div className="py-api-description">

Perturbation items from a list (items or dicts), a preset name or a config dict.

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>perturb</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
</tbody>
</table>

<p className="py-api-section-label">Returns</p>
<p><code><span className="py-api-type">list</span>[<a className="py-api-type" href="/api/wrappers#vuer_env.perturb--perturbation">Perturbation</a>]</code></p>

</div>
</section>

<a id="vuer_env.vector_perturb--batchedperturb" />

### `BatchedPerturb`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">class</span>
<code className="py-api-name">vuer&#95;env.vector&#95;perturb.BatchedPerturb</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector_perturb.py#L175">Source ↗</a>
</div>
<pre className="py-api-signature"><code>BatchedPerturb(<span className="py-api-param">items</span>, <span className="py-api-param">num&#95;envs</span>: <span className="py-api-type">int</span>, *, <span className="py-api-param">xp</span> = <span className="py-api-default">np</span>, <span className="py-api-param">device</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

Apply perturbation items to batched observations; see the module docstring.

``observation(obs, seeds, steps, reset_rows, dt, rows)`` returns a perturbed copy.
``seeds`` are the episode seeds ``(N,)``, ``steps`` the step in the episode
``(N,)``, ``reset_rows`` a bool ``(N,)`` mask of the rows that start an episode
(their item states restart), ``dt`` the env time since the last call (s).
``rows`` (bool ``(N,)``, default all) are the rows whose item states advance;
the output of the other rows is not defined (a partial reset merges rows).

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>items</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>num&#95;envs</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>xp</code></td><td><code>—</code><br /><span className="py-api-default"> = np</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>device</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.vector_perturb--batchedperturb.__init__" />

#### `BatchedPerturb.__init__`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.vector&#95;perturb.BatchedPerturb.&#95;&#95;init&#95;&#95;</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector_perturb.py#L186">Source ↗</a>
</div>
<pre className="py-api-signature"><code>BatchedPerturb.&#95;&#95;init&#95;&#95;(<span className="py-api-param">items</span>, <span className="py-api-param">num&#95;envs</span>: <span className="py-api-type">int</span>, *, <span className="py-api-param">xp</span> = <span className="py-api-default">np</span>, <span className="py-api-param">device</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>items</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>num&#95;envs</code></td><td><code><span className="py-api-type">int</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>xp</code></td><td><code>—</code><br /><span className="py-api-default"> = np</span></td><td>Keyword-only parameter.</td></tr>
<tr><td><code>device</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>Keyword-only parameter.</td></tr>
</tbody>
</table>

</div>
</section>

<a id="vuer_env.vector_perturb--batchedperturb.active" />

#### `BatchedPerturb.active`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">property</span>
<code className="py-api-name">vuer&#95;env.vector&#95;perturb.BatchedPerturb.active</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector_perturb.py#L196">Source ↗</a>
</div>
<pre className="py-api-signature"><code>BatchedPerturb.active: <span className="py-api-type">bool</span></code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Type</p>
<p><code><span className="py-api-type">bool</span></code></p>

</div>
</section>

<a id="vuer_env.vector_perturb--batchedperturb.observation_space" />

#### `BatchedPerturb.observation_space`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.vector&#95;perturb.BatchedPerturb.observation&#95;space</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector_perturb.py#L199">Source ↗</a>
</div>
<pre className="py-api-signature"><code>BatchedPerturb.observation&#95;space(<span className="py-api-param">space</span>)</code></pre>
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

<a id="vuer_env.vector_perturb--batchedperturb.observation" />

#### `BatchedPerturb.observation`

<section className="py-api">
<div className="py-api-header">
<span className="py-api-kind">method</span>
<code className="py-api-name">vuer&#95;env.vector&#95;perturb.BatchedPerturb.observation</code>
<a className="py-api-source" href="https://github.com/fortyfive-labs/robot-env/blob/main/packages/vuer-env/src/vuer_env/vector_perturb.py#L204">Source ↗</a>
</div>
<pre className="py-api-signature"><code>BatchedPerturb.observation(<span className="py-api-param">obs</span>, <span className="py-api-param">seeds</span>, <span className="py-api-param">steps</span>, <span className="py-api-param">reset&#95;rows</span>, <span className="py-api-param">dt</span>: <span className="py-api-type">float</span>, <span className="py-api-param">rows</span> = <span className="py-api-default">None</span>)</code></pre>
<div className="py-api-description">

<p className="py-api-section-label">Parameters</p>
<table className="py-api-fields">
<thead><tr><th>Parameter</th><th>Type / default</th><th>Description</th></tr></thead>
<tbody>
<tr><td><code>obs</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>seeds</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>steps</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>reset&#95;rows</code></td><td><code>—</code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>dt</code></td><td><code><span className="py-api-type">float</span></code><br /><span className="py-api-default">required</span></td><td>—</td></tr>
<tr><td><code>rows</code></td><td><code>—</code><br /><span className="py-api-default"> = None</span></td><td>—</td></tr>
</tbody>
</table>

</div>
</section>
