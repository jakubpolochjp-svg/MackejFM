"""Verify every lazy payload, exact source hash, LOD and complete PNG decode."""
import base64,gzip,hashlib,io,json,re,pathlib
from collections import Counter
from PIL import Image
from import_square_manifest import root,src,packed_hash,read_source

def sha(b):return hashlib.sha256(b).hexdigest()
def owned(v):return [v['id'],*v.get('fallbackIds',[])]
raw=(root/'fm-data/city-stream-catalog.js').read_text()
catalog=json.loads(raw.split('=',1)[1].rstrip(';\n'))
reg_doc=json.loads((root/'tools/city-stream-registry.json').read_text());registry=reg_doc['models']
eager=json.loads((root/'tools/square-import-registry.json').read_text())['models']
plan=json.loads((root/'tools/staged-map-plan.json').read_text())['models']
source={}
for p in sorted((root/'incoming-models').rglob('manifest.json')):
    for m in json.loads(p.read_text())['models']:
        m=dict(m,stagedPath=str((p.parent/m['stagedFile']).relative_to(root)))
        assert m['modelId'] not in source;source[m['modelId']]=m
assert len(plan)==len({p['modelId'] for p in plan})==len({p['id'] for p in plan})
assert {p['modelId'] for p in plan}==set(source)
assert {p['id'] for p in plan}=={(registry.get(p['modelId']) or eager[p['modelId']])['id'] for p in plan}
assert not (set(registry)&set(eager))
assert all(owned(p)==owned(registry.get(p['modelId']) or eager[p['modelId']]) for p in plan)
assert len({i for p in plan for i in owned(p)})==sum(len(owned(p)) for p in plan)
assert len(catalog['cells'])==len({c['name'] for c in catalog['cells']})==reg_doc['totals']['cells']
assert len(catalog['targets'])==len({p['id'] for p in catalog['targets']})==len(registry)
assert {p['id'] for p in catalog['targets']}=={r['id'] for r in registry.values()}
assert {t['id']:owned(t) for t in catalog['targets']}=={r['id']:owned(r) for r in registry.values()}
assert all(len(set(t.get('legacyOverlayIds',[])))==len(t.get('legacyOverlayIds',[])) and set(t.get('legacyOverlayIds',[]))<=set(owned(t)) for t in catalog['targets'])
assert len({i for r in [*eager.values(),*registry.values()] for i in owned(r)})==sum(len(owned(r)) for r in [*eager.values(),*registry.values()])
seen,decoded=set(),set()
counts=Counter()
for cell in catalog['cells']:
    b=(root/'fm-data'/cell['file']).read_bytes()
    assert len(b)==cell['bytes'] and sha(b)==cell['sha256']
    match=re.fullmatch(rb'window\.FMCityStream\.payload\("([^"]+)","([A-Za-z0-9+/=]+)"\);\n',b)
    assert match and match[1].decode()==cell['name']
    data=json.loads(gzip.decompress(base64.b64decode(match[2],validate=True)))
    assert set(cell['ids'])=={m['id'] for m in data['models']}==set(data['lod'])
    for m in data['models']:
        mid=m['modelId'];reg=registry[mid];lod=data['lod'][m['id']]
        assert mid not in seen and reg['cell']==cell['name'] and reg['id']==m['id']
        seen.add(mid)
        assert packed_hash(m)==reg['packedSHA256']
        assert packed_hash(lod)==reg['lodSHA256']
        assert sha(read_source(source[mid],src))==reg['sourceSHA256']
        assert m['triangles']==reg['nearTriangles'] and lod['triangles']==reg['farTriangles']
        assert m['vertices']==lod['vertices']==reg['vertices']
        for image in m['images']:
            assert image.startswith('data:image/png;base64,')
            png=base64.b64decode(image.split(',',1)[1],validate=True);h=sha(png)
            if h not in decoded:
                with Image.open(io.BytesIO(png)) as im:
                    assert im.format=='PNG' and im.width>0 and im.height>0;im.load()
                decoded.add(h)
            counts['images']+=1
        counts.update(models=1,near=m['triangles'],far=lod['triangles'])
    counts['cells']+=1
assert seen==set(registry) and set(source)==set(registry)|(set(eager)&set(source))
assert len(set(v['id'] for v in [*eager.values(),*registry.values()]))==len(eager)+len(registry)>=504
assert len(plan)>=372 and counts['models']==len(registry)==reg_doc['totals']['models']>=352
assert counts['cells']>=91 and counts['images']>=1494
for k in ('models','cells','near','far'):
    assert counts[k]==reg_doc['totals'][k],k
assert counts['images']==reg_doc['totals']['textures']
print('PASS exact staged source + packed + LOD hashes, PNG decode, unique IDs:',dict(counts),'unique textures',len(decoded))
