import json,numpy as np
from pathlib import Path
from scipy.optimize import least_squares
from shapely import Polygon,box,LineString
for cp in [3590,3588,3752]:
 p=Path(str(cp));d=json.load(open(p/'axes-rotated.json'));S=np.array(json.load(open(p/'sampleQA.json')));x,y=(S[:,:2]@np.array([d['u'],d['v']]).T).T;z=S[:,2];M=np.c_[x,y,np.ones(len(x))];R=np.array(d['ring'][:-1]);zones=[];seams=[]
 def fit(r,mask,p0,lo,hi,name='main',mode='min'):
  a=least_squares(lambda a:(M[mask]@a.reshape(-1,3).T).min(axis=1)-z[mask],np.array(p0).ravel(),bounds=(np.array(lo).ravel(),np.array(hi).ravel()),loss='soft_l1',f_scale=.18).x.reshape(-1,3);print(cp,name,a.tolist(),np.quantile(abs((M[mask]@a.T).min(axis=1)-z[mask]),[.5,.9,1]));zones.append(dict(name=name,ring=np.array(r).tolist(),planes=a.tolist(),mode=mode))
 if cp==3590:
  fit(R,(z>336.4),[[.43,0,339.7],[-.43,0,339.7],[0,.43,339.7],[0,-.43,339.7]],[[.1,-.18,337],[-1.3,-.18,337],[-.18,.1,337],[-.18,-1.3,337]],[[1.3,.18,342],[-.1,.18,342],[.18,1.3,342],[.18,-.1,342]])
 elif cp==3588:
  P=Polygon(R);cut=np.array([R[9,0],R[2,1]]);r0=list(R[2:10])+[cut];r1=[R[0],R[1],R[2],cut,R[9],R[10]]
  front=Polygon(r1);main=Polygon(r0);assert abs(front.area+main.area-P.area)<.001 and front.intersection(main).area<.001
  fit(r0,((x>2.17)|(y<1.25))&(z>337.8),[[.37,0,340.8],[-.37,0,341.4],[0,.35,342.5],[0,-.35,340.9]],[[.06,-.2,338],[-1.2,-.2,338],[-.2,.06,339],[-.2,-1.2,338]],[[1.2,.2,345],[-.06,.2,345],[.2,1.2,346],[.2,-.06,345]])
  fit(r1,(x<2.10)&(y>1.55)&(z>337.8),[[.37,0,341.8],[-.37,0,339.2],[0,.38,337.5],[0,-.38,341.8]],[[.05,-.2,338],[-1.2,-.2,336],[-.2,.05,334],[-.2,-1.2,339]],[[1.2,.2,347],[-.05,.2,343],[.2,1.2,341],[.2,-.05,347]],'garage')
  j=main.boundary.intersection(front.boundary)
  for line in (list(j.geoms) if j.geom_type=='MultiLineString' else [j]):
   pts=list(line.coords)
   for a,b in zip(pts,pts[1:]):seams.append(dict(a=0,b=1,p=a,q=b))
 else:
  rmain=R[[0,3,4,5,8,9,10,11]]
  mask=(x>-4.3)&(x<4.4)&(y>-6.7)&(y<2.8)&(z>337.7)&(~((x<-.65)&(y>-3.6)&(y<.7)))
  fit(rmain,mask,[[.95,0,343.75],[-.95,0,343.75]],[[.35,-.2,341],[-1.8,-.2,341]],[[1.8,.2,346],[-.35,.2,346]])
  # north appendage follows the lower independent DMP gable.
  mask=(x>-3.3)&(x<3.65)&(y>3.1)&(y<7.6)&(z>337)
  fit(R[[0,1,2,3]],mask,[[.80,0,342.5],[-.80,0,342.5]],[[.25,-.25,340],[-1.8,-.25,340]],[[1.8,.25,345],[-.25,.25,345]],'north')
  mask=(x<-4.7)&(y> -3.4)&(y<-.4)&(z>336);a=least_squares(lambda a:M[mask]@a-z[mask], [.35,0,339.7],loss='soft_l1',f_scale=.18).x
  print(cp,'porch',a.tolist(),np.quantile(abs(M[mask]@a-z[mask]),[.5,.9,1]));zones.append(dict(name='porch',ring=R[[5,6,7,8]].tolist(),planes=[a.tolist()],mode='min'))
  seams=[dict(a=0,b=1,p=R[0].tolist(),q=R[3].tolist()),dict(a=0,b=2,p=R[5].tolist(),q=R[8].tolist())]
 json.dump(dict(zones=zones,seams=seams),open(p/'roof-fit-initial.json','w'),indent=2)
