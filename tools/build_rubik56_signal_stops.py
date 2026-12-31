"""Derive game NPC stop lines from public M7 CAD road markings and the
physically validated directional route samples. The actual real-world
controller is adaptive; game timing is a separate conservative simulation."""
from pathlib import Path
import numpy as np,json,struct
p=Path(__file__).resolve().parents[1]
m=json.load(open(p/'tools/rubik55_handoff_candidates.json'))
cad=json.load(open(p/'tools/rubik50_cad_evidence.json'))
e=json.load(open(p/'tools/rubik49_user_evidence.json'))
mat=np.array(e['orthoGrid']['gameToEPSG5514']);inv=np.linalg.inv(mat[:2])
walk=json.load(open(p/'tools/rubik51_walks_qa.json'))
b=(p/'world/rubik55_traffic.fm').read_bytes();q=0;routes=[]
while q<len(b):
 n=struct.unpack_from('<I',b,q)[0];q+=4
 routes.append(np.frombuffer(b,'<f4',count=n*3,offset=q).reshape(-1,3));q+=n*12
assert len(routes)==len(m['routes'])==14
def cross(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
def inter(a,b,c,d):
 v=b-a;w=d-c;den=cross(v,w);ok=np.abs(den)>1e-8
 t=np.divide(cross(c-a,w),den,out=np.full_like(den,np.nan),where=ok)
 u=np.divide(cross(c-a,v),den,out=np.full_like(den,np.nan),where=ok)
 i=np.where((t>=0)&(t<=1)&(u>=0)&(u<=1))[0]
 return [(int(j),float(t[j]),float(u[j])) for j in i]
def at(r,u):
 i=int(u);return r[i]*(1-u+i)+r[i+1]*(u-i)
groups={'N':0,'S':1,'W':2,'E':3}
polys={'N':13,'S':142,'W':0,'E':176}
out=[]
for i,r in enumerate(routes):
 row=m['routes'][i];pts=r[:,[0,2]]
 if row['level']=='lower':
  nearest=int(np.argmin(np.linalg.norm(pts-[538,295],axis=1)))
  out.append({'id':row['id'],'routeIndex':i,'controlled':False,'spawnBefore':nearest-52})
  continue
 f,_,_=row['id'].removeprefix('extended_').split('_')
 hits=[]
 for w0 in walk['crossings']:
  for j,t,u in inter(pts[:-1],pts[1:],*np.array(w0['xz'])):hits.append((j+t,w0['id']))
 hits.sort();assert hits
 first=hits[0][0];last=hits[-1][0]
 poly_id=polys[f];ring=(np.array(cad['polygons'][poly_id]['ring'])-mat[2])@inv
 lo=int(first)-9;hi=int(first)-1;bars=[]
 for c,d in zip(ring[:-1],ring[1:]):
  for j,t,u in inter(pts[lo:hi-1],pts[lo+1:hi],c,d):
   at0=lo+j+t
   if -6.5<=at0-first<=-2.5:bars.append(at0)
 assert len(bars)>=2,(i,bars)
 entry=min(bars)
 stop=entry-2.4
 assert 2.5<first-entry<6.5 and stop<entry
 out.append({'id':row['id'],'routeIndex':i,'controlled':True,'group':groups[f],'approach':f,
             'cadPolygon':poly_id,'lineAt':round(entry,5),'stopAt':round(stop,5),'commitAt':round(stop+.18,5),
             'exitAt':round(last+5.0,5),'spawnBefore':round(stop-12.,4),'stopXYZ':at(r,stop).round(5).tolist(),
             'lineXZ':at(pts,entry).round(5).tolist(),'firstCrossing':hits[0][1],'lastCrossing':hits[-1][1],
             'crossingAt':round(first,5)})
 print(row['id'],poly_id,'bar',round(entry,2),'stop',round(stop,2),'first zebra',hits[0],'exit',round(last+5.,2))
report={'source':'Public M7 C401.02 CAD marking polygons and actual physically verified Godot path samples. CAD stop line locations only; game sequential protected groups are deliberately fictional and not the current real-world adaptive controller.','groups':['N','S','W','E'],'routes':out}
(p/'world/rubik56_signal_stops.fm').write_text(json.dumps(report,separators=(',',':'))+'\n')
