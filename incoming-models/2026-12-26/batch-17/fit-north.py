import json,numpy as np
from scipy.optimize import least_squares
from pathlib import Path
for cp in [1807,2147,2385,3857,1823,3429,1814]:
 p=Path(str(cp));d=json.load(open(p/'axes-rotated.json'));S=np.array(json.load(open(p/'sampleQA.json')));uv=S[:,:2]@np.array([d['u'],d['v']]).T;B=d['terrain_pivot'];x,y=uv.T;z=S[:,2]-B;A=np.c_[x,y,np.ones(len(x))];R=np.array(d['ring'][:-1]);params={};mode='maxminmulti'
 def prelim(typ):
  f=next(m for m in json.load(open(p/'roof-preliminary-candidates.json'))['models'] if m['type']==typ);P=np.array(f['planes']);P[:,2]-=B;return P
 if cp==2147:
  P=np.vstack([prelim('gableY'),[[1.25,0,10.8],[-1.25,0,9.3],[0,0.65,7.7]],[[.95,0,8.65],[-.95,0,8.0],[0,-.55,7.2]]]);groups=[2,3,3]
 elif cp==3857:
  P=np.vstack([prelim('gableY'),[[.65,0,7.2],[-.65,0,7.2],[0,.25,7.3]]]);groups=[2,3]
 elif cp==1807:
  P=np.vstack([prelim('gableX'),[[0,.95,8.65],[0,-.95,8.1],[-.10,0,8.85]]]);groups=[2,3]
 elif cp==1823:
  P=prelim('gableY');groups=[2]
  # lower attached entrance mass: continuous lower slope observed native y<-4.3; cap only in this southern region.
  keep=(y>-4.3)&(z>3.0);f=least_squares(lambda q:(A[keep]@q.reshape(2,3).T).min(1)-z[keep],P.ravel(),loss='soft_l1',f_scale=.1,max_nfev=1000);P=f.x.reshape(2,3)
  # simple planar annex blend via max of gable and lower shallow southern plane constrained toward the main mass
  P=np.vstack([P,[[0,.25,6.1],[0,-.85,4.0]]]);groups=[2,2]
 elif cp==1814:
  keep=(y<5.35)&(z>5.0);P=prelim('gableY');fit=least_squares(lambda q:(A[keep]@q.reshape(2,3).T).min(1)-z[keep],P.ravel(),loss='soft_l1',f_scale=.1,max_nfev=1000);ext=(y>5.5)&(z<5.0);lo=np.linalg.lstsq(A[ext],z[ext],rcond=None)[0];P=np.vstack([fit.x.reshape(2,3),lo]);mode='stepY';groups=[];params={'thresholdY':5.45}
 elif cp==2385:P=prelim('hip');groups=[4]
 else:P=prelim('gableY');groups=[2]
 def predict(q):
  vals=A@q.reshape(-1,3).T
  if mode=='stepY':return np.where(y>params['thresholdY'],vals[:,2],vals[:,:2].min(1))
  i=0;vv=[]
  for n in groups:vv.append(vals[:,i:i+n].min(1));i+=n
  return np.stack(vv,1).max(1)
 if len(groups)>1 and cp!=1823:
  lower=np.tile([-1.65,-1.65,0],len(P));upper=np.tile([1.65,1.65,25],len(P));fit=least_squares(lambda q:predict(q)-z,P.ravel(),bounds=(lower,upper),loss='soft_l1',f_scale=.1,max_nfev=900);P=fit.x.reshape(-1,3)
 err=np.abs(predict(P.ravel())-z);print(cp,np.round(P,3),'all p50/p90/max',np.percentile(err,[50,90,100]));P[:,2]+=B
 raw={'zones':[dict(name='legal',ring=R.tolist(),planes=P.tolist(),mode=mode,groups=groups,**params)],'nativeSampleCount':len(z),'allRoofP90':float(np.quantile(err,.9)),'allRoofMax':float(max(err))};(p/'roof-fit-east.json').write_text(json.dumps(raw,indent=2))
