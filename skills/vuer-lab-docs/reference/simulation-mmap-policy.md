# Run a policy with memory maps

The simulation runs on the host. The policy runs in Docker. Both processes map the same two files on the same machine. The simulator writes position and velocity to the observation file. The policy writes force to the action file.

<ol className="control-stack" aria-label="Policy and simulation data path">
  <li><strong>Simulation runtime</strong><span>Writes position and velocity</span></li>
  <li><strong>Shared memory maps</strong><span>Observation and action buffers</span></li>
  <li><strong>Docker policy</strong><span>Reads state and writes force</span></li>
</ol>

A Unix socket carries the step number and the ready signal. The observation and action values stay in the mapped files.

## 1. Build the policy image

Run from the repository root on Linux with Python 3.10 or later and Docker.

```sh
docker build -t vuer-env-mmap-policy:local examples/mmap_policy
```

## 2. Start the simulation and run the policy

```sh
exchange_dir=$(mktemp -d)
python3 examples/mmap_policy/runtime.py "$exchange_dir" &
runtime_pid=$!

until [ -S "$exchange_dir/control.sock" ]; do
  kill -0 "$runtime_pid" || exit 1
  sleep 0.1
done

docker run --rm --network none --read-only \
  --user "$(id -u):$(id -g)" \
  --mount "type=bind,src=$exchange_dir,dst=/exchange" \
  vuer-env-mmap-policy:local

wait "$runtime_pid"
rm "$exchange_dir/observation.f64" "$exchange_dir/action.f64"
rmdir "$exchange_dir"
```

The simulation starts at position 1.0. After 400 steps it prints a position near 0.000005 and a velocity near 0.000082. Each control step advances 0.02 s of simulated time. Linux host and Docker policy, 400 steps on Nov 24, 2026.

## 3. Read the step protocol

1. The runtime writes the observation and sends its step number.
2. The policy reads the observation, computes a force, and writes it to the action map.
3. The policy sends the action-ready signal with the same step number.
4. The runtime checks the step number and force, then advances the simulation.

The runtime stops if the policy disconnects, misses the timeout, or sends an invalid action. The policy can read the observation until it sends the action-ready signal. After that signal, the runtime can replace the observation.

## 4. Replace the example components

The example lives in `examples/mmap_policy/`. Change `policy.py` to try another controller. Keep the two maps and the step protocol when replacing the one-axis dynamics in `runtime.py`.

This example shares CPU buffers between local processes. A GPU policy or a simulator that stores observations in separate arrays needs a different buffer integration.

[Zero-copy inference design](performance.md)
