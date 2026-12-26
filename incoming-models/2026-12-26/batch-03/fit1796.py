import json,numpy as np
from pathlib import Path
from scipy.optimize import least_squares
p=Path('1796');d=json.load(open(p/'axes-rotated.json'));S=np.array(json.load(open(p/'sampleQA.json')));x,y=(S[:,:2]@np.array([d['u'],d['v']]).T).T;z=S[:,2];M=np.c_[x,y,np.ones(len(x))]
# Three dominant measured planes: ridge roughly north-south, southern true gable, north sloping roof.
p0=np.array([[.9,0,345.1],[-.9,0,345.1],[0,-.8,345.1]])
lo=np.array([[.2,-.18,343],[-2,-.18,343],[-.2,-2,343]])
hi=np.array([[2,.18,347],[-.2,.50,347],[.2,-.2,347]])
fit=least_squares(lambda a:(M@a.reshape(-1,3).T).min(axis=1)-z,p0.ravel(),bounds=(lo.ravel(),hi.ravel()),loss='soft_l1',f_scale=.14).x.reshape(-1,3)
print(fit,np.quantile(abs((M@fit.T).min(axis=1)-z),[.5,.9,1]))
json.dump({'zones':[{'name':'main','ring':d['ring'][:-1],'planes':fit.tolist(),'mode':'min'}]},open(p/'roof-fit.json','w'),indent=2)
