import json,numpy as np
from scipy.optimize import least_squares
from pathlib import Path
for cp in [3715,3428,3646,3194,1781]:
 p=Path(str(cp));d=json.load(open(p/'axes-rotated.json'));S=np.array(json.load(open(p/'sampleQA.json')));uv=S[:,:2]@np.array([d['u'],d['v']]).T;B=d['terrain_pivot'];x,y=uv.T;z=S[:,2]-B;A=np.c_[x,y,np.ones(len(x))];R=np.array(d['ring'][:-1]);params={};mode='maxminmulti'
 def prelim(typ):
  f=next(m for m in json.load(open(p/'roof-preliminary-candidates.json'))['models'] if m['type']==typ);P=np.array(f['planes']);P[:,2]-=B;return P
 if cp==3715:
  P=np.array([[.50,0,7.15],[-.50,0,6.25],[0,.49,7.70],[0,-.49,7.50],[.48,0,7.70],[-.48,0,7.10],[0,.48,5.60],[0,-.48,8.0],[.44,0,7.60],[-.44,0,5.0],[0,.44,5.3],[0,-.44,8.15]])
  groups=[4,4,4]
 elif cp==3646:
  P=np.array([[0,.72,9.25],[0,-.61,6.85],[.72,0,7.95],[-.72,0,8.4]])
  groups=[2,2]
 else:
  P=prelim('gableY');groups=[2]
 def predict(q):
  vals=A@q.reshape(-1,3).T;i=0;vv=[]
  for n in groups:vv.append(vals[:,i:i+n].min(1));i+=n
  return np.stack(vv,1).max(1)
 if len(groups)>1:
  fit=least_squares(lambda q:predict(q)-z,P.ravel(),loss='soft_l1',f_scale=.1,max_nfev=1200);P=fit.x.reshape(-1,3)
 err=np.abs(predict(P.ravel())-z);print(cp,P,'all p50/p90/max',np.percentile(err,[50,90,100]));P[:,2]+=B
 raw={'zones':[dict(name='legal',ring=R.tolist(),planes=P.tolist(),mode=mode,groups=groups,**params)],'nativeSampleCount':len(z),'allRoofP90':float(np.quantile(err,.9)),'allRoofMax':float(max(err))};(p/'roof-fit-east.json').write_text(json.dumps(raw,indent=2))
