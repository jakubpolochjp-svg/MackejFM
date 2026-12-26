import json,numpy as np
from scipy.optimize import least_squares
from pathlib import Path
for cp in [3495,3427,3304,3497,1819,3254,1818,2521]:
 p=Path(str(cp));d=json.load(open(p/'axes-rotated.json'));S=np.array(json.load(open(p/'sampleQA.json')));uv=S[:,:2]@np.array([d['u'],d['v']]).T;B=d['terrain_pivot'];x,y=uv.T;z=S[:,2]-B;A=np.c_[x,y,np.ones(len(x))];R=np.array(d['ring'][:-1]);params={};mode='maxminmulti'
 def prelim(typ):
  f=next(m for m in json.load(open(p/'roof-preliminary-candidates.json'))['models'] if m['type']==typ);P=np.array(f['planes']);P[:,2]-=B;return P
 if cp==3495:
  P=np.array([[0,.87,11.0],[0,-.87,5.55],[.79,0,6.85],[-.81,0,6.25],[0,.60,6.75],[1.10,0,7.15],[-1.10,0,7.55],[0,.64,11.3],[0,-.16,6.9]])
  groups=[2,3,4]
 elif cp==3427:
  P=np.array([[.80,0,9.25],[-.80,0,5.90],[0,.58,9.3],[0,-.58,8.0],[.59,0,5.3],[-.59,0,10.0],[0,.68,6.1],[0,-.68,8.1]]);groups=[4,4]
 elif cp==3304:
  P=np.array([[.78,0,7.9],[-.78,0,7.8],[0,-.59,8.6],[0,.25,9.55],[.79,0,5.9],[-.79,0,6.2],[0,.58,7.0]]);groups=[4,3]
 elif cp==3497:
  P=np.array([[.73,0,10.6],[-.73,0,5.95],[0,.57,7.4],[0,-.61,7.65],[-.25,0,9.35]]);groups=[2,3]
 elif cp==1819:P=prelim('gableX');groups=[2]
 elif cp==3254:
  P=np.vstack([prelim('gableX'),[[.75,0,7.65],[-1.1,0,9.0],[0,.6,6.3]]]);groups=[2,3]
 elif cp==1818:
  keep=(x<5.9)&(z>3.5);P=prelim('gableY');f=least_squares(lambda q:(A[keep]@q.reshape(2,3).T).min(1)-z[keep],P.ravel(),loss='soft_l1',f_scale=.1,max_nfev=1000);P=f.x.reshape(2,3)
  # Official near-ground returns in the eastern projection: use distinct low neutral mass, not invented high roof; height unresolved from the road.
  ext=(x>6.25)&(z<2.8);lo=np.linalg.lstsq(A[ext],z[ext],rcond=None)[0];lo[2]=max(lo[2],.80);P=np.vstack([P,lo]);mode='stepXHigh';groups=[];params={'thresholdX':6.05}
 else:
  P=np.array([[.69,.13,9.1],[-.19,.71,9.54],[-.11,-.80,9.28]]);groups=[3]
 def predict(q):
  vals=A@q.reshape(-1,3).T
  if mode=='stepXHigh':return np.where(x>params['thresholdX'],vals[:,2],vals[:,:2].min(1))
  i=0;vv=[]
  for n in groups:vv.append(vals[:,i:i+n].min(1));i+=n
  return np.stack(vv,1).max(1)
 if len(groups)>1:
  lower=np.tile([-1.65,-1.65,0],len(P));upper=np.tile([1.65,1.65,25],len(P));fit=least_squares(lambda q:predict(q)-z,P.ravel(),bounds=(lower,upper),loss='soft_l1',f_scale=.11,max_nfev=1200);P=fit.x.reshape(-1,3)
 if cp==2521:
  fit=least_squares(lambda q:predict(q)-z,P.ravel(),loss='soft_l1',f_scale=.1,max_nfev=1000);P=fit.x.reshape(-1,3)
 err=np.abs(predict(P.ravel())-z);print(cp,np.round(P,3),'all p50/p90/max',np.percentile(err,[50,90,100]));P[:,2]+=B
 raw={'zones':[dict(name='legal',ring=R.tolist(),planes=P.tolist(),mode=mode,groups=groups,**params)],'nativeSampleCount':len(z),'allRoofP90':float(np.quantile(err,.9)),'allRoofMax':float(max(err))};(p/'roof-fit-east.json').write_text(json.dumps(raw,indent=2))
