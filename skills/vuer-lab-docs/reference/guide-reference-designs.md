# Robot server example

The server exposes a `vuer-env` environment. It sends robot state and
sensor data to clients. A connection to a real robot starts in read-only
mode. To permit control, enable it on the server. Then acquire control
from the client.

From the `robot-infra` workspace, serve a simulated Astribot S1.

```sh
uv run rigs serve astribot-s1 --backend sim
```

See [Serve a robot](guide-rigs-serve.md) for connection, authentication, and
deployment. See [Robot control](guide-robot-control.md) for the control path.

## Dashboard example

The dashboard is an example client. It displays state, sensor data,
and the controls that the environment reports. See
[dashboard snapshots](guide-studio-backends.md#real-robot) for the simulator
and robot views.

| Design | What it shows |
| --- | --- |
| [Backend selection](guide-studio-backends.md) | Switch between environments and use their advertised capabilities. |
| [Fixed frames and the scene](guide-studio-fixed-frame.md) | Place LiDAR and depth points in the correct frame. |
| [Camera and RGBD visualization](guide-camera-rgbd.md) | Display color, depth, point clouds, and voxels. |
| [State replication](guide-state-replication.md) | Apply robot and scene state to the viewer. |
| [Minimap navigation](guide-minimap-navigation.md) | Set goals and inspect navigation progress. |

The `robot-infra` workspace contains both examples. Find the server
code in `packages/rigs/` and the dashboard code in `studio/`. The Vuer
backend is the intended replacement for this server.
