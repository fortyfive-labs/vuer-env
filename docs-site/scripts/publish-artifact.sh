#!/usr/bin/env bash
# Build the vuer-env docs artifact (docs-site/artifact) and publish it to
# DreamLake as a new version of fortyfive/vuer-env-docs (private).
#
# Run it from any directory after each merge:
#   docs-site/scripts/publish-artifact.sh             # fetch, stage, build, push
#   docs-site/scripts/publish-artifact.sh --dry-run   # fetch, stage and build only
#   docs-site/scripts/publish-artifact.sh --no-fetch  # use the local remote refs
#
# The stage step (docs-site/artifact/scripts/stage.mjs) copies the docs-site
# pages, docs/*.md and docs-site/artifact/content/*.mdx, takes the pages of open
# PRs from their branches (marked "merging"), and rebuilds the search index,
# the changelog (gh pr list) and the evidence data each time.
#
# Needs: git, gh (logged in), node >= 20, pnpm (or corepack), and the DreamLake
# CLI `dl` (logged in, member of the fortyfive namespace).
# Environment: ARTIFACT_ID (default vuer-env-docs), DL_NAMESPACE (default
# fortyfive), GIT_REMOTE (default origin), GH_REPO (default fortyfive-ai/robot-env).
set -euo pipefail

ARTIFACT_ID="${ARTIFACT_ID:-vuer-env-docs}"
DL_NAMESPACE="${DL_NAMESPACE:-fortyfive}"
GIT_REMOTE="${GIT_REMOTE:-origin}"
export GIT_REMOTE GH_REPO="${GH_REPO:-fortyfive-ai/robot-env}"

dry_run=false
fetch=true
for arg in "$@"; do
  case "$arg" in
    --dry-run) dry_run=true ;;
    --no-fetch) fetch=false ;;
    -h | --help) sed -n '2,20p' "$0"; exit 0 ;;
    *) echo "unknown option: $arg" >&2; exit 2 ;;
  esac
done

app="$(cd "$(dirname "$0")/../artifact" && pwd)"
cd "$app"

if command -v pnpm >/dev/null 2>&1; then
  pnpm() { command pnpm "$@"; }
elif command -v corepack >/dev/null 2>&1; then
  pnpm() { corepack pnpm "$@"; }
else
  echo "pnpm not found (install pnpm or enable corepack)" >&2
  exit 1
fi

if $fetch; then
  # The pages of open PRs come from their branches.
  git -C "$app" fetch --quiet "$GIT_REMOTE"
fi

pnpm install --frozen-lockfile
node scripts/stage.mjs
pnpm build

if $dry_run; then
  echo "dry run: built $app/dist/client; not pushed"
  exit 0
fi

dl artifact push dist/client --site \
  --id "$ARTIFACT_ID" \
  --namespace "$DL_NAMESPACE" \
  --visibility private \
  --title "vuer-env docs" \
  --description "Searchable vuer-env and rigs docs: env core, quickstart, robots, sensors, control, serve, conversion, API reference, evidence, decisions, plans and changelog."

cat <<EOF
Published $DL_NAMESPACE/$ARTIFACT_ID.
A new artifact is filed once (the version history keeps its place):
  dl project attach our-research --namespace $DL_NAMESPACE --type artifact --resource <catalog id>
then move it into the robot-infra folder in the web UI.
EOF
