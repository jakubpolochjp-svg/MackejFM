"""Pack the two original HTML exteriors exported by capture_sites.py --civic.
Run after rebuild95/build.py --104 with the civic-capture.json path.
"""
from pathlib import Path
import json, sys, struct, zlib
import numpy as np
import pack

def load(name):
    return json.loads((pack.out/name).read_text())

rows=load('neighborhood.fm')
owners=load('block_owners.fm')
lod=load('new_lod.fm')
meshes=json.loads(Path(sys.argv[1]).read_text())
assert len(meshes)==2 and len(rows)==1040
for m,key,title,block,count,start,end in [
    (meshes[0],'BU.29287976','Policie ČR · Hlavní třída','block_10_20',287,78,184),
    (meshes[1],'BU.29287978','Kino Vlast','block_10_21',253,0,253)]:
    assert m['tag']==key and key not in lod and block not in owners
    data=zlib.decompress((pack.out/(block+'.fm')).read_bytes()[8:])
    assert struct.unpack_from('<I',data)[0]==count*12
    proxy=np.frombuffer(data,'<f4',count*3,4).reshape(-1,3)[start:end]
    p=np.array(m['p']).reshape(-1,3)-[1110,41,1070]
    for f in (np.min,np.max):
        assert np.max(np.abs((f(p,0)-f(proxy,0))[[0,2]]))<.4
    pivot=(p.min(0)+p.max(0))/2
    pivot[1]=p[:,1].min()
    # Sink the bottom seam across the sloping terrain. Retain the original
    # footprint collision mesh when a detailed facade replaces its proxy.
    p[p[:,1]<pivot[1]+.01,1]-=.85
    ix=np.array(m['ix']).reshape(-1,3)
    pack.write(key+'.fm',[(p-pivot,np.array(m['n']).reshape(-1,3),
        np.array(m['vc']).reshape(-1,3),np.array(m['uv']).reshape(-1,2),ix,b'')])
    slot=len(rows)+1
    rows.append([key,title,*pivot,len(ix),'HTML_'+key,slot])
    owners[block]=[start,slot]+([end,0] if end<count else [])
    lod[key]=[[]]
for name,obj in [('neighborhood.fm',rows),('new_lod.fm',lod),('block_owners.fm',owners)]:
    (pack.out/name).write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':')))
