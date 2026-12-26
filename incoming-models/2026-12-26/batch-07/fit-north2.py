import json,numpy as np
from pathlib import Path
from scipy.optimize import least_squares
for cp in [3938,3620,1777,3676,132]:
 p=Path(str(cp));d=json.load(open(p/'axes-rotated.json'));S=np.array(json.load(open(p/'sampleQA.json')));x,y=(S[:,:2]@np.array([d['u'],d['v']]).T).T;z=S[:,2];M=np.c_[x,y,np.ones(len(x))];R=np.array(d['ring'][:-1]);zones=[]
 def fit(r,mask,p0,lo,hi,name='main'):
  a=least_squares(lambda a:(M[mask]@a.reshape(-1,3).T).min(axis=1)-z[mask],np.array(p0).ravel(),bounds=(np.array(lo).ravel(),np.array(hi).ravel()),loss='soft_l1',f_scale=.18).x.reshape(-1,3);print(cp,name,a.tolist(),np.quantile(abs((M[mask]@a.T).min(axis=1)-z[mask]),[.5,.9,1]));zones.append(dict(name=name,ring=np.array(r).tolist(),planes=a.tolist(),mode='min'))
 if cp==3938:
  cut=R[8]+(R[9]-R[8])*(R[1,0]-R[8,0])/(R[9,0]-R[8,0])
  r0=R[1:9].tolist()+[cut.tolist()]
  fit(r0,(x>-3.95)&(z>336.2),[[.42,0,338.0],[-.40,0,340.2],[0,.42,339.2],[0,-.43,339.15]],[[.10,-.18,336],[-1.2,-.18,338],[-.18,.1,337.5],[-.18,-1.2,337.5]],[[1.2,.18,340],[-.1,.18,342],[.18,1.2,341],[.18,-.1,341]])
  r1=[R[0],R[1],cut,R[9]]
  fit(r1,(x<-4.5)&(z>336),[[.42,0,341.5],[-.42,0,335.1],[0,.42,337.8],[0,-.42,339.0]],[[.12,-.18,338],[-1.1,-.18,331],[-.18,.12,336],[-.18,-1.1,337]],[[1.1,.18,347],[-.12,.18,339],[.18,1.1,340],[.18,-.12,342]],'garage')
 elif cp==3676:
  fit(R,(abs(x)<3.8)&(z>336),[[.78,0,340.4],[-.78,0,340.4]],[[.3,-.15,338],[-1.5,-.15,338]],[[1.5,.15,342],[-.3,.15,342]])
 elif cp==132:
  main=R[[0,1,2,5,6,7,8,9,10,11]]
  fit(main,(x>-2.45)&(z>332.5),[[.85,0,337.7],[-.85,0,339]],[[.25,-.2,335],[-1.8,-.2,336]],[[1.8,.2,340],[-.25,.2,342]])
  mask=(x<-3.0)&(abs(y)<2.4);f=least_squares(lambda a:M[mask]@a-z[mask], [0,0,np.median(z[mask])],loss='soft_l1',f_scale=.16).x; print(cp,'annex',f,np.quantile(abs(M[mask]@f-z[mask]),[.5,.9,1]));zones.append(dict(name='annex',ring=R[[2,3,4,5]].tolist(),planes=[f.tolist()],mode='min'))
 elif cp==3620:
  fit(R,(abs(x)<4.0)&(z>336.7),[[.78,0,340.8],[-.78,0,340.8]],[[.35,-.18,339],[-1.5,-.18,339]],[[1.5,.18,342.5],[-.35,.18,342.5]])
 else:
  f=least_squares(lambda a:M[z>338]@a-z[z>338], [0,0,np.median(z)],loss='soft_l1',f_scale=.16).x; print(cp,f,np.quantile(abs(M@f-z),[.5,.9,1]));zones.append(dict(name='main',ring=R.tolist(),planes=[f.tolist()],mode='min'))
 seams=([dict(a=0,b=1,p=R[2].tolist(),q=R[5].tolist())] if cp==132 else [dict(a=0,b=1,p=R[1].tolist(),q=cut.tolist())] if cp==3938 else []);json.dump(dict(zones=zones,seams=seams),open(p/'roof-fit.json','w'),indent=2)
