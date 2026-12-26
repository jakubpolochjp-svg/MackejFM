import json,numpy as np
from pathlib import Path
from scipy.optimize import least_squares
for cp in [2859,2814,2136]:
 p=Path(str(cp));D=json.load(open(p/'axes-rotated.json'));S=np.array(json.load(open(p/'sampleQA.json')));B=D['terrain_pivot'];uv=S[:,:2]@np.array([D['u'],D['v']]).T;x,y=uv.T;z=S[:,2];A=np.c_[x,y,np.ones(len(x))];R=np.array(D['ring'][:-1])
 def robust(mask,scale=.08):
  a=A[mask];v=z[mask];q=np.linalg.lstsq(a,v,rcond=None)[0];return least_squares(lambda q:a@q-v,q,loss='soft_l1',f_scale=scale,max_nfev=1000).x
 def fitmin(P0,mask):
  a=A[mask];v=z[mask];return least_squares(lambda p:(a@p.reshape(-1,3).T).min(1)-v,np.array(P0).ravel(),loss='soft_l1',f_scale=.1,max_nfev=3000).x.reshape(-1,3)
 if cp==2859:
  P=np.array([robust((x>-3.94)&(z>B+7.5)),robust((x<-4.4)&(y>1.4)&(z>B+4.0)&(z<B+5.4))]);params={'thresholdX':-4.03,'thresholdY':1.20};mode='annexX';pred=np.where((x<params['thresholdX'])&(y>params['thresholdY']),A@P[1],A@P[0]);groups=[1]
 elif cp==2814:
  P=fitmin([[0,.55,B+9.75],[0,-.32,B+8.94]],z>B+5.9);params={};mode='min';pred=(A@P.T).min(1);groups=[2]
 else:
  P=fitmin([[.12,0,B+5.05],[-.10,0,B+5.16]],z>B+4.4);params={};mode='min';pred=(A@P.T).min(1);groups=[2]
 err=np.abs(pred-z);raw={'zones':[dict(name='legal',ring=R.tolist(),planes=P.tolist(),mode=mode,groups=groups,**params)],'nativeSampleCount':len(z),'allRoofP90':float(np.quantile(err,.9)),'allRoofMax':float(max(err))};(p/'roof-fit-east.json').write_text(json.dumps(raw,indent=2));print(cp,np.round(P-[0,0,B],3).tolist(),np.quantile(err,[.5,.9,1]))
