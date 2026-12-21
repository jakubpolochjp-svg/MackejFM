#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p outputs/square-export outputs/square-render
# Compare the same camera and lighting, changing only the pavement flag.
for mode in gfx4 gfx5; do
  mkdir -p "outputs/square-export/$mode" "outputs/square-render/$mode"
  node tools/export_square_gfx4.cjs "outputs/square-export/$mode" "--$mode"
  blender -b -t 4 --python-exit-code 1 --python tools/render_square_gfx4.py -- \
    "outputs/square-export/$mode" "outputs/square-render/$mode" after:plaza
done
