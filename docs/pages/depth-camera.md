# Depth cameras in Vuer Lab

Imagine looking straight at a flat wall two metres away. The centre pixel reads
2 m. A pixel 45° off centre reads 2.83 m. Is the camera wrong?

It depends on what the policy expects.

| Measurement | What the number means | Centre | 45° off centre |
| --- | --- | ---: | ---: |
| `axial_z` | Distance along the camera’s forward axis | 2 m | 2 m |
| `ray_range` | Distance along the pixel’s viewing ray | 2 m | 2.83 m |

The angled ray travels farther to reach the same wall. If a policy learned on
axial depth and receives ray range at deployment, even a flat wall appears
to bend away at the edges.

## Keep the measurement fixed

**Version required.** Choosing `mode` separately from `format` needs a Vuer Unity
app and client built from its `main` branch after December 22, 2026. The
`v0.2.0.dev2` preview and earlier do not support it. There, the format
decides the measurement, as in the automatic mode column below.

For a policy that expects axial depth, start with this Vuer Unity capture file.
Save it as `depth.yaml`. Set the corresponding Vuer Env camera’s
`CameraCalibration.depth_mode` to `"axial_z"` too.

```yaml
sensors:
  depth:
    mode: axial_z
    format: f32
```

```bash
vuer-unity echo "$IP" depth --code "$VUER_UNITY_CODE" --seconds 5 --depth-config depth.yaml
```

The mode says what you measured. The format says how you stored it.
**Set the mode explicitly.** If you omit it, switching from `png16` to
`inverse` changes the 45° reading from 2 m to about 2.83 m on this wall.

## Choose an encoding

Live Quest streams and Unity topic recordings support either mode with
each of these five formats. The automatic mode applies only when you omit the measurement.

| Format | Representation | Automatic mode | When to use it |
| --- | --- | --- | --- |
| `f32` | Float32 metres and a validity mask | `axial_z` | Establish a reference for training and replay without extra quantisation. |
| `png16` | 16-bit grayscale PNG, normally 1 mm per count | `axial_z` | Keep uniform steps in metres. Decode using the frame’s `depth_scale`. |
| `inverse` | 16-bit PNG with evenly spaced steps in reciprocal distance | `ray_range` | Resolve small changes near the gripper when coarser steps farther away are acceptable. |
| `hue` | Equal distance steps mapped to colours | `axial_z` | Inspect a scene visually with consistent spacing in metres. |
| `combined` | Reciprocal distance mapped to colours | `ray_range` | Highlight nearby objects in a colour preview. |

For `inverse`, `hue` and `combined`, set `near` and `far` to cover the workspace.
The defaults are 0.2 m and 5 m. Samples outside the interval are invalid.
Keep these bounds with the frame so the decoder can recover metres.
For colour encodings, JPEG can change the colours and therefore the decoded distances.
PNG preserves the colour codes.

## Record and replay

**Quest local MCAP** accepts either measurement with `f32` and compresses it
losslessly. Use the YAML above for both live capture and local MCAP.
For an experiment comparing compressed image formats, use a topic recording.
Keep the eye, timestamp, intrinsics, pose and validity information with each frame.

**At the policy boundary**, decode the frame to metres and read its actual
measurement mode. Zero codes in the integer formats and black pixels in the
colour formats mean invalid. For `f32`, use the supplied mask.
Pass the decoded frame to the robot’s calibrated Vuer Env sensor suite.

```python
def policy_depth(suite, camera_name, metres, mode, valid, ray_z):
    return suite.depth(camera_name, metres, source=mode, valid=valid, ray_z=ray_z)
```

Here `ray_z` is the forward component of each calibrated unit ray.
To convert range to axial depth, the suite multiplies by that component.
At 45°, 2.83 m × 0.707 ≈ 2 m. The suite returns float32 metres and a boolean
mask. Exclude invalid pixels even though their output value is zero.

**Check a replay.** Capture a front-facing wall, then compare valid centre and
edge pixels before and after replay using the same calibration. For an axial
policy both should be near 2 m. If only the edges drift, check the recorded
mode and ray calibration first. Allow for the chosen encoding’s precision.

See [Unity depth and decoding](https://vuer-unity.vuer.ai/depth/),
[topic recording](https://vuer-unity.vuer.ai/recording/) and
[Quest local recording](https://vuer-unity.vuer.ai/quest-local/).
