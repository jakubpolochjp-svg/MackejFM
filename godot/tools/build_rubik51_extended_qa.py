"""QA routes only: extend the previously driven ten movements along the four
actual legacy ramp centerlines, northern/southern connected approaches, and
the two entire twin-lane lower road alignments. No game geometry generated.
Legacy coordinates are X,Z,Y; Godot X,Y,Z. Only original exterior paths."""
from pathlib import Path
import numpy as np,json,struct,zlib
from scipy.ndimage import gaussian_filter1d
from shapely import LineString, Point, Polygon, STRtree
p=Path(__file__).resolve().parents[1]
src=json.loads(json.loads((p.parent/'fm-data/world.js').read_text().split('JSON.parse(',1)[1].rsplit(')',1)[0]))
roads={r[-1]:r for r in src['roads']}
old=json.load(open(p/'tools/rubik50_movement_qa.json'))
def deck(k):
 a=np.array(src['decks'][k])-[1110,1070,41]
 return a[:,[0,2,1]]
def center(k):return np.array(roads[k][4])-[1110,1070]
def concat(arrs):return np.vstack([a if i==0 else a[1:] for i,a in enumerate(arrs)])
def sample(a,step=.65):
 d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(a[:,[0,-1]],axis=0),axis=1))]
 # a is either XZ or XYZ
 t=np.linspace(0,d[-1],int(np.ceil(d[-1]/step))+1)
 return np.column_stack([np.interp(t,d,a[:,i]) for i in range(a.shape[1])])
def off(a,distance):
 b=a.copy();v=np.gradient(a[:,[0,-1]],axis=0);v/=np.linalg.norm(v,axis=1)[:,None]
 b[:,0]-=v[:,1]*distance;b[:,-1]+=v[:,0]*distance
 return b
def smooth(a,sigma):
 b=gaussian_filter1d(a,sigma,axis=0,mode='nearest')
 w=np.minimum(1,np.minimum(np.arange(len(a)),np.arange(len(a))[::-1])/(sigma*3))
 return a*(1-w[:,None])+b*w[:,None]
# The current Godot road deck comes from the separately audited regional
# transport profiles. On remote western approaches these are up to 2.306 m
# higher than old HTML deck Y values, yet correctly supported by measured
# terrain (old HTML XZ alignments match). Use the actual lower deck triangle
# datum as the physics fixture instead of falsely excavating the existing road.
raw=(p/'world/rubik_adjusted_decks.fm').read_bytes();blob=zlib.decompress(raw[8:]);fields=[];q=0
for _ in range(6):
 n=struct.unpack_from('<I',blob,q)[0];q+=4;fields.append(blob[q:q+n]);q+=n
v=np.frombuffer(fields[0],'<f4').reshape(-1,3)
ix=np.frombuffer(fields[4],'<i4').reshape(-1,3)
tri=v[ix]
tri=tri[(tri[:,:,0].min(1)>260)&(tri[:,:,0].max(1)<780)&(tri[:,:,2].min(1)>190)&(tri[:,:,2].max(1)<455)&(tri[:,:,1].mean(1)<-20)]
ps=[Polygon(t[:,[0,2]]) for t in tri];tree=STRtree(ps)
H=np.frombuffer(zlib.decompress((p/'world/region.fm').read_bytes()),'<f4').reshape(2017,2049)
def ground(x,z):
 i=int(x)+1070;j=int(z)+1040;u=x-int(x);v=z-int(z)
 return float((1-v)*((1-u)*H[j,i]+u*H[j,i+1])+v*((1-u)*H[j+1,i]+u*H[j+1,i+1]))
def actual_lower(a):
 b=a.copy();diff=[];missing=[]
 for i,(x,y,z) in enumerate(a):
  pt=Point(x,z);levels=[]
  for j in tree.query(pt,predicate='intersects'):
   t=tri[j]
   try:
    w=np.linalg.solve((t[1:,[0,2]]-t[0,[0,2]]).T,[x-t[0,0],z-t[0,2]])
    levels.append(float(t[0,1]+np.dot(w,t[1:,1]-t[0,1])))
   except np.linalg.LinAlgError:pass
  if not levels:
   # Last eastern continuation is a documented at-grade source road.
   if x>700:b[i,1]=ground(x,z);continue
   missing.append(i);continue
  nearest=min(levels,key=lambda q:abs(q-y));b[i,1]=max(q for q in levels if abs(q-nearest)<.35);diff.append(abs(b[i,1]-y))
 # Missing samples are allowed only at the precise ends (clipped road-ribbon
 # geometry ends at the original surveyed span). Never skip an interior hole.
 assert all(i in (0,len(a)-1) for i in missing),missing
 if missing:b=np.delete(b,missing,axis=0)
 return b,round(max(diff),4),len(missing)
