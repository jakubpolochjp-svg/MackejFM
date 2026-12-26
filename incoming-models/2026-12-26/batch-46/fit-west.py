import json,numpy as np
from pathlib import Path
from scipy.optimize import least_squares
for cp in [2855,2808,2879,2762]:
 p=Path(str(cp));D=json.load(open(p/'axes-rotated.json'));S=np.array(json.load(open(p/'sampleQA.json')));B=D['terrain_pivot'];uv=S[:,:2]@np.array([D['u'],D['v']]).T;x,y=uv.T;z=S[:,2];A=np.c_[x,y,np.ones(len(x))];R=np.array(D['ring'][:-1])
 def robust(mask,scale=.08):
  a=A[mask];v=z[mask];q=np.linalg.lstsq(a,v,rcond=None)[0];return least_squares(lambda q:a@q-v,q,loss='soft_l1',f_scale=scale,max_nfev=1000).x
 if cp==2855:
  P=np.array([robust((y<5.4)&(z>B+4.7)),robust((y>5.6)&(z<B+2.1))]);params={'thresholdY':5.57};mode='annexY';pred=np.where(y>params['thresholdY'],A@P[1],A@P[0]);groups=[1]
 else:
  masks={2808:z>B+5.8,2879:z>B+3.5,2762:z>B+6.9};P=np.array([robust(masks[cp])]);params={};mode='min';pred=A@P[0];groups=[1]
 err=np.abs(pred-z);raw={'zones':[dict(name='legal',ring=R.tolist(),planes=P.tolist(),mode=mode,groups=groups,**params)],'nativeSampleCount':len(z),'allRoofP90':float(np.quantile(err,.9)),'allRoofMax':float(max(err))};(p/'roof-fit-east.json').write_text(json.dumps(raw,indent=2));print(cp,np.round(P-[0,0,B],3).tolist(),np.quantile(err,[.5,.9,1]))
