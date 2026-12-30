"""Repair original public footway connector using exact source route/collision rules."""
import argparse,pathlib,json,sys,hashlib,base64,zlib,collections
import numpy as np
from shapely import Polygon,LineString,constrained_delaunay_triangles
from shapely.geometry.polygon import orient
ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--capture',type=pathlib.Path,required=True);ap.add_argument('--prepared',type=pathlib.Path,required=True);ap.add_argument('--project',type=pathlib.Path,required=True);a=ap.parse_args();r=a.capture;p=a.project;w=p/'world';sys.path.insert(0,str(p/'tools'));import pack;pack.out=w
sha=lambda b:hashlib.sha256(b).hexdigest();id='OB.47636591'
qa=json.loads((p/'tools/mistek_trzni24_qa.json').read_text());obj=qa['objects'][0];anchor=np.array(obj['anchor'])
raw=[q for q in json.loads((r/'mistek-connector-buildings-capture.json').read_text()) if q['owner']==id];assert sum(len(q['ix'])//3 for q in raw)==42
source=json.loads((r/'trzni24-passage-meta.json').read_text());assert len(source['samples'])==29 and all(q['free'] for q in source['samples'])
route=next(q for q in source['passages'] if q['a']==[659.65,2286.68]);assert route['way']==48246464 and route['opening'] and route['w']==3
A=np.array(route['a'])-[1110,1070];B=np.array(route['b'])-[1110,1070];axis=(B-A)/np.linalg.norm(B-A);normal=np.array([-axis[1],axis[0]])
corridor=LineString([A,B]).buffer(1.5,cap_style='flat')
s=(a.prepared/'fm-data/outer.js').read_text();data=json.loads(json.loads(s.split('JSON.parse(')[1].split(');')[0]));owner=next(q for q in data['b'] if q[5]==47636591);legal=Polygon(np.array(owner[0]).reshape(-1,2)/10-[1110,1070]).buffer(0)
floor=corridor.intersection(legal);assert floor.area>15
h=np.frombuffer(zlib.decompress((w/'outer.fm').read_bytes()),'<f4').reshape(1921,3201)
def ground(x,z):
 u=(x+1070)/2;v=(z+1808)/2;i=int(u);j=int(v);return float((h[j,i]*(1-u+i)+h[j,i+1]*(u-i))*(1-v+j)+(h[j+1,i]*(1-u+i)+h[j+1,i+1]*(u-i))*(v-j))
legacy=json.loads((w/'legacy_map_index.fm').read_text())['images'];groups=collections.defaultdict(list);cutfaces=0;cutarea=0.
for q in raw:
 pos=np.asarray(q['p']).reshape(-1,3)-[1110,41,1070]
 norm=np.asarray(q['n']).reshape(-1,3);uv=np.asarray(q['uv']).reshape(-1,2);ix=np.asarray(q['ix'],dtype=np.int32).reshape(-1,3)
 col=np.broadcast_to(np.asarray(q['color'],dtype=float),pos.shape).copy()
 if q['vc']:col*=np.asarray(q['vc']).reshape(-1,3)
 tex=base64.b64decode(q['map'].split(',',1)[1]) if q['map'] else b''
 if tex:uv[:,1]=1-uv[:,1]
 key=(q['roughness'],q['metallic'],tex)
 attrs=np.column_stack([pos,norm,col,uv])
 for t in ix:
  v=attrs[t];xz=v[:,[0,2]]
  n=np.cross(v[1,:3]-v[0,:3],v[2,:3]-v[0,:3]);ln=np.linalg.norm(n)
  if ln<1e-8:continue
  # Only actual vertical exterior source wall faces intersecting the source
  # public footway. Preserve roofs and all other original faces.
  if abs(n[1]/ln)>.05:groups[key].append(v);continue
  pairs=[(i,j) for i in range(3) for j in range(i+1,3)];i,j=max(pairs,key=lambda q:np.linalg.norm(xz[q[0]]-xz[q[1]]));length=np.linalg.norm(xz[j]-xz[i])
  if length<1e-5:groups[key].append(v);continue
  origin=xz[i];direction=(xz[j]-origin)/length;tcoord=(xz-origin)@direction
  span=LineString([origin+direction*tcoord.min(),origin+direction*tcoord.max()])
  overlap=span.intersection(corridor)
  if overlap.is_empty or overlap.length<1e-6:groups[key].append(v);continue
  assert overlap.geom_type=='LineString'
  coords=np.array(overlap.coords);t0,t1=((coords-origin)@direction).min(),((coords-origin)@direction).max()
  h0=ground(*(origin+direction*t0));h1=ground(*(origin+direction*t1))
  cut=Polygon([[t0,h0-2],[t1,h1-2],[t1,h1+3.1],[t0,h0+3.1]])
  uv2=np.column_stack([tcoord,v[:,1]]);tri=Polygon(uv2)
  if tri.area<1e-8:groups[key].append(v);continue
  result=tri.difference(cut);removed=tri.area-result.area
  if removed<1e-5:groups[key].append(v);continue
  cutfaces+=1;cutarea+=removed
  if result.area>1e-7:
   for part in constrained_delaunay_triangles(result).geoms:
    if part.area<1e-7:continue
    xy=np.array(orient(part,sign=1. if tri.exterior.is_ccw else -1.).exterior.coords[:3])
    bary=np.linalg.solve(np.vstack([uv2.T,np.ones(3)]),np.vstack([xy.T,np.ones(3)])).T
    groups[key].append(bary@v)
assert cutfaces>=2 and cutarea>4,(cutfaces,cutarea)
# Source original outerPassageGeometry uses 3m corridor, plaster backing
# walls and a public covered ceiling. Neutral material only for the newly
# exposed connector; no private interior, no expansion outside legal parcel.
def linear(c):return np.array([((x/255+.055)/1.055)**2.4 if x/255>.04045 else x/255/12.92 for x in c])
def quad(vs,col):
 p=np.asarray(vs);normal=np.cross(p[1]-p[0],p[2]-p[0]);normal/=max(np.linalg.norm(normal),1e-9)
 attr=np.column_stack([p,np.broadcast_to(normal,p.shape),np.broadcast_to(linear(col),p.shape),np.zeros((4,2))])
 groups[(.84,0.,b'')].extend([attr[[0,1,2]],attr[[0,2,3]]])
for sign in [-1,1]:
 line=LineString([A+sign*normal*1.5,B+sign*normal*1.5]).intersection(legal)
 if line.is_empty:continue
 for line in ([line] if line.geom_type=='LineString' else line.geoms):
  for aa,bb in zip(line.coords,list(line.coords)[1:]):
   ya=ground(*aa);yb=ground(*bb)
   quad([[aa[0],ya-.22,aa[1]],[bb[0],yb-.22,bb[1]],[bb[0],yb+3.1,bb[1]],[aa[0],ya+3.1,aa[1]]],[216,205,182])
for tri in constrained_delaunay_triangles(floor).geoms:
 if tri.area<1e-7:continue
 xy=np.array(orient(tri,sign=1.).exterior.coords[:3]);p3=np.array([[x,ground(x,z)+3.1,z] for x,z in xy]);groups[(.84,0.,b'')].append(np.column_stack([p3,np.broadcast_to([0,-1.,0],p3.shape),np.broadcast_to(linear([110,102,90]),p3.shape),np.zeros((3,2))]))
parts=[];materials=[];pbr={};collision=[]
for key,rows in groups.items():
 q=np.concatenate(rows);q[:,:3]-=anchor
 v,ix=np.unique(q,axis=0,return_inverse=True)
 rough,metal,tex=key;imageKey=sha(tex)[:24] if tex else None
 if tex:assert legacy[imageKey]['sha256']==sha(tex)
 parts.append((v[:,:3],v[:,3:6],v[:,6:9],v[:,9:11],ix,b'@'+imageKey.encode() if tex else b''))
 collision.extend(v[ix.reshape(-1,3),:3].reshape(-1,3).tolist())
 materials.append(dict(faces=len(ix)//3,vertices=len(v),imageKey=imageKey,roughness=rough,metallic=metal))
 pbr[str(len(parts)-1)]={'imageKey':imageKey,'roughness':rough,'metallic':metal}
pack.write(id+'.fm',parts)
payload=np.asarray(collision,dtype='<f4').tobytes();f='arcade_collision_'+id+'.fm';(w/f).write_bytes(payload)
count=sum(q['faces'] for q in materials);obj.update(faces=count,materials=materials,packedSHA256=sha((w/(id+'.fm')).read_bytes()))
c=json.loads((w/'legacy_arcade_collision_sources.fm').read_text())
for row in c['blocks']['suburb_6_23']:
 if row['mapId']==id:row.update(sha256=sha(payload),triangles=len(collision)//3)
(w/'legacy_arcade_collision_sources.fm').write_text(json.dumps(c,separators=(',',':')))
rows=json.loads((w/'neighborhood.fm').read_text())
for row in rows:
 if row[0]==id:row[5]=count
(w/'neighborhood.fm').write_text(json.dumps(rows,ensure_ascii=False,separators=(',',':')))
lods=json.loads((w/'new_lod.fm').read_text());lods[id]=[[] for q in parts];(w/'new_lod.fm').write_text(json.dumps(lods,separators=(',',':')))
d=json.loads((w/'legacy_import_pbr.fm').read_text());d['models'][id]=pbr;(w/'legacy_import_pbr.fm').write_text(json.dumps(d,separators=(',',':')))
qa['faces']=count;qa['sourcePassage']=dict(source,cutWallFaces=cutfaces,cutWallAreaM2=cutarea,legalCorridorAreaM2=floor.area,openingHeightM=3.1,sourceWidthM=3.0,neutralConnectorInterior='source passage dimensions and original source plaster colors; no private interior')
qa['collisionRecords']={'suburb_6_23':[row for row in c['blocks']['suburb_6_23'] if row['mapId']==id]}
(p/'tools/mistek_trzni24_qa.json').write_text(json.dumps(qa,indent=2,ensure_ascii=False)+'\n')
print('Source passage cut',cutfaces,'wall triangles',round(cutarea,3),'m2,',count,'runtime faces,',len(collision)//3,'collision triangles')
