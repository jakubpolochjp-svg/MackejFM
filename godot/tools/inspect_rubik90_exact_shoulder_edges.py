"""Find actual exact projected shoulder/deck edge pair, independent of
rail-post visibility. Source geometry only; pending real physics probes.
No interpolation over unqualified location or unsupported road extension."""
from pathlib import Path
import numpy as np,json,struct,zlib
P=Path(__file__).resolve().parents[1];W=P/'world'
frame=json.loads((P/'tools/rubik63_west_transition_profiles.json').read_text());O=np.array(frame['originXZ']);A=np.array(frame['axis']);N=np.array(frame['normal'])
def fields(name):
 b=(W/(name+'.fm')).read_bytes();raw=zlib.decompress(b[8:]);off=0;out=[]
 for part in range(struct.unpack_from('<I',b,4)[0]):
  f=[]
  for k in range(6):
   l=struct.unpack_from('<I',raw,off)[0];off+=4;f.append(raw[off:off+l]);off+=l
  out.append(f)
 return out
def tris(f):
 return np.frombuffer(f[0],'<f4').reshape(-1,3)[np.frombuffer(f[4],'<i4').reshape(-1,3)].astype(float)
def local(t):
 ar=np.asarray(t,dtype=float);q=ar[:,:,[0,2]]-O
 return np.stack([q@A,q@N,ar[:,:,1]],axis=-1)
def section(t,st):
 t=t[(t[:,:,0].min(axis=1)<=st)&(t[:,:,0].max(axis=1)>=st)]
 data=[]
 for i,tri in enumerate(t):
  hits=[]
  for a,b in [(0,1),(1,2),(2,0)]:
   aa=tri[a];v=tri[b]-aa
   if abs(v[0])>1e-8 and (st-aa[0])*(st-aa[0]-v[0])<=0:
    hits.append((aa+v*(st-aa[0])/v[0])[1:])
  if len(hits)>=2:
   h=np.array(hits);lo=h[np.argmin(h[:,0])];hi=h[np.argmax(h[:,0])]
   if hi[0]-lo[0]>1e-6:data.append([lo,hi])
 return np.asarray(data)
support=local(np.concatenate([np.frombuffer((W/f).read_bytes(),'<f4').reshape(-1,3,3) for f in ['rubik70_original_support_10.fm','rubik71_held_asphalt_support.fm']]))
deck=local(tris(fields('rubik81_adjusted_decks')[0]))
# prior measured 0.5m qualified envelope coverage, independently use exact
# section for all physically supported shoulder geometry from s=-136..150.
rows=[]
for st in np.arange(-150.75,165.01,.25):
 if -40<st<40:continue
 a=section(support,st)
 if len(a)==0:continue
 for side in [-1,1]:
  aa=a.copy()
  if side==-1:aa=aa[:,::-1,:]*[-1,1]
  aa=aa[(aa[:,1,0]>.3)&(aa[:,1,0]<21.5)]
  if not len(aa):continue
  edge=aa[np.argmax(aa[:,1,0]),1];n,y=edge
  p=O+A*st+N*side*n
  rows.append({'s':float(st),'side':side,'edgeXZ':p.tolist(),'baseY':float(y)})
rows.sort(key=lambda r:(r['side'],r['s']))
out={'source':'Exact original physical shoulder mesh supports 10/held and existing adjusted deck, cross-sections every 0.25 m. Candidate only until real floor probes. No road or shoulder outside source edges is altered.','sourceSHA256':{f:__import__('hashlib').sha256((W/f).read_bytes()).hexdigest() for f in ['rubik70_original_support_10.fm','rubik71_held_asphalt_support.fm','rubik81_adjusted_decks.fm']},'normal':N.tolist(),'rows':rows}
(P/'tools/rubik90_exact_shoulder_edges.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
print('sections',len(rows))
