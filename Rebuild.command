#!/bin/zsh
set -eu
cd "${0:A:h}"
if [[ ! -x .venv/bin/python ]]; then
  python3.14 -m venv .venv
fi
if ! .venv/bin/python -B -c 'import markdown, manifold3d, rectpack, trimesh, scipy, networkx' 2>/dev/null; then
  .venv/bin/python -m pip install -r Design/requirements.txt
fi
exec .venv/bin/python -B Design/build.py "$@"
