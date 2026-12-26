import json,numpy as np
from pathlib import Path
from scipy.optimize import least_squares
for cp in [1856,1855,2743,1357]:
 p=Path(str(cp));d=json.load(open(p/'axes-rotated.json'));S=np.array(json.load(open(p/'sampleQA.json')));B=d['terrain_pivot'];uv=S[:,:2]@np.array([d['u'],d['v']]).T;x,y=uv.T;z=S[:,2]-B;A=np.c_[x,y,np.ones(len(x))];R=np.array(d['ring'][:-1]);mode='maxminmulti';params={}
 pre=json.load(open(p/'roof-preliminary-candidates.json'))['models']
 def mono(mask):
  return least_squares(lambda q:A[mask]@q-z[mask],np.linalg.lstsq(A[mask],z[mask],rcond=None)[0],loss='soft_l1',f_scale=.1).x
 if cp in (1856,1357):
  f=next(m for m in pre if m['type']=='gableX');P=np.array(f['planes']);P[:,2]-=B;groups=[2]
 elif cp==1855:
  # Gable with low prolonged left slope and raised right shallow roof, as seen from both street angles.
  P=np.array([[2.5,0,10.45],[-1.0,0,10.05],[.015,.00,7.27],[5.,0,-.8],[.63,0,7.15],[-3.,0,4.]])
  P=np.vstack([P,[0.,.04,5.25]]);groups=[2,2,2];mode='annexYLow';params={'thresholdY':-4.81,'thresholdX2':2.23}
 elif cp==2743:
  # Source shows a broad low-pitch gable on the main volume, low entrance/garage roof west.
  P=np.array([[0,.55,11.86],[0,-.55,11.94],mono(x<-6.8)]);groups=[2];mode='annexX';params={'thresholdX':-6.40,'thresholdY':-100.}
 def pred(q):
  vals=A@q.reshape(-1,3).T;i=0;vv=[]
  for n in groups:vv.append(vals[:,i:i+n].min(1));i+=n
  a=np.stack(vv,1).max(1)
  if mode=='annexYLow':a=np.where((y<params['thresholdY'])&(x>params['thresholdX2']),vals[:,-1],a)
  if mode=='annexX':a=np.where((x<params['thresholdX'])&(y>params['thresholdY']),vals[:,-1],a)
  return a
 if cp in (1855,2743):
  lo=P-np.broadcast_to(np.array([.25,.25,1.0]),P.shape);hi=P+np.broadcast_to(np.array([.25,.25,1.0]),P.shape)
  if cp==1855:
   lo[-1]=P[-1]-[.1,.08,.28];hi[-1]=P[-1]+[.1,.08,.28]
  P=least_squares(lambda q:pred(q)-z,P.ravel(),bounds=(lo.ravel(),hi.ravel()),loss='soft_l1',f_scale=.12,max_nfev=1200).x.reshape(-1,3)
 err=np.abs(pred(P.ravel())-z);print(cp,np.round(P,2),'P50/90/max',np.percentile(err,[50,90,100]));P[:,2]+=B
 raw={'zones':[dict(name='legal',ring=R.tolist(),planes=P.tolist(),mode=mode,groups=groups,**params)],'nativeSampleCount':len(z),'allRoofP90':float(np.quantile(err,.9)),'allRoofMax':float(max(err))};(p/'roof-fit-east.json').write_text(json.dumps(raw,indent=2))
