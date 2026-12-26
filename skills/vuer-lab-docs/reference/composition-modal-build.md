# Inspect a build locally or with Modal

[Open the 3D viewer](https://vuer-lab.dreamlake.ai/examples/composition-viewer/) to inspect the tool and wrist without installing Python. Compare the layout, straight and rotated poses. The left tool stays still. The right tool follows the wrist.

The viewer reads a JSON snapshot of the composed scene. The browser processes selected files locally. It does not upload them or run a physics solver.

## How do I load a build?

[Download the sample build](https://vuer-lab.dreamlake.ai/examples/weld-build.json) and drop the file onto the viewer. You can also use the file picker. Select the straight pose and check that the tool origin sits at 0.48 m and its socket meets the wrist offset at 0.53 m.

To inspect your own changes, [download the build example](https://vuer-lab.dreamlake.ai/examples/modal-weld.zip) and extract the archive. The example contains the [four OpenUSD layers](composition-weld-a-tool.md), a joint check, an exporter and a Modal entry point. Run these commands from the directory containing `examples/` with Python 3.11 in a virtual environment.

```sh
python -m pip install usd-core==26.11
python examples/usd-composition/export.py --output build.json
```

Load `build.json` in the viewer. The exporter expects this example’s prim paths and cube geometry. Use it as a starting point for your own exporter. The viewer cannot open a raw USD file, wheel or Python checkout.

## How do I run the same check on Modal?

Install the pinned Modal client. First run the function on your machine. It checks both joint configurations and writes a snapshot.

```sh
python -m pip install modal==1.7.1
python examples/modal/weld.py --output local.json
```

For a remote run, use an account with access to [Modal](https://modal.com/docs/guide/apps). Run `modal token new` once if you still need to authenticate. The next command sends the example code and layers to a temporary CPU worker. Modal usage charges may apply.

```sh
modal run examples/modal/weld.py --output remote.json
```

The local entry point saves the returned JSON. Open `remote.json` in the same viewer. The rotated socket and wrist offset should meet at `(0.3, -0.03, 0.5)` metres. This integration is a preview. The local build and CLI have been tested. The hosted worker still needs verification.

## What does the viewer read?

The top-level object specifies metres (`units: "m"`), Z up and three scenes named `layout`, `straight` and `rotated`. Each scene has two lists.

- `parts` gives each box a name, dimensions, colour and world pose.
- `frames` gives each coordinate frame a name and a resolved world pose. Each pose is a position in metres followed by an xyzw quaternion.

In the Python API, a frame can be a local offset or a reference to a body. The exporter resolves it into world space so you can compare the socket and wrist offset directly.
