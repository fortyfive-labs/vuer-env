#!/usr/bin/env bash
# Slurm wrapper for suite.sh. Set PY (Isaac Lab Python) and WORK (scratch folder):
#
#   sbatch -p <gpu partition> --output=<log> --export=ALL,PY=...,WORK=... gpu_tests/suite.sbatch [stage ...]
#
#SBATCH --job-name=vuer-isaaclab-suite
#SBATCH --gres=gpu:1
#SBATCH --nodes=1 --ntasks=1 --cpus-per-task=8
#SBATCH --time=03:00:00
set -uo pipefail
: "${PY:?}" "${WORK:?}"
export OMNI_KIT_ACCEPT_EULA=YES ACCEPT_EULA=Y PYTHONUNBUFFERED=1
# Isaac Lab caches remote assets under TMPDIR; keep caches in the scratch folder.
export TMPDIR=$WORK/.tmp WARP_CACHE_PATH=$WORK/.warp
mkdir -p "$TMPDIR" "$WARP_CACHE_PATH"
nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv,noheader
exec bash "${SLURM_SUBMIT_DIR:-.}/gpu_tests/suite.sh" "$@"
