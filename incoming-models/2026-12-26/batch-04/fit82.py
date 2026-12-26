import json,numpy as np
from pathlib import Path
from scipy.optimize import least_squares
p=Path('82');d=json.load(open(p/'axes-rotated.json'));S=np.array(json.load(open(p/'sampleQA.json')));x,y=(S[:,:2]@np.array([d['u'],d['v']]).T).T;z=S[:,2];M=np.c_[x,y,np.ones(len(x))];R=np.array(d['ring'][:-1]);mask=(x>.3)&(x<3.12)&(abs(y)<3.6)
f=least_squares(lambda a:M[mask]@a-z[mask],[-.65,0,331.9],bounds=([-1.3,-.25,331],[-.25,.25,333]),loss='soft_l1',f_scale=.1).x; print('east',f,np.quantile(abs(M[mask]@f-z[mask]),[.5,.9,1]));ridge=.20; west=[-f[0],f[1],f[2]+2*f[0]*ridge]; fit=[west,f.tolist()];print(fit);json.dump({'zones':[{'name':'main','ring':R.tolist(),'planes':fit,'mode':'min'}]},open(p/'roof-fit.json','w'),indent=2)
