"""GPU test stages for vuer-lab-isaaclab. Each stage runs in its own process.

Every stage prints ``RESULT {json}`` and exits non-zero when a check fails.
``suite.sh`` runs them in order; see ``README.md`` in this folder.
"""

import argparse
import dataclasses
import json
import os
import resource
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
EXAMPLES = HERE.parent / "examples"
sys.path.insert(0, str(EXAMPLES))

import cartpole  # noqa: E402
from vuer_lab.envs import (  # noqa: E402
    ActionTermCfg,
    ManagerBasedRLEnvCfg,
    ObservationTermCfg,
)
from vuer_lab.scene import SceneCfg  # noqa: E402
from vuer_lab_isaaclab import (  # noqa: E402
    IsaacLabScene,
    make_task_env,
    make_task_vec_env,
    on_isaac_thread,
)

from vuer_env import make, registry  # noqa: E402
from vuer_env.spaces import Box  # noqa: E402

DEVICE = os.environ.get("VUER_TEST_DEVICE", "cuda:0")
# Over 600 evaluation steps, pushing nothing scores about -93 and balancing about +10.
# One environment and 50k steps are too few to learn to balance: Isaac Lab's own
# RSL-RL PPO also fails on one environment. So training checks that the policy
# beats pushing nothing, which shows that learning signals flow end to end.
MIN_REWARD = -60.0
CART_START, POLE_START = 0.3, 0.2


def actions(n, amplitude=0.5):
    """A fixed, smooth action sequence."""
    return [np.array([amplitude * np.sin(t / 7)], np.float32) for t in range(n)]


def variant(scene_fn=None, render=None):
    """The cart-pole task with another scene function or render setting."""
    cfg = cartpole.task_cfg(DEVICE)
    options = dict(cfg.scene.backend_options)
    if scene_fn is not None:
        options["scene"] = f"{__name__}:{scene_fn}"
    if render is not None:
        options["render"] = render
    return dataclasses.replace(
        cfg, scene=dataclasses.replace(cfg.scene, backend_options=options)
    )


def open_task(cfg):
    return make_task_env(cfg)


# ---------------------------------------------------------------- determinism


def determinism():
    """The same seed and actions give the same trajectory, also after reopening."""

    def rollout(env):
        obs, _ = env.reset(seed=5)
        rows, rewards = [obs["policy"]["joint_pos"].tolist()], []
        for action in actions(250):
            obs, reward, terminated, truncated, _ = env.step(action)
            rows.append(obs["policy"]["joint_pos"].tolist() + obs["policy"]["joint_vel"].tolist())
            rewards.append(reward)
            if terminated or truncated:
                break
        return rows, rewards

    with open_task(cartpole.task_cfg(DEVICE)) as env:
        first = rollout(env)
        second = rollout(env)
    with open_task(cartpole.task_cfg(DEVICE)) as env:
        third = rollout(env)

    def diff(a, b):
        assert len(a[0]) == len(b[0]), (len(a[0]), len(b[0]))
        rows = max(
            float(np.max(np.abs(np.array(x) - np.array(y))))
            for x, y in zip(a[0][1:], b[0][1:], strict=True)
        )
        return max(rows, float(np.max(np.abs(np.subtract(a[1], b[1])))))

    report = {
        "steps": len(first[1]),
        "same_env_max_diff": diff(first, second),
        "reopened_max_diff": diff(first, third),
        "start": first[0][0],
    }
    assert report["same_env_max_diff"] < 1e-4, report
    assert report["reopened_max_diff"] < 1e-4, report
    return report


# ---------------------------------------------------------------- parity with Isaac Lab


def _set_state(scene, sim, robot):
    """Put the cart and pole at a fixed state, at rest."""
    ids, _ = robot.find_joints(["slider_to_cart", "cart_to_pole"], preserve_order=True)
    pos = robot.data.default_joint_pos.torch.clone()
    pos[:, ids[0]] += CART_START
    pos[:, ids[1]] += POLE_START
    robot.write_joint_position_to_sim_index(position=pos)
    robot.write_joint_velocity_to_sim_index(velocity=robot.data.default_joint_vel.torch.clone())
    scene.write_data_to_sim()
    sim.forward()
    return ids


def _record(robot, ids):
    pos = robot.data.joint_pos.torch[0, ids].cpu().numpy()
    vel = robot.data.joint_vel.torch[0, ids].cpu().numpy()
    return pos.tolist() + vel.tolist()


