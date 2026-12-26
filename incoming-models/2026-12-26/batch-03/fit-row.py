from pathlib import Path
import json,numpy as np
from scipy.optimize import least_squares
for cp in [2985,2986,2987,2988]:
 p=Path(str(cp));a=json.load(open(p/'axes-rotated.json'));S=np.array(json.load(open(p/'sampleQA.json')));x=S[:,:2]@np.array([a['u'],a['v']]).T;z=S[:,2];M=np.c_[x,np.ones(len(x))]
 fit=least_squares(lambda a:M@a-z,[0,0,np.median(z)],loss='soft_l1',f_scale=.12).x
 print(cp,fit,np.quantile(abs(M@fit-z),[.5,.9,1]))
 json.dump({'zones':[{'name':'main','ring':a['ring'][:-1],'planes':[fit.tolist()],'mode':'min'}]},open(p/'roof-fit.json','w'),indent=2)