# Four long lanes ~395m apiece from actual source deck profile.
routes=[]
for ids in [['1124103378','166981679','166981680'],['41115786','166981685','1124103377']]:
 # Continue into the adjacent road segments, so the deck-edge seam is
 # driven rather than used as a questionable spawn point.
 westbound=ids[1]=='166981679'
 main=concat([deck(k) for k in ids])
 if westbound:
  east=sample(center('448521182'))[-43:];east=np.column_stack([east[:,0],np.full(len(east),main[0,1]),east[:,1]])
  west=deck('340355540')[:23]
  main=concat([east,main,west])
  extended_ids=['448521182']+ids+['340355540']
 else:
  west=deck('509640481')[-23:];east=sample(center('448521180'))[:43];east=np.column_stack([east[:,0],np.full(len(east),main[-1,1]),east[:,1]])
  main=concat([west,main,east])
  extended_ids=['509640481']+ids+['448521180']
 a=sample(main,.85)
 for shift in [-1.6,1.6]:
  b,delta,trim=actual_lower(off(a,shift))
  routes.append(dict(id=f"full_lower_{ids[1]}_{shift:+.1f}",level="lower",xyz=b.round(5).tolist(),sourceRoads=extended_ids,maxSourceYDifferenceM=delta,endpointSamplesTrimmed=trim))
# Base paths in exterior (one-way path points follow traffic). Upper ramp
# route extensions align to source centers and blend smoothly into already
# verified core trajectories without changing the inner movements.
north=sample(concat([center('23721515')[-5:],deck('27560147')[:,[0,2]]]))
south=sample(concat([deck('256600034')[:,[0,2]],deck('387234771')[:,[0,2]],deck('166981681')[:,[0,2]],deck('166280720')[:,[0,2]]]))
inbound={'N':off(north,1.6),'S':off(south[::-1],1.6),'W':sample(deck('26580926')[:,[0,2]]),'E':sample(center('448521176'))}
outbound={'N':off(north[::-1],1.6),'S':off(south,1.6),'W':sample(deck('26580931')[:,[0,2]]),'E':sample(center('448521181'))}
north_right=sample(concat([off(center('23721515')[-5:],1.6),deck('26580932')[:,[0,2]]]))
def approach(exterior,core):
 # Preserve all exterior alignment outside the last 12 m. Project actual
 # core start onto source centerline and interpolate the offset over 12m.
 line=LineString(exterior)
 s=line.project(Point(core[0]))
 pivot=np.array(line.interpolate(s).coords[0])
 delta=np.asarray(core[0])-pivot
 ds=np.linspace(0,s,max(2,int(np.ceil(s/.65))+1))
 a=np.array([line.interpolate(float(t)).coords[0] for t in ds])
 w=np.clip(1-(s-ds)/14,0,1);w=w*w*(3-2*w)
 a=a+delta*w[:,None]
 return a[:-1],float(np.linalg.norm(delta))
for r in old['routes']:
 if r['level']!='upper':continue
 a=np.array(r['xz']);f,_,t=r['id'].split('_')
 pre,dev1=approach(north_right if r["id"]=="N_to_W" else inbound[f],a)
 post,dev2=approach(outbound[t][::-1],a[::-1])
 b=sample(np.vstack([pre,a,post[::-1]]),.55)
 b=smooth(b,2.)
 routes.append(dict(id='extended_'+r['id'],level='upper',xz=b.round(5).tolist(),coreId=r['id'],joinDisplacementM=[round(dev1,3),round(dev2,3)],coreStart=a[0].tolist(),coreEnd=a[-1].tolist()))
for r in routes:
 a=np.array(r.get('xyz',r.get('xz')));length=np.linalg.norm(np.diff(a[:,[0,-1]],axis=0),axis=1).sum();r['routeLengthM']=round(length,3)
 print(r['id'],r['routeLengthM'],r.get('joinDisplacementM',''))
(p/'tools/rubik51_extended_qa.json').write_text(json.dumps({'source':'Original HTML fm-data/world.js documented road/deck alignments and stage50 verified core movements. Approaches blended to source road lines. QA-only.', 'routes':routes},separators=(',',':'))+'\n')
