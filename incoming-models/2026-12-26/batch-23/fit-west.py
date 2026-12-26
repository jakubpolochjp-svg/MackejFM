import json,numpy as np
from pathlib import Path
from scipy.optimize import least_squares
CPS=[2912,2368,2708,2686,2687]
for cp in CPS:
 p=Path(str(cp));d=json.loads((p/'axes-rotated.json').read_text());S=np.array(json.loads((p/'sampleQA.json').read_text()));B=d['terrain_pivot'];uv=S[:,:2]@np.array([d['u'],d['v']]).T;x,y=uv.T;z=S[:,2]-B;A=np.c_[x,y,np.ones(len(x))];R=np.array(d['ring'][:-1]);mode='maxminmulti';params={}
 def prelim(typ):
  f=next(m for m in json.loads((p/'roof-preliminary-candidates.json').read_text())['models'] if m['type']==typ);P=np.array(f['planes']);P[:,2]-=B;return P
 if cp in (2686,2687):P=np.array([[0,0,338.65-B]]);groups=[1]
 elif cp==2708:P=prelim('gableX');groups=[2]
 elif cp==2368:
  P=np.array([[0,.91,9.98],[0,-.60,9.90],[.90,0,10.05],[-.90,0,9.45],[0,.12,10.10],[.60,0,8.0],[-.60,0,8.0],[0,-.10,8.52]])
  groups=[2,3,3]
 elif cp==2912:
  def mono(mask):
   return least_squares(lambda q:A[mask]@q-z[mask],np.linalg.lstsq(A[mask],z[mask],rcond=None)[0],loss='soft_l1',f_scale=.1).x
  H=mono((y>1.7)&(x>-6.7)&(z>4.4));E=mono((x>2.)&(y<1.5));L=mono((x<.1)&(y<1.1))
  P=np.vstack([H,E,L]);groups=[1,1,1];mode='stepXY';params={'thresholdX':1.4,'thresholdY':1.45,'thresholdX2':-7.03}
 def pred(q):
  vals=A@q.reshape(-1,3).T;i=0;vv=[]
  if mode=='stepXY':return np.where((y>params['thresholdY'])&(x>params['thresholdX2']),vals[:,0],np.where(x>params['thresholdX'],vals[:,1],vals[:,2]))
  for n in groups:vv.append(vals[:,i:i+n].min(1));i+=n
  return np.stack(vv,1).max(1)
 if len(groups)>1 and mode=='maxminmulti':
  lo=np.tile([-1.5,-1.5,0],len(P));hi=np.tile([1.5,1.5,25],len(P))
  P=least_squares(lambda q:pred(q)-z,P.ravel(),bounds=(lo,hi),loss='soft_l1',f_scale=.1,max_nfev=1000).x.reshape(-1,3)
 err=np.abs(pred(P.ravel())-z);print(cp,np.round(P,2),'P50/90/max',np.percentile(err,[50,90,100]));P[:,2]+=B
 raw={'zones':[dict(name='legal',ring=R.tolist(),planes=P.tolist(),mode=mode,groups=groups,**params)],'nativeSampleCount':len(z),'allRoofP90':float(np.quantile(err,.9)),'allRoofMax':float(max(err))};(p/'roof-fit-east.json').write_text(json.dumps(raw,indent=2))
