"""Port the actual geometry captured from the user's working HTML Rubikova routines."""
import argparse,pathlib,json,base64,struct,zlib,sys,hashlib,math
import numpy as np
from shapely import Polygon, Point, LineString, STRtree, union_all, constrained_delaunay_triangles
from shapely.geometry.polygon import orient
ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--capture',type=pathlib.Path,required=True);ap.add_argument('--project',type=pathlib.Path,required=True);ap.add_argument('--world-js',type=pathlib.Path,required=True);a=ap.parse_args();r=a.capture;project=a.project;world=project/'world';sys.path.insert(0,str(project/'tools'));import pack;pack.out=world
sha=lambda b:hashlib.sha256(b).hexdigest();summary=json.load(open(r/'rubik-capture-summary.json'));origin=np.array([1110,41,1070]);report={'schema':1,'legacyHTMLSHA256':sha((r/'Frydek-Mistek.html').read_bytes()),'source':'actual old HTML streetWorld + buildRubikInterchange geometry capture; mesh batches, not reconstructed road shape','groups':[]};source={}
selected=list(range(23,43))+list(range(47,53));assert all(summary[i]['phase']=='rubik' for i in selected)
for i in selected:
 j=json.load(open(r/f'capture-{i:03}.json'));p=np.asarray(j['p'],dtype=np.float64).reshape(-1,3)-origin;uv=np.asarray(j['uv']).reshape(-1,2);tri=p.reshape(-1,3,3);norm=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);norm/=np.maximum(np.linalg.norm(norm,axis=1)[:,None],1e-8);norm=np.repeat(norm,3,axis=0);tex=base64.b64decode(j['map'].split(',',1)[1]) if j['map'] else b'';assert not j['transparent'] and len(uv)==len(p)
 # Preserve every supplied triangle and exact position/UV; weld only identical vertices.
 v=np.column_stack([p,norm,uv]);uniq,ix=np.unique(v,axis=0,return_inverse=True);part=(uniq[:,:3],uniq[:,3:6],np.broadcast_to(j['colour'],uniq[:,:3].shape),uniq[:,6:8],ix,tex);source[i]=(j,p.reshape(-1,3,3),part);report['groups'].append({'captureId':i,'function':j['origin'].split(' | ')[1].split(' (')[0].strip(),'faces':len(p)//3,'bounds':[p.min(0).tolist(),p.max(0).tolist()],'textured':bool(tex),'emissive':j['emissive']})
for name,ids in [('rubik_plate',[38]),('rubik_structures',list(range(23,36))+[37,39,40,41]),('rubik_details',[36,42]+list(range(47,53)))]:pack.write(name+'.fm',[source[i][2] for i in ids])
# Horizontal exact asphalt plate replaces only overlapping old upper-deck
# polygons. Source lower deck and all unrelated geometry are retained.
plate_tri=source[38][1];polylist=[Polygon(t[:,[0,2]]) for t in plate_tri if Polygon(t[:,[0,2]]).area>1e-9];coverage=union_all(polylist);assert coverage.area>1000;bounds=coverage.bounds;report['plateAreaM2']=coverage.area;report['plateBoundsXZ']=list(bounds)
def load(id):
 b=(world/(id+'.fm')).read_bytes();size,parts=struct.unpack_from('<II',b);assert parts==1;raw=zlib.decompress(b[8:]);q=0;f=[]
 for _ in range(6):
  n=struct.unpack_from('<I',raw,q)[0];q+=4;f.append(raw[q:q+n]);q+=n
 p=np.frombuffer(f[0],'<f4').reshape(-1,3);n=np.frombuffer(f[1],'<f4').reshape(-1,3);rgb=np.frombuffer(f[2],'u1').reshape(-1,4)[:,:3]/255.;color=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4);uv=np.frombuffer(f[3],'<f4').reshape(-1,2);ix=np.frombuffer(f[4],'<i4').reshape(-1,3)[:,::-1];return p,n,color,uv,ix
# Cut original upper-deck and girder visualization only within the captured
# asphalt footprint; interpolate clipped vertices so surface remains exact.
def filter_old(id):
 p,n,c,uv,ix=load(id);attrs=np.column_stack([p,n,c,uv]);triangles=[];kept=0;clipped=0;removed=0;before_area=after_area=0.
 for ids in ix:
  pp=p[ids];x,z=pp[:,0],pp[:,2]
  if pp[:,1].mean()<-20.2 or x.max()<bounds[0] or x.min()>bounds[2] or z.max()<bounds[1] or z.min()>bounds[3]:triangles.append(attrs[ids]);kept+=1;continue
  q=Polygon(pp[:,[0,2]])
  if q.area<1e-7 or not q.intersects(coverage):
   # Vertical old girder inside captured plate would overlap exact slab.
   if id=='girders' and q.area<1e-7 and coverage.contains(Point(float(x.mean()),float(z.mean()))):removed+=1;continue
   triangles.append(attrs[ids]);kept+=1;continue
  rem=q.difference(coverage)
  if q.area-rem.area<1e-6:triangles.append(attrs[ids]);kept+=1;continue
  before_area+=q.area;after_area+=rem.area
  if rem.area<1e-6:removed+=1;continue
  clipped+=1;source_sign=np.sign(np.linalg.det(np.column_stack([pp[1,[0,2]]-pp[0,[0,2]],pp[2,[0,2]]-pp[0,[0,2]]])))
  inv=np.linalg.inv(np.column_stack([pp[1,[0,2]]-pp[0,[0,2]],pp[2,[0,2]]-pp[0,[0,2]]]))
  for piece in ([rem] if rem.geom_type=='Polygon' else list(rem.geoms)):
   if piece.geom_type!='Polygon' or piece.area<1e-7:continue
   for t in constrained_delaunay_triangles(piece).geoms:
    if t.area<1e-7:continue
    coords=np.array(orient(t,sign=source_sign).exterior.coords[:3]);vw=(coords-pp[0,[0,2]])@inv.T;weights=np.column_stack([1.-vw.sum(1),vw]);new=weights@attrs[ids];triangles.append(new)
 combined=np.concatenate(triangles);unique,index=np.unique(combined,axis=0,return_inverse=True);pack.write('rubik_adjusted_'+id+'.fm',[(unique[:,:3],unique[:,3:6],unique[:,6:9],unique[:,9:11],index,b'')]);report[id]={'originalFaces':len(ix),'retainedUnchanged':kept,'removed':removed,'clipped':clipped,'newFaces':len(index)//3,'overlapRemovedM2':before_area-after_area}
filter_old('decks');filter_old('girders')
# Actual source walls, rails and soffit are physical obstacles; thin paint,
# joints, and road markings are visual only.
solid_ids=[23,25,26,27,28,32,34,35,37,39,40,41]
# In the HTML source the lower retaining walls are ignored by upper-plate
# vehicle obstruction when they overlap the upper layer. In Godot a single
# static collider needs the matching physical separation: cap only lower
# wall collision at the true upper surface minus clearance. Visual mesh stays exact.
tri2=[(t,Polygon(t[:,[0,2]])) for t in plate_tri if Polygon(t[:,[0,2]]).area>1e-9];tree=STRtree([q for t,q in tri2]);changes=0;clipped_faces=[]
def plate_y(x,z):
 pt=Point(float(x),float(z));levels=[]
 for i in tree.query(pt):
  t,q=tri2[i]
  if not q.buffer(1e-6).covers(pt):continue
  mat=np.column_stack([t[1,[0,2]]-t[0,[0,2]],t[2,[0,2]]-t[0,[0,2]]]);v=np.linalg.solve(mat,[x-t[0,0],z-t[0,2]]);levels.append(t[0,1]+v[0]*(t[1,1]-t[0,1])+v[1]*(t[2,1]-t[0,1]))
 return min(levels) if levels else None
for i in solid_ids:
 t=source[i][1].copy()
 if i in (23,25,26,27,28,32,34,35):
  for face in t:
   if face[:,1].min()>=-20.:continue
   for v in face:
    if v[1]<-20.:continue
    y=plate_y(v[0],v[2])
    if y is not None and v[1]>y-.24:v[1]=y-.24;changes+=1
 clipped_faces.append(t.reshape(-1,3))
faces=np.concatenate(clipped_faces);(world/'rubik_structure_collision.fm').write_bytes(np.asarray(faces,dtype='<f4').tobytes());report['structureCollisionFaces']=len(faces)//3;report['lowerWallCollisionVerticesCapped']=changes
# Remove generated piers only where they intrude into the documented lower
# roads or captured plate volume. Existing approach piers elsewhere stay.
ww=json.loads(json.loads(a.world_js.read_text().split('JSON.parse(',1)[1].rsplit(')',1)[0]));lower=[]
for key in ww['rubik']['lower']:
 d=ww['decks'].get(key)
 if d:lower.append(LineString([(p[0]-1110,p[1]-1070) for p in d]))
piers=json.load(open(world/'piers.fm'));removed=[];keep=[]
for row in piers[1]:
 pt=Point(row[0],row[2]);near=min(l.distance(pt) for l in lower)
 if near<4.75 and coverage.buffer(12).contains(pt):removed.append({'position':row,'lowerRoadDistanceM':near})
 else:keep.append(row)
assert removed;report['removedGeneratedPiers']=removed;(world/'rubik_piers.fm').write_text(json.dumps([piers[0],keep],separators=(',',':')))
# Existing bridge wheel-query index extended to the captured plate polygon.
cells={tuple(x) for x in json.load(open(world/'bridge_cells.fm'))};lo=np.floor(np.array(bounds[:2])/24).astype(int);hi=np.floor(np.array(bounds[2:])/24).astype(int)
for xx in range(lo[0],hi[0]+1):
 for zz in range(lo[1],hi[1]+1):cells.add((xx,zz))
(world/'rubik_bridge_cells.fm').write_text(json.dumps(sorted(cells),separators=(',',':')))
# Route fixtures from exact source profile coordinates, not law/navigation.
routes={}
for key in ww['rubik']['tunnels']+['27560147','256600034']:
 routes[key]=[[p[0]-1110,p[2]-41,p[1]-1070] for p in ww['decks'][key]]
report['routes']=routes;(project/'tools/rubik_legacy_qa.json').write_text(json.dumps(report,indent=2)+'\n');print({k:v for k,v in report.items() if k not in ('groups','routes')});print('faces ported',sum(x['faces'] for x in report['groups']))