def parity_ours(out):
    """Vuer Lab's cart-pole on the adapter, from a fixed state with fixed actions."""
    with open_task(cartpole.task_cfg(DEVICE)) as env:
        env.reset(seed=0)
        robot = env.scene["robot"]
        ids = on_isaac_thread(lambda: _set_state(env.scene.scene, env.scene.sim, robot))
        rows = [on_isaac_thread(lambda: _record(robot, ids))]
        for action in actions(200):
            _, _, terminated, truncated, _ = env.step(action)
            assert not (terminated or truncated), len(rows)
            rows.append(on_isaac_thread(lambda: _record(robot, ids)))
    Path(out).write_text(json.dumps(rows))
    return {"steps": len(rows) - 1, "final": rows[-1]}


def parity_native(out):
    """Isaac Lab's own Isaac-Cartpole-v0 manager env, same state and actions."""
    import torch
    from isaaclab.app import launch_simulation
    from isaaclab_physx.physics import PhysxCfg
    from isaaclab_tasks.core.cartpole.cartpole_manager_env_cfg import CartpoleEnvCfg

    cfg = CartpoleEnvCfg()
    cfg.scene.num_envs = 1
    cfg.sim.physics = PhysxCfg()  # the adapter's default physics
    cfg.sim.device = DEVICE
    with launch_simulation(cfg, {"visualizer": "none", "device": DEVICE}):
        from isaaclab.envs import ManagerBasedRLEnv as IsaacEnv

        env = IsaacEnv(cfg=cfg)
        try:
            env.reset(seed=0)
            robot = env.scene["robot"]
            ids = _set_state(env.scene, env.sim, robot)
            rows = [_record(robot, ids)]
            for action in actions(200):
                _, _, terminated, truncated, _ = env.step(
                    torch.as_tensor(action, device=env.device)[None]
                )
                assert not (bool(terminated[0]) or bool(truncated[0])), len(rows)
                rows.append(_record(robot, ids))
            # Leaving launch_simulation shuts Kit down and ends the process, so
            # write and report before that.
            Path(out).write_text(json.dumps(rows))
            print("RESULT " + json.dumps({"steps": len(rows) - 1, "final": rows[-1]}), flush=True)
        finally:
            env.close()
    return {"steps": len(rows) - 1, "final": rows[-1]}


def parity_compare(ours, native):
    a = np.array(json.loads(Path(ours).read_text()))
    b = np.array(json.loads(Path(native).read_text()))
    assert a.shape == b.shape, (a.shape, b.shape)
    error = np.abs(a - b)
    report = {
        "steps": len(a) - 1,
        "max_abs_diff_pos": float(error[:, :2].max()),
        "max_abs_diff_vel": float(error[:, 2:].max()),
        "first_step_over_1e-3": int(np.argmax(error.max(axis=1) > 1e-3))
        if (error > 1e-3).any()
        else None,
        "cart_range": [float(a[:, 0].min()), float(a[:, 0].max())],
        "pole_range": [float(a[:, 1].min()), float(a[:, 1].max())],
    }
    assert report["max_abs_diff_pos"] < 1e-3 and report["max_abs_diff_vel"] < 1e-2, report
    return report


# ---------------------------------------------------------------- scene contents


def cartpole_with_cube(cfg):
    import isaaclab.sim as sim_utils
    from isaaclab.assets import RigidObjectCfg
    from isaaclab.utils import configclass

    base = type(cartpole.cartpole_scene(cfg))

    @configclass
    class WithCube(base):
        cube = RigidObjectCfg(
            prim_path="{ENV_REGEX_NS}/Cube",
            spawn=sim_utils.CuboidCfg(
                size=(0.2, 0.2, 0.2),
                rigid_props=sim_utils.UsdPhysicsRigidBodyCfg(),
                mass_props=sim_utils.MassCfg(mass=1.0),
                collision_props=sim_utils.UsdPhysicsCollisionCfg(),
            ),
            init_state=RigidObjectCfg.InitialStateCfg(pos=(0.0, 1.5, 2.0)),
        )

    return WithCube(num_envs=1, env_spacing=4.0)


def rigid_reset():
    """A rigid object falls, then reset puts it back at its start pose."""
    with open_task(variant("cartpole_with_cube")) as env:
        cube = env.scene["cube"]
        pos = lambda: on_isaac_thread(lambda: env.scene.numpy(cube.data.root_pos_w).copy())  # noqa: E731
        env.reset(seed=0)
        start = pos()
        zero = np.zeros(1, np.float32)
        for _ in range(120):
            env.step(zero)
        landed = pos()
        env.reset(seed=0)
        again = pos()
        speed = float(
            np.linalg.norm(on_isaac_thread(lambda: env.scene.numpy(cube.data.root_lin_vel_w)))
        )
    report = {
        "start": start.tolist(),
        "after_2s": landed.tolist(),
        "after_reset": again.tolist(),
        "speed_after_reset": speed,
    }
    assert abs(start[2] - 2.0) < 1e-3, report
    assert landed[2] < 0.2, report  # resting on the ground
    assert np.allclose(again, start, atol=1e-3) and speed < 1e-3, report
    return report


