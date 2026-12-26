"""Refine the 3876 lower photographed right roof without altering the legal footprint."""
import json,numpy as np
from pathlib import Path
from scipy.optimize import least_squares
p=Path('3876');D=json.load(open(p/'axes-rotated.json'));S=np.array(json.load(open(p/'sampleQA.json')));x,y=(S[:,:2]@np.array([D['u'],D['v']]).T).T;z=S[:,2];M=np.c_[x,y,np.ones(len(x))];raw=json.load(open(p/'roof-fit-east.json'));P=np.array(raw['zones'][0]['planes'])
assert len(P)==4
def pred(a):
 PP=a.reshape(-1,3);v=M@PP.T;return np.maximum(v[:,:3].min(axis=1),v[:,3:].min(axis=1))
p0=np.vstack([P[:2],[-1.3,0,342.5],P[2:]]).ravel()
lo=np.array([[-.10,.23,340.0],[-.10,-1.5,337.5],[-3.0,-.12,340.8],[.15,-.12,338.],[-1.4,-.12,340.0]]).ravel()
hi=np.array([[.10,1.4,345.],[.10,-.25,342.5],[-.35,.12,344.5],[1.4,.12,342.],[-.15,.12,345.]]).ravel()
fit=least_squares(lambda a:pred(a)-z,p0,bounds=(lo,hi),loss='soft_l1',f_scale=.1,max_nfev=1000);Q=fit.x.reshape(-1,3);e=abs(pred(fit.x)-z);qs=np.quantile(e,[.5,.9,1]);assert qs[1]<raw['fit']['p90'];raw['zones'][0].update(planes=Q.tolist(),groups=[3,2]);raw['fit'].update(p50=float(qs[0]),p90=float(qs[1]),max=float(qs[2]));(p/'roof-fit-east.json').write_text(json.dumps(raw,indent=2));print(qs.tolist())
