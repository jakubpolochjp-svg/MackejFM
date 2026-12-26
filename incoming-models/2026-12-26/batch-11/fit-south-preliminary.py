import json,numpy as np
from pathlib import Path
from scipy.optimize import least_squares
for cp in [3830,3411,1787]:
 p=Path(str(cp));D=json.load(open(p/'axes-rotated.json'));S=np.array(json.load(open(p/'sampleQA.json')));x,y=(S[:,:2]@np.array([D['u'],D['v']]).T).T;z=S[:,2];M=np.c_[x,y,np.ones(len(x))];R=np.array(D['ring'][:-1]);peak=np.quantile(z,.97)
 if cp==3830:
  a=least_squares(lambda a:M@a-z,[0,-.10,float(np.median(z))],loss='soft_l1',f_scale=.1).x.reshape(1,3)
 elif cp==3411:
  a=least_squares(lambda a:(M@a.reshape(-1,3).T).min(axis=1)-z,np.array([[0,.55,peak],[0,-.55,peak]]).ravel(),bounds=(np.array([[-.2,.15,peak-2],[-.2,-1.4,peak-2]]).ravel(),np.array([[.2,1.4,peak+1],[.2,-.15,peak+1]]).ravel()),loss='soft_l1',f_scale=.16).x.reshape(-1,3)
 else:
  mask=(y<7.0)&(z>337.8);a=least_squares(lambda a:(M[mask]@a.reshape(-1,3).T).min(axis=1)-z[mask],np.array([[.9,0,peak],[-.9,0,peak]]).ravel(),bounds=(np.array([[.25,-.2,peak-1],[-1.8,-.2,peak-1]]).ravel(),np.array([[1.8,.2,peak+2],[-.25,.2,peak+2]]).ravel()),loss='soft_l1',f_scale=.15).x.reshape(-1,3)
 pred=(M@a.T).min(axis=1);qs=np.quantile(abs(pred-z),[.5,.9,1]);print(cp,qs.tolist(),a.tolist());f={'candidateOnly':True,'zones':[dict(name='preliminary',ring=R.tolist(),planes=a.tolist(),groups=[len(a)],mode='min')],'seams':[],'fit':dict(p50=float(qs[0]),p90=float(qs[1]),max=float(qs[2]),nativeSamples=len(x))};(p/'roof-preliminary-south.json').write_text(json.dumps(f,indent=2))