def usd_default(workdir):
    """No scene function: the model USD file is spawned as a static asset."""
    # Written as text: importing pxr before Isaac Sim starts loads the wrong USD libraries.
    path = Path(workdir) / "model.usda"
    path.write_text(
        '#usda 1.0\n(\n    defaultPrim = "Root"\n)\n\n'
        'def Xform "Root"\n{\n    def Cube "Box"\n    {\n        double size = 0.5\n    }\n}\n'
    )

    ticks = Box(0, 1e6, shape=(1,), dtype=np.float32)
    cfg = ManagerBasedRLEnvCfg(
        scene=SceneCfg(path, 1 / 120, 2, 10, {"device": DEVICE}),
        action_space=Box(-1, 1, shape=(1,), dtype=np.float32),
        actions=ActionTermCfg(lambda env, action: None),
        observations={
            "policy": {
                "ticks": ObservationTermCfg(
                    lambda env: np.array([env.scene.ticks], np.float32), ticks
                )
            }
        },
    )
    with open_task(cfg) as env:
        env.reset(seed=0)
        def box_exists():
            from isaaclab.sim.utils.stage import get_current_stage

            return bool(get_current_stage().GetPrimAtPath("/World/envs/env_0/Model/Box").IsValid())

        valid = on_isaac_thread(box_exists)
        steps, truncated = 0, False
        while not truncated:
            obs, _, _, truncated, _ = env.step(np.zeros(1, np.float32))
            steps += 1
    report = {"prim_valid": valid, "steps": steps, "ticks": float(obs["policy"]["ticks"][0])}
    assert valid and steps == 10 and report["ticks"] == 20, report
    return report


def cartpole_with_camera(cfg):
    import isaaclab.sim as sim_utils
    from isaaclab.sensors import CameraCfg
    from isaaclab.utils import configclass

    base = type(cartpole.cartpole_scene(cfg))

    @configclass
    class WithCamera(base):
        camera = CameraCfg(
            prim_path="{ENV_REGEX_NS}/Camera",
            offset=CameraCfg.OffsetCfg(pos=(-5.0, 0.0, 2.0), rot=(0.0, 0.0, 0.0, 1.0), convention="world"),
            data_types=["rgb"],
            spawn=sim_utils.PinholeCameraCfg(
                focal_length=24.0,
                focus_distance=400.0,
                horizontal_aperture=20.955,
                clipping_range=(0.1, 20.0),
            ),
            width=64,
            height=64,
        )

    return WithCamera(num_envs=1, env_spacing=4.0)


def camera():
    """A camera in the scene renders, without extra launcher settings, and sees motion."""
    with open_task(variant("cartpole_with_camera", render=True)) as env:
        cam = env.scene["camera"]
        env.reset(seed=0)
        image = lambda: on_isaac_thread(  # noqa: E731
            lambda: env.scene.numpy(cam.data.output["rgb"]).astype(np.float32)
        )
        env.step(np.zeros(1, np.float32))
        first = image()
        for _ in range(90):
            env.step(np.zeros(1, np.float32))
        later = image()
    if os.environ.get("WORK"):
        from PIL import Image

        for name, image in (("camera-step1.png", first), ("camera-step91.png", later)):
            Image.fromarray(image[..., :3].astype(np.uint8)).resize((256, 256)).save(
                Path(os.environ["WORK"]) / name
            )
    report = {
        "shape": list(first.shape),
        "mean": float(first.mean()),
        "std": float(first.std()),
        "mean_abs_change_after_90_steps": float(np.abs(later - first).mean()),
    }
    assert first.shape[:2] == (64, 64), report
    assert report["std"] > 1.0, report  # not a blank frame
    assert report["mean_abs_change_after_90_steps"] > 0.1, report  # the pole fell
    return report


# ---------------------------------------------------------------- errors and soak


def in_worker(fn):
    from concurrent.futures import ThreadPoolExecutor

    with ThreadPoolExecutor(1) as pool:
        return pool.submit(fn).result()


