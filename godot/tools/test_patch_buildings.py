import json, tempfile, shutil, pathlib, sys
from patch_buildings import run, clean, area2, digest
def verify(source,world):
    world=pathlib.Path(world)
    expected=world/'patches/south14/buildings'
    with tempfile.TemporaryDirectory() as td:
        out=pathlib.Path(td)/'buildings'
        shutil.copytree(expected.parent/'height',out.parent/'height')
        doc=run(source,world,out)
        for name in ['manifest.json','footprints.json']:
            assert (out/name).read_bytes()==(expected/name).read_bytes(),name
        assert doc['centroidCandidates']==364 and len(doc['rows'])==360 and len(doc['held'])==4
        raw=pathlib.Path(source).read_bytes()
        src=json.loads(json.loads(raw.decode().split('JSON.parse(')[1].split(');')[0]))
        orig={'OB.'+str(r[-1]):r for r in src['b']}
        seen=set()
        for id,h,flat in doc['rows']:
            assert id not in seen;seen.add(id)
            a=orig[id];poly=clean(a[0])
            assert h==a[1] and [v for p in poly for v in p]==flat
            assert area2(poly)>0
        assert doc['sourceSHA256']==digest(raw)
        print('PASS 360 exact source IDs, rings and heights; 4 boundary holds; byte-identical rebuild')
if __name__=='__main__':verify(sys.argv[1],sys.argv[2])
