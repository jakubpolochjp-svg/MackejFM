import json,numpy as np
from pathlib import Path
from scipy.optimize import least_squares
for cp in [1765,1773,1772,1771]:
 p=Path(str(cp));d=json.load(open(p/'axes-rotated.json'));S=np.array(json.load(open(p/'sampleQA.json')));x,y=(S[:,:2]@np.array([d['u'],d['v']]).T).T;z=S[:,2];M=np.c_[x,y,np.ones(len(x))];R=np.array(d['ring'][:-1]);zones=[]
 def fit(r,mask,p0,lo,hi,name='main'):
  pp=np.array(p0);a=least_squares(lambda a:(M[mask]@a.reshape(-1,3).T).min(axis=1)-z[mask],pp.ravel(),bounds=(np.array(lo).ravel(),np.array(hi).ravel()),loss='soft_l1',f_scale=.20).x.reshape(-1,3);print(cp,name,a.tolist(),np.quantile(abs((M[mask]@a.T).min(axis=1)-z[mask]),[.5,.9,1]));zones.append(dict(name=name,ring=np.array(r).tolist(),planes=a.tolist(),mode='min'))
 def simple(r,mask,slope0=0,name='annex'):
  f=least_squares(lambda a:M[mask]@a-z[mask], [0,0,np.median(z[mask])],loss='soft_l1',f_scale=.18).x; print(cp,name,f.tolist(),np.quantile(abs(M[mask]@f-z[mask]),[.5,.9,1]));zones.append(dict(name=name,ring=np.array(r).tolist(),planes=[f.tolist()],mode='min'))
 if cp==1765:
  mask=(x>-2.9)&(x<3.1)&(abs(y)<10)&(z<339)&(z>332)
  fit(R[[0,1,4,5,6,7,8,9,10]],mask,[[.85,0,337],[-.85,0,337]],[[.35,-.2,335],[-1.6,-.2,335]],[[1.6,.2,339],[-.35,.2,339]])
  simple(R[[1,2,3,4]],(x<-3.5)&(z<339))
 elif cp==1773:
  c=R[9]+(R[10]-R[9])*(4.64-R[9,0])/(R[10,0]-R[9,0]); mask=(x>-5.3)&(x<4.2)&(abs(y)<11)&(z<341.4)&(z>335)
  fit([*R[[0,3,4,5,6,7,8,9]],c,R[14]],mask,[[.54,0,341],[-.80,0,341]],[[.15,-.2,339],[-1.7,-.2,339]],[[1.3,.2,343],[-.3,.2,343]])
  simple(R[[0,1,2,3]],(x>4.85)&(y>.25)&(y<3.15));simple([R[14],R[13],R[12],R[11],R[10],c],(x>5.05)&(y<-5.6),'annex2')
 elif cp==1772:
  mask=(x>-4.7)&(x<3.7)&(abs(y)<4.6)&(z>336)
  fit(R[[0,1,2,3,4,8,9]],mask,[[.83,0,341.3],[-.83,0,341.3]],[[.3,-.25,339],[-1.6,-.25,339]],[[1.6,.25,343],[-.3,.25,343]])
  simple(R[[4,5,6,7,8]],(x>4.3)&(y>-.2)&(y<3.5))
 else:
  mask=(abs(x)<4.65)&(abs(y)<4.65)&(z>337.7)&(z<341.9)
  fit(R,mask,[[0,.7,341],[0,-.7,341]], [[-.25,.25,338.7],[-.25,-1.7,338.7]],[[.25,1.7,343],[.25,-.25,343]])
 json.dump(dict(zones=zones),open(p/'roof-fit.json','w'),indent=2)
