# Convert scene formats (`rigs convert`)

`rigs.convert` converts scene files:

| From | To | Function | Use |
|---|---|---|---|
| USD | MJCF | `usd_to_mjcf(stage_or_path, out_dir)` | MuJoCo simulation |
| USD | GLB | `usd_to_glb(stage_or_path, out_path)` | Web viewer |
| USD | URDF | `usd_to_urdf(stage_or_path, out_dir)` | One URDF for each articulation |
| MJCF | USD | `mjcf_to_usd(mjcf_path, out_path)` | Isaac Sim (S1 tabletop model) |

`convert(src, to)` adds a content cache. The command `rigs-convert` gives the same functions.

## Install

The converters need the `convert` extra (`usd-core`, `trimesh`, `blake3`, `scipy`):

```sh
uv sync --extra convert
```

The core package and `vuer_env` do not import these libraries. A test makes sure of this.

## Command

```sh
rigs-convert --src scene.usda --to mjcf          # MJCF for MuJoCo
rigs-convert --src scene.usda --to glb --out web # GLB, also copied to web/
rigs-convert --src scene.usda --to urdf          # one URDF per articulation
rigs-convert --src s1_tabletop.xml --to usd      # MJCF to USD
rigs-convert --help
```

The command prints the path of the output. The output is in `~/.cache/rigs/convert/<key>/`.
Set `RIGS_CONVERT_CACHE` to use a different directory.

Boolean options accept `--lights`, `--lights false`, `--lights=false` and `--no-lights`.

## Python

```python
from rigs.convert import convert, usd_to_mjcf

result = convert("scene.usda", "mjcf")   # cached
print(result.path, result.hit)

xml = usd_to_mjcf("scene.usda", "out/")  # no cache
```

## Cache

The cache key is BLAKE3 of:

- each input file: BLAKE3 of the file bytes (the same rule as bundles),
- the converter name and version,
- the options.

For a USD input, the input files are the dependency closure of the stage
(`UsdUtils.ComputeAllDependencies`: layers, textures and other assets).
For an MJCF input, the input files are all files below the directory of the XML file.

A cache hit does not import the USD library. The cache keeps the closure of the last
conversion of each input path and hashes these files again. If a file changes, the key
changes and the converter runs again.

## Bundle entry

`--bundle-entry <dir>` copies the output into `<dir>/converted/<entry>/` and writes
`<dir>/entries/<entry>.json` in the stored form of the bundle contract:

```json
{
  "converter": {"name": "rigs.convert", "options": {"to": "mjcf", "...": "..."}, "version": "1.0.0"},
  "derivedFrom": "fortyfive/rizon4s-bench-d405@15#scene",
  "kind": "scene",
  "model": "converted/<entry>/scene.xml",
  "sourceHash": "blake3:<hex>",
  "title": "...",
  "uses": ["converted/<entry>/"]
}
```

Give the source entry with `--derived-from ns/bundle@N#entry`.

## What the USD converter reads

- **Bodies.** A prim with `UsdPhysics.RigidBodyAPI` is a body. A gprim belongs to the
  nearest body above it. Gprims without a body are static (the world body).
  A kinematic body is static.
- **Joints.** Revolute, prismatic, spherical and fixed `UsdPhysics` joints make a tree.
  A body that no joint connects to the world gets a free joint. A joint that closes a loop
  becomes an equality constraint. Other joint types become fixed joints, with a warning.
- **Joint values.** The MJCF joint `ref` is the joint value at the authored pose, so the
  limits and the drive targets keep their USD meaning.
- **Drives.** A drive with stiffness becomes a position actuator; a drive with damping only
  becomes a velocity actuator. USD angular gains are per degree; the converter changes
  them to per radian. The keyframe `init` holds the authored pose and the drive targets.
  The MJCF uses the `implicitfast` integrator, because USD drive gains can be stiff.
- **Contacts.** Bodies that a joint connects do not collide (the UsdPhysics default).
  `UsdPhysics.FilteredPairsAPI` becomes `<contact><exclude>`.
- **Mass.** `UsdPhysics.MassAPI` mass, center of mass and inertia are used. With a mass and
  no inertia, the inertia comes from the collision shapes, scaled to the mass.
