import json,numpy as np
from pathlib import Path
from scipy.optimize import least_squares
for cp in [3889,2551,2976]:
 p=Path(str(cp));D=json.load(open(p/'axes-rotated.json'));S=np.array(json.load(open(p/'sampleQA.json')));B=D['terrain_pivot'];uv=S[:,:2]@np.array([D['u'],D['v']]).T;x,y=uv.T;z=S[:,2];A=np.c_[x,y,np.ones(len(x))];R=np.array(D['ring'][:-1])
 def robust(mask,scale=.08):
  a=A[mask];v=z[mask];q=np.linalg.lstsq(a,v,rcond=None)[0];return least_squares(lambda q:a@q-v,q,loss='soft_l1',f_scale=scale,max_nfev=1000).x
 def fitmin(P0,mask=None):
  mask=np.ones(len(z),bool) if mask is None else mask
  a=A[mask];v=z[mask];return least_squares(lambda p:(a@p.reshape(-1,3).T).min(1)-v,np.array(P0).ravel(),loss='soft_l1',f_scale=.1,max_nfev=3000).x.reshape(-1,3)
 if cp==3889:
  # Native asymmetric gable along u: low street eave and higher ridge.
  P=fitmin([[0,.5,B+9.4],[0,-.44,B+9.2]],z>B+5.9);params={};mode='min';pred=(A@P.T).min(1);groups=[2]
 elif cp==2551:
  # Low dark roof, ridge across main width; fit native shallow two-plane roof.
  P=fitmin([[0,.22,B+9.4],[0,-.31,B+9.15]],z>B+7.0);params={};mode='min';pred=(A@P.T).min(1);groups=[2]
  P2=fitmin([[0,.22,B+9.4],[0,-.31,B+9.15],[.17,0,B+9.85],[-.17,0,B+9.9]],z>B+7.0);p2=(A@P2.T).min(1);print('hip trial',np.round(P2-[0,0,B],3),np.quantile(abs(p2-z),[.5,.9,1]))
  if np.quantile(abs(p2-z),.9)+.06<np.quantile(abs(pred-z),.9):P=P2;pred=p2;groups=[4]
 else:
  # two confirmed low roofs with a native step on the western extension.
  P=np.array([robust((x>-6.7)&(z>B+4.9)),robust((x<-7.3)&(z>B+4.0))]);params={'thresholdX':-6.94};mode='stepXReverse';pred=np.where(x<params['thresholdX'],A@P[1],A@P[0]);groups=[1,1]
 err=np.abs(pred-z);raw={'zones':[dict(name='legal',ring=R.tolist(),planes=P.tolist(),mode=mode,groups=groups,**params)],'nativeSampleCount':len(z),'allRoofP90':float(np.quantile(err,.9)),'allRoofMax':float(max(err))};(p/'roof-fit-east.json').write_text(json.dumps(raw,indent=2));print(cp,np.round(P-[0,0,B],3).tolist(),np.quantile(err,[.5,.9,1]))
