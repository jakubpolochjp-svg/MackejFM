import json,numpy as np
from scipy.optimize import least_squares
from pathlib import Path
CPS=[3717,3738,3212,3437,1822,7,3873,1821]
for cp in CPS:
 p=Path(str(cp));d=json.load(open(p/'axes-rotated.json'));S=np.array(json.load(open(p/'sampleQA.json')));uv=S[:,:2]@np.array([d['u'],d['v']]).T;B=d['terrain_pivot'];x,y=uv.T;z=S[:,2]-B;A=np.c_[x,y,np.ones(len(x))];R=np.array(d['ring'][:-1]);params={};mode='maxminmulti'
 def prelim(typ):
  f=next(m for m in json.load(open(p/'roof-preliminary-candidates.json'))['models'] if m['type']==typ);P=np.array(f['planes']);P[:,2]-=B;return P
 def fit2(P,mask=np.ones(len(z),bool)):
  return least_squares(lambda q:(A[mask]@q.reshape(-1,3).T).min(1)-z[mask],P.ravel(),loss='soft_l1',f_scale=.1,max_nfev=1000).x.reshape(-1,3)
 if cp==3717:
  # Source proves the western low valba and eastern taller gable. Fit both using sides of the legal seam.
  sep=-1.38;main=x>sep+.25;low=x<sep-.25
  high=fit2(np.array([[0,.55,8.4],[0,-.55,7.2]]),main)
  lowp=fit2(np.array([[.2,0,5.2],[-.2,0,3.8],[0,.2,5.5],[0,-.2,5.4]]),low)
  P=np.vstack([high,lowp]);mode='stepXMulti';groups=[2,4];params={'thresholdX':sep,'thresholdY':-6.22,'thresholdYHigh':3.94,'thresholdX2':-.93}
 elif cp==3738:P=fit2(prelim('gableY'));groups=[2]
 elif cp==3212:
  P=fit2(np.array([[0,.50,7.11],[0,-.54,5.79]]));groups=[2]
 elif cp==3437:
  P=np.array([[.87,0,8.92],[-.81,0,7.59],[0,.66,9.5],[0,-.56,9.8],[.66,0,6.8],[-.66,0,9.8],[0,.59,8.7],[0,-.59,8.1]])
  groups=[4,4]
 elif cp==1822:
  P=np.array([[.63,0,6.6],[-.83,0,7.8],[.32,.08,4.2],[-.30,-.10,4.0],[.52,0,6.0],[-.8,0,7.8],[0,-.43,6.3]])
  groups=[2,2,3]
 elif cp==7:P=fit2(np.array([[0,.88,12.05],[0,-.36,8.85]]));groups=[2]
 elif cp==3873:P=fit2(np.array([[.54,0,6.34],[-.64,0,9.53]]));groups=[2]
 elif cp==1821:
  P=fit2(np.array([[.74,-.02,8.05],[-.70,.02,7.39],[0,.35,10.3],[0,-.35,10.4]]));groups=[4]
 def predict(q):
  vals=A@q.reshape(-1,3).T
  if mode=='stepXMulti':return np.where((x>params['thresholdX'])&((x>params['thresholdX2'])|((y>params['thresholdY'])&(y<params['thresholdYHigh']))),vals[:,:2].min(1),vals[:,2:].min(1))
  i=0;vv=[]
  for n in groups:vv.append(vals[:,i:i+n].min(1));i+=n
  return np.stack(vv,1).max(1)
 if len(groups)>1 and cp!=3717:
  lower=np.tile([-1.65,-1.65,0],len(P));upper=np.tile([1.65,1.65,25],len(P));fit=least_squares(lambda q:predict(q)-z,P.ravel(),bounds=(lower,upper),loss='soft_l1',f_scale=.11,max_nfev=1600);P=fit.x.reshape(-1,3)
 err=np.abs(predict(P.ravel())-z);print(cp,np.round(P,3),'all p50/p90/max',np.percentile(err,[50,90,100]));P[:,2]+=B
 raw={'zones':[dict(name='legal',ring=R.tolist(),planes=P.tolist(),mode=mode,groups=groups,**params)],'nativeSampleCount':len(z),'allRoofP90':float(np.quantile(err,.9)),'allRoofMax':float(max(err))};(p/'roof-fit-east.json').write_text(json.dumps(raw,indent=2))
