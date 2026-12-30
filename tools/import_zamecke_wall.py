"""Port actual original castle retaining wall and its continuous source barrier."""
import argparse,pathlib,json,sys,hashlib
import numpy as np
from shapely import Polygon,LineString,Point,constrained_delaunay_triangles
from shapely.geometry.polygon import orient
ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--capture',type=pathlib.Path,required=True);ap.add_argument('--project',type=pathlib.Path,required=True);a=ap.parse_args();r=a.capture;p=a.project;w=p/'world'
sys.path.insert(0,str(p/'tools'));import pack
pack.out=w
sha=lambda b:hashlib.sha256(b).hexdigest()
raw=json.loads((r/'zamecke-wall-capture.json').read_text());source=json.loads((r/'zamecke-wall-meta.json').read_text());q=raw[0]
assert len(raw)==1 and q['group']=='zamek229-zamecka-castle-wall' and len(q['ix'])//3==5941
v=np.asarray(q['p']).reshape(-1,3)-[1110,41,1070];n=np.asarray(q['n']).reshape(-1,3);c=np.asarray(q['vc']).reshape(-1,3);uv=np.asarray(q['uv']).reshape(-1,2);ix=np.asarray(q['ix'],np.int32)
assert np.isfinite(v).all() and np.isfinite(n).all() and np.isfinite(c).all() and not q['map']
anchor=np.asarray(q['origin'])-[1110,41,1070]
values,inv=np.unique(np.column_stack([v-anchor,n,c,uv]),axis=0,return_inverse=True)
pack.write('html_zamecke_wall.fm',[(values[:,:3],values[:,3:6],values[:,6:9],values[:,9:11],inv[ix],b'')])
segments=source['segments'];assert len(segments)==19
line=LineString([segments[0]['a']]+[s['b'] for s in segments]);road=LineString(source['road']);barrier=line.buffer(.32,quad_segs=8)
assert barrier.distance(road)>3.35
data=json.loads(json.loads((r/'fm-data/world.js').read_text().split('JSON.parse(',1)[1].rsplit(')',1)[0]))
overlaps=[(b[0],barrier.intersection(Polygon(b[2][0],b[2][1:]).buffer(0)).area) for b in data['buildings'] if barrier.intersection(Polygon(b[2][0],b[2][1:]).buffer(0)).area>.01]
assert not overlaps
def y_at(x,z):
 q=np.array([x,z]);best=(1e9,0)
 for s in segments:
  a=np.asarray(s['a']);b=np.asarray(s['b']);d=b-a;t=np.clip((q-a)@d/(d@d),0,1);dist=np.linalg.norm(q-(a+t*d))
  if dist<best[0]:best=(dist,(1-t)*s['y0']+t*s['y1'])
 return best[1]
def vertex(p,y):return np.array([p[0]-1110,y_at(*p)+y-41,p[1]-1070])-anchor
faces=[]
# Exact source wall collision envelope ±.32m; source collision vertical range -.86 to +2.42.
for tri in constrained_delaunay_triangles(barrier).geoms:
 for h,sign in [(2.42,-1.),(-.86,1.)]:
  faces.extend(vertex(p,h) for p in list(orient(tri,sign=sign).exterior.coords)[:3])
for a,b in zip(barrier.exterior.coords,list(barrier.exterior.coords)[1:]):
 v0,v1,v2,v3=vertex(a,-.86),vertex(a,2.42),vertex(b,2.42),vertex(b,-.86)
 faces.extend([v0,v1,v2,v0,v2,v3])
payload=np.asarray(faces,dtype='<f4').tobytes();(w/'html_zamecke_wall_collision.fm').write_bytes(payload)
meta={'schema':1,'id':'html_zamecke_wall','anchor':anchor.tolist(),'sourceHTMLSHA256':sha((r/'Frydek-Mistek.html').read_bytes()),'source':source['wall'],'sourceCenterlineLengthM':line.length,'originalBarrier':{'radius':.32,'bottomRelative':-.86,'topRelative':2.42,'minRoadCenterlineClearanceM':barrier.distance(road),'otherBuildingOverlaps':overlaps},'segments':segments,'road':source['road'],'sourceFaces':len(ix)//3,'vertices':len(values),'packedSHA256':sha((w/'html_zamecke_wall.fm').read_bytes()),'collisionSHA256':sha(payload),'collisionTriangles':len(faces)//3}
(w/'html_zamecke_wall_meta.fm').write_text(json.dumps(meta,separators=(',',':')))
(p/'tools/zamecke_wall_qa.json').write_text(json.dumps(meta,indent=2))
print('Original wall',meta['sourceFaces'],'faces, 19 segments,',meta['collisionTriangles'],'collision triangles, clear road',round(barrier.distance(road),3))
