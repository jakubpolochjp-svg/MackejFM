import json,numpy as np
from pathlib import Path
from scipy.optimize import least_squares
p=Path('2329');d=json.load(open(p/'axes-rotated.json'));S=np.array(json.load(open(p/'sampleQA.json')));x,y=(S[:,:2]@np.array([d['u'],d['v']]).T).T;z=S[:,2];M=np.c_[x,y,np.ones(len(x))];R=np.array(d['ring'][:-1]);main=y<4.2;mask=main&(x>-4.1)&(x<4.1)&(y>-4.8)&~((abs(y)<1.8)&(x<0))
p0=np.array([[.9,0,328.5],[-.9,0,328.5]]);lo=np.array([[.3,-.25,326],[-1.6,-.25,326]]);hi=np.array([[1.6,.25,330],[-.3,.25,330]])
fit=least_squares(lambda a:(M[mask]@a.reshape(-1,3).T).min(axis=1)-z[mask],p0.ravel(),bounds=(lo.ravel(),hi.ravel()),loss='soft_l1',f_scale=.18).x.reshape(-1,3);print('main',fit,np.quantile(abs((M[mask]@fit.T).min(axis=1)-z[mask]),[.5,.9,1]));annex=(y>4.65)&(y<6.45)&(x>-2.4)&(x<.15);az=float(np.median(z[annex]));print('annex',az,np.quantile(z[annex],[.1,.5,.9]));zones=[{'name':'main','ring':R[:7].tolist(),'planes':fit.tolist(),'mode':'min'},{'name':'annex','ring':R[[6,7,8,9,0]].tolist(),'planes':[[0,0,az]],'mode':'min'}];json.dump({'zones':zones},open(p/'roof-fit.json','w'),indent=2)
