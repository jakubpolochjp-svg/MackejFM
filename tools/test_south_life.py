"""Reproduce the checked life bundle and independently audit source route types."""
import json, tempfile, shutil, pathlib, sys, struct
import numpy as np
from south_life import run,sha,KINDS,WALK,contained,ORIGIN
def verify(source,world,patch="south14",inner=None):
    world=pathlib.Path(world)
    expected=world/'patches'/patch/'life'
    with tempfile.TemporaryDirectory() as td:
        root=pathlib.Path(td)
        for sub in ['height','surface','buildings']:shutil.copytree(expected.parent/sub,root/sub)
        out=root/'life'
        m=run(source,world,out,inner,1.5 if patch in ("westhigh14","westtop14","dobraeast14","dobranorth14") else 0.)
        for name in ['manifest.json','trees.json','traffic.fm','footpaths.fm']:
            assert (out/name).read_bytes()==(expected/name).read_bytes(),name
        src=json.loads(json.loads(pathlib.Path(source).read_text().split('JSON.parse(')[1].split(');')[0]))
        lookup={str(r[-1]):r for r in src['r']}
        if inner:
            other=json.loads(json.loads(pathlib.Path(inner).read_text().split('JSON.parse(')[1].split(');')[0]))
            lookup.update({str(r[-1]):r for r in other['roads']})
        source_trees={tuple(r) for r in src['t']}
        if inner:source_trees.update(tuple(r) for r in other['trees'])
        trees=json.loads((out/'trees.json').read_text())
        count={"south14":259,"west14":89,"riviera14":212,"southcentral14":258,"southgap14":146,"westupper14":17,"westhigh14":52,"westtop14":131,"dobraeast14":428,"dobranorth14":180}[patch]
        assert len(trees)==count and len({tuple(r) for r in trees})==count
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
                if patch=="westhigh14" and key=="traffic":
                    xy=p[:,[0,2]].astype(float)
                    prev=np.roll(xy,1,axis=0);nxt=np.roll(xy,-1,axis=0)
                    edge_a=xy-prev;edge_b=nxt-xy
                    cross=np.abs(edge_a[:,0]*edge_b[:,1]-edge_a[:,1]*edge_b[:,0])
                    radius=np.linalg.norm(edge_a,axis=1)*np.linalg.norm(edge_b,axis=1)*np.linalg.norm(nxt-prev,axis=1)/np.maximum(2*cross,1e-8)
                    assert radius.min()>=1.5
                    assert m['traffic']['minimumRadiusGateM']==1.5 and len(m['traffic']['heldTightCurvatureCandidates'])==4
                at+=n*12
            assert at==len(b)
        print(f"PASS byte-identical {count} source tree records, {m['traffic']['count']} vehicle loops/{m['footpaths']['count']} pedestrian paths, source access classes and data bounds")
if __name__=='__main__':verify(sys.argv[1],sys.argv[2],sys.argv[3] if len(sys.argv)>3 else "south14",sys.argv[4] if len(sys.argv)>4 else None)