def errors():
    """Misuse fails with a clear error and leaves the process usable."""
    seen = {}

    def expect(name, kind, fn):
        try:
            fn()
        except kind as error:
            seen[name] = f"{type(error).__name__}: {error}"[:160]
            return
        raise AssertionError(f"{name}: no {kind.__name__}")

    bad = dataclasses.replace(
        cartpole.task_cfg(DEVICE),
        scene=dataclasses.replace(
            cartpole.task_cfg(DEVICE).scene,
            backend_options={"scene": "cartpole:cartpole_scene", "physics": "mujoco"},
        ),
    )
    expect("bad physics option", ValueError, lambda: open_task(bad))
    env = open_task(cartpole.task_cfg(DEVICE))
    expect("second open scene", RuntimeError, lambda: open_task(cartpole.task_cfg(DEVICE)))
    expect("step before reset", RuntimeError, lambda: env.step(np.zeros(1, np.float32)))
    expect("env stepped from a worker thread", RuntimeError,
           lambda: in_worker(lambda: env.step(np.zeros(1, np.float32))))
    expect("scene stepped from a worker thread", RuntimeError, lambda: in_worker(env.scene.step))
    env.reset(seed=0)
    expect("action outside space", ValueError, lambda: env.step(np.array([3.0], np.float32)))
    env.reset(seed=0)
    env.step(np.zeros(1, np.float32))
    scene = env.scene
    env.close()
    expect("step closed scene", RuntimeError, lambda: on_isaac_thread(scene.step))
    expect("reset closed env", RuntimeError, lambda: env.reset(seed=0))
    expect(
        "task built on a worker thread",
        RuntimeError,
        lambda: in_worker(lambda: open_task(cartpole.task_cfg(DEVICE))),
    )
    with open_task(cartpole.task_cfg(DEVICE)) as again:
        again.reset(seed=0)
        again.step(np.zeros(1, np.float32))
    seen["reopened after errors"] = "ok"
    return seen


def soak(steps):
    """Many steps and resets with random actions: no errors and no memory growth."""
    import torch

    rng = np.random.default_rng(0)
    rss = lambda: resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024  # noqa: E731
    free = lambda: torch.cuda.mem_get_info()[0] / 2**20  # noqa: E731
    with open_task(cartpole.task_cfg(DEVICE)) as env:
        env.reset(seed=0)
        episodes, marks, start = 0, {}, time.perf_counter()
        for step in range(steps):
            obs, reward, terminated, truncated, _ = env.step(
                rng.uniform(-1, 1, size=1).astype(np.float32)
            )
            assert np.isfinite(reward) and all(
                np.isfinite(v).all() for v in obs["policy"].values()
            ), step
            if terminated or truncated:
                episodes += 1
                env.reset()
            if step == 2000:
                marks["warm"] = (rss(), free())
        elapsed = time.perf_counter() - start
        marks["end"] = (rss(), free())
    report = {
        "steps": steps,
        "episodes": episodes,
        "steps_per_s": steps / elapsed,
        "peak_rss_mb_warm_end": [marks["warm"][0], marks["end"][0]],
        "gpu_free_mb_warm_end": [marks["warm"][1], marks["end"][1]],
    }
    assert episodes > steps / 300 * 0.5, report
    assert marks["end"][0] - marks["warm"][0] < 300, report
    assert marks["warm"][1] - marks["end"][1] < 100, report
    return report


def worker_thread():
    """Open the task as the servers do: make_async, on a worker thread, twice."""
    import asyncio
    import threading

    cartpole.register(DEVICE)

    async def episode():
        env = await registry.make_async(cartpole.ENV_ID)
        try:
            obs, _ = await env.reset(seed=0)
            start = float(obs["policy"]["joint_pos"][cartpole.POLE])
            for _ in range(100):
                obs, *_ = await env.step(np.zeros(1, np.float32))
            return start, float(obs["policy"]["joint_pos"][cartpole.POLE])
        finally:
            await env.close()

    first = asyncio.run(episode())
    second = asyncio.run(episode())
    try:
        in_worker(lambda: open_task(variant(render=True)))
        render_refused = None
    except RuntimeError as error:
        render_refused = str(error)
    report = {
        "main_thread": threading.current_thread() is threading.main_thread(),
        "first_pole_start_end": first,
        "second_pole_start_end": second,
    }
    report["render_off_main_thread"] = render_refused
    assert render_refused and "main thread" in render_refused, report
    assert first == second, report  # same seed, same result in a new thread
    assert abs(first[1]) > abs(first[0]) + 0.1, report
    return report


# ---------------------------------------------------------------- training and serving


