#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p outputs/square-export outputs/square-render
node tools/export_square_gfx4.cjs outputs/square-export
blender -b -t 4 --python tools/render_square_gfx4.py -- outputs/square-export outputs/square-render
# Exporter covers GFX4 geometry/materials; GFX5 pavement is not fully represented here.
