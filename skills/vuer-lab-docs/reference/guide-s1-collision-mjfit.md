# S1 robot collision (mjfit)

In the default S1 sim model, the robot has no collision geoms. The arms go
through the table, and the robot does not detect self-collision. The `mjfit`
variant adds convex collision pieces to each link. The pieces cover the visual
meshes. MuJoCo collides them natively.

## Use

```python
from vuer_env import registry

env = registry.make("fortyfive/s1-tabletop-mjfit-mujoco-v0")  # the tabletop with robot collision
env = registry.make("fortyfive/s1-tabletop-mujoco-v0", collision="mjfit")  # the same model
env = registry.make("fortyfive/s1-lab-mjfit-mujoco-v0")  # the lab room with robot collision
```

In the lab room, the default env has one collision cylinder on the chassis
(radius 0.32 m). The lab mjfit env does not add this cylinder, because the
chassis pieces replace it. All links collide with the walls and the furniture.

| Item | Value |
|---|---|
| Config field | `collision`: `"none"` (default) or `"mjfit"` on `rigs.sim.tabletop.S1Tabletop` |
| Model | `packages/rigs/src/rigs/sim/assets/s1_tabletop/s1_tabletop_mjfit.xml` (the tabletop model, plus the pieces) |
| Pieces | 301 convex mesh geoms on 39 links. Geom group 3, contype 1, conaffinity 1, density 0 |
| Visuals | Not changed. The cameras and the LiDAR rays do not see group 3 |
| Inertias | Not changed (density 0) |
| Excludes | 14 body pairs (see below) |

## How the pieces are made

`scripts/build_s1_mjfit_collision.py` makes the pieces from the visual meshes of
the DreamLake bundle `fortyfive/astribot-s1` (entry `s1-vendor-aos`, version @5,
`model/mjcf/robot/s1_kinematic.xml`). Only this script uses
[mjfit](https://github.com/younghyopark/mjfit) (optional extra `mjfit`, pinned
to commit `5833f46`). The sim reads only the MJCF.

For each link, the script does these steps:

1. It samples the visual surface in the link frame (2 mm spacing).
2. It selects an extrusion frame: the link axes or the principal axes of the
   surface. Then it cuts the link into 1 to 8 slabs along one axis.
3. For each slab, it makes two candidates:
   - the exact 2-D convex hull of the slab points (one prism);
   - the outline of the covering cells (4 mm grid, holes included), simplified
     outward only and cut into convex polygons with mjfit
     (`mjfit._polygon.triangulate`, then a merge of the triangles).
4. A small search selects the frame, the axis, the slab count and the candidate
   for each slab. The result has the smallest volume with 10 pieces or fewer per
   link.
5. Each convex polygon is extruded over its slab: one convex prism. If a visual
   vertex is outside the prisms, the script moves the prism edges outward with
   `mjfit._polygon.offset_outward`.

The chassis and the wheel pieces start 2 cm above the floor. Thus the parked
base does not touch the floor.

**Excludes.** Body pairs that touch at the zero pose or at the home pose are
excluded: each upper arm and the torso, the head and the torso, and two torso
links. Arm links one joint apart (elbow and wrist) are also excluded. With the
envelope margin, their pieces touch at most poses, but the joint limits keep
the real links apart.

**mjfit API.** The script uses the private module `mjfit._polygon`
(`triangulate`, `convex_hull`, `offset_outward`, `is_convex`, `signed_area`).
mjfit has no public 2-D API. The dependency is pinned to one commit, so a change
in mjfit cannot change the pieces silently.

**Extrusion fit.** Most S1 links are not extrusions: they are rounded shells
that taper. Thus 269 of 277 slabs use the convex hull candidate. Only 8 slabs
use the mjfit decomposition of a non-convex outline (torso link 1, wrist link 6,
the finger links L1 and R1). The pieces are stacked prisms. They are not a
lofted hull.

<img src="/media/s1-mjfit-collision.jpg" alt="The S1 at home, three views. Top: the visual meshes. Bottom: the mjfit pieces (orange) over the visual meshes" />

## Comparison

Measured with `examples/s1_mjfit_collision_compare.py` on the RTX PRO 6000
workstation (CPU MuJoCo 3.17, physics step 4 ms). The evidence is in
`docs/evidence/s1-mjfit/` (`compare.json`, `links.json`).

| Measure | Default (`collision="none"`) | mjfit |
|---|---|---|
| Geoms, tabletop model | 56 | 357 |
| Robot collision geoms | 0 (the library model: 6 gripper boxes) | 301 |
| Compile time, tabletop model | 0.057 s | 0.077 s |
| Compile time, library model | 0.54 s | 0.56 s |
| Physics steps per second, both arms swing | 57,297 (229x real time) | 31,106 (124x real time) |
| Self contacts at home | 0 | 0 |
| Random arm poses with self contact (500, SDK ranges) | 0 (no geoms) | 139 (most: arm and head) |
| Gripper pushed 9 cm into the table top | goes through: lowest point at 0.673 m | stops on the top: 0.761 m (top at 0.760 m) |
| Visual vertices outside the pieces | (no pieces) | 0 |
| Volume of all pieces | (no pieces) | 123.6 L (one 3-D convex hull per link: 129.4 L) |

**Envelope error** per link group: the distance from the surface of the pieces
to the nearest visual surface (`links.json`).

| Links | Max | Mean |
|---|---|---|
| Gripper base and fingers | 7 to 15 mm | 1.1 to 2.4 mm |
| Arm links 1 to 7 | 15 to 45 mm | 2.7 to 6.1 mm |
| Torso and head | 13 to 82 mm | 2.6 to 14.6 mm |
| Chassis | 93 mm | 19.7 mm |
| Wheels | 21 mm | 3.3 mm |

The maximum is at slab corners, where a slab hull fills a concave region of the
shell. The wheel bottoms (2 cm above the floor) are the only visual parts that
are outside the pieces. This is intentional.

## Library model

The S1 model is a DreamLake bundle entry (`fortyfive/astribot-s1`, entry `s1-vendor-aos`), pinned in `rigs.robots.assets` by version and content hash (`S1_VERSION`, `S1_CONTENT`).
Version @6 holds the pieces: `model/mjcf/robot/s1_kinematic_mjfit.xml` (load this model),
`kinematic_visual_mjfit.xml`, `collision_mjfit.xml` and `scene_kinematic_mjfit.xml` (with a floor).
The script built them from version @5 (the CAD lens-centre camera mount). The other files are the same as in @5.
The tabletop and lab environments do not load the bundle model: `s1_tabletop_mjfit.xml` in this repository holds the same pieces.
A test (`tests/test_s1_mjfit.py`) compares the piece names of the two models.
When the S1 model changes, run the script with `--tabletop --library-out`, push a new bundle version, then update `S1_VERSION` and `S1_CONTENT`.

## Limits

- The pieces are conservative. Contacts start up to a few centimetres before the
  visual meshes touch (see the envelope error).
- In the library variant, the gripper boxes of the source model are off. The
  finger pieces replace them.
- The step rate is about half of the default model.
- `s1_tabletop_mjfit.xml` is `s1_tabletop.xml` plus the pieces. When the default
  model changes, run the script again (a test compares the two models).
