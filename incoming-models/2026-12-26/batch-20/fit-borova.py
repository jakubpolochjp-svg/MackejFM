import json,numpy as np
from pathlib import Path
from scipy.optimize import least_squares
CPS=[3494,3775,3645,3686,3939,3730,3786,3765,3909,2500,3580,3426]
for cp in CPS:
 p=Path(str(cp));d=json.loads((p/'axes-rotated.json').read_text());S=np.array(json.loads((p/'sampleQA.json').read_text()));B=d['terrain_pivot'];uv=S[:,:2]@np.array([d['u'],d['v']]).T;x,y=uv.T;z=S[:,2]-B;A=np.c_[x,y,np.ones(len(x))];R=np.array(d['ring'][:-1]);params={};mode='maxminmulti'
 def prelim(typ):
  f=next(m for m in json.loads((p/'roof-preliminary-candidates.json').read_text())['models'] if m['type']==typ);P=np.array(f['planes']);P[:,2]-=B;return P
 def fit(P,mask=np.ones(len(z),bool)):
  return least_squares(lambda q:(A[mask]@q.reshape(-1,3).T).min(1)-z[mask],P.ravel(),loss='soft_l1',f_scale=.1,max_nfev=1000).x.reshape(-1,3)
 if cp in (3775,3786):P=prelim('hip');groups=[4]
 elif cp==3426:P=prelim('gableX');groups=[2]
 elif cp==3939:P=fit(np.array([[0,0,float(np.median(z))]]));groups=[1]
 elif cp==3494:
  # Source shows a low garage toward west and higher main cross roof. Low and high zones modeled separately.
  P=np.array([[0,.55,8.6],[0,-.55,7.9],[.58,0,9.0],[-.60,0,11.0],[.40,0,6.1],[-.40,0,3.8],[0,.28,6.0],[0,-.28,6.2]])
  # Main roof as two nested gables; garage in western spine. Fit constrained piecewise, rather than invent a roof over low section.
  H=fit(P[:2],x>-2.0);L=fit(P[4:],x<-3.6);P=np.vstack([H,L]);groups=[2,4];mode='stepXMulti';params={'thresholdX':-2.0,'thresholdX2':-1.6,'thresholdY':-5.3,'thresholdYHigh':2.65}
 elif cp==3645:
  P=np.array([[.67,0,13.1],[-.67,0,4.8],[0,.62,10.15],[0,-.62,10.0],[.48,0,6.35],[-.48,0,14.4]])
  groups=[2,4] # cross-shaped roof ridge: two primary directional gables, additional end planes
 elif cp==3686:
  P=np.array([[.60,.03,7.64],[-.78,-.01,9.58],[-.06,.49,8.89],[-.18,-.42,7.67],[.42,0,8.0],[-.45,0,4.4],[0,.40,7.0],[0,-.40,8.8]])
  groups=[4,4]
 elif cp==3730:
  # Source-supported intersecting pult and low almost flat section, robust against vegetation.
  P=np.array([[0,.36,5.75],[.0,.03,4.5]])
  groups=[1,1]
 elif cp==3765:
  P=np.array([[.56,0,9.6],[-.62,0,9.9],[0,.67,10.48],[0,-.48,10.0],[.60,0,10.6],[-.60,0,8.9],[0,.52,8.0],[0,-.52,10.8]])
  groups=[4,4]
 elif cp==3909:
  # elevated main flat roof and lower side/terrace roofs; split using legal steps in UV.
  hi=(x<4.65)&(y>-3.50);low=~hi
  H=fit(np.array([[0,0,7.1]]),hi);L=fit(np.array([[0,0,3.95]]),low);P=np.vstack([H,L]);groups=[1,1];mode='flatSteps';params={'thresholdX':4.62,'thresholdY':-3.54}
 elif cp==2500:
  P=np.array([[.35,0,11.0],[-.35,0,12.0],[0,.08,10.9],[0,-.08,11.0]])
  groups=[4]
 elif cp==3580:
  P=np.array([[.48,0,7.3],[-.48,0,7.8],[0,.48,7.6],[0,-.50,6.80],[-.25,0,5.1],[.18,0,6.70],[0,.33,6.70],[0,-.35,6.50]])
  groups=[4,4]
 def pred(q):
  vals=A@q.reshape(-1,3).T
  if mode=='stepXMulti':return np.where((x>params['thresholdX'])&((x>params['thresholdX2'])|((y>params['thresholdY'])&(y<params['thresholdYHigh']))),vals[:2].min(1) if False else vals[:,:2].min(1),vals[:,2:].min(1))
  if mode=='flatSteps':return np.where((x<params['thresholdX'])&(y>params['thresholdY']),vals[:,0],vals[:,1])
  i=0;vv=[]
  for n in groups:vv.append(vals[:,i:i+n].min(1));i+=n
  return np.stack(vv,1).max(1)
 if len(groups)>1 and mode=='maxminmulti':
  lo=np.tile([-1.5,-1.5,0],len(P));hi=np.tile([1.5,1.5,25],len(P));f=least_squares(lambda q:pred(q)-z,P.ravel(),bounds=(lo,hi),loss='soft_l1',f_scale=.13,max_nfev=1400);P=f.x.reshape(-1,3)
 err=np.abs(pred(P.ravel())-z);print(cp,np.round(P,2),'P50/90/max',np.percentile(err,[50,90,100]));P[:,2]+=B
 raw={'zones':[dict(name='legal',ring=R.tolist(),planes=P.tolist(),mode=mode,groups=groups,**params)],'nativeSampleCount':len(z),'allRoofP90':float(np.quantile(err,.9)),'allRoofMax':float(max(err))};(p/'roof-fit-east.json').write_text(json.dumps(raw,indent=2))
