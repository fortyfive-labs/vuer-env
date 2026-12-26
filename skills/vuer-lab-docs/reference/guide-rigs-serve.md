# Serve a robot: `rigs serve`

`rigs serve <robot>` starts the robot server and the live dashboard on one port.
The server sends the built dashboard (the studio) over HTTP. The same port
accepts the WebSocket of the env API (`ws://<host>:<port>/robot-env`). You do not
need Node.js to run it. Robot control is OFF unless you enable it.

## Commands

| Command | Result |
| --- | --- |
| `rigs serve astribot-s1` | S1, ROS backend. Run it in the ROS container of the robot computer. |
| `rigs serve astribot-s1 --backend sim` | Simulated S1 (MuJoCo, `sim-s1`) on this computer. |
| `rigs serve rizon4s` | Simulated Rizon 4s (`fortyfive/rizon4s-claw-desk-mujoco-v0`). |
| `rigs serve rizon4s --backend ros` | Error: the real Rizon 4s backend is not available yet. |
| `rigs serve astribot-s1 --install` | Write and start the systemd user unit `rigs-astribot-s1.service`. |
| `rigs serve astribot-s1 --uninstall` | Stop, disable and remove the unit. The environment file stays. |
| `rigs status astribot-s1` | Show the unit state and test `http://127.0.0.1:<port>/`. |
| `rigs stop astribot-s1 --port 8767` | Stop the server on that port. The unit uses it at stop. |
| `rigs control-stats` | Loop timing of the running control worker (jitter, overruns, latency, GC pauses). Read-only. See [Plans](plans.md#rust-control-worker). |

## Options

| Option | Default | Meaning |
| --- | --- | --- |
| `--backend` | `auto` | `ros` or `sim`. `auto` is `ros` for `astribot-s1` and `sim` for `rizon4s`. |
| `--host` | `127.0.0.1` | Interface. `0.0.0.0` gives access from the LAN. |
| `--port` | `8767` | HTTP and WebSocket port. |
| `--allowed-origin` | none | Exact browser origins. `$RIGS_ALLOWED_ORIGINS` adds more. The page origin on loopback is always allowed. |
| `--allowed-host` | none | Host names that can connect. Loopback names can always connect. Empty: all hosts. `$RIGS_ALLOWED_HOSTS` adds more. |
| `--enable-control` | `false` | Control gate. `true/false`, `1/0` and `yes/no` are correct values. Without the flag, `$RIGS_ENABLE_CONTROL` sets it. |
| `--idle-timeout-s` | `0.5` | Control lease: stop when no step or keepalive comes in this time. |
| `--velocity-scale` | `1.0` | Scale of the joint velocity and acceleration limits, in (0, 1]. |
| `--enable-navigation` | `false` | Minimap navigation on the real robot. Needs the `ros` backend and `--enable-control`. Not a unit option. See [Minimap navigation](guide-minimap-navigation.md#real-robot). |
| `--nav-lidars` | `front` | LiDARs of real-robot navigation: `front` or `both`. |
| `$RIGS_CONTROL_WORKER_PYTHON` | server Python | Python of the SDK worker on the robot, for example `/usr/bin/python3` (the system Python with the vendor SDK, OpenCV and its NumPy). `robot-viewer --control-worker-python` sets the same. See [Preflight](#preflight-before-every-restart). |
| `--studio-dir` | installed build | Built studio. `none` turns off the dashboard. |
| `--install`, `--uninstall` | `false` | Manage the systemd unit, then exit. |
| `--user` | `true` | User unit. `--user false` makes a system unit (needs root). |
| `--dry-run` | `false` | With `--install`: show the unit and the environment file only. |
| `--container` | `astribot2` | ROS container of the `ros` unit. |
| `--runtime-dir` | `/root/astribot_ws/rigs-runtime` | Checkout with `.venv`, as the container sees it. |
| `--ros-setup` | three Humble/Astribot scripts | Scripts that the unit sources in the container. |

## Where the studio comes from

`scripts/build_studio.sh` builds `studio/` and copies the result into the Python
package (`packages/rigs/src/rigs/_studio`). `rigs serve` looks for the build in this order:
`$RIGS_STUDIO_DIR`, the package copy, and `studio/dist/client` of an editable
checkout. Without a build, the server serves only the WebSocket and tells you so.
For development, `pnpm dev` in `studio/` is still the correct tool.

## The unit

`rigs serve astribot-s1 --install` writes this unit for the ROS backend:

```ini
[Unit]
Description=rigs astribot-s1 server and live dashboard (ros backend)
StartLimitIntervalSec=60
StartLimitBurst=5

[Service]
Type=simple
EnvironmentFile=-/home/lucid/.config/rigs/rigs-astribot-s1.env
ExecStartPre=-/usr/bin/docker exec astribot2 /root/astribot_ws/rigs-runtime/.venv/bin/rigs stop astribot-s1 --port 8767
ExecStart=/usr/bin/docker exec -e RIGS_ALLOWED_ORIGINS -e RIGS_ALLOWED_HOSTS -e RIGS_ENABLE_CONTROL astribot2 bash -c 'set -eo pipefail; source /opt/ros/humble/setup.bash; source /root/astribot_ws/ros2_ws/install/setup.bash; source /root/astribot_ws/astribot_sdk_ros2/env.sh; cd /root/astribot_ws/rigs-runtime; exec .venv/bin/rigs serve astribot-s1 --backend ros --host 127.0.0.1 --port 8767 --session-capacity 32 --idle-timeout-s 0.5 --velocity-scale 1'
ExecStop=-/usr/bin/docker exec astribot2 /root/astribot_ws/rigs-runtime/.venv/bin/rigs stop astribot-s1 --port 8767
Restart=on-failure
RestartSec=3
TimeoutStopSec=15

[Install]
WantedBy=default.target
```

- When the `docker exec` client stops, the server in the container continues.
  Thus the unit runs `rigs stop` in the container before each start and at stop.
- The environment file holds the origins, the hosts and the control gate. Its
  first value of `RIGS_ENABLE_CONTROL` is `false`. A new install keeps the file.
- A simulated robot runs on the host. Its unit starts the `rigs` command that
  installed it, with `KillSignal=SIGINT`, in `~/.local/share/rigs/<robot>`.
- To keep a user unit running after logout, do `loginctl enable-linger $USER`.

## Preflight before every restart

The server venv and the SDK worker use different interpreters. Before you start
or restart a new runtime, run both preflights in the container, with the three
ROS scripts sourced:

```sh
cd /root/astribot_ws/rigs-runtime
.venv/bin/python scripts/preflight_robot_runtime.py --role server   # add --nav with navigation
/usr/bin/python3 scripts/preflight_robot_runtime.py --role worker
```

Each prints one JSON object and exits 1 when an import fails. It imports
modules only: no ROS node, no SDK client, no robot contact. Do not restart when a
preflight fails. Keep the running server, or roll back.

## Unified studio host

One studio and one server (the hub) serve all envs (sim, the S1 robot, a replay),
with the env switcher and one token (see the studio-backends guide). They run on
the workstation under systemd user units:

| Unit | Runs |
| --- | --- |
| `robot-studio` | The studio production build (`vite preview`) on port 3101. It proxies `/robot-env/<env id>` to the hub. |
| `robot-hub` | The hub (`robot-viewer --hub ~/.config/robot-studio/envs.json`) on 18760. It starts the sim env host (`--backend sim-s1`, lab room, 18767, the pinned lidar-slam snapshot on `PYTHONPATH`) and the replay env host (18768) as child processes, and connects to the robot env host (8767, in the robot container). |
| `robot-dashboard-redirect` | The old real-dashboard port (3000): a redirect to the unified URL. The browser keeps the `#token` fragment, so old links work. |

Layout: `~/robot-studio/releases/<sha>` (code, `.venv`, studio build),
`~/robot-studio/current` (the active release), `~/robot-studio/vendor`
(lidar-slam) and `~/robot-studio/toolchain/node`.

Install the units one time:
`scripts/install_studio_units.sh <public host> [--recording <bag dir>]`.
Update with one command: `scripts/deploy_studio.sh [--rev REV]`. It builds the
release one time, runs a preflight (imports, and a scratch hub with a scratch sim
env host that must answer through one link), switches `current`, restarts the
units, and verifies. When the verification fails, it goes back to the previous
release. `--rollback` goes back by hand. The robot env host has its own script:
`scripts/deploy_robot_runtime.sh`.

## Access links

Make a link with `robot-env token` on the studio host. It signs the link with the
studio key (`~/.local/share/robot-studio/signing-key`); it needs no server URL:

```sh
~/robot-studio/current/.venv/bin/robot-env token \
  --dashboard-url https://example.trycloudflare.com/ --ttl 300 --uses 2
```

| Option | Default | Meaning |
| --- | --- | --- |
| `--ttl` | `120` | Lifetime of the link in seconds, 30 to 600. |
| `--uses` | `1` | Number of browser sessions, 1 to 50. |
| `--reusable` | off | Any number of browser sessions until the link expires. |
| `--scope` | none | Add `<env>:control` (for example `robot:control`, an operator link) or `<env>:view`. |
| `--view-only` | off | No control, not even of the sim. |
| `--backend` | the hub's default env | The env that the studio opens first. The link opens every env in its scope. |

The token signs its uses and its scope. The hub counts each browser session one
time; the session then opens every env in the scope. The default scope views all
envs and controls only the sim. Control of the robot needs `--scope robot:control`
and an explicit acquisition. Do not publish a link.

## Public tunnel

Point the tunnel at the server port: `cloudflared tunnel --url http://127.0.0.1:8767`.
Add the tunnel origin to `RIGS_ALLOWED_ORIGINS` and its host name to
`RIGS_ALLOWED_HOSTS`. Then restart the unit.

## Enable control

Enable control only for a supervised session, with a second person at the
physical emergency stop. Set `RIGS_ENABLE_CONTROL=true` in the environment file
and restart the unit. Use `--velocity-scale` (install again) for lower limits.
After the session, set the value to `false` and restart again. See
[Robot control](guide-robot-control.md).
