"""Public native 2024 ortho + DMP, actual stage88 floor probes. Reopen only
the proven west railway sidewalk seam, preserve all original assets/routes.
Source raw imagery not distributed. No other road material/physics changes."""
from pathlib import Path
import numpy as np,json,struct,zlib,hashlib
from shapely import Polygon,LineString,union_all,constrained_delaunay_triangles
import pack
P=Path(__file__).resolve().parents[1];W=P/'world';pack.out=W
Q=P.parent
probes=json.load(open(P/'tools/rubik90_south_walk_preprobe.json'));d={(x[0],x[1]):x for x in probes}
def interp_grid(x,z,col):
 x0=np.floor(x*2)/2.;z0=np.floor(z);u=(x-x0)*2.;v=z-z0
 return (1-v)*((1-u)*d[x0,z0][col]+u*d[x0+.5,z0][col])+v*((1-u)*d[x0,z0+1][col]+u*d[x0+.5,z0+1][col])
# Exact existing west end edge up to z346.16, then conservative visible
# pale continuous walkway in the 0.125 m ortho, DMP top verified separately.
rows=np.array([[345.25,543.704,547.56],[346.16,544.0662255657808,547.965],[347.,544.69,548.34],[348.,545.12,548.79],[349.,545.70,549.23],[350.,546.18,549.68],[351.,546.62,550.12],[352.,547.08,550.57]])
# Narrow patch as source bridge joins grade, the last cross section is actual
# terrain at original scene without an added height or raised lip.
fit=[r for r in probes if 343<=r[1]<=345 and r[3]=='RubikLegacyPlate' and 544<=r[0]<=550 and r[4]>.98]
A=np.array([[r[0]-547,r[1]-345,1] for r in fit]);coef=np.linalg.lstsq(A,np.array([r[2] for r in fit]),rcond=None)[0]
assert len(fit)>=15 and abs(coef[0])<.08 and abs(coef[1])<.15
fit_res=float(abs(A@coef-np.array([r[2] for r in fit])).max());assert fit_res<.06,fit_res
def plane(x,z):return float((np.array([x-547,z-345,1])@coef))
def grade(x,z):
 t=np.clip((z-349.)/3.,0.,1.);t=t*t*(3-2*t)
 return (1-t)*plane(x,z)+t*interp_grid(x,z,5)+.001+.014*t
def fields(name):
 b=(W/(name+'.fm')).read_bytes();raw=zlib.decompress(b[8:]);off=0;out=[]
 for part in range(struct.unpack_from('<I',b,4)[0]):
  f=[]
  for k in range(6):
   l=struct.unpack_from('<I',raw,off)[0];off+=4;f.append(raw[off:off+l]);off+=l
  out.append(f)
 return out
def get_tris(f):
 return np.frombuffer(f[0],'<f4').reshape(-1,3)[np.frombuffer(f[4],'<i4').reshape(-1,3)].astype(float)
def polys(g):
 if g.geom_type=='Polygon':
  if g.area>1e-8:yield g
 elif hasattr(g,'geoms'):
  for x in g.geoms:yield from polys(x)
# Difference exact high source top meshes, in order to never duplicate a
# covered strip. Existing meshes retain their exact vertices and indices.
domain=Polygon([(a,z) for z,a,b in rows]+[(b,z) for z,a,b in rows[::-1]]).buffer(0)
cov=[]
for name,parts in [('rubik48_plate',[0]),('rubik48_infill',[0,1]),('rubik49_extra_top',[0,1]),('rubik50_top_repair',[0,1,2]),('rubik81_deck_outer',[0])]:
 fs=fields(name)
 for q in parts:
  for t in get_tris(fs[q]):
   if t[:,1].mean()<-21 or t[:,2].max()<345.2 or t[:,2].min()>352 or t[:,0].max()<543 or t[:,0].min()>552:continue
   p=Polygon(t[:,[0,2]])
   if p.area>1e-8 and p.intersects(domain):
    cov.append(p.intersection(domain))
existing=union_all(cov).buffer(0)
hole=domain.difference(existing).buffer(0)
faces=[]
from shapely import box
for z in np.arange(345.0,352,.25):
 for x in np.arange(543,552,.25):
  for p in polys(hole.intersection(box(x,z,x+.25,z+.25))):
   for t in constrained_delaunay_triangles(p).geoms:
    if t.area<1e-9:continue
    xy=np.array(t.exterior.coords[:3]);tri=np.array([[a,grade(a,b),b] for a,b in xy])
    if np.cross(tri[1]-tri[0],tri[2]-tri[0])[1]<0:tri=tri[::-1]
    faces.append(tri)
