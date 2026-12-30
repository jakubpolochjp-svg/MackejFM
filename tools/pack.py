"""Pack validated city meshes with their final WebGL datums for Godot."""
import base64, json, struct, io, zlib, sys, re
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[2]
src=root/'fm-data'
out=root/'godot/world'
cache=root/'outputs/gd'
def load(p): return json.loads(p.read_text())
def js(p): return json.loads(p.read_text().split('=',1)[1].rstrip(';\n '))
def arr(s,d='<f4'):return np.frombuffer(base64.b64decode(s),d)
def write(path,surfaces):
 raw=io.BytesIO()
 for p,n,c,uv,i,tex in surfaces:
  p=np.asarray(p,dtype='<f4').reshape(-1,3)
  i=np.asarray(i,dtype='<i4').reshape(-1,3)
  assert i.max()<len(p) and i.min()>=0 and np.isfinite(p).all()
  if n is None:
   a,b,d=p[i].transpose(1,0,2);norm=np.cross(b-a,d-a)
   n=np.zeros_like(p)
   for col in i.T:np.add.at(n,col,norm)
   n/=np.maximum(1e-8,np.linalg.norm(n,axis=1,keepdims=True))
  c=np.broadcast_to(c,p.shape).clip(0,1)
  c=np.where(c<.0031308,12.92*c,1.055*c**(1/2.4)-.055)
  rgba=np.column_stack([np.rint(c*255),np.full(len(c),255)]).astype('u1')
  indices=i[:,::-1].tobytes()
  if path.startswith('land'):
   if path=='land.fm':(out/'grid.fm').write_bytes(zlib.compress(indices,6))
   indices=b''
  for data in [p.tobytes(),np.asarray(n,'<f4').tobytes(),rgba.tobytes(),np.asarray(uv,'<f4').tobytes(),indices,tex]:
   raw.write(struct.pack('<I',len(data)));raw.write(data)
 data=raw.getvalue()
 (out/path).write_bytes(struct.pack('<II',len(data),len(surfaces))+zlib.compress(data,4))
def buildings():
 load_before,grades=load(Path(__file__).with_name('grades.json'))
 special={'BP-'+str(q['ids'][0]):q for q in js(src/'zamecka.js')['models']}
 html=(root/'Frydek-Mistek.html').read_text()
 skirts={k:json.loads(re.sub(r',\s*]',']',v)) for k,v in re.findall(r"'(BU\.\d+)':\[\d+,\[ // [^\n]+\n([\d,\s]+)\]\]",html) for v in ['['+v+']']}
 idx=[]
 for block in sorted(src.glob('square-block-??.js')):
  for m in js(block):
   key=m['id'];g=grades.get(key)
   if g is None:continue
   name=m['name'];m=special.get(m['modelId'],m)
   p=arr(m['p']).reshape(-1,3).copy();n=arr(m['n']).reshape(-1,3);c=arr(m['c']).reshape(-1,3)
   uv=arr(m['uv']).reshape(-1,2) if 'uv' in m else np.zeros((len(p),2))
   ix=arr(m['i'],'<u4' if 'ids' in m or m.get('indexType')=='u32' else '<u2')
   if key in skirts:
    # Each entry was sampled against the final terrain during the grade audit.
    orig=load_before[key]['a'];old=dict(zip(orig[::2],orig[1::2]))
    for k in skirts[key]:p[k,1]+=min(0,-.25-old[k]/1000-(g['y']-load_before[key]['y']))
   if key=='BU.29274925':
    p[(p[:,1]>=.12)&(p[:,1]<=.4)&(np.hypot(p[:,0]+g['x']-1041,p[:,2]+g['z']-1087.8)<1.15),1]+=.08
   groups=[]
   for start,count,slot in m.get('groups',[(0,len(ix),0)]):
    if not count:continue
    ids,indices=np.unique(ix[start:start+count],return_inverse=True)
    if slot and slot>len(m['images']):slot=m['extraMaterials'][slot-len(m['images'])-1]['image']+1
    tex=base64.b64decode(m['images'][slot-1].split(',')[1]) if slot else b''
    groups.append((p[ids],n[ids],c[ids],uv[ids],indices,tex))
   write(key+'.fm',groups)
   idx.append([key,name,g['x']-1110,g['y']-41,g['z']-1070,len(ix)//3])
 print(len(idx),sum('Zámecké nám.' in i[1] for i in idx),sum(i[5] for i in idx))
 (out/'houses.fm').write_text(json.dumps(idx,ensure_ascii=False))
if __name__=='__main__':
 out.mkdir(exist_ok=True)
 buildings()
