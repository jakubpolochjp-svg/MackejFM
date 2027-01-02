"""Pack the exterior groups of buildLandmarks() in the local Godot frame."""
import base64, json, struct, sys, zlib
from pathlib import Path
import numpy as np
import pack

items = json.loads(Path(sys.argv[1]).read_text())
assert len(items) == 194 and sum(len(m['ix'])//3 for m in items)==15392
# Independent culling per site. Merge by texture, using vertex colours.
sites = dict(polarka=(0,32), fryda=(32,64), autobus=(64,65), nadrazi=(65,77),
             vypravna=(77,78), mcd=(79,121), skola=(121,122), penny=(122,123))
for site,(start,end) in sites.items():
    batches={}
    for m in items[start:end]:
        assert not m['transparent'] and m['opacity']==1
        tex=base64.b64decode(m['map'].split(',')[1]) if m['map'] else b''
        p=np.array(m['p']).reshape(-1,3)-[1110,41,1070]
        uv=np.array(m['uv'],float).reshape(-1,2)
        uv[:,1]=1-uv[:,1]
        q=np.column_stack([p,np.array(m['n']).reshape(-1,3),np.broadcast_to(m['color'],p.shape),uv])
        batches.setdefault(tex,[]).append(q[m['ix']])
    # Fill blank shopfronts between the original entrance meshes. Local
    # coordinates are measured along the two facade vertices in world.js.
    def strip(first,last,outward,lo,hi,depth,colour):
        a,b=wall
        u=(b-a)/np.linalg.norm(b-a)
        n=np.array([u[1],-u[0]])*outward
        def v(x,y):
            X,Z=a+x*u+depth*n
            return [X,y,Z]
        verts=[v(first,lo),v(last,lo),v(last,hi),v(first,hi)]
        row=np.column_stack([verts,np.tile([n[0],0,n[1]],(4,1)),np.tile(colour,(4,1)),np.zeros((4,2))])
        batches.setdefault(b'',[]).append(row[[0,1,2,2,3,0] if outward<0 else [0,2,1,2,0,3]])
    if site=='mcd':
        wall=np.array([[123.25,466.62],[143.87,498.25]])
        strip(0,37.7,1,-29.3,-28.15,.048,[.046,.06,.053])
        strip(0,37.7,1,-28.19,-28.09,.075,[.56,.26,.09])
        for x in (2,3.55,5.1,6.65,8.2,9.75,11.3,12.85,24.5,26.05,27.6,29.15,30.7,32.25,33.8):
            strip(x,x+1.48,1,-33.1,-30.15,.064,[.088,.155,.18])
            strip(x,x+1.48,1,-30.83,-30.77,.081,[.038,.052,.054])
    if site=='nadrazi':
        wall=np.array([[449.15,830.15],[495.33,902.34]])
        strip(0,85.6,-1,-27.09,-26.91,.083,[.68,.56,.39])
        strip(0,85.6,-1,-27.6,-27.12,.071,[.14,.073,.043])
        for x in (16,39,62):
            strip(x,x+6,-1,-31.97,-28.42,.09,[.035,.071,.06])
            for i in range(5):
                strip(x+.16+i*1.17,x+1.23+i*1.17,-1,-31.44,-28.66,.116,[.086,.16,.18])
            strip(x-.35,x+6.35,-1,-28.51,-28.26,.19,[.62,.52,.36])
    parts=[]
    for tex,group in batches.items():
        q,ix=np.unique(np.vstack(group),axis=0,return_inverse=True)
        parts.append((q[:,:3],q[:,3:6],q[:,6:9],q[:,9:],ix,tex))
    pack.write('site_'+site+'.fm',parts)
    print(site,len(parts),sum(len(s[4])//3 for s in parts))

# Retain geometry, collision and ownership. Only replace default facade material.
# Shared blocks use the contiguous vertex range of the surveyed footprint.
def finish(block,total,start,end,tint,windows):
    path=pack.out/('block_'+block+'.fm')
    buf=path.read_bytes()
    size,count=struct.unpack_from('<II',buf)
    raw=bytearray(zlib.decompress(buf[8:]))
    assert len(raw)==size and count==1
    fields=[]
    off=0
    for _ in range(6):
        length=struct.unpack_from('<I',raw,off)[0]
        fields.append(memoryview(raw)[off+4:off+4+length])
        off+=4+length
    colors=np.frombuffer(fields[2],'u1').reshape(-1,4)
    uv=np.frombuffer(fields[3],'<f4').reshape(-1,2)
    assert len(colors)==len(uv)==total
    ix=np.frombuffer(fields[4],'<i4').reshape(-1,3)
    inside=(ix>=start)&(ix<end)
    assert (inside.all(1)==inside.any(1)).all()
    mask=(np.arange(total)>=start)&(np.arange(total)<end)&(uv[:,0]>=0)
    colors[mask,:3]=list(bytes.fromhex(tint))
    if not windows:uv[mask,0]=-1
    path.write_bytes(buf[:8]+zlib.compress(raw,6))

finish('12_15',533,0,533,'3d4448',False)
finish('11_16',169,0,169,'c3c4bd',False)
finish('12_16',100,0,78,'59625d',False)
finish('16_20',239,0,239,'a4604c',True)
finish('5_15',375,57,289,'eeeeea',False)