- **Collisions.** `--collision auto` (default) uses `UsdPhysics.CollisionAPI` prims.
  A body without them uses its visual gprims. Cubes, spheres, cylinders and capsules
  become MuJoCo primitives. Meshes become convex parts: the converter cuts a concave
  mesh until each part is within `--tolerance` (default 0.01 m) of its hull. Use
  `--convex hull` for one hull per mesh. `--collision usd` uses only the USD colliders.
- **Visuals.** Visible gprims with purpose `default` or `render`. Meshes are merged per
  body and material. Open meshes marked `doubleSided` get back faces.
- **Materials.** `UsdPreviewSurface` and `OmniPBR`: base color, color texture, roughness,
  metallic, opacity and emission. UV transforms (`UsdTransform2d`) are applied.
  UDIM textures are not supported; the material keeps its color.
- **Units and axes.** Positions are multiplied by `metersPerUnit`. A Y-up stage is turned
  to Z-up for MJCF. The GLB is Y-up (glTF) unless you give `--up z`.
- **Cameras and lights.** USD cameras become MuJoCo cameras (the same frame: view along -z,
  y up). Distant lights become directional lights; sphere, disk and rect lights become
  spot lights (at most 8, brightest first).

URDF output: one file for each tree that has a revolute or prismatic joint. The static world
and free bodies are not written. URDF has no spherical joint, so a spherical joint is an error.

## Results

Scenes from DreamLake (namespace `fortyfive`). Each time is from a new process.
"Cold" is a conversion; "hit" is a second call with the same input (hash check only).

| Scene | USD open (pxr) | MJCF cold | MJCF hit | MJCF load (MuJoCo) | GLB cold | GLB hit | GLB load (trimesh) |
|---|---|---|---|---|---|---|---|
| `rizon4s-desk-usd@5` (static room) | 0.09 s | 2.1 s | 0.08 s | 0.18 s | 2.0 s | 0.08 s | 0.21 s |
| `rizon4s-bench-d405@15` (Rizon 4s, 11 joints) | 0.09 s | 3.4 s | 0.08 s | 0.21 s | 2.6 s | 0.12 s | 0.19 s |
| `disney-dish-island-c@1` (kitchen, 136 free bodies) | 0.19 s | 81 s | 0.14 s | 2.8 s | 53 s | 0.14 s | 0.72 s |

Without the cache, each load from USD to MuJoCo pays the cold conversion time.
With the cache, it pays the hit time and the MJCF load time.

Checks for each scene: the MJCF compiles and steps 1 s with finite state.
On the bench, the arm holds its pose (the largest change is 0.08 rad at joint 2,
which is gravity sag at the USD gains). In the kitchen, 18 of 136 free bodies move more
than 5 cm in 1 s while they settle (median 1.9 cm, largest 0.14 m). The GLB files load
in trimesh. The data and renders are in `docs/evidence/convert/` (`results.json`);
`scripts/bench_convert.py` makes them again.

## Choice of converter

| Candidate | Result | Decision |
|---|---|---|
| MuJoCo 4 native USD import (`mujoco-usd` 4.0.1, `MjSpec.from_file`) | Compiles the desk. Fails on the bench (a filtered pair to a prim that is not a body) and on the kitchen (UDIM textures are fatal). Needs Python 3.11 or later; the robot uses Python 3.10. | Not used. Try again when it is stable. |
| `image-to-sim-scene` skill exporter (`export_mjcf.py`) | Visual-only (no contacts, no joints); names of the kitchen scene are part of its rules. | Material reading and primitive meshing are reused from it. |
| DreamLake SDK `assets_tools`, `envlayer` | No USD reader. | Not applicable. |
| NVIDIA Newton USD import | Builds a Newton model, not MJCF. Needs Warp. | Not used. |
| `scripts/build_s1_usd.py` (MJCF to USD) | The current tool for Isaac Sim. | Moved to `rigs.convert.mjcf_usd`; the output is byte-identical. |

## Limits

- `mjcf_to_usd` supports the S1 tabletop model conventions only (planar chassis, z-axis hinges).
- A large scene makes large files: the kitchen GLB is 309 MB (8.8 M triangles). There is no mesh decimation yet.
- The convex parts for concave visual meshes are an approximation. Objects that start inside
  a part move when the simulation starts.
- `physxScene` and other PhysX-only attributes are not read, except the time step and the joint armature.
