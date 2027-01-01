"""Cross-check HTML and DOT registries against the active Godot meshes."""
from pathlib import Path
import json,sys,hashlib,subprocess

project=Path(__file__).resolve().parents[1]
world=project/'world'
html=Path(sys.argv[1])
dot=Path(sys.argv[2])
def read(path):
    return json.loads(path.read_text())
def legacy(name):
    path=html/name
    data=path.read_bytes()
    oid=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
    assert oid==subprocess.check_output(['git','rev-parse','6b850305:fm-data/'+name],cwd=project,text=True).strip(),name
    return json.loads(data.decode().split('=',1)[1].rstrip(';\n '))
models=read(world/'houses.fm')+read(world/'neighborhood.fm')
rows={r[0]:r for r in models}
assert len(rows)==len(models)
for key in rows:
    assert (world/(('model_' if key.startswith('AUX.') else '')+key+'.fm')).stat().st_size>8,key
targets=legacy('city-stream-catalog.js')['targets']
blocks=sum([legacy(f'square-block-{n:02}.js') for n in range(1,17)],[])
aliases={}
for m in blocks:
    if m['id'] not in rows:
        row,=[r for r in models if len(r)>6 and r[6]==m['modelId']]
        assert abs(row[2]+1110-m['x'])<1 and abs(row[4]+1070-m['z'])<1
        aliases[m['id']]=row[0]
ids={aliases.get(t['id'],t['id']) for t in targets+blocks}
assert ids<=rows.keys(),ids-rows.keys()
catalog=read(dot/'INDEX.json')
assert len(catalog)==len({m['mapId'] for m in catalog})==len({m['modelId'] for m in catalog})
for m in catalog:
    assert rows[m['mapId']][6]==m['modelId'],m['mapId']
print(json.dumps(dict(city=len(targets),blocks=len(blocks),htmlAddresses=len(ids),aliases=aliases,dot=len(catalog),total=len(rows)),indent=2))
