#!/usr/bin/env bash
# Run the GPU test stages, each in its own process, and print one STAGE line per stage.
#
#   PY=/path/to/IsaacLab/.venv/bin/python WORK=/scratch/dir gpu_tests/suite.sh [stage ...]
#
# Without stage names every stage runs. The last line is "SUITE passed=N failed=M".
set -uo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
PKG=$(dirname "$HERE")
PY=${PY:?set PY to the Python of the Isaac Lab environment}
WORK=${WORK:?set WORK to a scratch folder}
BIN=$(dirname "$PY")
STAGES_PY="$HERE/stages.py"
mkdir -p "$WORK"
cd "$PKG"
PASSED=0 FAILED=0

report() {  # name rc start log
  local name=$1 rc=$2 start=$3 log=$4
  echo "STAGE $name rc=$rc wall=$(( $(date +%s) - start ))s $(grep -h '^RESULT' "$log" | tail -1 | cut -c8-)"
  if [ "$rc" -ne 0 ]; then
    FAILED=$((FAILED + 1))
    grep -E "Error|Traceback|assert" "$log" | grep -v Warning | tail -6 | sed 's/^/    /'
  else
    PASSED=$((PASSED + 1))
  fi
}

run() {  # name command...
  local name=$1; shift
  local start; start=$(date +%s)
  "$@" > "$WORK/$name.log" 2>&1
  report "$name" $? "$start" "$WORK/$name.log"
}

serve_and_run() {  # name kind target
  local name=$1 kind=$2 target=$3 server=()
  local start; start=$(date +%s)
  if [ "$kind" = shm ]; then
    rm -f "$WORK/sim.sock"
    server=("$BIN/vuer-lab" --bundle "$WORK/bundle" serve --socket "$WORK/sim.sock" --max-clients 1)
  else
    server=("$BIN/vuer-lab" --bundle "$WORK/bundle" serve --port 8791 --max-clients 1)
  fi
  "${server[@]}" > "$WORK/$name-server.log" 2>&1 &
  local pid=$!
  for _ in $(seq 300); do
    if [ "$kind" = shm ]; then [ -S "$WORK/sim.sock" ] && break
    # Read the listening sockets instead of connecting: a bare TCP connection
    # makes the WebSocket server log a handshake error.
    else grep -q ':2257 00000000:0000 0A' /proc/net/tcp && break
    fi
    kill -0 $pid 2>/dev/null || break
    sleep 1
  done
  { "$PY" "$STAGES_PY" remote_client "$target" && "$PY" "$STAGES_PY" remote_train "$target" "$WORK"; } \
    > "$WORK/$name.log" 2>&1
  local rc=$?
  kill $pid 2>/dev/null; wait $pid 2>/dev/null
  if grep -q Traceback "$WORK/$name-server.log"; then
    echo "    server log has a traceback:"; grep -A3 Traceback "$WORK/$name-server.log" | tail -4 | sed 's/^/    /'
    rc=1
  fi
  report "$name" $rc "$start" "$WORK/$name.log"
}

