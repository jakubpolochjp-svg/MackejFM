"""Actual M7 CAD zebra centroids locate crossing axis, correcting ambiguous
quadrilateral order in prior photo-traced preview. Join pedestrian routes only
through documented sidewalks, refuges and raised tunnel caps."""
import json,numpy as np
from pathlib import Path
from shapely import Polygon, Point, LineString, union_all
from shapely.ops import nearest_points
p=Path(__file__).resolve().parents[1]
e=json.load(open(p/'tools/rubik49_user_evidence.json'));cad=json.load(open(p/'tools/rubik50_cad_evidence.json'));g=e['orthoGrid'];mat=np.array(g['gameToEPSG5514']);bbox=g['bbox'];u=np.array(e['userToOrthoAffine'])
def coords(q):ort=np.array(q)@u[:2]+u[2];return (ort*[.25,-.25]+[bbox[0],bbox[3]]-mat[2])@np.linalg.inv(mat[:2])
def en(q):return (np.array(q)-mat[2])@np.linalg.inv(mat[:2])
polys=[Polygon(en(m['ring'])) for m in cad['polygons']]
area={'NW_outer':2.,'N_main':.85,'NE_outer':2.,'NW_inner':2.25,'NE_inner':2.54,'SW_inner':2.37,'SE_inner':2.33,'SW_outer':2.08,'S_main':.85,'SE_outer':2.}
walks=[];nodes={}
for w in e['crosswalks']:
 key=w['id'];p0=Polygon(coords(np.array(w['quads']).reshape(-1,2))).convex_hull
 near=[q for q in polys if p0.buffer(1.7).intersects(q) and abs(q.area-area[key])<.09]
 # main double zebras: PCA of stripe centroids gives cross-traffic axis.
 cs=np.array([q.centroid.coords[0] for q in near])
 center=cs.mean(0);_,vec=np.linalg.eigh(np.cov((cs-center).T));axis=vec[:,-1]
 v=np.concatenate([np.array(q.exterior.coords) for q in near])
 along=(v-center)@axis
 a=center+axis*(along.min()-.20);b=center+axis*(along.max()+.20)
 if a[0]>b[0]:a,b=b,a
 nodes[key]=[a,b]
 walks.append(dict(id=key,xz=[a.round(4).tolist(),b.round(4).tolist()],stripes=len(near),lengthM=round(float(np.linalg.norm(b-a)),3)))
 print(key,len(near),a.round(2),b.round(2))
# Preserve the original externally traced refuge and island outer outlines
# and verify that endpoints actually connect into those walkable bodies.
domains={x['id']:Polygon(coords(x['points'])).buffer(0) for x in e['paving']}
for a,d in e['approaches'].items():
 for k in ['outerPavingLeft','outerPavingRight']:domains[a+'_'+k]=Polygon(coords(d[k])).buffer(0)
for k,vs in nodes.items():
 print(k,[(min(domains,key=lambda n:domains[n].distance(Point(a))),round(min(d.distance(Point(a)) for d in domains.values()),2)) for a in vs])
# Manual waypoints from the georeferenced orthophoto enlarged x2 (0.125 m/pixel);
# all four exterior approach paths follow actual visible paving. No source
# image or texture is copied to the repo, just the derived path coordinates.
def ortho2(q):
 return (np.asarray(q)/8*[1,-1]+[-466946,-1118830]-mat[2])@np.linalg.inv(mat[:2])
hub={k:ortho2(v) for k,v in {'NW':(575,535),'NE':(745,490),'SW':(667,788),'SE':(807,739)}.items()}
def join(a,*b):
 return [np.asarray(x).round(4).tolist() for x in [a,*b]]
