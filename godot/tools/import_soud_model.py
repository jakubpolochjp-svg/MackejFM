"""Pack exact original public-exterior HTML overlays, not new building proxies."""
import argparse,pathlib,json,sys,hashlib,collections,base64
import numpy as np
from shapely import Polygon,constrained_delaunay_triangles,union_all
from shapely.geometry.polygon import orient
ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--capture',type=pathlib.Path,required=True);ap.add_argument('--project',type=pathlib.Path,required=True);a=ap.parse_args();r=a.capture;p=a.project;w=p/'world';sys.path.insert(0,str(p/'tools'));import pack;pack.out=w
sha=lambda b:hashlib.sha256(b).hexdigest()
raw=json.loads((r/'soud-capture.json').read_text());assert len(raw)==140 and sum(len(q['ix'])//3 for q in raw)==3462
# The original straight roof ribs project outside the sphere by metres.
# Fit the same 16 narrow rib profiles to the exact existing ellipsoid meridians,
# rather than invent a new roof. Do not change the original dome dimensions.
dome=np.asarray(raw[11]['p']).reshape(-1,3)
cx,cz=((dome.min(0)+dome.max(0))/2)[[0,2]]
cy=dome[:,1].min();R=(dome[:,0].max()-dome[:,0].min())/2;Ry=dome[:,1].max()-cy
assert abs(R-7.)<.01 and abs(Ry-4.34)<.01
source_records=raw.copy()
for i in range(16):
 q=dict(raw[12+i]);angle=i*np.pi/8;radial=np.array([np.sin(angle),0,np.cos(angle)]);tangent=np.array([np.cos(angle),0,-np.sin(angle)])
 verts=[];normals=[];indices=[]
 for j in range(13):
  theta=max(.059,j*np.pi/24);loc=np.array([cx,cy,cz])+radial*R*np.sin(theta)+[0,Ry*np.cos(theta),0]
  normal=radial*np.sin(theta)/R+np.array([0,np.cos(theta)/Ry,0]);normal/=np.linalg.norm(normal)
  for sign in (-1,1):
   verts.append(loc+normal*.055+sign*tangent*.06);normals.append(normal)
  if j:
   a=2*(j-1);indices.extend([a,a+3,a+1,a,a+2,a+3])
 q.update(p=np.asarray(verts).reshape(-1).tolist(),n=np.asarray(normals).reshape(-1).tolist(),uv=[0.,0.]*len(verts),ix=indices)
 raw[12+i]=q
clusters=collections.defaultdict(list)
for q in raw:
 v=np.array(q['p']).reshape(-1,3)
 clusters['frydek'].append(q)
# The two original fan-shaped terrace platforms share the same top
# elevation. Union their visible top surface, preserving the original edge
# and all non-overlapping source triangles; no invented terrace geometry.
cap=raw[126];fan=raw[127]
def top_tri(r):
 p=np.asarray(r['p']).reshape(-1,3)
 ix=np.asarray(r['ix']).reshape(-1,3)
 y=p[:,1].max()
 return p,ix,[t for t in ix if np.max(abs(p[t,1]-y))<1e-5 and Polygon(p[t][:,[0,2]]).area>1e-7],y
cp,ci,ct,cy=top_tri(cap);fp,fi,ft,fy=top_tri(fan)
assert abs(cy-fy)<1e-5 and len(ct)>0 and len(ft)>0
cover=union_all([Polygon(cp[t][:,[0,2]]) for t in ct]);old_area=sum(Polygon(fp[t][:,[0,2]]).area for t in ft)
meta=[];removed_area=0.;source_faces=sum(len(q['ix'])//3 for q in source_records)
for where,rows in clusters.items():
 allp=np.concatenate([np.asarray(q['p']).reshape(-1,3)-[1110,41,1070] for q in rows])
 anchor=(allp.min(0)+allp.max(0))/2;anchor[1]=allp.min(0)[1]
 groups=collections.defaultdict(list)
 for q in rows:
  point=np.asarray(q['p']).reshape(-1,3)-[1110,41,1070]-anchor
  normal=np.asarray(q['n']).reshape(-1,3);uv=np.asarray(q['uv']).reshape(-1,2);ix=np.asarray(q['ix'],dtype=np.int32)
  col=np.broadcast_to(np.asarray(q['color'],dtype=float),point.shape).copy()
  if q['vc']:col*=np.asarray(q['vc']).reshape(-1,3)
  tex=base64.b64decode(q['map'].split(',',1)[1]) if q['map'] else b''
  if tex:uv[:,1]=1-uv[:,1]
  if q is fan:
   flat=ix.reshape(-1,3);keep=[];newp=[];newn=[];newcol=[];newuv=[];newix=[]
   for t in flat:
    pp=point[t];poly=Polygon(pp[:,[0,2]])
    if np.max(abs((pp[:,1]+anchor[1]+41)-fy))>1e-5 or poly.area<1e-7:
     keep.extend(t);continue
    global_poly=Polygon((pp+anchor+[1110,41,1070])[:,[0,2]])
    rest=global_poly.difference(cover);removed_area+=global_poly.area-rest.area
    if rest.area<1e-7:continue
    sign=1. if global_poly.exterior.is_ccw else -1.
    for tri in constrained_delaunay_triangles(rest).geoms:
     if tri.area<1e-7:continue
     vertices=np.array([[x,fy,z] for x,z in orient(tri,sign=sign).exterior.coords[:3]])-[1110,41,1070]-anchor
     start=len(point)+len(newp);newp.extend(vertices);newn.extend([normal[t[0]]]*3);newcol.extend([col[t[0]]]*3);newuv.extend([[0.,0.]]*3);newix.extend([start,start+1,start+2])
   assert removed_area>10. and newp
   point=np.concatenate([point,np.asarray(newp)]);normal=np.concatenate([normal,np.asarray(newn)]);col=np.concatenate([col,np.asarray(newcol)]);uv=np.concatenate([uv,np.asarray(newuv)]);ix=np.asarray(keep+newix,dtype=np.int32)
  key=(q['transparent'],q['opacity'],q['roughness'],q['metallic'],tex)
  groups[key].append((point,normal,col,uv,ix))
 parts=[];materials=[]
 for key,rs in groups.items():
  values=[];indices=[];offset=0
  for v,n,c,uv,ix in rs:values.append(np.column_stack([v,n,c,uv]));indices.append(ix+offset);offset+=len(v)
  v,inv=np.unique(np.concatenate(values),axis=0,return_inverse=True);ix=inv[np.concatenate(indices)]
  alpha,opacity,rough,metal,tex=key
  parts.append((v[:,:3],v[:,3:6],v[:,6:9],v[:,9:11],ix,tex))
  materials.append(dict(faces=len(ix)//3,vertices=len(v),transparent=alpha,opacity=opacity,roughness=rough,metallic=metal,textured=bool(tex),textureSHA256=sha(tex) if tex else None))
 ident='html_soud'
 pack.write(ident+'.fm',parts)
 meta.append(dict(id=ident,anchor=anchor.tolist(),sourceMeshes=len(rows),sourceFaces=source_faces,correctedDomeRibs=16,runtimeFaces=sum(x['faces'] for x in materials),removedCoplanarTerraceM2=removed_area,materials=materials,sha256=sha((w/(ident+'.fm')).read_bytes()),owner='BU.29276320',fallback='block_12_18'))
report=dict(schema=1,objects=meta,legacyHTMLSHA256=sha((r/'Frydek-Mistek.html').read_bytes()),source='direct mkSoud() public exterior only; no interior, including original instanced dormers. HTML indexBuilding originally retains legal ring. Existing legal block collision retained.')
(w/'html_soud_meta.fm').write_text(json.dumps(report,separators=(',',':'),ensure_ascii=False))
(p/'tools/soud_html_qa.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
print([(o['id'],o['sourceMeshes'],o['sourceFaces'],len(o['materials'])) for o in meta])