v=np.concatenate(faces).astype('<f4');tex=fields('rubik49_extra_top')[1][5]
pack.write('rubik90_south_walk.fm',[(v,None,[.79,.77,.73],(v[:,[0,2]]+[1110,1070])/.45,np.arange(len(v)),tex)])
# Local west edge fascia and guarded continuation matching the original
# bridge rail family. Actual exposed drop decreases to terrain; only the
# already traced paved edge is guarded, never a new transverse obstacle.
guard=[];side=[]
def bar(a,b,width,height):
 a=np.array(a);b=np.array(b);delta=b[[0,2]]-a[[0,2]]
 if np.linalg.norm(delta)<1e-6:side=np.array([width/2,0,0]);other=np.array([0,0,height/2])
 else:
  delta=delta/np.linalg.norm(delta);side=np.array([-delta[1],0,delta[0]])*width/2;other=np.array([0,height/2,0])
 corners=[a-side-other,a+side-other,a+side+other,a-side+other,b-side-other,b+side-other,b+side+other,b-side+other]
 for f in [(0,1,2,3),(4,7,6,5),(0,4,5,1),(3,2,6,7),(0,3,7,4),(1,5,6,2)]:
  guard.extend([np.array([corners[j] for j in (f[0],f[1],f[2])]),np.array([corners[j] for j in (f[0],f[2],f[3])])])
def left(z):return float(np.interp(z,rows[:,0],rows[:,1]))
edge=[]
for z in np.arange(346.16,352.0001,.20):
 x=left(z);drop=grade(x,z)-interp_grid(x,z,5)
 edge.append([x,z,drop])
# Protect exposed edge until drop remains small; exact join original rail at
# x544.066,z346.164. If last sample still >.3, extend to terrain join.
ends=[r for r in edge if r[2]>.30];zstop=min(352.,ends[-1][1]+.2) if ends else 346.16
zs=np.linspace(346.1642138301662,zstop,int(np.ceil((zstop-346.1642138301662)/.15))+1)
coords=np.column_stack([np.interp(zs,rows[:,0],rows[:,1]),zs]);coords[0]=[544.0662255657808,346.1642138301662]
# Existing blue rail base is source road grade. Set same y from fitted plane,
# then follow exactly the new sidewalk top. No extension into streets.
for a,b in zip(coords,coords[1:]):
 for level in [.18,1.04]:bar([a[0],grade(*a)+level,a[1]],[b[0],grade(*b)+level,b[1]],.07,.07)
 for aa,bb in [(a,b)]:
  A=np.array([aa[0],grade(*aa)-.005,aa[1]]);B=np.array([bb[0],grade(*bb)-.005,bb[1]])
  C=np.array([bb[0],min(grade(*bb)-.02,interp_grid(*bb,5)-.02),bb[1]]);D=np.array([aa[0],min(grade(*aa)-.02,interp_grid(*aa,5)-.02),aa[1]])
  side.extend([np.array([A,B,C]),np.array([A,C,D])])
for a in coords:bar([a[0],grade(*a)+.16,a[1]],[a[0],grade(*a)+1.04,a[1]],.033,.033)
for z in np.linspace(zs[0],zs[-1],int(np.ceil((zs[-1]-zs[0])/1.8))+1):
 x=left(z);bar([x,grade(x,z)+.02,z],[x,grade(x,z)+1.1,z],.085,.085)
sv=np.concatenate(side).astype('<f4');gv=np.concatenate(guard).astype('<f4')
pack.write('rubik90_south_walk_edge.fm',[(sv,None,[.38,.37,.35],sv[:,[0,2]]/.6,np.arange(len(sv)),b''),(gv,None,[.07,.095,.13],gv[:,[0,2]]/.6,np.arange(len(gv)),b'')])
out={'source':'User screenshot 1; public CUZK visible pale sidewalk and projected native 0.5m DMP continuity across south railway bridge. Actual original high mesh projected gap and 2835 real Godot floor probes, not a reconstruction of private infrastructure. Extend only the southwest public walkway; no road/traffic/rail changes. Existing source geometry unmodified. End on current terrain grade.', 'inputStable':'dc1307e77dec7ce9e9bde700df4fab1c0c137f87','orthoSHA256':'06c5ad788fab63d2d85acc979ec97929848bb8a7a094dbabf4e556ae2314610b','dmpSHA256':'89f84f2699a71d1ebb803a74aa67dcab9ac228f87fe96e986b8a2063bb1281a0','domainRows':rows.tolist(),'domainAreaM2':domain.area,'existingOverlapM2':existing.area,'newAreaM2':hole.area,'topTriangles':len(faces),'edgeTriangles':len(side),'railTriangles':len(guard),'endRailZ':float(zstop),'maxExposedDropM':max(x[2] for x in edge),'fittedGradePlane':coef.tolist(),'gradeFitMaxResidualM':fit_res,'walkSHA256':hashlib.sha256((W/'rubik90_south_walk.fm').read_bytes()).hexdigest(),'edgeSHA256':hashlib.sha256((W/'rubik90_south_walk_edge.fm').read_bytes()).hexdigest()}
(P/'tools/rubik90_south_walk_qa.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
