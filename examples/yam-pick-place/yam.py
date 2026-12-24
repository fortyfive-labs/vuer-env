"""Contact-based pick and place on the YAM model from the pinned lift bundle.

These targets are for the simulated position servos only. The expert commands
the six arm joints and one coupled finger. It never sets the cube pose in flight.
"""

import json
from hashlib import sha256
from pathlib import Path

import mujoco as mj
import numpy as np

BUNDLE = "fortyfive/yam-cube-lift"
VERSION = 2
TRAY = np.array([0.31, 0.115, 0.0])
TICKS = (65, 45, 25, 45, 65, 45, 25, 50)
HORIZON = sum(TICKS)
SUBSTEPS = 10


class Workcell:
    """The YAM arm, a free cube, a fixed tray, and an optional obstruction."""

    def __init__(self, root: Path, *, box=False):
        index = json.loads((root / ".dreamlake/bundle-index.json").read_text())
        if (index["bundle"], index["version"]) != (BUNDLE, VERSION):
            raise ValueError(f"Expected {BUNDLE}@{VERSION}")
        self.snapshot = index["rootHash"]
        settings = root / "tasks/yam-cube-lift/simulation.json"
        # The index identifies the upstream release. Also detect local changes
        # to the model, meshes and this example's procedural scene and controls.
        digest = sha256(Path(__file__).read_bytes())
        for path in (
            settings,
            *sorted(root.glob("scenes/cube-lift/*.xml")),
            *sorted(root.glob("robots/yam/assets/*.stl")),
        ):
            digest.update(path.relative_to(root).as_posix().encode())
            digest.update(sha256(path.read_bytes()).digest())
        self.inputs = digest.hexdigest()
        cfg = json.loads(settings.read_text())
        spec = mj.MjSpec.from_file(str(root / "scenes/cube-lift/scene.xml"))
        spec.option.timestep = 0.002
        spec.option.integrator = mj.mjtIntegrator.mjINT_IMPLICITFAST
        spec.option.cone = mj.mjtCone.mjCONE_ELLIPTIC
        spec.option.impratio = 10
        spec.body("arm").pos[2] = cfg["arm_base_height"]
        self.home = np.array(cfg["home_position"])
        self.home[6:] = [0.034, -0.034]
        # The lift task uses relative commands. This demo instead uses absolute
        # joint targets with gravity compensation and the arm's force limits.
        for body in spec.bodies:
            if body.name not in ("cube", "world"):
                body.gravcomp = 1
        for joint, kp, kv, limit in zip(
            cfg["arm_joints"][:-1],
            (500, 500, 500, 100, 60, 20, 1000),
            (30, 30, 30, 4, 3, 1.5, 10),
            cfg["motor_force_limits"],
            strict=True,
        ):
            spec.joint(joint).armature = 0.2 if joint == "left_finger" else 0.025
            motor = spec.add_actuator(
                name=joint,
                target=joint,
                trntype=mj.mjtTrn.mjTRN_JOINT,
                forcelimited=True,
                forcerange=(-limit, limit),
            )
            motor.set_to_position(kp=kp, kv=kv)
        for geom in spec.geoms:
            if geom.name.startswith(("lf_down", "rf_down")):
                geom.condim, geom.priority = 6, 1
                geom.friction = (1.0, 0.005, 0.0005)
                geom.solref = (0.006, 1.0)

        tray = spec.worldbody.add_body(name="tray", pos=TRAY)
        cuboid = mj.mjtGeom.mjGEOM_BOX
        tray.add_geom(
            name="tray_base", type=cuboid, pos=[0, 0, 0.002], size=[0.07, 0.07, 0.002]
        )
        for side in (-1, 1):
            tray.add_geom(
                type=cuboid, pos=[side * 0.067, 0, 0.014], size=[0.003, 0.07, 0.014]
            )
            tray.add_geom(
                type=cuboid, pos=[0, side * 0.067, 0.014], size=[0.07, 0.003, 0.014]
            )
        if box:
            spec.worldbody.add_geom(
                name="box",
                type=cuboid,
                pos=[0.325, 0.023, 0.07],
                size=[0.055, 0.015, 0.07],
            )
        self.model = spec.compile()
        layout = [self.model.joint(i).name for i in range(self.model.njnt)]
        if layout != [*cfg["arm_joints"], "cube_free"]:
            raise ValueError(f"Unexpected joint order: {layout}")

    def reset(self, seed):
        data = mj.MjData(self.model)
        data.qpos[:8] = self.home
        data.qpos[8:10] = [0.31, -0.095] + np.random.default_rng(seed).uniform(
            -0.035, 0.035, 2
        )
        data.ctrl[:] = self.home[:7]
        mj.mj_forward(self.model, data)
        return data

    def _solve(self, data, target):
        """Find a downward grasp by iterating on the end-effector Jacobian."""
        grasp = data.site("grasp_site")
        down = np.diag([-1.0, 1.0, -1.0])
        jac = np.empty((6, self.model.nv))
        for _ in range(40):
            mj.mj_fwdPosition(self.model, data)
            rotation = grasp.xmat.reshape(3, 3)
            angular = 0.5 * np.cross(rotation.T, down.T).sum(axis=0)
            error = np.r_[target - grasp.xpos, angular]
            if np.linalg.norm(error) < 1e-7 and np.allclose(rotation, down, atol=1e-6):
                return data.qpos[:6].copy()
            mj.mj_jacSite(self.model, data, jac[:3], jac[3:], grasp.id)
            delta = np.linalg.solve(jac[:, :6], error)
            data.qpos[:6] += np.clip(delta, -0.15, 0.15)
        raise ValueError(f"Cannot reach grasp pose {target}")

    def expert(self, start):
        # Solve in a separate scratch state. Only the joint targets enter the rollout.
        scratch = mj.MjData(self.model)
        scratch.qpos[:] = start
        cube = start[8:11]
        wide, closed = 0.034, 0.011
        grasp = cube + [0, 0, 0.006]
        drop = TRAY + [0, 0, 0.045]
        above = TRAY + [0, 0, 0.13]
        waypoints = (
            (cube + [0, 0, 0.10], wide),
            (grasp, wide),
            (grasp, closed),
            (cube + [0, 0, 0.11], closed),
            (above, closed),
            (drop, closed),
            (drop, wide),
            (above, wide),
        )
        prev = start[:7]
        commands = []
        for (target, grip), ticks in zip(waypoints, TICKS, strict=True):
            end = np.r_[self._solve(scratch, target), grip]
            t = (np.arange(1, ticks + 1) / ticks)[:, None]
            commands.append(prev + (end - prev) * t**2 * (3 - 2 * t))
            prev = end
        return np.concatenate(commands)

    def _contacts(self, data):
        sides = set()
        box = False
        for contact in data.contact:
            names = {self.model.geom(i).name for i in contact.geom}
            box |= "box" in names
            if "cube_geom" in names:
                sides.update(names - {"cube_geom"})
        return [
            any(name.startswith(prefix) for name in sides)
            for prefix in ("lf_down", "rf_down", "tray_base")
        ] + [box]

    def run(self, data, actions, *, playback=None):
        """Return T actuator commands, T+1 measured states, and per-state contact flags."""
        if actions.shape != (HORIZON, 7) or not np.isfinite(actions).all():
            raise ValueError("Invalid absolute joint targets")
        poses, speeds = [data.qpos.copy()], [data.qvel.copy()]
        contacts = [self._contacts(data)]
        for i, action in enumerate(actions, 1):
            data.ctrl[:] = action
            if playback is None:
                mj.mj_step(self.model, data, nstep=SUBSTEPS)
            else:
                data.qpos[:] = playback["qpos"][i]
                data.qvel[:] = playback["qvel"][i]
                data.time = playback["time"][i]
            mj.mj_forward(self.model, data)
            poses.append(data.qpos.copy())
            speeds.append(data.qvel.copy())
            contacts.append(self._contacts(data))
        return {
            "qpos": np.stack(poses),
            "qvel": np.stack(speeds),
            "actions": actions,
            "time": np.arange(HORIZON + 1) * self.model.opt.timestep * SUBSTEPS,
            "contacts": np.array(contacts),
        }


def score(trace):
    """Measure a two-sided lift followed by a stable, unassisted placement."""
    left, right, base, box = trace["contacts"].T
    cube = trace["qpos"][:, 8:11]
    lifted = left & right & (cube[:, 2] > 0.1)
    inside = (np.abs(cube[:, :2] - TRAY[:2]) < 0.044).all(axis=1)
    stable = np.linalg.norm(trace["qvel"][:, 8:11], axis=1) < 0.01
    released = base & inside & stable & ~left & ~right
    return {
        "success": bool(lifted.any() and released[-10:].all()),
        "peak_height_m": float(cube[:, 2].max()),
        "box_contact": bool(box.any()),
        "final_xyz_m": cube[-1].tolist(),
    }
