"""Initial measured fit of the visible front dormer, to be reconciled with front and ortho."""
import numpy as np,json
from scipy.optimize import least_squares
from pathlib import Path
p=Path('3529');D=json.load(open(p/'axes-rotated.json'));S=np.array(json.load(open(p/'sampleQA.json')));x,y=(S[:,:2]@np.array([D['u'],D['v']]).T).T;z=S[:,2];M=np.c_[x,y,np.ones(len(x))];raw=json.load(open(p/'roof-preliminary-next.json'));P=np.array(raw['zones'][0]['planes'])
sel=x>-4.5;X=M[sel];z1=z[sel];orig=(X@P[:2].T).min(axis=1)
def pred(k):return np.maximum(orig,(X@k.reshape(-1,3).T).min(axis=1))
init=np.array([[.66,0,339.8],[-.66,0,342.5],[0,.65,343.6],[0,-.8,342.2]])
lo=np.array([[.3,-.08,338.0],[-1.8,-.08,341.],[-.1,.05,341.0],[-.1,-1.7,340.]])
hi=np.array([[1.7,.08,342.],[-.3,.08,346.],[.1,1.5,346.],[.1,-.2,344.]])
f=least_squares(lambda k:pred(k)-z1,init.ravel(),bounds=(lo.ravel(),hi.ravel()),loss='soft_l1',f_scale=.1,max_nfev=1000).x.reshape(-1,3)
a=np.where(sel,np.maximum((M@P[:2].T).min(axis=1),(M@f.T).min(axis=1)),(M@P[2:].T).min(axis=1));qs=np.quantile(abs(a-z),[.5,.9,1]);out={'candidateOnly':True,'mainGable':P[:2].tolist(),'garageGable':P[2:].tolist(),'dormerCandidate':f.tolist(),'garageThresholdX':-4.5,'P90':float(qs[1]),'P50':float(qs[0]),'max':float(qs[2]),'note':'Dormer fit improves native error; actual front face needs setback/height verification against photo; do not extend to missing walls.'};(p/'roof-dormer-preliminary.json').write_text(json.dumps(out,indent=2));print(qs.tolist())