def curve(physics, steps, seed, points, num_envs):
    """Train once, then evaluate saved checkpoints to see how learning progresses."""
    from vuer_lab.training import evaluate

    report = cartpole.train_and_evaluate(DEVICE, physics, steps, seed=seed, num_envs=num_envs)
    folder = Path(report["checkpoint"]).parent / "checkpoints"
    saved = sorted(folder.glob("step-*.pt"), key=lambda p: int(p.stem.split("-")[1]))
    picks = [saved[round(i * (len(saved) - 1) / (points - 1))] for i in range(points)]
    rows = []
    for path in dict.fromkeys(picks):
        result = evaluate(cartpole.ENV_ID, path, seed=11, steps=600)
        rows.append([int(path.stem.split("-")[1]), round(result["reward"], 2), result["episodes"]])
    report["curve_step_reward_episodes"] = rows
    return report


def train(physics, steps, seed, min_reward, num_envs):
    report = cartpole.train_and_evaluate(DEVICE, physics, steps, seed=seed, num_envs=num_envs)
    report["num_envs"] = num_envs
    report["min_reward"] = min_reward
    assert report["eval"]["reward"] > min_reward, report
    return report


# ------------------------------------------------------- many copies in one scene


def _state(obs):
    """Joint positions and velocities of every copy, (N, 4)."""
    policy = obs["policy"]
    return np.concatenate([policy["joint_pos"], policy["joint_vel"]], axis=-1)


def vec_parity(steps=600):
    """One copy in IsaacLabVecEnv gives exactly the single environment's results."""
    sequence = actions(steps, amplitude=0.9)
    single = []
    with open_task(cartpole.task_cfg(DEVICE)) as env:
        env.reset(seed=3)
        for action in sequence:
            obs, reward, terminated, truncated, _ = env.step(action)
            row = [_state(obs), reward, terminated, truncated, None]
            if terminated or truncated:
                obs, _ = env.reset()
                row[4] = _state(obs)
            single.append(row)
    episodes = sum(row[4] is not None for row in single)
    assert episodes >= 2, f"the sequence must cross episode ends: {episodes}"
    vec = make_task_vec_env(cartpole.task_cfg(DEVICE), 1)
    state_diff = reward_diff = 0.0
    try:
        vec.reset(seed=3)
        for action, (state, reward, terminated, truncated, after) in zip(sequence, single):
            obs, rewards, term, trunc, info = vec.step(action[None])
            state_diff = max(state_diff, float(np.abs(_state(info["final_obs"])[0] - state).max()))
            reward_diff = max(reward_diff, abs(float(rewards[0]) - reward))
            assert (bool(term[0]), bool(trunc[0])) == (terminated, truncated), (term, trunc)
            if after is not None:
                state_diff = max(state_diff, float(np.abs(_state(obs)[0] - after).max()))
    finally:
        vec.close()
    report = {"steps": steps, "episodes": episodes, "max_state_diff": state_diff,
              "max_reward_diff": reward_diff}
    assert state_diff == 0.0 and reward_diff < 1e-6, report
    return report


def vec_batch(num_envs=8):
    """Copies start apart, act on their own actions only, and reset on their own."""
    import torch

    vec = make_task_vec_env(cartpole.task_cfg(DEVICE), num_envs)
    try:
        obs, _ = vec.reset(seed=0)
        start = _state(obs)
        distinct = len({tuple(np.round(row[:2], 5)) for row in start})
        push = np.zeros((num_envs, 1), np.float32)
        push[0], push[1] = 1.0, -1.0
        for _ in range(12):
            obs, _, terminated, truncated, _ = vec.step(push)
            assert not (terminated | truncated).any(), "a copy ended while pushing"
        moved = _state(obs)[:, 0] - start[:, 0]
        others = moved[2:]

        # The cached rows equal the simulation's own arrays for every copy.
        robot = vec.scene["robot"]

        def direct():
            pos = robot.data.joint_pos.torch - robot.data.default_joint_pos.torch
            return torch.cat([pos, robot.data.joint_vel.torch], dim=-1).cpu().numpy()

        ids = cartpole.CART, cartpole.POLE
        joint_ids = list(vec.rows[0]._joint_ids)
        truth = on_isaac_thread(direct)
        cols = [joint_ids[i] for i in ids] + [len(robot.data.joint_names) + joint_ids[i] for i in ids]
        cache_diff = float(np.abs(truth[:, cols] - _state(obs)).max())

        # Run on without pushing: every copy ends at least once, on its own step.
        ends = np.zeros(num_envs, dtype=int)
        final_checked = 0
        for _ in range(320):
            obs, _, terminated, truncated, info = vec.step(np.zeros((num_envs, 1), np.float32))
            done = terminated | truncated
            ends += done
            assert (info["_final_obs"] == done).all()
            assert (info["episode_steps"][done] == 0).all()
            assert (info["episode_steps"][~done] > 0).all()
            final_checked += int(done.sum())
        report = {
            "num_envs": num_envs,
            "distinct_starts": distinct,
            "cart_moved": [round(float(x), 3) for x in moved],
            "cache_vs_sim_max_diff": cache_diff,
            "episode_ends_per_copy": ends.tolist(),
            "ticks": vec.scene.ticks,
        }
        assert distinct == num_envs, report
        assert moved[0] > others.max() + 0.2 and moved[1] < others.min() - 0.2, report
        assert cache_diff < 1e-6, report
        assert (ends >= 1).all(), report
        return report
    finally:
        vec.close()


