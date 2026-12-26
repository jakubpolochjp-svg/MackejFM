import json,numpy as np
from pathlib import Path
from scipy.optimize import least_squares
CPS=[2111,2112,2113,2337,2115,2355]
for cp in CPS:
 p=Path(str(cp));d=json.loads((p/'axes-rotated.json').read_text());S=np.array(json.loads((p/'sampleQA.json').read_text()));B=d['terrain_pivot'];uv=S[:,:2]@np.array([d['u'],d['v']]).T;x,y=uv.T;z=S[:,2]-B;A=np.c_[x,y,np.ones(len(x))];R=np.array(d['ring'][:-1]);mode='maxminmulti';params={}
 def gable(mask,ridge=10,center=0):
  a=A[mask];v=z[mask];return least_squares(lambda q:(a@q.reshape(-1,3).T).min(1)-v,np.array([[1.,0,ridge-center],[-1.,0,ridge+center]]).ravel(),loss='soft_l1',f_scale=.1,max_nfev=1000).x.reshape(-1,3)
 def mono(mask):
  return least_squares(lambda q:A[mask]@q-z[mask],np.linalg.lstsq(A[mask],z[mask],rcond=None)[0],loss='soft_l1',f_scale=.1).x
 if cp==2111:
  base=gable((y<-2.4)|(y>3.1),ridge=10.6)
  P=np.vstack([base,[[-.12,.01,8.6],[0,4.0,14.4],[0,-4,18.3],[4,0,4.8]]]);groups=[2,4]
 elif cp==2112:
  base=np.array([[1.18,0,10.1],[-1.15,0,11.2]])
  P=np.vstack([base,[[0,1.3,10.8],[0,-1.55,11.9],[.05,0,10.5]],mono((x<-4.25)&(y>1.4))]);groups=[2,3];mode='annexX';params={'thresholdX':-4.02,'thresholdY':1.43}
 elif cp==2113:
  base=gable((y<-2.65)&(z>3),ridge=9.4,center=.45)
  P=np.vstack([base,[[-.14,.02,9.1],[0,3.8,14.4],[0,-4.0,20.8],[4,0,4.7]],mono(y>4.8)]);groups=[2,4];mode='annexY';params={'thresholdY':4.18}
 elif cp==2337:
  base=gable(((y<-5.8)|(y>1.8)&(y<3.6))&(z>4.9),ridge=10.3,center=-.3)
  P=np.vstack([base,[[.13,0,8.75],[0,3.0,26.8],[0,-3.0,15.8],[-3,0,6.6]], [[-.08,.00,9.30],[0,4,22.0],[0,-4,2.1],[3,0,5.5]],mono(y>5.2)]);groups=[2,4,4];mode='annexY';params={'thresholdY':4.2}
 elif cp==2115:
  base=np.array([[1.10,0,10.75],[-1.05,0,10.60]])
  P=np.vstack([base,[[0,2.1,14.4],[0,-1.15,7.1],[.05,0,10.1],[3,0,5.5]]]);groups=[2,4]
 elif cp==2355:
  base=np.array([[1.08,0,10.15],[-1.08,0,11.28]])
  P=np.vstack([base,[[0,1.35,10.5],[0,-1.4,11.75],[.0,0,10.4]],mono((x<-4.5)&(y>1.65))]);groups=[2,3];mode='annexX';params={'thresholdX':-4.31,'thresholdY':1.62}
 def pred(q):
  vals=A@q.reshape(-1,3).T;i=0;vv=[]
  for n in groups:vv.append(vals[:,i:i+n].min(1));i+=n
  a=np.stack(vv,1).max(1)
  if mode=='annexX':a=np.where((x<params['thresholdX'])&(y>params['thresholdY']),vals[:,-1],a)
  if mode=='annexY':a=np.where(y>params['thresholdY'],vals[:,-1],a)
  return a
 # Constrain primary gable pitch, dormer transitions and architecture, never optimize slope into impossible inverted roof.
 lo=P-np.broadcast_to(np.array([.50,.50,2.0]),P.shape);hi=P+np.broadcast_to(np.array([.50,.50,2.0]),P.shape);lo[:2]=P[:2]-[.24,.15,1.2];hi[:2]=P[:2]+[.24,.15,1.2]
 if cp in (2112,2115,2355):lo[:2]=P[:2]-[.12,.06,.42];hi[:2]=P[:2]+[.12,.06,.42]
 P=least_squares(lambda q:pred(q)-z,P.ravel(),bounds=(lo.ravel(),hi.ravel()),loss='soft_l1',f_scale=.16,max_nfev=1200).x.reshape(-1,3)
 err=np.abs(pred(P.ravel())-z);print(cp,np.round(P,2),'P50/90/max',np.percentile(err,[50,90,100]));P[:,2]+=B
 raw={'zones':[dict(name='legal',ring=R.tolist(),planes=P.tolist(),mode=mode,groups=groups,**params)],'nativeSampleCount':len(z),'allRoofP90':float(np.quantile(err,.9)),'allRoofMax':float(max(err))};(p/'roof-fit-east.json').write_text(json.dumps(raw,indent=2))
