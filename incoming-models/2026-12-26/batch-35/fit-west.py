import json,numpy as np
from pathlib import Path
from scipy.optimize import least_squares
for cp in [3488,3665]:
 p=Path(str(cp));d=json.load(open(p/'axes-rotated.json'));S=np.array(json.load(open(p/'sampleQA.json')));B=d['terrain_pivot'];uv=S[:,:2]@np.array([d['u'],d['v']]).T;x,y=uv.T;z=S[:,2];A=np.c_[x,y,np.ones(len(x))];R=np.array(d['ring'][:-1])
 pre=json.load(open(p/'roof-preliminary-candidates.json'))['models'];m=next(t for t in pre if t['type']=='gableY');P=np.array(m['planes']);mode='maxminmulti';params={};groups=[len(P)]
 def gable(mask,ridge,pitch):
  a=A[mask];v=z[mask];q=np.array([[0.,pitch,B+ridge],[0.,-pitch,B+ridge]])
  return least_squares(lambda q:(a@q.reshape(-1,3).T).min(1)-v,q.ravel(),loss='soft_l1',f_scale=.1).x.reshape(-1,3)
 if cp==3665:
  main=gable(x>-2.35,8.0,.65);low=gable(x<-4.0,5.6,.6);P=np.vstack([main,low]);mode='garageGable';params={'thresholdX':-2.52};groups=[2,2]
  pred=np.where(x<params['thresholdX'],(A@low.T).min(1),(A@main.T).min(1))
 else:pred=(A@P.T).min(1)
 err=np.abs(pred-z);raw={'zones':[dict(name='legal',ring=R.tolist(),planes=P.tolist(),mode=mode,groups=groups,**params)],'nativeSampleCount':len(z),'allRoofP90':float(np.quantile(err,.9)),'allRoofMax':float(max(err))};(p/'roof-fit-east.json').write_text(json.dumps(raw,indent=2));print(cp,np.round(P,2).tolist(),np.quantile(err,.9),max(err))