def vec_speed(sizes=(1, 64, 1024, 4096), steps=100):
    """Environment steps per second for several numbers of copies."""
    report = {}
    rng = np.random.default_rng(0)
    for n in sizes:
        vec = make_task_vec_env(cartpole.task_cfg(DEVICE), n)
        try:
            vec.reset(seed=0)
            vec.step(np.zeros((n, 1), np.float32))  # warm up
            start = time.perf_counter()
            for _ in range(steps):
                vec.step(rng.uniform(-1, 1, (n, 1)).astype(np.float32))
            seconds = time.perf_counter() - start
        finally:
            vec.close()
        report[str(n)] = {"env_steps_per_s": round(n * steps / seconds), "step_ms": round(1000 * seconds / steps, 2)}
    return report


# ------------------------------------------- Isaac Lab as an installed engine

STOCK_ID = "vuer-lab-isaaclab-test/cartpole-v0"
STOCK_EPISODE_STEPS = 200  # the stock registration's setting, which Isaac Lab must use too

STOCK_MODULE = """\"\"\"A stock cart-pole engine in NumPy: the task id that Isaac Lab replaces.\"\"\"

import numpy as np

from vuer_env import Env, EnvSpec, registry
from vuer_env.spaces import Box, Dict

ID = {stock_id!r}
LIMITS = Box(-np.inf, np.inf, shape=(2,), dtype=np.float32)


class StockCartpole(Env):
    spec = EnvSpec(backend="sim", connection="direct", rate_hz=60.0)
    action_space = Box(-1, 1, shape=(1,), dtype=np.float32)
    observation_space = Dict({{"policy": Dict({{"joint_pos": LIMITS, "joint_vel": LIMITS}})}})

    def __init__(self, episode_steps=300):
        self.episode_steps = episode_steps
        self.rng = np.random.default_rng()

    def _obs(self):
        return {{"policy": {{"joint_pos": self.q.astype(np.float32), "joint_vel": self.v.astype(np.float32)}}}}

    def reset(self, *, seed=None, options=None):
        if seed is not None:
            self.rng = np.random.default_rng(seed)
        self.q = np.array([self.rng.uniform(-1, 1), self.rng.uniform(-0.25, 0.25) * np.pi])
        self.v = np.zeros(2)
        self.t = 0
        return self._obs(), {{}}

    def step(self, action, *, modes=None, dt=None):
        force, dt = 100.0 * float(action[0]), 1 / 60
        theta = self.q[1]
        pole_acc = 9.81 * np.sin(theta) - 0.1 * force * np.cos(theta)
        self.v += dt * np.array([force, pole_acc])
        self.q += dt * self.v
        self.t += 1
        out = abs(self.q[0]) > 3
        reward = (1.0 - self.q[1] ** 2 - 2.0 * out) / 60
        return self._obs(), reward, out, self.t >= self.episode_steps, {{}}

    def close(self):
        pass


def register():
    registry.register(ID, StockCartpole, episode_steps={episode_steps})
"""

ISAAC_MODULE = """\"\"\"Isaac Lab as the engine of the stock cart-pole id.\"\"\"

import dataclasses
import sys

sys.path.insert(0, {examples!r})

import cartpole  # noqa: E402
from vuer_lab_isaaclab import TaskBackend, vec_registrar  # noqa: E402

ID = {stock_id!r}


def task_cfg(episode_steps=300):
    \"\"\"The cart-pole written for Isaac Lab, with the stock registration's settings.\"\"\"
    cfg = cartpole.task_cfg({device!r})
    return dataclasses.replace(cfg, scene=dataclasses.replace(cfg.scene, episode_steps=episode_steps))


backend = TaskBackend(ID, task_cfg)
SIMULATION_FACTORIES = {{ID: "isaac_cartpole:backend"}}
register_vec_envs = vec_registrar(backend)
"""


