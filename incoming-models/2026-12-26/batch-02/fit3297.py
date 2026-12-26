from pathlib import Path
import json,numpy as np
from scipy.optimize import least_squares
p=Path('3297');d=json.load(open(p/'axes-rotated.json'));S=np.array(json.load(open(p/'sampleQA.json')));x=S[:,:2]@np.array([d['u'],d['v']]).T;z=S[:,2];M=np.c_[x,np.ones(len(x))]
a=least_squares(lambda a:M@a-z,[0,0,np.median(z)],loss='soft_l1',f_scale=.1).x
print('fit plane',a,'err',np.quantile(abs(M@a-z),[.5,.9,1]))
json.dump({'zones':[{'name':'main','ring':d['ring'][:-1],'planes':[a.tolist()],'mode':'min'}]},open(p/'roof-fit.json','w'),indent=2)
