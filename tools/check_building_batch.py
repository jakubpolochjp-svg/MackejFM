"""Read-only preflight for an extracted GLB batch with a WGS84 model manifest."""
import argparse
import hashlib
import struct
import json
from collections import Counter
from pathlib import Path
from shapely import Polygon, STRtree
from import_square_manifest import root, world, xy, pack


def check(manifest, directory):
    reg = json.loads((root / 'tools/square-import-registry.json').read_text())
    registry = reg['models']
    baseline = json.loads((root / 'square-block-source' / reg['sourceManifest']).read_text(encoding='utf-8-sig'))
    known = {m['modelId']: m for m in baseline['models']}
    fields = ('pivotWGS84','footprintWGS84','kotvaBpv','areaM2','yaw','address')
    assigned = {v['id']: k for k, v in registry.items()}
    models = json.loads(manifest.read_text(encoding='utf-8-sig'))['models']
    ids = Counter(m['modelId'] for m in models)
    hashes = Counter(m['fingerprintSHA256'] for m in models)
    existing = {v['sourceSHA256']: k for k,v in registry.items()}
    rings = {b[0]: Polygon(b[2][0]).buffer(0) for b in world['buildings'] if len(b[2][0]) >= 3}
    names = list(rings)
    tree = STRtree(list(rings.values()))
    report = []
    for m in models:
        key, sha = m['modelId'], m['fingerprintSHA256']
        row = dict(model=key, address=m.get('address'), status='review')
        report.append(row)
        try:
            file = directory / Path(m['file']).name
            if not file.is_file() or file.is_symlink() or file.parent != directory:
                raise ValueError('missing GLB or invalid path')
            with file.open('rb') as stream:
                if hashlib.file_digest(stream,'sha256').hexdigest() != sha:
                    raise ValueError('SHA-256 mismatch')
            if ids[key] > 1 or hashes[sha] > 1 or existing.get(sha,key) != key:
                raise ValueError('duplicate ID or content')
            footprint = Polygon([xy(*p) for p in m['footprintWGS84'][0]])
            if not footprint.is_valid or not footprint.area:
                raise ValueError('invalid footprint')
            scores = []
            for i in tree.query(footprint):
                other = rings[names[i]]
                overlap = footprint.intersection(other).area
                scores.append((overlap/(footprint.area+other.area-overlap), names[i]))
            scores.sort(reverse=True)
            if not scores:
                raise ValueError('no matching world footprint')
            score, target = scores[0]
            row.update(id=target, iou=round(score,4))
            if score <= .85 or (len(scores)>1 and scores[1][0]>.75):
                raise ValueError('uncertain footprint')
            if assigned.get(target,key)!=key or registry.get(key,{}).get('id',target)!=target:
                raise ValueError('map ID conflict')
            if key in registry and registry[key]['sourceSHA256']==sha:
                if key not in known or any(m[f] != known[key][f] for f in fields):
                    raise ValueError('placement or metadata changed without new GLB')
                row['status']='unchanged'
                continue
            packed=pack(m,target,directory)
            row.update(status='changed' if key in registry else 'new',triangles=packed['triangles'])
        except (struct.error, ArithmeticError, ValueError, KeyError, AssertionError, OSError, IndexError, TypeError) as error:
            row['reason']=str(error) or type(error).__name__
    targets=Counter(row.get('id') for row in report)
    for row in report:
        if 'id' in row and targets[row['id']]>1:
            row.update(status='review',reason='multiple models for one map ID')
    return report


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest',type=Path)
    parser.add_argument('directory',type=Path)
    args=parser.parse_args()
    rows=check(args.manifest,args.directory)
    print(json.dumps(dict(counts=Counter(row['status'] for row in rows),models=rows),ensure_ascii=False,indent=2))
    raise SystemExit(any(row['status']=='review' for row in rows))
