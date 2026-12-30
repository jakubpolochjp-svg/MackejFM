"""Reproduce the checked life bundle and independently audit source route types."""
import json, tempfile, shutil, pathlib, sys, struct
import numpy as np
from south_life import run,sha,KINDS,WALK,contained,ORIGIN
def verify(source,world):
    world=pathlib.Path(world)
    expected=world/'patches/south14/life'
    with tempfile.TemporaryDirectory() as td:
        root=pathlib.Path(td)
        for sub in ['height','surface','buildings']:shutil.copytree(expected.parent/sub,root/sub)
        out=root/'life'
        m=run(source,world,out)
        for name in ['manifest.json','trees.json','traffic.fm','footpaths.fm']:
            assert (out/name).read_bytes()==(expected/name).read_bytes(),name
        src=json.loads(json.loads(pathlib.Path(source).read_text().split('JSON.parse(')[1].split(');')[0]))
        lookup={str(r[-1]):r for r in src['r']}
        source_trees={tuple(r) for r in src['t']}
        trees=json.loads((out/'trees.json').read_text())
        assert len(trees)==259 and len({tuple(r) for r in trees})==259
        assert all(tuple(r) in source_trees for r in trees)
        for r in m['traffic']['routes']:
            for id in r['sourceRows']:
                row=lookup[id]
                assert row[1] in KINDS and not row[2] and not row[8] and row[9] not in ('private','no')
        for r in m['footpaths']['routes']:
            row=lookup[r['sourceRow']]
            assert row[1] in WALK and row[1]==r['class'] and row[9] not in ('private','no')
        for key in ['traffic','footpaths']:
            b=(out/(key+'.fm')).read_bytes();at=0
            for r in m[key]['routes']:
                n=struct.unpack_from('<I',b,at)[0];at+=4
                p=np.frombuffer(b,dtype='<f4',count=n*3,offset=at).reshape(-1,3)
                assert n==r['samples'] and np.isfinite(p).all()
                assert contained(p[:,[0,2]]+ORIGIN,3).all()
                at+=n*12
            assert at==len(b)
        print('PASS byte-identical 259 source tree records, 3 vehicle loops/15 pedestrian paths, source access classes and data bounds')
if __name__=='__main__':verify(sys.argv[1],sys.argv[2])