ALL="unit check_physx check_newton check_cpu determinism parity rigid_reset usd_default camera
errors worker_thread soak vec_parity vec_batch vec_speed train_physx_seed1 train_vec_physx_seed1
train_vec_physx_seed2 train_vec_newton sim_backend cli_train_play serve_shm serve_ws"
# A policy that balances scores about +10 over 600 evaluation steps; pushing nothing, about -93.
BALANCED=5
VEC_ENVS=${VEC_ENVS:-64}
for stage in ${*:-$ALL}; do
  case $stage in
    unit) run unit "$PY" -m unittest discover -s tests ;;
    check_physx) run check_physx "$PY" examples/cartpole.py check ;;
    check_newton) run check_newton "$PY" examples/cartpole.py check --physics newton_mjwarp ;;
    check_cpu) run check_cpu "$PY" examples/cartpole.py check --device cpu ;;
    determinism|rigid_reset|camera|errors|worker_thread|vec_parity|vec_batch|vec_speed)
      run $stage "$PY" "$STAGES_PY" $stage ;;
    usd_default) run usd_default "$PY" "$STAGES_PY" usd_default "$WORK" ;;
    soak) run soak "$PY" "$STAGES_PY" soak --steps 30000 ;;
    parity)
      run parity_ours "$PY" "$STAGES_PY" parity_ours "$WORK/parity-ours.json"
      run parity_native "$PY" "$STAGES_PY" parity_native "$WORK/parity-native.json"
      run parity_compare "$PY" "$STAGES_PY" parity_compare "$WORK/parity-ours.json" "$WORK/parity-native.json" ;;
    train_physx_seed1) run $stage "$PY" "$STAGES_PY" train --seed 1 ;;
    train_physx_seed2) run $stage "$PY" "$STAGES_PY" train --seed 2 ;;
    train_newton) run $stage "$PY" "$STAGES_PY" train --physics newton_mjwarp --seed 1 ;;
    train_vec_physx_seed*)
      run $stage "$PY" "$STAGES_PY" train --num-envs "$VEC_ENVS" --steps 200000 \
        --seed "${stage##*seed}" --min-reward $BALANCED ;;
    train_vec_newton)
      run $stage "$PY" "$STAGES_PY" train --num-envs "$VEC_ENVS" --steps 200000 \
        --physics newton_mjwarp --seed 1 --min-reward $BALANCED ;;
    cli_train_play)
      "$PY" "$STAGES_PY" make_bundle "$WORK/bundle" > /dev/null
      rm -rf "$WORK/cli-run"
      printf '{"target": "vuer-lab-isaaclab/cartpole-v0", "seed": 3, "num_envs": %s, "total_steps": 200000, "rollout_steps": 16, "hidden_dims": [32, 32], "normalize_observations": false, "output": "%s"}\n' \
        "$VEC_ENVS" "$WORK/cli-run" > "$WORK/run.json"
      run cli_train "$BIN/vuer-lab" --bundle "$WORK/bundle" train "$WORK/run.json"
      run cli_play "$BIN/vuer-lab" --bundle "$WORK/bundle" play "$WORK/cli-run/policy.pt" --seed 3 --steps 600
      run cli_play_check "$PY" "$STAGES_PY" cli_check "$WORK/cli_play.log" --min-reward $BALANCED ;;
    sim_backend)
      # Install a stock cart-pole engine, then Isaac Lab for the same id, as packages.
      "$PY" "$STAGES_PY" sim_backend_pkg "$WORK/pkgs" > /dev/null
      PYTHONPATH="$WORK/pkgs/stock" run sim_backend_stock "$PY" "$STAGES_PY" sim_backend --stock-only
      PYTHONPATH="$WORK/pkgs/stock:$WORK/pkgs/isaac" run sim_backend_isaac "$PY" "$STAGES_PY" sim_backend
      # A server of the stock id, which runs Isaac Lab; the client keeps the stock id's target.
      rm -f "$WORK/stock.sock"
      start=$(date +%s)
      PYTHONPATH="$WORK/pkgs/stock:$WORK/pkgs/isaac" "$PY" -m vuer_env.transport.shm_server \
        vuer-lab-isaaclab-test/cartpole-v0 --socket "$WORK/stock.sock" --max-clients 1 \
        > "$WORK/sim_backend_serve-server.log" 2>&1 &
      pid=$!
      for _ in $(seq 300); do [ -S "$WORK/stock.sock" ] && break; kill -0 $pid 2>/dev/null || break; sleep 1; done
      { "$PY" "$STAGES_PY" remote_client "shm://$WORK/stock.sock" --episode-steps 200 \
        && "$PY" "$STAGES_PY" remote_train "shm://$WORK/stock.sock" "$WORK"; } > "$WORK/sim_backend_serve.log" 2>&1
      rc=$?
      kill $pid 2>/dev/null; wait $pid 2>/dev/null
      if grep -q Traceback "$WORK/sim_backend_serve-server.log"; then rc=1; fi
      grep -q "Isaac" "$WORK/sim_backend_serve-server.log" || { echo "    the server did not start Isaac Lab"; rc=1; }
      report sim_backend_serve $rc "$start" "$WORK/sim_backend_serve.log" ;;
    serve_shm)
      "$PY" "$STAGES_PY" make_bundle "$WORK/bundle" > /dev/null
      serve_and_run serve_shm shm "shm://$WORK/sim.sock" ;;
    serve_ws)
      "$PY" "$STAGES_PY" make_bundle "$WORK/bundle" > /dev/null
      export VUER_ENV_TOKEN=${VUER_ENV_TOKEN:-gpu-suite-token}
      serve_and_run serve_ws ws "ws://127.0.0.1:8791" ;;
    curve_physx_seed*) run $stage "$PY" "$STAGES_PY" curve --seed "${stage##*seed}" --steps "${CURVE_STEPS:-200000}" ;;
    curve_vec_physx_seed*) run $stage "$PY" "$STAGES_PY" curve --num-envs "$VEC_ENVS" --seed "${stage##*seed}" --steps "${CURVE_STEPS:-200000}" ;;
    curve_newton_seed*) run $stage "$PY" "$STAGES_PY" curve --physics newton_mjwarp --seed "${stage##*seed}" --steps "${CURVE_STEPS:-200000}" ;;
    *) echo "unknown stage $stage"; FAILED=$((FAILED + 1)) ;;
  esac
done
echo "SUITE passed=$PASSED failed=$FAILED"
[ "$FAILED" -eq 0 ]
