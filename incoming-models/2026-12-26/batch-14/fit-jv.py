import json,numpy as np
from scipy.optimize import least_squares
from pathlib import Path
for cp in [3259,1784,1783]:
 p=Path(str(cp));d=json.load(open(p/'axes-rotated.json'));S=np.array(json.load(open(p/'sampleQA.json')));uv=S[:,:2]@np.array([d['u'],d['v']]).T;B=d['terrain_pivot'];x,y=uv.T;z=S[:,2]-B;A=np.c_[x,y,np.ones(len(x))];R=np.array(d['ring'][:-1])
 # 3259: continuous roof with main ridge north/south, cross-gable east and short hips toward north/south.
 if cp==3259:
  # main west/east slopes, main partial hip at both ends, east wing separate cross gable.
  P=np.array([[.80,0,9.3],[-.66,0,6.7],[0,-.52,10.3],[0,.65,11.3],[0,.60,7.05],[0,-.63,7.0]])
  def pred(q):
   v=A@q.reshape(-1,3).T;return np.maximum(v[:,:4].min(1),v[:,4:].min(1))
  keep=np.ones(len(z),bool)
  fit=least_squares(lambda q:pred(q)-z,P.ravel(),loss='soft_l1',f_scale=.1,max_nfev=1000);P=fit.x.reshape(-1,3);mode='maxminmulti';groups=[4,2];params={};
 elif cp==1784:
  # Ortho unequivocally shows one continuous gable, not an annex; DMP western fringe has gross height mismatches. Fit continuous ridge and both slopes from reliable central/ eastern points, do not invent step.
  keep=(z>4.1)&(x> -1.65)&(y<9.5)&(y>-9.5)
  P0=np.array([[.70,0,8.7],[-.92,0,8.7]])
  f=least_squares(lambda q:(A[keep]@q.reshape(2,3).T).min(1)-z[keep],P0.ravel(),loss='soft_l1',f_scale=.1,max_nfev=1000)
  P=f.x.reshape(2,3);P[0,0]=max(.65,min(.95,P[0,0]));mode='maxminmulti';groups=[2];params={};pred=lambda q:(A@q.reshape(2,3).T).min(1)

 else:
  # DMP shows continuously sloping upper roof; 2023 panorama confirms cladding but does not prove roof division. Keep plane and mark both upper mass/roof subdivisions not verified.
  keep=(z>5)&(z<11);P=np.array([np.linalg.lstsq(A[keep],z[keep],rcond=None)[0]]);mode='maxminmulti';groups=[1];params={};pred=lambda q:A@q.reshape(1,3).T[:,0]
 err=np.abs(pred(P.ravel())-z);print(cp,P,'all p50/p90/max',np.percentile(err,[50,90,100]),'fit inlier',np.mean(err<.35))
 P[:,2]+=B
 # external source truth and numeric constraints intentionally separate
 raw={'zones':[dict(name='legal',ring=R.tolist(),planes=P.tolist(),mode=mode,groups=groups,**params)],'nativeSampleCount':len(z),'allRoofP90':float(np.quantile(err,.9)),'allRoofMax':float(max(err))}
 (p/'roof-fit-east.json').write_text(json.dumps(raw,indent=2))
