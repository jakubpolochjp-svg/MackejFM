"""Run on 104 with the HTML directory after capture_sites.py --native."""
from pathlib import Path
import base64, json, hashlib, sys, struct, zlib, io
from collections import defaultdict
import numpy as np
from PIL import Image
import pack

root=Path(sys.argv[1])
def read(p):return json.loads(p.read_text())
def load(name):return read(pack.out/(name+'.fm'))
def save(name,data):
    (pack.out/(name+'.fm')).write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')))
source=read(root/'native-capture.json')
spec=read(Path(__file__).with_name('native105.json'))
assert set(spec)=={m['tag'] for m in source} and len(source)==67
rows=load('neighborhood')
lod=load('new_lod')
owners={name:load(name+'_owners') for name in ('block','suburb')}
assert len(rows)==1042
credits=[]
for f in ['batch-building-tower','batch-building-row']:
    meta=json.loads((root/'fm-data'/(f+'.js')).read_text().split('=',2)[2].rstrip(';\n '))['meta']
    assert meta['license']=='CC BY 4.0' and meta['id'] in spec
    credits.extend([meta['title']+' — '+meta['author'],meta['source'],meta['license']+' '+meta['licenseUrl'],meta['modifications'],'Godot adaptation — repacked geometry, terrain fitting and texture conversion.',''])
(pack.out.parent/'CREDITS-105.txt').write_text('\n'.join(credits))
def assign(block,count,start,end,slot):
    table=owners[block.split('_')[0]]
    raw=zlib.decompress((pack.out/(block+'.fm')).read_bytes()[8:])
    assert struct.unpack_from('<I',raw)[0]==count*12 and 0<=start<end<=count
    old=table.get(block,[])
    labels=np.zeros(count,dtype=int)
    for i in range(0,len(old),2):labels[old[i]:old[i+2] if i+2<len(old) else count]=old[i+1]
    assert not labels[start:end].any()
    labels[start:end]=slot
    table[block]=[int(t) for i in np.flatnonzero(np.diff(labels,prepend=0)) for t in (i,labels[i])]
    # No triangle may straddle two different proxy slots.
    off=0
    for _ in range(4):off+=4+struct.unpack_from('<I',raw,off)[0]
    ix=np.frombuffer(raw,'<i4',struct.unpack_from('<I',raw,off)[0]//4,off+4).reshape(-1,3)
    assert (np.ptp(labels[ix],axis=1)==0).all()
for key,(block,count,start,end,bounds,probe,title) in spec.items():
    assert key not in lod
    slot=len(rows)+1
    assign(block,count,start,end,slot)
    if key=='BU.29276277':
        assign(block,count,501,593,slot)
        assign('suburb_21_19',142,0,142,slot)
    batches=defaultdict(list)
    for m in source:
        if m['tag']!=key:continue
        p=np.array(m['p']).reshape(-1,3)
        if key=='BU.29274314' and p[:,0].max()<1820:continue # detached street furniture
        uv=np.array(m['uv']).reshape(-1,2)
        if m.get('flip',True):uv[:,1]=1-uv[:,1]
        colors=np.array(m['vc']).reshape(-1,3) if m['vc'] else np.broadcast_to(m['color'],p.shape)
        tex=b''
        if m['map']:
            image=Image.open(io.BytesIO(base64.b64decode(m['map'].split(',')[1])))
            image.thumbnail((512,512),Image.Resampling.LANCZOS)
            data=io.BytesIO()
            image.convert('RGBA').save(data,'PNG')
            tex=data.getvalue()
        q=np.column_stack([p,np.array(m['n']).reshape(-1,3),colors,uv])
        batches[tex].append(q[m['ix']])
    xyz=np.vstack([q[:,:3] for group in batches.values() for q in group])
    lo,hi=xyz.min(0),xyz.max(0)
    center=(lo+hi)/2
    center[1]=lo[1]
    pivot=center-[1110,41,1070]
    assert np.linalg.norm(pivot[[0,2]]-probe)<45
    surfaces=[]
    for tex,group in batches.items():
        q,ix=np.unique(np.vstack(group),axis=0,return_inverse=True)
        p=q[:,:3]-center
        normals=q[:,3:6]
        if key in ['BU.29288495','BU.29288496']:
            scale=(np.array(bounds[2:])-bounds[:2])/(hi-lo)[[0,2]]
            p[:,[0,2]]*=scale
            normals[:,[0,2]]/=scale
            normals/=np.maximum(1e-8,np.linalg.norm(normals,axis=1,keepdims=True))
        p[p[:,1]<.04,1]-=.65
        surfaces.append((p,normals,q[:,6:9],q[:,9:],ix,tex))
    faces=sum(s[4].size//3 for s in surfaces)
    rows.append([key,title,*pivot,faces,'HTML_'+key,slot])
    lod[key]=[[] for s in surfaces]
    pack.write(key+'.fm',surfaces)
    print(key,title,faces,len(surfaces))
save('neighborhood',rows)
save('new_lod',lod)
for name,data in owners.items():save(name+'_owners',data)
print('total',sum(r[5] for r in rows))