links=[]
# Refuges: actual three zebra endpoints on each pedestrian island.
for hub_id,r in {'NW':[('NW_outer',1),('N_main',0),('NW_inner',0)],'NE':[('NE_outer',0),('N_main',1),('NE_inner',0)],'SW':[('SW_outer',0),('S_main',0),('SW_inner',1)],'SE':[('SE_outer',0),('S_main',1),('SE_inner',1)]}.items():
 for key,side in r:
  links.append(dict(id=hub_id+'_refuge_to_'+key,xz=join(hub[hub_id],nodes[key][side])))
# West/east cap sidewalks: cross actual raised platform, avoiding the
# documented blue rail on the curved road boundary.
links+= [
 dict(id='west_cap_NW_to_SW',xz=join(nodes['NW_inner'][1],*ortho2([[579,617],[580,651],[597,686]]),nodes['SW_inner'][0])),
 dict(id='east_cap_NE_to_SE',xz=join(nodes['NE_inner'][1],*ortho2([[786,587],[795,610],[793,631]]),nodes['SE_inner'][0])),
 dict(id='north_west_outer_approach',xz=join(nodes['NW_outer'][0],*ortho2([[510,475],[517,457],[526,423],[529,390],[525,348],[518,315],[510,280]]))),
 dict(id='north_east_outer_approach',xz=join(nodes['NE_outer'][1],*ortho2([[753,424],[739,408],[723,389],[700,368],[687,345],[675,313]]))),
 dict(id='south_west_outer_approach',xz=join(nodes['SW_outer'][1],*ortho2([[660,851],[683,867],[704,893],[716,927],[727,961],[739,991],[749,1021]]))),
 dict(id='south_east_outer_approach',xz=join(nodes['SE_outer'][1],*ortho2([[839,779],[827,799],[824,828],[828,860],[837,896],[849,931],[858,961],[868,991]]))),
]
# Whole continuous walks, no relocation between shared route endpoints.
by_id={r['id']:r['xz'] for r in walks+links}
def journey(key,parts):
 pts=[]
 for name in parts:
  rev=name.startswith('-');name=name.lstrip('-');q=by_id[name][::-1] if rev else by_id[name]
  if pts:assert np.linalg.norm(np.array(q[0])-pts[-1])<.001,(key,name,pts[-1],q[0])
  pts.extend(q if not pts else q[1:])
 return dict(id=key,xz=pts)
journeys=[
 journey('journey_west_north_south',['-north_west_outer_approach','NW_outer','-NW_refuge_to_NW_outer','NW_refuge_to_NW_inner','NW_inner','west_cap_NW_to_SW','SW_inner','-SW_refuge_to_SW_inner','SW_refuge_to_SW_outer','SW_outer','south_west_outer_approach']),
 journey('journey_east_north_south',['-north_east_outer_approach','-NE_outer','-NE_refuge_to_NE_outer','NE_refuge_to_NE_inner','NE_inner','east_cap_NE_to_SE','SE_inner','-SE_refuge_to_SE_inner','SE_refuge_to_SE_outer','SE_outer','south_east_outer_approach']),
 journey('journey_north_west_east',['-north_west_outer_approach','NW_outer','-NW_refuge_to_NW_outer','NW_refuge_to_N_main','N_main','-NE_refuge_to_N_main','NE_refuge_to_NE_outer','NE_outer','north_east_outer_approach']),
 journey('journey_south_west_east',['-south_west_outer_approach','-SW_outer','-SW_refuge_to_SW_outer','SW_refuge_to_S_main','S_main','-SE_refuge_to_S_main','SE_refuge_to_SE_outer','SE_outer','south_east_outer_approach']),
]
(p/'tools/rubik51_walks_qa.json').write_text(json.dumps({'source':'2019 M7 exact CAD vector stripe clusters, and separate georeferenced exterior orthophoto. Crossing endpoints follow stripe centroid major direction. Refuges, caps and outer sidewalks connect on visible pavement; orthophoto original is not distributed.', 'crossings':walks,'links':links,'journeys':journeys},separators=(',',':'))+'\n')


