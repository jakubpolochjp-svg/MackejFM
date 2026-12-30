"""Pack exact original Na Pustkach 2026 terraces, walkable source floor and obstacles."""
import argparse,pathlib,json,sys,hashlib,collections,base64,zlib
import numpy as np
from shapely import Point,LineString,constrained_delaunay_triangles
from shapely.geometry.polygon import orient
ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--capture',type=pathlib.Path,required=True);ap.add_argument('--project',type=pathlib.Path,required=True);a=ap.parse_args();r=a.capture;p=a.project;w=p/'world'
sys.path.insert(0,str(p/'tools'));import pack
pack.out=w
sha=lambda b:hashlib.sha256(b).hexdigest()
raw=json.loads((r/'zamecke-pustky-capture.json').read_text());source=json.loads((r/'zamecke-pustky-meta.json').read_text())
assert len(raw)==212 and sum(len(q['ix'])//3 for q in raw)==7510 and len(source['blocks'])==22
anchor=np.array([source['frame']['x']-1110,-5.,source['frame']['z']-1070])
groups=collections.defaultdict(list)
triangles=[]
for i,q in enumerate(raw):
 pp=np.asarray(q['p']).reshape(-1,3)-[1110,41,1070]-anchor
 n=np.asarray(q['n']).reshape(-1,3);uv=np.asarray(q['uv']).reshape(-1,2);ix=np.asarray(q['ix'],np.int32)
 c=np.broadcast_to(np.asarray(q['color']),pp.shape).copy()
 if q['vc']:c*=np.asarray(q['vc']).reshape(-1,3)
 tex=base64.b64decode(q['map'].split(',',1)[1]) if q['map'] else b''
 if tex:uv[:,1]=1-uv[:,1]
 assert np.isfinite(pp).all() and np.isfinite(n).all()
 groups[(q['roughness'],q['metallic'],q['transparent'],q['opacity'],tex)].append((pp,n,c,uv,ix))
 triangles.append(pp[ix.reshape(-1,3)])
parts=[];materials=[]
for key,rs in groups.items():
 values=[];indices=[];offset=0
 for v,n,c,uv,ix in rs:values.append(np.column_stack([v,n,c,uv]));indices.append(ix+offset);offset+=len(v)
 v,inv=np.unique(np.concatenate(values),axis=0,return_inverse=True);ix=inv[np.concatenate(indices)]
 rough,metal,transparent,opacity,tex=key
 parts.append((v[:,:3],v[:,3:6],v[:,6:9],v[:,9:11],ix,tex))
 materials.append(dict(faces=len(ix)//3,vertices=len(v),roughness=rough,metallic=metal,transparent=transparent,opacity=opacity,textured=bool(tex),imageSHA256=sha(tex) if tex else None))
pack.write('html_pustky_park.fm',parts)
assert sum(m['faces'] for m in materials)==7510
floors=np.concatenate([triangles[i] for i in [202,203]])
assert len(floors)==2650
cross=np.cross(floors[:,1]-floors[:,0],floors[:,2]-floors[:,0]);assert np.min(cross[:,1]/np.linalg.norm(cross,axis=1))>.6
floorpayload=floors.astype('<f4').tobytes();(w/'html_pustky_floor.fm').write_bytes(floorpayload)
# Source terrain counterpart under the new public platforms.
height=np.frombuffer(zlib.decompress((w/'region.fm').read_bytes()),'<f4').reshape(2017,2049)
def base_y(x,z):
 u=x+1070;v=z+1040;i,j=int(u),int(v)
 return float((height[j,i]*(1-u+i)+height[j,i+1]*(u-i))*(1-v+j)+(height[j+1,i]*(1-u+i)+height[j+1,i+1]*(u-i))*(v-j))
A=floors[:,0][:,[0,2]];B=floors[:,1][:,[0,2]]-A;C=floors[:,2][:,[0,2]]-A;det=B[:,0]*C[:,1]-B[:,1]*C[:,0]
assert np.all(abs(det)>.00001)
def floor_y(x,z):
 P=np.array([x,z])-anchor[[0,2]]-A;u=(P[:,0]*C[:,1]-P[:,1]*C[:,0])/det;v=(B[:,0]*P[:,1]-B[:,1]*P[:,0])/det
 hit=(u>=-1e-5)&(v>=-1e-5)&(u+v<=1.00001)
 if not np.any(hit):return None
 ys=floors[:,0,1]+u*(floors[:,1,1]-floors[:,0,1])+v*(floors[:,2,1]-floors[:,0,1])
 return float(ys[hit].max()+anchor[1])
probes=[]
for q in source['probes']:
 x,z=np.array(q['pos'])-[1110,1070];y=floor_y(x,z)
 assert y is not None,(q['u'],q['v'])
 error=y-(q['sourceY']-41+.022)
 probes.append(dict(u=q['u'],v=q['v'],xz=[x,z],sourceY=q['sourceY']-41+.022,packedFloorY=y,errorM=error,baseTerrainY=base_y(x,z)))
assert max(abs(q['errorM']) for q in probes)<.12
# Exact vertical edge, retaining/guard geometry plus well rim. Source
# pergola posts/benches/young trees/recycling get the original 2D barrier
# envelope, at visually appropriate heights, not invented full-height walls.
structure=np.concatenate([triangles[i] for i in [200,201,204,206,207,208]])
extra=[]
for i,(a,b,rad) in enumerate(source['blocks']):
 if i in (0,7,8):continue # already exact wall and guard geometry
 a,b=np.array(a)-[1110,1070],np.array(b)-[1110,1070]
 poly=(Point(a) if np.linalg.norm(a-b)<.001 else LineString([a,b])).buffer(rad,quad_segs=6)
 height_m=2.9 if 1<=i<=6 else .78 if 9<=i<=13 else 1.8 if 14<=i<=17 else 1.08
 def vert(v,high):
  x,z=v;y=floor_y(x,z);y=base_y(x,z) if y is None else y
  return np.array([x,y+(height_m if high else -.12),z])-anchor
 for tri in constrained_delaunay_triangles(poly).geoms:
  for high,sign in [(True,-1.),(False,1.)]:
   extra.extend(vert(v,high) for v in list(orient(tri,sign=sign).exterior.coords)[:3])
 for a,b in zip(poly.exterior.coords,list(poly.exterior.coords)[1:]):
  p0,p1,p2,p3=vert(a,False),vert(a,True),vert(b,True),vert(b,False)
  extra.extend([p0,p1,p2,p0,p2,p3])
# Original source excavates beneath the deck. Close only exposed outer
# edges without an original edge face: source-matched neutral stone skirts
# from the real slab edge to existing terrain, no change to walking surface.
frame=source['frame'];origin=np.array([frame['x']-1110,frame['z']-1070])
U=np.array([frame['dx'],frame['dz']]);V=np.array([frame['dz'],-frame['dx']])
skirt_vertices=[];skirt_normals=[];skirt_ix=[]
for (u0,v0),(u1,v1),inside in [(( -4.65,-3.),(-4.65,18.6),U),((51.15,-3.),(51.15,18.6),-U),((-4.65,18.6),(51.15,18.6),-V),((-4.65,-3.),(0.,-3.),V),((46.5,-3.),(51.15,-3.),V)]:
 edge_a=origin+U*u0+V*v0;edge_b=origin+U*u1+V*v1;N=int(np.ceil(np.linalg.norm(edge_b-edge_a)/.45))
 for i in range(N):
  a=edge_a+(edge_b-edge_a)*(i/N);b=edge_a+(edge_b-edge_a)*((i+1)/N)
  ya=floor_y(*(a+inside*.001));yb=floor_y(*(b+inside*.001))
  if ya is None or yb is None:continue
  ga=base_y(*a)-.05;gb=base_y(*b)-.05
  if max(ya-ga,yb-gb)<.08:continue
  ga=min(ga,ya-.01);gb=min(gb,yb-.01)
  pts=np.array([[a[0],ga,a[1]],[a[0],ya,a[1]],[b[0],yb,b[1]],[b[0],gb,b[1]]])-anchor
  norm=np.cross(pts[1]-pts[0],pts[2]-pts[0]);norm/=np.linalg.norm(norm)
  if norm[[0,2]]@inside>0:
   pts=pts[::-1];norm=-norm
  k=len(skirt_vertices);skirt_vertices.extend(pts);skirt_normals.extend([norm]*4);skirt_ix.extend([k,k+1,k+2,k,k+2,k+3])
assert skirt_vertices
sv=np.asarray(skirt_vertices);sn=np.asarray(skirt_normals);si=np.asarray(skirt_ix,np.int32)
pack.write('html_pustky_skirt.fm',[(sv,sn,np.broadcast_to(np.asarray(raw[204]['color']),sv.shape),np.zeros((len(sv),2)),si,b'')])
collision=np.concatenate([floors.reshape(-1,3),structure.reshape(-1,3),np.asarray(extra).reshape(-1,3),sv[si]])
payload=collision.astype('<f4').tobytes();(w/'html_pustky_collision.fm').write_bytes(payload)
frame=source['frame'];tree=[frame['x']+48.2*frame['dx']+21.3*frame['dz'],frame['z']+48.2*frame['dz']-21.3*frame['dx']]
meta={'schema':1,'id':'html_pustky_park','anchor':anchor.tolist(),'sourceHTMLSHA256':sha((r/'Frydek-Mistek.html').read_bytes()),'sourceFaces':7510,'sourceMeshes':212,'materials':materials,'packedSHA256':sha((w/'html_pustky_park.fm').read_bytes()),'floorSHA256':sha(floorpayload),'floorTriangles':len(floors),'collisionSHA256':sha(payload),'collisionTriangles':len(collision)//3,'probes':probes,'sourceFrame':{k:frame[k] for k in ['x','z','dx','dz','L']},'sourceBlocks':source['blocks'],'skirt':{'id':'html_pustky_skirt','faces':len(si)//3,'sha256':sha((w/'html_pustky_skirt.fm').read_bytes()),'sourceColor':raw[204]['color'],'scope':'outer exposed slab edges to existing terrain, no change to source walk surface'},'treeRelocation':{'old':[1160.61,983.16],'new':tree},'heightQA':{'maxErrorM':max(abs(q['errorM']) for q in probes),'maxAboveOriginalTerrainM':max(q['packedFloorY']-q['baseTerrainY'] for q in probes)}}
(w/'html_pustky_meta.fm').write_text(json.dumps(meta,ensure_ascii=False,separators=(',',':')))
(p/'tools/zamecke_pustky_qa.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
print('Pustky',meta['sourceFaces'],'triangles',len(materials),'materials,',len(floors),'source floor tris,',len(collision)//3,'collisions; probes',len(probes),'max error',meta['heightQA'])
