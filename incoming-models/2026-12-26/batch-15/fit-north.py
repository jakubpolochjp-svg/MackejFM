import json,numpy as np
from scipy.optimize import least_squares
from pathlib import Path
for cp in [3908,3447,1780,3911,1782]:
 p=Path(str(cp));d=json.load(open(p/'axes-rotated.json'));S=np.array(json.load(open(p/'sampleQA.json')));uv=S[:,:2]@np.array([d['u'],d['v']]).T;B=d['terrain_pivot'];x,y=uv.T;z=S[:,2]-B;A=np.c_[x,y,np.ones(len(x))];R=np.array(d['ring'][:-1]);params={};mode='maxminmulti'
 if cp==3908:
  f=next(m for m in json.load(open(p/'roof-preliminary-candidates.json'))['models'] if m['type']=='hip');P=np.array(f['planes']);P[:,2]-=B;groups=[4];predict=lambda q:(A@q.reshape(-1,3).T).min(1)
 elif cp==3447:
  # Main ridge north/south, half hips and lower intersecting west roof; source supports front bay below the main roof.
  P=np.array([[.73,0,8.0],[-.60,0,8.9],[0,-.45,10.05],[0,.54,10.7],[0,.72,6.45],[0,-.72,6.35]])
  groups=[4,2];predict=lambda q:np.maximum((A@q.reshape(-1,3).T)[:,:4].min(1),(A@q.reshape(-1,3).T)[:,4:].min(1));fit=least_squares(lambda q:predict(q)-z,P.ravel(),loss='soft_l1',f_scale=.1,max_nfev=1000);P=fit.x.reshape(-1,3)
 elif cp==1780:
  f=next(m for m in json.load(open(p/'roof-preliminary-candidates.json'))['models'] if m['type']=='gableY');P=np.array(f['planes']);P[:,2]-=B;groups=[2];predict=lambda q:(A@q.reshape(-1,3).T).min(1)
 elif cp==3911:
  keep=(z>3.1)&(y<3.75);P0=np.array([[0,.44,6.7],[0,-.91,8.9]]);fit=least_squares(lambda q:(A[keep]@q.reshape(2,3).T).min(1)-z[keep],P0.ravel(),loss='soft_l1',f_scale=.1,max_nfev=1000);P=fit.x.reshape(-1,3);groups=[2];predict=lambda q:(A@q.reshape(-1,3).T).min(1)
 else:
  keep=(y<4.0)&(z>3.5)&(z<10.5);P0=np.array([[0,.61,8.4],[0,-.60,8.2]]);fit=least_squares(lambda q:(A[keep]@q.reshape(2,3).T).min(1)-z[keep],P0.ravel(),loss='soft_l1',f_scale=.1,max_nfev=1000);ext=(y>4.1)&(z>2.8)&(z<5.5);lo=np.linalg.lstsq(A[ext],z[ext],rcond=None)[0];P=np.vstack([fit.x.reshape(2,3),lo]);mode='stepY';groups=[];params={'thresholdY':4.0};predict=lambda q:np.where(y>4.,(A@q.reshape(3,3).T)[:,2],(A@q.reshape(3,3).T)[:,:2].min(1))
 err=np.abs(predict(P.ravel())-z);print(cp,P,'all p50/p90/max',np.percentile(err,[50,90,100]));P[:,2]+=B
 raw={'zones':[dict(name='legal',ring=R.tolist(),planes=P.tolist(),mode=mode,groups=groups,**params)],'nativeSampleCount':len(z),'allRoofP90':float(np.quantile(err,.9)),'allRoofMax':float(max(err))};(p/'roof-fit-east.json').write_text(json.dumps(raw,indent=2))
