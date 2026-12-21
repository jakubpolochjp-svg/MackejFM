#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
# Run in published Codex environment setup, with approved package registry access.
# System packages are installed only when missing; no paid services or cloud GPU.
if ! command -v blender >/dev/null || ! command -v git-lfs >/dev/null; then
  root=()
  if [[ $(id -u) != 0 ]]; then
    command -v sudo >/dev/null || { echo "Install Blender and Git LFS in environment setup before proceeding"; exit 1; }
    root=(sudo)
  fi
  "${root[@]}" apt-get update
  "${root[@]}" apt-get install -y --no-install-recommends blender git-lfs python3-venv
fi
git lfs install --local
git lfs pull
git lfs fsck
node -v
npm install --no-audit --no-fund
python3 -m venv .venv
.venv/bin/python -m pip install -r dev/requirements.txt
# Enable browser installation only for a setup with approved network access.
if [[ ${INSTALL_CHROMIUM:-0} == 1 ]]; then
  .venv/bin/python -m playwright install --with-deps chromium
fi
bash dev/test.sh
