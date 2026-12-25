# Weld a tool to a wrist

Drag the Rizon 4S to rotate it. Click or tap to inspect the V2 hand. The blue point marks the fixed joint. The model views come from the MuJoCo bench at its home pose. The marker projects the joint anchor from the [exported USD snapshot](https://vuer-lab.dreamlake.ai/examples/rizon-home.usda).

## Export the Python mount

The Vuer Lab preview can write a pose-only USD stage with `usd-core` installed. Pass the world pose of the wrist as metres and an xyzw quaternion. For the Rizon bench, `vendor_flange` is a MuJoCo site.

```python
from vuer_lab.examples.rizon import assemble
from vuer_lab.usd import export_welds

arm = assemble()
flange = (0.5110261755, -0.1129791692, 0.6474799344,
          0.0007065673, 0.9999595437, 0.0005555086, 0.0089500342)
stage = export_welds(arm, "rizon.usda", frames={"vendor_flange": flange})
```

The file stores the wrist and hand transforms and their fixed joint. The arm links, meshes, actuators and controllers stay in the source model. Reopening the exported stage reproduces the MuJoCo hand position and orientation to within 1e-7 for each translation and rotation matrix component.

## Inspect the offsets with a simple tool

Place the same tool on both sides of a workcell. Mount the right tool on a wrist, then rotate the wrist. The left tool should stay where you put it.

[Open the 3D viewer](https://vuer-lab.dreamlake.ai/examples/composition-viewer/) to inspect the straight and rotated poses. You can also [load your own build locally or with Modal](composition-modal-build.md).

![The tool socket and wrist offset meet 53 cm above the floor.](https://vuer-lab.dreamlake.ai/examples/wrist-assembly.svg)

[Download the OpenUSD example](https://vuer-lab.dreamlake.ai/examples/tool-to-wrist.zip). It includes four small USDA layers and a Python check. You need Python 3.11 and [uv](https://docs.astral.sh/uv/). Extract the archive and run this command inside the extracted directory.

```sh
uv run --no-project --with usd-core==26.11 python verify.py
```

The check compares both position and orientation. The joint frames meet at `(0.3, 0, 0.53)` metres with the wrist upright and at `(0.3, -0.03, 0.5)` after rotation. You can inspect the assembled poses without running a physics solver.

## What belongs in each layer?

1. **tool.usda** defines one housing and a named translation operation.
2. **layout.usda** references that asset at `/World/Left` and `/World/Right`. Each instance has its own position.
3. **mounted.usda** uses the layout as a sublayer. It overrides the right tool’s translation and adds a fixed joint. Both tools retain their shared geometry.
4. **rotated.usda** changes the wrist, tool and joint rotations. It authors the new tool pose explicitly. The check catches mismatched frames before simulation.

The stronger layer can change one property without repeating the whole tool. This excerpt from `mounted.usda` replaces the right tool’s translation vector. The op order comes from the referenced asset.

```usda
over "Right"
{
    double3 xformOp:translate:placement = (0.3, 0, 0.48)
}
```

## Which way does the weld go?

Start at the tool socket and attach it to the wrist. In this example the tool is body 0 and the wrist is body 1. Each anchor is expressed in its own body’s coordinates.

```usda
def PhysicsFixedJoint "ToolToWrist"
{
    rel physics:body0 = </World/Right>
    rel physics:body1 = </World/Wrist>
    point3f physics:localPos0 = (0, 0, 0.05)
    point3f physics:localPos1 = (0, 0, 0.03)
}
```

The wrist origin is 50 cm above the floor. Add its 3 cm offset to get the 53 cm anchor height. The tool socket sits 5 cm above the tool origin, so place that origin at 48 cm. When frames rotate, compare their full world transforms. Swapping body order also requires swapping the two local frames.

## Is a weld specific to MuJoCo?

A weld locks relative position and orientation. The three representations below describe that same intent.

- **Vuer Lab** records the target frame, tool socket and relative pose when you call `weld_to()`. The call updates the arm in memory. It does not write a USD file.
- **OpenUSD** uses a [PhysicsFixedJoint](https://openusd.org/release/api/class_usd_physics_fixed_joint.html) with a local frame on each body. In this example, `localPos0` and `localRot0` describe the tool socket. `localPos1` and `localRot1` describe the wrist offset. The two frames must coincide in world space.
- **MuJoCo** provides an [equality weld](https://mujoco.readthedocs.io/en/stable/XMLreference.html#equality-weld) that the solver enforces between bodies. For a permanent mount, Vuer Lab’s `mjcf.assemble()` instead attaches the tool’s fixed root under the wrist in the model tree. The fingers keep their joints.

The preview reads poses exported from the authored USD layers. Choose **Layout** to see the unattached parts. **Straight** and **Rotated** show the two fixed-joint configurations. The readout compares the two anchors in space. The viewer does not simulate a constraint.

## How does this look in Vuer Lab?

**API preview.** This example requires the Vuer Lab composition preview. The OpenUSD files above run independently of Vuer Lab.

```python
from vuer_lab import Robot, load

arm = Robot.load("arm", frames={"wrist": (0.3, 0, 0.5, 0, 0, 0, 1)})
tool = load("tool", frames={"socket": (0, 0, 0.05, 0, 0, 0, 1)})
left = tool.place(name="left", position=(-0.3, 0, 0))
hand = tool.weld_to(
    arm.frames["wrist"],
    name="right",
    socket="socket",
    position=(0, 0, 0.03),
    orientation=(0, 0, 0, 1),
)
robot = arm
print(robot.mounts["right"].resolve()[:3])
```

Expect approximately `(0.3, 0, 0.48)`. The weld updates the arm in place and returns the mounted hand. `robot = arm` gives that same arm another name. A second weld with the same mount name raises an error. Vuer uses quaternion order `xyzw`. USDA writes the real component first, in `wxyz` order.

## How do named frames work?

The `frames` mapping gives names to coordinate systems on an asset. A coordinate system has an origin and an orientation. Choose the value according to where that information comes from.

- `frames={"wrist": "link_7"}` tells the simulator to look up the body named `link_7`. The wrist frame moves with that link.
- `frames={"socket": (0, 0, 0.05, 0, 0, 0, 1)}` defines a socket 5 cm along the tool’s local Z axis with no rotation.

The call `tool.weld_to(arm.frames["wrist"], name="right", socket="socket")` aligns those frames. Add `position=(0, 0, 0.03)` to put the socket 3 cm along the wrist’s local Z axis. The socket stays 5 cm from the tool origin.

The expression `arm.frames["wrist"]` identifies both the arm and the attachment point. If you omit `frames`, the provider resolves the names when it assembles the model. For the MuJoCo adapter, give the parent frame a body name. The numeric wrist in the example above lets you check the geometry without a simulator.

Use `place()` for provider-defined attributes such as surface material. Each call preserves the explicit overrides in `placement_layers`. A later value replaces the earlier value for that top-level key. A provider can validate those options and apply them to its scene. Pass tool-specific options through `weld_to(..., options={...})`. The weld’s position and orientation are always relative to the target wrist.

See [OpenUSD asset references](https://openusd.org/release/tut_referencing_layers.html), [transform operations](https://openusd.org/release/api/class_usd_geom_xformable.html) and [joint frames](https://openusd.org/release/api/class_usd_physics_joint.html).
