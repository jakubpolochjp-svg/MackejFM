"""Complete exterior upper rail and lower guardrail along the two rebuilt
west wall ends, using registered blue road-rail plan vectors and actual
original source rail joins. Exact visual/collision face pairs; do not
alter any existing road or rail mesh. Actual ground rays support the posts."""
from pathlib import Path
import numpy as np,json,struct,zlib,hashlib,argparse,math
from shapely import LineString,points,distance
import pack
P=Path(__file__).resolve().parents[1]
a=argparse.ArgumentParser();a.add_argument('--output',type=Path,required=True);args=a.parse_args();args.output.mkdir(exist_ok=True,parents=True);pack.out=args.output
d=json.loads((P/'tools/rubik67_west_rail_design.json').read_text());support=json.loads((P/'tools/rubik67_west_rail_support.json').read_text())
raw0=(P/'world/rubik50_structures.fm').read_bytes();raw=zlib.decompress(raw0[8:]);q=0;ss=[]
for i in range(struct.unpack_from('<I',raw0,4)[0]):
 f=[]
 for _ in range(6):
  z=struct.unpack_from('<I',raw,q)[0];q+=4;f.append(raw[q:q+z]);q+=z
 ss.append(f)
def paths(name):
 b=(P/'world'/f'{name}.fm').read_bytes();q=0;r=[]
 while q<len(b):
  c=struct.unpack_from('<I',b,q)[0];q+=4;r.append(np.frombuffer(b,dtype='<f4',count=c*3,offset=q).reshape(-1,3));q+=12*c
 return np.concatenate(r)
cars=np.concatenate([paths('traffic'),paths('rubik59_traffic')]);walk=np.concatenate([paths('footpaths'),paths('rubik57_walk_lanes')])
masts=np.array([r['xz'] for r in json.loads((P/'tools/rubik60_lighting_design.json').read_text())['records']])
def near(line,a):
 p=a[:,[0,2]];minx,minz,maxx,maxz=line.bounds
 m=(p[:,0]>minx-12)&(p[:,0]<maxx+12)&(p[:,1]>minz-12)&(p[:,1]<maxz+12)
 return float(distance(line,points(p[m])).min()) if m.any() else 99.
def face(ls,a,b,c): 
 tri=np.array([a,b,c])
 if np.linalg.norm(np.cross(tri[1]-tri[0],tri[2]-tri[0]))>1e-8:ls.append(tri)
def quad(ls,a,b,c,d):
 face(ls,a,b,c);face(ls,a,c,d)
def box_between(ls,a,b,width,height):
 # Square steel post, completely matching visual and collision geometry.
 direction=np.array([0.,1.,0.]);x=np.array([width/2,0,0]);z=np.array([0,0,width/2])
 A=[a-x-z,a+x-z,a+x+z,a-x+z];B=[b-x-z,b+x-z,b+x+z,b-x+z]
 for i in range(4):j=(i+1)%4;quad(ls,A[i],A[j],B[j],B[i])
 quad(ls,B[0],B[1],B[2],B[3]);quad(ls,A[3],A[2],A[1],A[0])
def rail(ls,xy,ys,bar_depth,bar_height):
 # Shared rectangular cross sections at each path point: no separate segments
 # with holes between bars. Heights follow actually sampled support.
 rings=[]
 for i,p in enumerate(xy):
  t=xy[min(i+1,len(xy)-1)]-xy[max(i-1,0)];t/=np.linalg.norm(t);n=np.array([-t[1],t[0]])*bar_depth*.5
  l=p-n;r=p+n;h=ys[i]
  rings.append([np.array([l[0],h-bar_height,l[1]]),np.array([r[0],h-bar_height,r[1]]),np.array([r[0],h,r[1]]),np.array([l[0],h,l[1]])])
 for a,b in zip(rings,rings[1:]):
  for i in range(4):j=(i+1)%4;quad(ls,a[i],a[j],b[j],b[i])
 quad(ls,*rings[0]);quad(ls,*rings[-1][::-1])
