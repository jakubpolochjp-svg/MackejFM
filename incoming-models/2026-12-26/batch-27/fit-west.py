import json,numpy as np
from pathlib import Path
from scipy.optimize import least_squares
CPS=[2116, 2117, 2149, 2118, 2550, 2497]
for cp in CPS:
 p=Path(str(cp));d=json.loads((p/'axes-rotated.json').read_text());S=np.array(json.loads((p/'sampleQA.json').read_text()));B=d['terrain_pivot'];uv=S[:,:2]@np.array([d['u'],d['v']]).T;x,y=uv.T;z=S[:,2]-B;A=np.c_[x,y,np.ones(len(x))];R=np.array(d['ring'][:-1]);mode='maxminmulti';params={}
 def gable(mask,ridge=10,center=0):
  a=A[mask];v=z[mask];return least_squares(lambda q:(a@q.reshape(-1,3).T).min(1)-v,np.array([[1.,0,ridge-center],[-1.,0,ridge+center]]).ravel(),loss='soft_l1',f_scale=.1,max_nfev=1000).x.reshape(-1,3)
 def mono(mask):
  return least_squares(lambda q:A[mask]@q-z[mask],np.linalg.lstsq(A[mask],z[mask],rcond=None)[0],loss='soft_l1',f_scale=.1).x
 if cp==2116:
  base=np.array([[1.05,0,9.25],[-1.05,0,10.5]])
  P=np.vstack([base,[[0,1.05,9.4],[0,-1.1,10.7],[.02,0,9.8],[3.5,0,4.0]],mono((x<-4.3)&(y>1.35))]);groups=[2,4];mode='annexX';params={'thresholdX':-4.11,'thresholdY':1.32}
 elif cp==2117:
  base=np.array([[1.04,0,10.1],[-1.03,0,10.0]])
  P=np.vstack([base,[[0,1.0,12.4],[0,-1.1,7.6],[.05,0,10.0],[3.2,0,4.7]],mono(y>7.0)]);groups=[2,4];mode='annexY';params={'thresholdY':6.53}
 elif cp==2149:
  base=np.array([[1.05,0,9.4],[-1.04,0,10.8]])
  P=np.vstack([base,[[0,1.1,9.5],[0,-1.1,11.1],[.02,.0,9.9],[3.5,0,4.4]],mono((x<-4.55)&(y>-.5))]);groups=[2,4];mode='annexX';params={'thresholdX':-4.20,'thresholdY':-.50}
 elif cp==2118:
  base=np.array([[1.15,0,10.6],[-1.10,0,11.3]])
  P=np.vstack([base,[[0,1.05,9.6],[0,-1.0,12.1],[.02,.0,10.8],[3.5,0,5.0]],mono((x<-4.6)&(y>1.25))]);groups=[2,4];mode='annexX';params={'thresholdX':-4.25,'thresholdY':1.21}
 elif cp==2550:
  base=np.array([[1.12,0,10.8],[-1.05,0,12.15]])
  P=np.vstack([base,[[.02,.02,10.10],[0,3.8,16.3],[-3.0,0,7.2]],[[.03,.02,7.45],[0,4.0,17.1],[0,-4.0,23.2],[3.6,0,-5.7]]]);groups=[2,3,4]
 elif cp==2497:
  f=next(m for m in json.loads((p/'roof-preliminary-candidates.json').read_text())['models'] if m['type']=='hip');P=np.array(f['planes']);P[:,2]-=B;groups=[4]
 def pred(q):
  vals=A@q.reshape(-1,3).T;i=0;vv=[]
  for n in groups:vv.append(vals[:,i:i+n].min(1));i+=n
  a=np.stack(vv,1).max(1)
  if mode=='annexX':a=np.where((x<params['thresholdX'])&(y>params['thresholdY']),vals[:,-1],a)
  if mode=='annexY':a=np.where(y>params['thresholdY'],vals[:,-1],a)
  return a
 # Constrain primary gable pitch, dormer transitions and architecture, never optimize slope into impossible inverted roof.
 lo=P-np.broadcast_to(np.array([.50,.50,2.0]),P.shape);hi=P+np.broadcast_to(np.array([.50,.50,2.0]),P.shape);lo[:2]=P[:2]-[.24,.15,1.2];hi[:2]=P[:2]+[.24,.15,1.2]
 if cp!=2497:lo[:2]=P[:2]-[.12,.06,.42];hi[:2]=P[:2]+[.12,.06,.42]
 if cp!=2497:P=least_squares(lambda q:pred(q)-z,P.ravel(),bounds=(lo.ravel(),hi.ravel()),loss='soft_l1',f_scale=.16,max_nfev=1200).x.reshape(-1,3)
 err=np.abs(pred(P.ravel())-z);print(cp,np.round(P,2),'P50/90/max',np.percentile(err,[50,90,100]));P[:,2]+=B
 raw={'zones':[dict(name='legal',ring=R.tolist(),planes=P.tolist(),mode=mode,groups=groups,**params)],'nativeSampleCount':len(z),'allRoofP90':float(np.quantile(err,.9)),'allRoofMax':float(max(err))};(p/'roof-fit-east.json').write_text(json.dumps(raw,indent=2))
