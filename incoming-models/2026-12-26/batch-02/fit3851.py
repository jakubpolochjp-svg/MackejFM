import json,numpy as np
from scipy.optimize import least_squares
from pathlib import Path
p=Path('3851');d=json.load(open(p/'axes-rotated.json'));S=np.array(json.load(open(p/'sampleQA.json')));x,y=(S[:,:2]@np.array([d['u'],d['v']]).T).T;z=S[:,2]
def pred(p):return p[1]+np.minimum(p[2]*(y-p[0]),p[3]*(y-p[0]))+p[4]*x
p1=least_squares(lambda p:pred(p)-z,[-.5,328.1,.5,-.4,0],loss='soft_l1',f_scale=.14).x
y0,z0,k1,k2,t=p1;planes=[[t,k1,z0-k1*y0],[t,k2,z0-k2*y0]]
print('gable',p1,np.quantile(abs(pred(p1)-z),[.5,.9,1]))
json.dump({'zones':[{'name':'main','ring':d['ring'][:-1],'planes':planes,'mode':'min'}]},open(p/'roof-fit.json','w'),indent=2)
