import json,numpy as np
from pathlib import Path
from scipy.optimize import least_squares
for cp in [2828,2724,2817]:
 p=Path(str(cp));D=json.load(open(p/'axes-rotated.json'));S=np.array(json.load(open(p/'sampleQA.json')));B=D['terrain_pivot'];uv=S[:,:2]@np.array([D['u'],D['v']]).T;x,y=uv.T;z=S[:,2];A=np.c_[x,y,np.ones(len(x))];R=np.array(D['ring'][:-1])
 def robust(mask,scale=.08):
  a=A[mask];v=z[mask];q=np.linalg.lstsq(a,v,rcond=None)[0];return least_squares(lambda q:a@q-v,q,loss='soft_l1',f_scale=scale,max_nfev=1000).x
 if cp==2828:
  # two genuine flat roof elevations: main 2NP and lower rear wing.
  P=np.array([robust(x<1.25),robust(x>2.65)]);params={'thresholdX':1.72};mode='stepXPair';pred=np.where(x<1.72,A@P[0],A@P[1]);groups=[1,1]
 elif cp==2724:
  # main body, east low rear wing and sloped porch roof/podium in constrained legal footprint.
  P=np.array([robust((x>-6.55)&(x<5.15)),robust(x>5.9),np.array([.02,.04,B+3.20])]);params={'thresholdX':-6.64,'thresholdX2':5.65};mode='stepXTriple';pred=np.where(x<-6.64,A@P[2],np.where(x>5.65,A@P[1],A@P[0]));groups=[1,1,1]
 else:
  P=np.array([robust(z>B+5.6)]);mode='min';params={};groups=[1];pred=A@P[0]
 err=np.abs(pred-z);raw={'zones':[dict(name='legal',ring=R.tolist(),planes=P.tolist(),mode=mode,groups=groups,**params)],'nativeSampleCount':len(z),'allRoofP90':float(np.quantile(err,.9)),'allRoofMax':float(max(err))};(p/'roof-fit-east.json').write_text(json.dumps(raw,indent=2));print(cp,np.round(P-[0,0,B],3).tolist(),np.quantile(err,[.5,.9,1]))
