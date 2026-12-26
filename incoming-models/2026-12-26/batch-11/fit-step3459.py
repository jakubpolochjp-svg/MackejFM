"""Refine the two documented roof levels of 3459 using native samples."""
import json,numpy as np
from scipy.optimize import least_squares
from pathlib import Path
p=Path('3459');d=json.load(open(p/'axes-rotated.json'));S=np.array(json.load(open(p/'sampleQA.json')));x,y=(S[:,:2]@np.array([d['u'],d['v']]).T).T;z=S[:,2];M=np.c_[x,y,np.ones(len(x))]
best=None
for cut in np.arange(4.05,5.75,.10):
 a=(y<cut);b=~a
 f=least_squares(lambda v:(M[a]@v.reshape(-1,3).T).min(axis=1)-z[a], [0,.23,343.8,0,-.24,343.25],loss='soft_l1',f_scale=.1).x.reshape(-1,3)
 g=least_squares(lambda v:M[b]@v-z[b], [0,-.12,341.],loss='soft_l1',f_scale=.1).x
 pred=np.where(a,(M@f.T).min(axis=1), M@g);err=abs(pred-z);qs=np.quantile(err,[.5,.9,1]);score=np.mean(np.minimum(err,.8))
 if best is None or score<best[0]:best=(score,cut,qs,np.vstack([f,g]))
_,cut,qs,planes=best; result=json.load(open(p/'roof-fit-east.json')); result['zones'][0].update(planes=planes.tolist(),groups=[2,1],mode='stepY',thresholdY=float(cut));result['fit'].update(p50=float(qs[0]),p90=float(qs[1]),max=float(qs[2]));(p/'roof-fit-east.json').write_text(json.dumps(result,indent=2)); print(cut,qs.tolist())
