"""Present the YAM workcell as a Vuer Lab scene, so a host can switch its tasks."""

import mujoco as mj
import numpy as np
from vuer_env.spaces import JointSpace

from vuer_lab.scene import SceneCfg
from yam import HORIZON, SUBSTEPS, Workcell


class Robot:
    """Six arm joints in radians and one coupled finger in metres."""

    def __init__(self, scene):
        self._scene = scene

    @property
    def joint_positions(self):
        return self._scene.data.qpos[:7]

    def set_joint_positions(self, targets):
        self._scene.data.ctrl[:] = targets


class Cube:
    def __init__(self, scene):
        self._scene = scene

    @property
    def position_m(self):
        return self._scene.data.qpos[8:11]

    @property
    def grasped(self):
        """Whether both fingers touch the cube."""
        left, right, _, _ = self._scene.contacts()
        return left and right


class Tray:
    def __init__(self, scene):
        self._scene = scene

    def supports(self, cube):
        """Whether the cube touches the tray base."""
        return self._scene.contacts()[2]


class YamScene:
    """Real contact physics behind the interface that ``TaskRegistry.make`` expects."""

    def __init__(self, root, *, box=False, episode_steps=HORIZON):
        self.world = Workcell(root, box=box)
        model = self.world.model
        self.config = SceneCfg(
            root / "scenes/cube-lift/scene.xml",
            physics_dt=model.opt.timestep,
            decimation=SUBSTEPS,
            episode_steps=episode_steps,
        )
        joints = [model.joint(i) for i in range(7)]
        low, high = np.array([joint.range for joint in joints]).T
        self.joint_space = JointSpace([joint.name for joint in joints], low, high)
        self.data = self.world.reset(0)
        self.robot = Robot(self)
        self.entities = {"cube": Cube(self), "tray": Tray(self)}

    def contacts(self):
        return self.world._contacts(self.data)

    def reset(self, *, seed, options):
        self.data = self.world.reset(seed)

    def step(self):
        mj.mj_step(self.world.model, self.data)

    def close(self):
        pass
