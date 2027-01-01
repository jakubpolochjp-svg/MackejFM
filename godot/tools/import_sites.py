"""Port original HTML filling stations and Jana Čapka exteriors."""
import base64,json,sys
from pathlib import Path
import numpy as np
import pack

def write_site(name,source,solid=()):
    batches={}
    faces=[]
    for i,m in source:
        tex=base64.b64decode(m['map'].split(',')[1]) if m['map'] else b''
        p=np.array(m['p']).reshape(-1,3)-[1110,41,1070]
        if i in solid:faces.append(p[m['ix']])
        uv=np.array(m['uv'],float).reshape(-1,2)
        uv[:,1]=1-uv[:,1]
        colors=np.array(m['vc']).reshape(-1,3) if m['vc'] else np.broadcast_to(m['color'],p.shape)
        q=np.column_stack([p,np.array(m['n']).reshape(-1,3),colors,uv])
        batches.setdefault(tex,[]).append(q[m['ix']])
    parts=[]
    for tex,group in batches.items():
        q,ix=np.unique(np.vstack(group),axis=0,return_inverse=True)
        parts.append((q[:,:3],q[:,3:6],q[:,6:9],q[:,9:],ix,tex))
    pack.write('site_'+name+'.fm',parts)
    if faces:(pack.out/('site_'+name+'_collision.fm')).write_bytes(np.vstack(faces).astype('<f4').tobytes())
    print(name,len(parts),sum(len(s[4])//3 for s in parts))

if __name__=='__main__':
    items=json.loads(Path(sys.argv[1]).read_text())
    assert len(items)==256
    for name,start,pylon,end in [('eurobit',0,26,93),('shell',93,155,162),('mol',172,222,251)]:
        # Keep the existing DOT shop at Shell, remove the solid roof proxy.
        # Avoid blocking wheels on the decorative forecourt.
        source=[(i,items[i]) for i in range(start,end)]
        write_site(name,source,range(start+1,pylon+1))
    write_site('capka',[(i,items[i]) for i in range(251,256)])
    stores=json.loads(Path(sys.argv[2]).read_text())
    assert len(stores)==67
    for name,key,start,end in [('billa','Billa',0,14),('albert','Albert',14,32),('parada','PARÁDA',34,42),('kb','KB',58,67)]:
        assert all(m['tag']==key for m in stores[start:end])
        selection=list(range(start,end))
        if name=='parada':
            # Keep the existing detailed owner. Add glazing, frames,
            # information pylon and fascia only, no second main shell.
            selection.extend([32,42,43,44,45,46,47,52,53])
        write_site(name,[(i,stores[i]) for i in selection],[42] if name=='parada' else [])
