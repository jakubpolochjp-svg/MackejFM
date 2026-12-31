"""Isolate the original lower tunnel road into its own Godot draw mesh
so Compatibility's per-object lights can illuminate it. Exact source
triangles, positions, normals, colors, UVs and index winding preserved.
The original collider is untouched."""
from pathlib import Path
import numpy as np,struct,zlib,json,hashlib
p=Path(__file__).resolve().parents[1];w=p/'world'
b=(w/'rubik_adjusted_decks.fm').read_bytes();raw=zlib.decompress(b[8:]);q=0
assert struct.unpack_from('<I',b,4)[0]==1
f=[]
for _ in range(6):
 size=struct.unpack_from('<I',raw,q)[0];q+=4;f.append(raw[q:q+size]);q+=size
assert q==len(raw)
points=np.frombuffer(f[0],'<f4').reshape(-1,3)
norm=np.frombuffer(f[1],'<f4').reshape(-1,3)
rgba=np.frombuffer(f[2],'u1').reshape(-1,4)
uv=np.frombuffer(f[3],'<f4').reshape(-1,2)
idx=np.frombuffer(f[4],'<i4').reshape(-1,3)
c=points[idx].mean(1)
d=np.array([.931,-.364]);offset=c[:,[0,2]]-[518.025,303.06];longi=offset@d;side=offset@np.array([-d[1],d[0]])
which=(longi>-6)&(longi<48)&(np.abs(side)<10)&(c[:,1]<-22.)
assert 10<sum(which)<len(idx)
out={}
for name,mask in [('rubik54_deck_tunnel',which),('rubik54_deck_outer',~which)]:
 subset=idx[mask];ids,inv=np.unique(subset,return_inverse=True)
 mapped=inv.reshape(-1,3).astype('<i4')
 assert np.array_equal(points[ids][mapped],points[subset])
 assert np.array_equal(norm[ids][mapped],norm[subset])
 assert np.array_equal(uv[ids][mapped],uv[subset])
 assert np.array_equal(rgba[ids][mapped],rgba[subset])
 fields=[points[ids].tobytes(),norm[ids].tobytes(),rgba[ids].tobytes(),uv[ids].tobytes(),mapped.tobytes(),f[5]]
 data=b''.join(struct.pack('<I',len(v))+v for v in fields)
 final=struct.pack('<II',len(data),1)+zlib.compress(data,4)
 (w/(name+'.fm')).write_bytes(final)
 out[name]={'triangles':len(subset),'vertices':len(ids),'sha256':hashlib.sha256(final).hexdigest()}
assert sum(x['triangles'] for x in out.values())==len(idx)
(p/'tools/rubik54_deck_split_qa.json').write_text(json.dumps({'originalTriangles':len(idx),'sourceSHA256':hashlib.sha256(b).hexdigest(),'outputs':out,'exactPositionsNormalsUVAndColors':True,'collisionUnchanged':True},indent=2)+'\n')
print(out)
