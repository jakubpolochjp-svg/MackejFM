"""Public C201-2 green legend: end transition structural alterations, not
main cyan pilot-wall repair. Exterior footprints only, no underground data.
Compare the two held west lamp roots with the registered design polygons.
"""
from pathlib import Path
import numpy as np,fitz,json,hashlib,argparse
P=Path(__file__).resolve().parents[1]
a=argparse.ArgumentParser();a.add_argument('pdf',type=Path);args=a.parse_args()
base=json.loads((P/'tools/rubik58_wall_design.json').read_text())
fit=np.array(base['C201_2']['pdfToEPSG5514']);m=np.array(json.loads((P/'tools/rubik49_user_evidence.json').read_text())['orthoGrid']['gameToEPSG5514'])
def to_game(a):
 b=np.column_stack([np.array(a),np.ones(len(a))])@fit
 return (b-m[2])@np.linalg.inv(m[:2])
doc=fitz.open(args.pdf);ds=doc[0].get_drawings()
groups={'R4':(5743,5755),'R1':(5859,5875),'R3':(6221,6225),'R2':(6233,6243)}
def distance(p,t):
 a=np.array(t);b=np.roll(a,-1,axis=0);v=b-a;q=p-a
 f=v[:,0]*q[:,1]-v[:,1]*q[:,0]
 if (f>=-1e-8).all() or (f<=1e-8).all():return 0.
 z=np.clip(np.sum(q*v,axis=1)/np.sum(v*v,axis=1),0,1)
 return float(np.min(np.linalg.norm(q-z[:,None]*v,axis=1)))
rows=[]
for name,(lo,hi) in groups.items():
 tris=[];area=0
 for d in ds:
  if not lo<=d['seqno']<=hi or tuple(round(v,3) for v in d.get('fill') or [])!=(.6,1.,.702):continue
  start=None;path=[]
  for item in d['items']:
   assert item[0]=='l'
   a=np.array([item[1].x,item[1].y]);b=np.array([item[2].x,item[2].y])
   if start is None:start=a;path=[a]
   elif np.linalg.norm(path[-1]-a)>.02:start=a;path=[a]
   path.append(b)
   if np.linalg.norm(start-b)<.02:
    if len(path)==4:
     t=to_game(path[:-1]);v=t[1]-t[0];w=t[2]-t[0];ar=abs(v[0]*w[1]-v[1]*w[0])*.5
     if ar>1e-7:tris.append(t.tolist());area+=ar
    start=None;path=[]
 v=np.array(tris).reshape(-1,2)
 rows.append({'wall':name,'cadVectorSeq':[lo,hi],'trianglesXZ':tris,'areaM2':area,'boundsXZ':[v.min(0).tolist(),v.max(0).tolist()]})
lamps=json.loads((P/'tools/rubik60_lighting_design.json').read_text())['records']
points=[]
for r in lamps:
 if r['id'] not in [12,17,59]:continue
 p=np.array(r['xz']);dist=min((min(distance(p,t) for t in w['trianglesXZ']),w['wall']) for w in rows)
 points.append({'id':r['id'],'nearestTransition':dist[1],'distanceToRegisteredGreenFootprintM':dist[0]})
out={'source':'Public registered C201-2 2018 design green fill legend: alteration of wall end transitions. Not as-built, no geometry installed. Original PDF not redistributed.','sourceSHA256':hashlib.sha256(args.pdf.read_bytes()).hexdigest(),'legendTotalAreaM2':180.,'legendTotalLengthM':148.8,'mainGreenAreaM2':sum(w['areaM2'] for w in rows),'geometryStatus':'Partial registered green fill; legend 180 m2, extracted 174.46 m2. Unclassified cyan fragment omitted; cannot claim full extent or vertical design.','walls':rows,'heldLampRootProjections':points}
(P/'tools/rubik62_end_transitions.json').write_text(json.dumps(out,indent=2)+'\n')
print('total',out['mainGreenAreaM2'])
for r in rows:print(r['wall'],len(r['trianglesXZ']),r['areaM2'],r['boundsXZ'])
print(points)