def _package(folder, name, module, entry_points):
    """Install ``module`` as a distribution on ``folder``: put ``folder`` on PYTHONPATH."""
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{name}.py").write_text(module)
    info = folder / f"{name}-0.1.dist-info"
    info.mkdir(exist_ok=True)
    (info / "METADATA").write_text(f"Metadata-Version: 2.1\nName: {name}\nVersion: 0.1\n")
    (info / "entry_points.txt").write_text(entry_points)


def sim_backend_pkg(root):
    """Two installable packages: a stock cart-pole engine, and Isaac Lab for its id."""
    root = Path(root)
    _package(
        root / "stock", "stock_cartpole",
        STOCK_MODULE.format(stock_id=STOCK_ID, episode_steps=STOCK_EPISODE_STEPS),
        "[vuer_env.envs]\nstock-cartpole = stock_cartpole:register\n",
    )
    _package(
        root / "isaac", "isaac_cartpole",
        ISAAC_MODULE.format(
            stock_id=STOCK_ID, device=DEVICE,
            examples=str(Path(cartpole.__file__).resolve().parent),
        ),
        "[vuer_env.sim_backends]\nisaac-cartpole = isaac_cartpole:SIMULATION_FACTORIES\n"
        "[vuer_env.vec_envs]\nisaac-cartpole = isaac_cartpole:register_vec_envs\n",
    )
    return {"root": str(root), "id": STOCK_ID}


def sim_backend(stock_only, num_envs, steps, min_reward):
    """The stock id runs on the stock engine, or on Isaac Lab once its backend is installed."""
    from vuer_env.vector import SyncVecEnv, make_vec
    from vuer_lab_isaaclab import IsaacLabEnv, IsaacLabVecEnv

    with make(STOCK_ID) as env:
        engine = type(env).__name__
        if stock_only:
            assert engine == "StockCartpole", engine
            envs = make_vec(STOCK_ID, 4)
            assert isinstance(envs, SyncVecEnv), type(envs)
            envs.close()
            return {"engine": engine, "vec": type(envs).__name__}
        assert isinstance(env, IsaacLabEnv), engine
        # The stock setting reaches Isaac Lab: with no push, the pole falls and the
        # cart stays on the track, so the episode ends at the stock length.
        env.reset(seed=0)
        for length in range(1, 400):
            _, _, terminated, truncated, _ = env.step(np.zeros(1, np.float32))
            if terminated or truncated:
                break
        assert (truncated, length) == (True, STOCK_EPISODE_STEPS), (terminated, truncated, length)
    envs = make_vec(STOCK_ID, 8)
    try:
        assert isinstance(envs, IsaacLabVecEnv), type(envs)
        assert envs.cfg.scene.episode_steps == STOCK_EPISODE_STEPS
        envs.reset(seed=0)
        envs.step(np.zeros((8, 1), np.float32))
    finally:
        envs.close()
    report = cartpole_training(STOCK_ID, num_envs, steps, seed=1)
    report.update(engine=engine, vec="IsaacLabVecEnv", episode_steps=length, min_reward=min_reward)
    assert report["eval"]["reward"] > min_reward, report
    return report


def cartpole_training(target, num_envs, steps, seed):
    """Train ``target`` with the cart-pole example's settings, then evaluate 600 steps."""
    import tempfile

    from vuer_lab.config import configured
    from vuer_lab.training import evaluate
    from vuer_lab.training import train as run_training

    output = Path(tempfile.mkdtemp(prefix="vuer-lab-isaaclab-")) / "run"
    start = time.perf_counter()
    checkpoint = run_training(configured({
        "target": target, "seed": seed, "num_envs": num_envs, "total_steps": steps,
        "rollout_steps": 16, "hidden_dims": (32, 32), "normalize_observations": False,
        "learning_rate": 0.001, "output": str(output),
    }))
    seconds = time.perf_counter() - start
    return {"num_envs": num_envs, "train_seconds": seconds,
            "eval": evaluate(target, checkpoint, seed=11, steps=600)}


def make_bundle(root):
    """A local task bundle whose Isaac Lab backend registers the cart-pole task."""
    root = Path(root)
    (root / "backends").mkdir(parents=True, exist_ok=True)
    (root / "backends" / "isaaclab.py").write_text(
        "import sys\n"
        f"sys.path.insert(0, {str(EXAMPLES)!r})\n"
        "import cartpole\n\n\n"
        "def register_tasks():\n"
        "    return cartpole.register()\n"
    )
    manifest = {
        "name": "cartpole-test",
        "entries": {
            "cartpole": {
                "kind": "task",
                "backends": {"isaaclab": "#isaaclab-backend"},
                "defaultBackend": "isaaclab",
            },
            "isaaclab-backend": {"kind": "backend", "path": "backends/isaaclab.py"},
        },
    }
    (root / "bundle.json").write_text(json.dumps(manifest, indent=2))
    return {"bundle": str(root), "task": cartpole.ENV_ID}


