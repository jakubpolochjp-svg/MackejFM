"""Validate distant indices against the four rendered Zámecká meshes."""
import argparse
import json
from build_square_lod import build_lod, root, dec, enc
import numpy as np

parser = argparse.ArgumentParser()
parser.add_argument('--write', action='store_true')
args = parser.parse_args()
source = root / 'fm-data/zamecka.js'
pack = json.loads(source.read_text().split('=', 1)[1].rstrip(';\n'))
registry = json.loads((root / 'tools/square-import-registry.json').read_text())['models']
result = {}
for model in pack['models']:
    key = 'BP-' + str(model['ids'][0])
    uid = registry[key]['id']
    assert uid in pack['removeWorld'] and uid not in result
    assert not model.get('images') and model.get('finishes')
    vertices = len(dec(model, 'p', '<f4', 3))
    faces = dec(model, 'i', '<u4', 3)
    assert faces.max() < vertices <= 65535
    # The connectivity pass only reads positions. The facade shader builds UVs at runtime.
    lod = build_lod(dict(model, vertices=vertices, triangles=len(faces),
                         i=enc(faces, '<u2'), uv=enc(np.zeros((vertices, 2)), '<f4'),
                         groups=[[0, faces.size, 0]]))
    result[key] = dict(id=uid, vertices=vertices, triangles=lod['triangles'], i=lod['i'])
    print(key, len(faces), '->', lod['triangles'])
assert set(pack['removeWorld']) == {entry['id'] for entry in result.values()}
output = root / 'fm-data/zamecka-lod.js'
text = 'window.FM_DATA.zameckaLod=' + json.dumps(result, separators=(',', ':')) + ';\n'
if args.write:
    output.write_text(text)
else:
    assert output.read_text() == text
