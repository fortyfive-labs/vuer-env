#!/bin/sh
# Generate the API reference pages (pages/api/<topic>) from the two
# distributions, ../src/vuer_env and ../packages/rigs/src/rigs, with
# autodoc-py. api-pages.json maps the modules to the topic pages. autodoc-py
# reads one source directory, so the script copies both packages into a
# temporary directory; `--module ''` documents every package in it, and
# autodoc_api.py points the vuer_env source links at src.
# AUTODOC_REV pins the reviewed generator revision (a public repository: no
# token), and Python is pinned so ast.unparse output is the same here and in CI.
# CI runs this and fails when the committed pages differ (the API pages workflow,
# only when an input of the generation changes; cached autodoc-py build).
# pages/api/+Page.mdx is hand-written; the generator does not own it.
set -eu
cd "$(dirname "$0")/.."
AUTODOC_REV="${AUTODOC_REV:-94be3c9035de9e4e565f9b5d5192ac96aeb47dbf}"
SOURCE_REV="${SOURCE_REV:-main}"
SOURCES="$(mktemp -d)"
trap 'rm -rf "$SOURCES"' EXIT
cp -R "${RIGS_SRC:?Set RIGS_SRC to the legacy rigs package directory for the archived reference}" ../src/vuer_env "$SOURCES"/
uv run --no-project --python 3.10 \
  --with "dreamlake-autodoc-py @ git+https://github.com/dreamlake-ai/autodoc-py.git@${AUTODOC_REV}" \
  python scripts/autodoc_api.py \
  "$SOURCES" --module '' \
  --output pages/api --url-prefix /api \
  --section 'API reference' \
  --page-map api-pages.json \
  --source-url "https://github.com/fortyfive-labs/vuer-env/blob/${SOURCE_REV}/src"
