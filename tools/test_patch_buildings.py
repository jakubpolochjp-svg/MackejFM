import json, tempfile, shutil, pathlib, sys
from patch_buildings import run, clean, area2, digest
def verify(source,world,patch="south14"):
    world=pathlib.Path(world)
    expected=world/'patches'/patch/'buildings'
    with tempfile.TemporaryDirectory() as td:
        out=pathlib.Path(td)/'buildings'
        shutil.copytree(expected.parent/'height',out.parent/'height')
        doc=run(source,world,out)
        for name in ['manifest.json','footprints.json']:
            assert (out/name).read_bytes()==(expected/name).read_bytes(),name
        total,accepted,held={'south14':(364,360,4),'west14':(329,312,17),'riviera14':(292,276,16),'rivieraeast14':(153,144,9),'southcentral14':(13,13,0),'southgap14':(44,43,1),'dobraeast14':(44,42,2),'dobranorth14':(64,59,5)}[patch]
        assert doc['centroidCandidates']==total and len(doc['rows'])==accepted and len(doc['held'])==held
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
        print(f'PASS {accepted} exact source IDs, rings and heights; {held} boundary holds; byte-identical rebuild')
if __name__=='__main__':verify(sys.argv[1],sys.argv[2],sys.argv[3] if len(sys.argv)>3 else "south14")
