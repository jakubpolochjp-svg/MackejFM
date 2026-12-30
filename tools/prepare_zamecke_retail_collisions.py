"""Replace only each retail owner's old roof/side proxy with its source roof datum."""
import argparse,pathlib,json,sys,hashlib,struct,zlib,collections
import numpy as np
from shapely import Polygon,constrained_delaunay_triangles
from shapely.geometry.polygon import orient
ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--capture',type=pathlib.Path,required=True);ap.add_argument('--project',type=pathlib.Path,required=True);a=ap.parse_args();r=a.capture;p=a.project;w=p/'world'
sha=lambda b:hashlib.sha256(b).hexdigest()
raw=json.loads((r/'zamecke-retail-capture.json').read_text())
d=json.loads(json.loads((r/'fm-data/world.js').read_text().split('JSON.parse(',1)[1].rsplit(')',1)[0]));rows={b[0]:b for b in d['buildings']}
qa=json.loads((p/'tools/zamecke_retail_qa.json').read_text());masks=json.loads((w/'block_owners.fm').read_text());records={}
for model in qa['objects']:
 id=model['id'];slot=model['slot'];block=model['ownerBlocks'][0];poly=Polygon(rows[id][2][0],rows[id][2][1:]).buffer(0)
 roof_areas=collections.Counter();bottom=1e9
 for q in raw:
  if q['owner']!=id:continue
  pp=np.array(q['p']).reshape(-1,3);bottom=min(bottom,pp[:,1].min())
  for tri in pp[np.array(q['ix']).reshape(-1,3)]:
   if np.ptp(tri[:,1])<.001:
    roof_areas[round(tri[:,1].mean(),3)]+=Polygon(tri[:,[0,2]]).area
 roof,area=roof_areas.most_common(1)[0];assert abs(area-poly.area)<poly.area*.09,(id,roof,area,poly.area)
 assert roof>bottom+3.
 faces=[]
 # True cadastral exterior, roof at dominant actual original roof plane.
 def pt(v,y):return [v[0]-1110,y-41,v[1]-1070]
 for tri in constrained_delaunay_triangles(poly).geoms:
  pts=list(orient(tri,sign=-1.).exterior.coords)[:3];faces.extend(pt(v,roof) for v in pts)
 for ring in [poly.exterior,*poly.interiors]:
  for A,B in zip(ring.coords,list(ring.coords)[1:]):
   v0,v1,v2,v3=pt(A,bottom-.15),pt(A,roof),pt(B,roof),pt(B,bottom-.15)
   faces.extend([v0,v1,v2,v0,v2,v3])
 payload=np.asarray(faces,dtype='<f4').tobytes();file='collision_'+id+'.fm';(w/file).write_bytes(payload)
 # Decode old packed block and prove exact untouched neighbors after mask filter.
 bb=(w/(block+'.fm')).read_bytes();size,parts=struct.unpack_from('<II',bb);assert parts==1
 data=zlib.decompress(bb[8:]);cursor=0;fields=[]
 for _ in range(6):
  n=struct.unpack_from('<I',data,cursor)[0];cursor+=4;fields.append(data[cursor:cursor+n]);cursor+=n
 v=np.frombuffer(fields[0],'<f4').reshape(-1,3);ix=np.frombuffer(fields[4],'<i4').reshape(-1,3);owners=np.zeros(len(v),dtype=int);runs=masks[block]
 for j in range(0,len(runs),2):owners[runs[j]:runs[j+2] if j+2<len(runs) else len(v)]=runs[j+1]
 slots=owners[ix];assert (slots==slots[:,:1]).all()
 keep=slots[:,0]!=slot;removed=int((~keep).sum())
 retained=v[ix[keep]].reshape(-1,3).astype('<f4').tobytes()
 assert removed>0
 record=dict(mapId=id,slot=slot,file=file,sha256=sha(payload),triangles=len(faces)//3,retainedFaces=int(keep.sum()),retainedSHA256=sha(retained),removedFaces=removed,roofY=roof-41,sourceDominantRoofM2=area,baseGroundY=bottom-.15-41)
 records[block]=record;model['collision']=record
(w/'zamecke_retail_collisions.fm').write_text(json.dumps({'schema':1,'blocks':records},separators=(',',':')))
qa['source']='Direct original kaufland3470Build / hruska547Build capture; original public exterior and texture canvases; no interior. Selective owner-only collision replacement uses exact original dominant roof plane and legal ring, all neighboring old triangles unchanged.'
(p/'tools/zamecke_retail_qa.json').write_text(json.dumps(qa,indent=2,ensure_ascii=False)+'\n')
print(records)
