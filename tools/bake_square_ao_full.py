"""Offline ray-traced vertex AO using the actual packed model triangles.
Outputs compact u8 factors, does not alter source positions, textures or colors."""
import pathlib,json,base64,math,sys,hashlib
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
p=pathlib.Path(__file__).resolve().parents[1]
ids={v['id'] for v in json.loads((p/'tools/square-import-registry.json').read_text())['models'].values() if v['name'].startswith('Zámecké nám.')}
out=json.loads((p/'fm-data/square-gfx-ao.js').read_text().split('=',1)[1].rstrip(';\n'))
for f in sorted((p/'fm-data').glob('square-block-[0-9][0-9].js')):
 for m in json.loads(f.read_text().split('=',1)[1].rstrip(';\n')):
  if m['id'] not in ids or m['id'] in out:continue
  pos=np.frombuffer(base64.b64decode(m['p']),'<f4').reshape(-1,3)
  norm=np.frombuffer(base64.b64decode(m['n']),'<f4').reshape(-1,3)
  idx=np.frombuffer(base64.b64decode(m['i']),'<u4' if m.get('indexType')=='u32' else '<u2').reshape(-1,3)
  tree=BVHTree.FromPolygons(pos.tolist(),idx.tolist(),all_triangles=True,epsilon=0.0)
  # Deterministic cosine-weighted hemisphere, 24 rays, 1.35m radius.
  samples=[]
  for k in range(16):
   r=math.sqrt((k+.5)/16);phi=k*math.pi*(3-math.sqrt(5))
   samples.append((r*math.cos(phi),r*math.sin(phi),math.sqrt(1-r*r)))
  uniq,inv=np.unique(np.round(np.column_stack([pos,norm]),4),axis=0,return_inverse=True)
  coeff=[]
  for x,y,z,nx,ny,nz in uniq:
   n=Vector((nx,ny,nz))
   if n.length<.5:coeff.append(255);continue
   n.normalize();t=n.cross(Vector((0,1,0) if abs(n.y)<.9 else (1,0,0))).normalized();b=n.cross(t)
   point=Vector((x,y,z))+n*.012
   occ=0.
   for u,v,w in samples:
    direction=t*u+b*v+n*w
    hit,_,_,distance=tree.ray_cast(point,direction,1.35)
    if hit is not None and distance>.009:occ+=max(0.,1-distance/1.35)**.6
   # Deliberately bounded; preserve original colors and prevent black crevices.
   coeff.append(round(255*max(.48,1-.70*occ/len(samples))))
  a=np.asarray(coeff,np.uint8)[inv]
  out[m['id']]={'factor':base64.b64encode(a.tobytes()).decode(),'vertices':m['vertices'],'source':hashlib.sha256(base64.b64decode(m['p'])+base64.b64decode(m['i'])).hexdigest()}
  print(m['id'],len(a),'AO range/mean',a.min(),a.max(),float(a.mean()),'darkened',float((a<245).mean()),flush=True)
(p/'fm-data/square-gfx-ao.js').write_text('window.FM_DATA.squareGfxAO='+json.dumps(out,separators=(',',':'))+';\n')
