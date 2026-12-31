"""Use original user-supplied rendered wall cap only as local support for design
lamp roots. Clip exact visible cap triangles to a 0.36m square, never invent a
wall or move a design point. Reserve two west-end roots missing rendered cap.
"""
from pathlib import Path
import json,numpy as np,struct,zlib,hashlib
P=Path(__file__).resolve().parents[1]
def sha(b):return hashlib.sha256(b).hexdigest()
raw=(P/'world/rubik50_structures.fm').read_bytes();b=zlib.decompress(raw[8:]);q=0;ss=[]
for i in range(struct.unpack_from('<I',raw,4)[0]):
 f=[]
 for j in range(6):
  n=struct.unpack_from('<I',b,q)[0];q+=4;f.append(b[q:q+n]);q+=n
 v=np.frombuffer(f[0],'<f4').reshape(-1,3);ix=np.frombuffer(f[4],'<i4').reshape(-1,3)
 ss.append(v[ix].astype(float))
assert q==len(b)
def hits(p,t):
 a=t[:,0][:,[0,2]];u=t[:,1][:,[0,2]]-a;v=t[:,2][:,[0,2]]-a;d=p-a;det=u[:,0]*v[:,1]-u[:,1]*v[:,0];mask=np.abs(det)>1e-8
 s=np.zeros(len(t));r=s.copy();s[mask]=(d[mask,0]*v[mask,1]-d[mask,1]*v[mask,0])/det[mask];r[mask]=(u[mask,0]*d[mask,1]-u[mask,1]*d[mask,0])/det[mask]
 m=mask&(s>=-1e-5)&(r>=-1e-5)&(s+r<=1.00001)
 y=t[:,0,1]+s*(t[:,1,1]-t[:,0,1])+r*(t[:,2,1]-t[:,0,1])
 return [(float(y[i]),int(i)) for i in np.flatnonzero(m)]
def clip(poly,k,bound,sign):
 result=[]
 for a,b in zip(poly,np.roll(poly,-1,axis=0)):
  da=(a[k]-bound)*sign;db=(b[k]-bound)*sign
  if da>=0:result.append(a)
  if (da>=0)!=(db>=0):result.append(a+(b-a)*da/(da-db))
 return np.array(result)
def read(n):
 b=(P/'world'/f'{n}.fm').read_bytes();q=0;r=[]
 while q<len(b):
  c=struct.unpack_from('<I',b,q)[0];q+=4;t=np.frombuffer(b,dtype='<f4',count=c*3,offset=q).reshape(-1,3);q+=12*c;r.append(t)
 return np.concatenate(r)
cars=np.concatenate([read('traffic'),read('rubik59_traffic')]);walk=np.concatenate([read('footpaths'),read('rubik57_walk_lanes')])
def clearance(a,p,y):
 m=(a[:,1]>=y-1.9)&(a[:,1]<=y+12.3)
 return float(np.linalg.norm(a[m][:,[0,2]]-p,axis=1).min())
design=json.loads((P/'tools/rubik60_lighting_design.json').read_text()); rows=[];faces=[];held=[]
for r in design['records']:
 p=np.array(r['xz']);samples=[(y,i,j) for i in [8,10] for y,j in hits(p,ss[i])]
 if not samples:
  held.append({'id':r['id'],'reason':'No current rendered coping at exact design root; do not lower to terrain or invent elevation.'});continue
 y,s,tri=max(samples);local=[];half=.18
 # Original triangles clipped to the actual position of the visible fixture foot.
 for t in ss[s]:
  if (t[:,[0,2]].max(0)<p-half).any() or (t[:,[0,2]].min(0)>p+half).any():continue
  poly=t
  for k,o in [(0,0),(2,1)]:
   for bound,sign in [(p[o]-half,1),(p[o]+half,-1)]:
    poly=clip(poly,k,bound,sign)
    if len(poly)<3:break
   if len(poly)<3:break
  if len(poly)<3:continue
  for j in range(1,len(poly)-1):
   a=np.array([poly[0],poly[j],poly[j+1]])
   n=np.cross(a[1]-a[0],a[2]-a[0])
   if abs(n[1])<1e-7:continue
   if n[1]<0:a=a[::-1]
   local.append(a)
 if not local:held.append({'id':r['id'],'reason':'No physical facing cap candidate'});continue
 local=np.array(local)
 heights=[]
 for offset in [np.zeros(2)]+[.14*np.array([np.cos(t),np.sin(t)]) for t in np.arange(8)*np.pi/4]:
  v=hits(p+offset,local)
  if v:heights.append(max(h for h,_ in v))
 # A plate must be supported across its actual small footprint.
 if len(heights)!=9 or max(heights)-min(heights)>.08:
  held.append({'id':r['id'],'reason':'Support footprint incomplete or uneven','hits':len(heights)});continue
 c=clearance(cars,p,y);w=clearance(walk,p,y)
 if c<1.8 or w<.65:
  held.append({'id':r['id'],'reason':'Near current route','carM':c,'walkM':w});continue
 faces.extend(local);rows.append({'id':r['id'],'bank':r['bank'],'position':[float(p[0]),y,float(p[1])],'heading':r['heading'],'heads':2,'mastHeightM':12.,'armM':2.5,'supportSurface':s,'sourceTriangle':tri,'supportTriangles':len(local),'supportNineHeightRangeM':max(heights)-min(heights),'closestCarSampleM':c,'closestWalkSampleM':w})
# Only old illustrative poles that are physically rooted in the original visual coping
# and within the renewed SO401 wall corridor. Retain all other old placements.
old=np.array(list(struct.iter_unpack('<4f',(P/'world/rubik50_lights.fm').read_bytes())))
points=np.array([r['xz'] for r in design['records']]);removed=[]
for i,t in enumerate(old):
 if np.linalg.norm(points-t[:2],axis=1).min()>13.:continue
 if any(hits(t[:2],ss[s]) for s in [8,10]):
  removed.append({'index':i,'xz':t[:2].tolist(),'reason':'Illustrative terrain-rooted pole overlaps actual visual coping; replaced by supported design fixture(s).'})
out=np.asarray(faces,dtype='<f4').tobytes()
(P/'world/rubik60_lamp_support.fm').write_bytes(out)
report={'source':design['source'],'originalStructuresSHA256':sha(raw),'supportSHA256':sha(out),'fixtureCount':len(rows),'headCount':len(rows)*2,'supportTriangles':len(faces),'records':rows,'held':held,'removedOldGeneric':removed,'note':'Collision only from exact already visible original coping; never extend to unsupported surroundings. Exact layout is 2018 design; present as-built unverified.'}
(P/'tools/rubik60_lighting_support.json').write_text(json.dumps(report,indent=2)+'\n')
print('candidate',len(rows),'held',held,'triangles',len(faces),'removed',[e['index'] for e in removed])
