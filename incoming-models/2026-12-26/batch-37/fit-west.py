import json,numpy as np
from pathlib import Path
from scipy.optimize import least_squares
for cp in [3029,3003]:
 p=Path(str(cp));d=json.load(open(p/'axes-rotated.json'));S=np.array(json.load(open(p/'sampleQA.json')));B=d['terrain_pivot'];uv=S[:,:2]@np.array([d['u'],d['v']]).T;x,y=uv.T;z=S[:,2];A=np.c_[x,y,np.ones(len(x))];R=np.array(d['ring'][:-1])
 if cp==3029:
  P=np.array([next(t for t in json.load(open(p/'roof-preliminary-candidates.json'))['models'] if t['type']=='mono')['planes'][0]]);mode='maxminmulti';groups=[1];params={};pred=A@P[0]
 else:
  def fit(mask,q):
   return least_squares(lambda v:A[mask]@v-z[mask],q,loss='soft_l1',f_scale=.06,max_nfev=1000).x
  hi=fit(x>-.75,[-.135,0,B+6.49]);lo=fit(x<-1.65,[.16,0,B+5.6]);threshold=-1.095
  P=np.array([hi,hi,lo,lo]);mode='garageGable';groups=[2,2];params={'thresholdX':threshold};pred=np.where(x<threshold,A@lo,A@hi)
 err=np.abs(pred-z);raw={'zones':[dict(name='legal',ring=R.tolist(),planes=P.tolist(),mode=mode,groups=groups,**params)],'nativeSampleCount':len(z),'allRoofP90':float(np.quantile(err,.9)),'allRoofMax':float(max(err))};(p/'roof-fit-east.json').write_text(json.dumps(raw,indent=2));print(cp,np.round(P-np.array([0,0,B]),3).tolist(),np.quantile(err,[.5,.9,1]))