def remote_client(target, episode_steps):
    """Drive the served task like a local one."""
    with make(target, token=os.environ.get("VUER_ENV_TOKEN")) as env:
        assert env.action_space.shape == (1,), env.action_space
        obs, _ = env.reset(seed=0)
        start = float(obs["policy"]["joint_pos"][cartpole.POLE])
        steps = 0
        for steps in range(1, episode_steps + 1):
            obs, reward, terminated, truncated, _ = env.step(np.zeros(1, np.float32))
            assert np.isfinite(reward)
            if terminated or truncated:
                break
        end = float(obs["policy"]["joint_pos"][cartpole.POLE])
        env.reset(seed=1)
        cart0 = float(env.step(np.zeros(1, np.float32))[0]["policy"]["joint_pos"][0])
        for _ in range(10):
            obs, *_ = env.step(np.ones(1, np.float32))
        moved = float(obs["policy"]["joint_pos"][0]) - cart0
    report = {"steps": steps, "pole_start_end": [start, end], "cart_move_push_right": moved}
    assert steps == episode_steps and abs(end) > abs(start) + 0.1 and moved > 0.01, report
    return report


def remote_train(target, workdir):
    from vuer_lab.config import configured
    from vuer_lab.training import evaluate
    from vuer_lab.training import train as run_training

    cfg = configured(
        {
            "target": target,
            "seed": 1,
            "total_steps": 4096,
            "rollout_steps": 64,
            "hidden_dims": (32, 32),
            "output": str(Path(workdir) / f"remote-{int(time.time() * 1000)}"),
        }
    )
    checkpoint = run_training(cfg)
    result = evaluate(target, checkpoint, seed=2, steps=300)
    return {"checkpoint": str(checkpoint), "eval": result}


def cli_check(stdout_file, min_reward):
    """Read the JSON that ``vuer-lab play`` printed."""
    lines = [line for line in Path(stdout_file).read_text().splitlines() if line.startswith("{")]
    result = json.loads(lines[-1])
    assert result["reward"] > min_reward, result
    return result


def main():
    if os.environ.get("VUER_TEST_STACKS"):
        import faulthandler
        import signal

        # kill -USR1 <pid> prints every thread's stack, to debug a hang.
        faulthandler.register(signal.SIGUSR1, all_threads=True)
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="stage", required=True)
    for name in ("determinism", "rigid_reset", "camera", "errors", "worker_thread"):
        sub.add_parser(name)
    for name in ("vec_parity", "vec_batch", "vec_speed"):
        sub.add_parser(name)
    p = sub.add_parser("curve")
    p.add_argument("--num-envs", type=int, default=1)
    p.add_argument("--physics", default=None)
    p.add_argument("--steps", type=int, default=200000)
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--points", type=int, default=8)
    p = sub.add_parser("parity_ours")
    p.add_argument("out")
    p = sub.add_parser("parity_native")
    p.add_argument("out")
    p = sub.add_parser("parity_compare")
    p.add_argument("ours")
    p.add_argument("native")
    p = sub.add_parser("usd_default")
    p.add_argument("workdir")
    p = sub.add_parser("soak")
    p.add_argument("--steps", type=int, default=30000)
    p = sub.add_parser("train")
    p.add_argument("--num-envs", type=int, default=1)
    p.add_argument("--physics", default=None)
    p.add_argument("--steps", type=int, default=50000)
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--min-reward", type=float, default=MIN_REWARD)
    p = sub.add_parser("sim_backend_pkg")
    p.add_argument("root")
    p = sub.add_parser("sim_backend")
    p.add_argument("--stock-only", action="store_true")
    p.add_argument("--num-envs", type=int, default=64)
    p.add_argument("--steps", type=int, default=200000)
    p.add_argument("--min-reward", type=float, default=5.0)
    p = sub.add_parser("make_bundle")
    p.add_argument("root")
    p = sub.add_parser("remote_client")
    p.add_argument("target")
    p.add_argument("--episode-steps", type=int, default=300)
    p = sub.add_parser("remote_train")
    p.add_argument("target")
    p.add_argument("workdir")
    p = sub.add_parser("cli_check")
    p.add_argument("stdout_file")
    p.add_argument("--min-reward", type=float, default=MIN_REWARD)
    args = vars(parser.parse_args())
    stage = args.pop("stage")
    report = globals()[stage](**args)
    print("RESULT " + json.dumps(report), flush=True)


if __name__ == "__main__":
    main()
