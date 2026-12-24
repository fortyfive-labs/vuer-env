"""Lift the cube, then place it in the tray, on one simulated robot and scene."""

import argparse
import json
import sys
from pathlib import Path

import mujoco as mj
import numpy as np

from vuer_lab.robots import joint_positions
from vuer_lab.tasks import TaskRegistry

TASKS = Path(__file__).resolve().parents[2] / "packages/vuer-lab/examples/tasks"
sys.path.insert(0, str(TASKS))

from cube_lift import cube_lift  # noqa: E402
from pick_place import pick_place  # noqa: E402
from scene import YamScene  # noqa: E402
from verifiers import CubeLiftVerifier, PickPlaceVerifier  # noqa: E402


def make_host(root, *, box=False):
    scene = YamScene(root, box=box)
    tasks = TaskRegistry()
    tasks.register("cube_lift", cube_lift())
    tasks.register("pick_place", pick_place())
    return tasks.make(
        {"task": "cube_lift"},
        scene=scene,
        robot=joint_positions(scene.joint_space),
        verifiers={"cube_lift": CubeLiftVerifier(), "pick_place": PickPlaceVerifier()},
    )


def lift_commands(host, *, rise_m=0.19, hold_ticks=75):
    """Grasp the cube, raise it, hold it for some control steps, then open the gripper."""
    world = host.scene.world
    start = host.scene.data.qpos.copy()
    cube = start[8:11]
    grasp = cube + [0, 0, 0.006]
    top = cube + [0, 0, rise_m + 0.006]
    scratch = mj.MjData(world.model)
    scratch.qpos[:] = start
    space = host.scene.joint_space
    previous, commands = start[:7], []
    for target, grip, ticks in (
        (cube + [0, 0, 0.10], 0.034, 65),
        (grasp, 0.034, 45),
        (grasp, 0.011, 25),
        (top, 0.011, 90),
        (top, 0.011, hold_ticks),
        (top, 0.034, 25),
    ):
        # Near the top the wrist reaches its limit, so the gripper tilts slightly.
        end = np.r_[world._solve(scratch, target), grip].clip(space.low, space.high)
        t = (np.arange(1, ticks + 1) / ticks)[:, None]
        commands.append(previous + (end - previous) * t**2 * (3 - 2 * t))
        previous = end
    return np.concatenate(commands)


def place_commands(host):
    return host.scene.world.expert(host.scene.data.qpos.copy())


def run_episode(host, task, plan, *, seed):
    """Run one open-loop episode to its step limit and return the host's verdict."""
    host.select_task({"task": task})
    host.reset(seed=seed)
    commands = plan(host)
    ended = False
    while not ended:
        # The host switches tasks only after an episode ends, so hold the last command.
        command = commands[min(host.step_count, len(commands) - 1)]
        _, _, terminated, truncated, _ = host.step(command)
        ended = terminated or truncated
    return host.last_verified


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle", type=Path, help="directory of the pulled YAM bundle")
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()
    with make_host(args.bundle) as host:
        for task, plan in (("cube_lift", lift_commands), ("pick_place", place_commands)):
            verdict = run_episode(host, task, plan, seed=args.seed)
            print(json.dumps({"task": task, "seed": args.seed, "verified": verdict}))


if __name__ == "__main__":
    main()
