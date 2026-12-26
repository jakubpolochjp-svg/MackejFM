import json,numpy as np
from pathlib import Path
from scipy.optimize import least_squares
from shapely.geometry import Polygon,box,Point
for cp in [1775,46460004]:
 p=Path(str(cp));d=json.load(open(p/'axes-rotated.json'));S=np.array(json.load(open(p/'sampleQA.json')));x,y=(S[:,:2]@np.array([d['u'],d['v']]).T).T;z=S[:,2];M=np.c_[x,y,np.ones(len(x))];R=np.array(d['ring'][:-1]);P=Polygon(R);zones=[]
 def coords(g):return np.array(g.exterior.coords)[:-1].tolist()
 def fitt(r,mask,p0,lo,hi,name,mode='min',split=None):
  pp=np.array(p0)
  def pred(a):
   v=M[mask]@a.reshape(-1,3).T
   return v.min(axis=1) if mode=='min' else np.maximum(v[:,:split].min(axis=1),v[:,split:].min(axis=1))
  a=least_squares(lambda a:pred(a)-z[mask],pp.ravel(),bounds=(np.array(lo).ravel(),np.array(hi).ravel()),loss='soft_l1',f_scale=.18).x.reshape(-1,3);print(cp,name,a.tolist(),np.quantile(abs(pred(a)-z[mask]),[.5,.9,1]));v=dict(name=name,ring=coords(r),planes=a.tolist(),mode=mode)
  if split is not None:v['split']=split
  zones.append(v)
 if cp==1775:
  mask=(abs(x)<8.7)&(z<340.3)&(abs(y)<8)
  fitt(P,mask,[[0,.40,341.6],[0,-.20,339.7]], [[-.25,.15,337],[-.25,-.6,337]], [[.25,.85,345],[.25,-.03,343]],'main')
 else:
  # Two independently determined roof-edge lines from dense native DMP high/low discontinuity (124 and 78 points).
  south=lambda x:-.10071408*x-1.17053389
  eastedge=lambda y:.13566159*y-3.97631509
  tower=P.intersection(Polygon([(-30,south(-30)),(30,south(30)),(30,30),(-30,30)])).intersection(Polygon([(-30,-30),(eastedge(-30),-30),(eastedge(30),30),(-30,30)])); west=P.intersection(box(-30,-30,1.9,3.4)).difference(tower); north=P.intersection(box(-30,3.4,1.9,30)).difference(tower); mid=P.intersection(box(1.9,-30,4.97,30));east=P.intersection(box(4.97,-30,30,30));print('areas',P.area,[(q.geom_type,q.area)for q in(tower,west,north,mid,east)])
  # fit broad 4-slope upper wooden room roof, plus narrow central spire at observed DMP peak; near-edge returns may represent adjacent lower roof.
  m=(x<-4.3)&(y>-.6)&(z>350)
  coarse=np.array([[.75,.01,361.0],[-.65,0,350.0],[0,.8,353.0],[0,-.8,357.5],[3.3,0,383.0],[-3.3,0,334.0],[0,3.3,345.0],[0,-3.3,373.0]])
  # fixture initial planes with 4 broad slopes, central spire constrained to x=-7.5,y=4.2; fit broad separately retaining narrow point anchor.
  mm=m&(z<356.2)&(x>-10.6)&(x<-4.4)&(y>0)&(y<7.8)
  broad=least_squares(lambda a:(M[mm]@a.reshape(-1,3).T).min(axis=1)-z[mm],coarse[:4].ravel(),bounds=(np.array([[.2,-.25,354],[-1.4,-.25,344],[-.25,.2,349],[-.25,-1.7,353]]).ravel(),np.array([[1.5,.25,367],[-.15,.25,357],[.25,1.7,359],[.25,-.15,364]]).ravel()),loss='soft_l1',f_scale=.18).x.reshape(-1,3)
  cx,cy=-7.48,4.21;peak=359.19;sl=3.7;sp=np.array([[sl,0,peak-sl*cx],[-sl,0,peak+sl*cx],[0,sl,peak-sl*cy],[0,-sl,peak+sl*cy]])
  pl=np.concatenate([broad,sp]);vv=M[m]@pl.T;print('tower broad + spire',pl.tolist(),np.quantile(abs(np.maximum(vv[:,:4].min(axis=1),vv[:,4:].min(axis=1))-z[m]),[.5,.9,1]));zones.append(dict(name='tower',ring=coords(tower),planes=pl.tolist(),mode='maxmin',split=4))
  # Main south wing: measured shallow peaked roof and stepped north/rear roofs.
  m=(x<1.6)&(y<3.1)&(z>339)&(z<345.8)&~((x<-3.9)&(y>-.9));fitt(west,m,[[.20,.05,344.6],[-.62,.02,341.8],[0,-.4,343.5]],[[.05,-.3,339],[-1.4,-.3,337],[-.3,-1.4,339]],[[.9,.3,349],[-.1,.3,347],[.3,-.05,347]],'wing')
  m=(x>-3.7)&(x<1.6)&(y>3.6)&(z<340);fitt(north,m,[[0,-.10,338.7]],[[-.3,-.9,335]],[[.3,.3,343]],'north')
  m=(x>2.05)&(x<4.8)&(z<342);fitt(mid,m,[[0,-.22,339.4]],[[-.5,-1,335]],[[.5,.3,344]],'mid')
  m=(x>5.1)&(x<11.1)&(z<341);fitt(east,m,[[-.13,0,338.5],[.4,0,333.4]],[[-.8,-.25,336],[.05,-.25,329]],[[-.02,.25,344],[1.0,.25,339]],'east')
 assert abs(sum(Polygon(q['ring']).area for q in zones)-P.area)<.02,(cp,sum(Polygon(q['ring']).area for q in zones),P.area)
 segs=[];Z=[Polygon(q['ring'])for q in zones]
 for i,a in enumerate(Z):
  for j,b in enumerate(Z[i+1:],i+1):
   shared=a.boundary.intersection(b.boundary)
   for gg in getattr(shared,'geoms',[shared]):
    if gg.geom_type!='LineString':continue
    cs=list(gg.coords)
    for q,r in zip(cs,cs[1:]):
     m=Point((q[0]+r[0])/2,(q[1]+r[1])/2)
     if P.boundary.distance(m)>1e-5 and np.linalg.norm(np.array(q)-r)>1e-5:segs.append({'a':i,'b':j,'p':list(q),'q':list(r)})
 json.dump(dict(zones=zones,seams=segs),open(p/'roof-fit.json','w'),indent=2)
