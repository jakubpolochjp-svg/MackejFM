import json,numpy as np
from pathlib import Path
from scipy.optimize import least_squares
for cp in [2696,2718,2695,2787]:
 p=Path(str(cp));d=json.load(open(p/'axes-rotated.json'));S=np.array(json.load(open(p/'sampleQA.json')));B=d['terrain_pivot'];uv=S[:,:2]@np.array([d['u'],d['v']]).T;x,y=uv.T;z=S[:,2];A=np.c_[x,y,np.ones(len(x))];R=np.array(d['ring'][:-1])
 pre=json.load(open(p/'roof-preliminary-candidates.json'))['models'];m=next(t for t in pre if t['type']=='mono');P=np.array(m['planes']);mode='maxminmulti';params={};groups=[len(P)]
 def robust(mask):
  a=A[mask];v=z[mask];q=np.linalg.lstsq(a,v,rcond=None)[0];return least_squares(lambda q:a@q-v,q,loss='soft_l1',f_scale=.1).x
 if cp==2695:
  main=robust(x>-3.1)
  south=robust((x<-3.3)&(y<.05))
  north=robust((x<-3.3)&(y>.6))
  P=np.array([main,south,north]);mode='westTwo';params={'thresholdX':-3.25,'thresholdY':.50};groups=[1,1,1]
  pred=np.where(x>=params['thresholdX'],A@main,np.where(y<params['thresholdY'],A@south,A@north))
 else:pred=(A@P.T).min(1)
 err=np.abs(pred-z);raw={'zones':[dict(name='legal',ring=R.tolist(),planes=P.tolist(),mode=mode,groups=groups,**params)],'nativeSampleCount':len(z),'allRoofP90':float(np.quantile(err,.9)),'allRoofMax':float(max(err))};(p/'roof-fit-east.json').write_text(json.dumps(raw,indent=2));print(cp,np.round(P,2).tolist(),np.quantile(err,.9),max(err))
