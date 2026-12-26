#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
node --test tests/*.test.cjs
node tools/overit_mosty.mjs
py=python3
[[ ! -x .venv/bin/python ]] || py=.venv/bin/python
"$py" tools/import_square_manifest.py
"$py" tools/build_square_lod.py
"$py" tools/build_zamecka_lod.py
if [[ -f fm-data/city-stream-catalog.js ]]; then "$py" tools/verify_staged_stream.py; fi
blender -b --factory-startup --python-expr "import bpy; print('BLENDER_OK', bpy.app.version_string)"