faces={'upper':[],'lower':[]};summary=[]
for rec,sup in zip(d['rails'],support['rails']):
 assert rec['wall']==sup['wall'] and rec['kind']==sup['kind']
 xy=np.array([x['xz'] for x in rec['rows']]);station=np.array([x['s'] for x in rec['rows']])
 base=np.array([x['y'] for x in sup['rows']]);new=np.array([x['onNewWall'] for x in sup['rows']]);kind=rec['kind']
 assert np.isfinite(base).all()
 if kind=='upper':
  # The source join can be just outside the new cap footprint. No new post
  # on that unsupported last fragment; continuous bars bridge to existing rail.
  last=int(np.flatnonzero(new)[-1]);top=base+1.10
  target=rec['joinTopY'];first=max(0,last-4)
  for i in range(first,len(top)):
   f=(station[i]-station[first])/(station[-1]-station[first]);top[i]=top[first]*(1-f)+target*f
  assert rec['endS']-station[last]<1.05
  # Outer tapered first piece follows actual grade, end starts on actual terrain.
  primary=.05;depth=.06;secondary_offset=.50;secondary_height=.05;post_width=.065
 else:
  top=base+1.05;first=max(0,len(top)-5)
  for i in range(first,len(top)):
   f=(station[i]-station[first])/(station[-1]-station[first]);top[i]=top[first]*(1-f)+rec['joinTopY']*f
  last=len(top)-2;primary=.07;depth=.095;secondary_offset=.26;secondary_height=.33;post_width=.10
 line=LineString(xy);c=near(line,cars);w=near(line,walk)
 assert c>1.8 and w>.65,(rec['wall'],kind,c,w)
 mast_min=float(distance(line,points(masts)).min())
 assert mast_min>.20,(rec['wall'],kind,mast_min)
 f=faces[kind];before=len(f)
 rail(f,xy,top,depth,primary);rail(f,xy,top-secondary_offset,depth,secondary_height)
 # Source design strokes spaced approximately 2 m. Include first safe post
 # and a final near the source junction, supported by current geometry.
 posts=list(range(0,last+1,8))
 if last-posts[-1]>2:posts.append(last)
 if kind=='upper':
  posts=[i for i in posts if new[i] or i==0]
 for i in posts:
  p=xy[i];b=np.array([p[0],base[i]-.025,p[1]]);t=np.array([p[0],top[i],p[1]])
  box_between(f,b,t,post_width,top[i]-base[i]+.025)
 # Preserve original top rail elevations and exact plan endpoints.
 summary.append({'wall':rec['wall'],'kind':kind,'lengthM':line.length,'maxPlanAdaptM':rec['maxLateralAdaptM'],'nearestCarSampleM':c,'nearestWalkSampleM':w,'nearestDesignMastM':mast_min,'postCount':len(posts),'rows':[{'s':float(station[i]),'xz':xy[i].tolist(),'baseY':float(base[i]),'topY':float(top[i]),'post':i in posts,'newWallSupport':bool(new[i])} for i in range(len(xy))],'triangles':len(f)-before,'postIndices':posts})
surfaces=[];combined=[]
for kind,i in [('upper',9),('lower',11)]:
 p=np.asarray(faces[kind],dtype='<f4').reshape(-1,3);combined.extend(faces[kind])
 surfaces.append((p,None,[1.,1.,1.],p[:,[0,2]]/2.,np.arange(len(p)),ss[i][5]))
pack.write('rubik67_west_rails.fm',surfaces)
a=np.asarray(combined,dtype='<f4');(args.output/'rubik67_west_rail_collision.fm').write_bytes(a.tobytes())
out={'source':'Public registered upper and lower rail axes and actual source join; missing west spans only. Upper blue and lower gray material from previously supplied city model. All visible new faces have exactly matching collision. Design interpretation, not survey.','collisionSHA256':hashlib.sha256(a.tobytes()).hexdigest(),'faces':len(a),'rails':summary}
(args.output/'rubik67_west_rail_qa.json').write_text(json.dumps(out,indent=2)+'\n')
for r in summary:print(r['wall'],r['kind'],round(r['lengthM'],3),r['postCount'],r['triangles'],r['nearestCarSampleM'],r['nearestDesignMastM'])
