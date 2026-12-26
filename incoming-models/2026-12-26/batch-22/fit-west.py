import json,numpy as np
from pathlib import Path
from scipy.optimize import least_squares
CPS=[3458,3448,3432,1787,3519,2910]
for cp in CPS:
 p=Path(str(cp));d=json.loads((p/'axes-rotated.json').read_text());S=np.array(json.loads((p/'sampleQA.json').read_text()));B=d['terrain_pivot'];uv=S[:,:2]@np.array([d['u'],d['v']]).T;x,y=uv.T;z=S[:,2]-B;A=np.c_[x,y,np.ones(len(x))];R=np.array(d['ring'][:-1]);mode='maxminmulti';params={}
 def prelim(typ):
  f=next(m for m in json.loads((p/'roof-preliminary-candidates.json').read_text())['models'] if m['type']==typ);P=np.array(f['planes']);P[:,2]-=B;return P
 if cp in (3458,3519,1787):P=prelim('gableX');groups=[2]
 elif cp==3432:P=prelim('hip');groups=[4]
 elif cp==3448:
  # steep half-hip gable, south visible in street; smaller rear section and polygonal east bay
  P=np.array([[.91,-.02,8.0],[-.86,-.04,8.12],[0,-.55,9.2],[0,.85,12.0],[.5,0,9.0],[-.3,0,7.2],[0,.62,8.1],[0,-.62,4.9]])
  groups=[4,4]
 elif cp==2910:
  # High pult on east, lower adjoining section to west, lower covered extension.
  def mono(mask):
   return least_squares(lambda q:A[mask]@q-z[mask],np.linalg.lstsq(A[mask],z[mask],rcond=None)[0],loss='soft_l1',f_scale=.1).x
  H=mono((x>1.3)&(z>4.5));M=mono((x<-.65)&(x>-6.2)&(z<4.8));L=mono((x<-6.6)&(z>1.8))
  P=np.vstack([H,M,L]);groups=[1,1,1];mode='stepTripleX';params={'thresholdX':.45,'thresholdX2':-6.43}
 def pred(q):
  vals=A@q.reshape(-1,3).T;i=0;vv=[]
  if mode=='stepTripleX':return np.where(x>params['thresholdX'],vals[:,0],np.where(x<params['thresholdX2'],vals[:,2],vals[:,1]))
  for n in groups:vv.append(vals[:,i:i+n].min(1));i+=n
  return np.stack(vv,1).max(1)
 if len(groups)>1 and mode=='maxminmulti':
  lo=np.tile([-1.5,-1.5,0],len(P));hi=np.tile([1.5,1.5,25],len(P))
  P=least_squares(lambda q:pred(q)-z,P.ravel(),bounds=(lo,hi),loss='soft_l1',f_scale=.1,max_nfev=1000).x.reshape(-1,3)
 err=np.abs(pred(P.ravel())-z);print(cp,np.round(P,2),'P50/90/max',np.percentile(err,[50,90,100]));P[:,2]+=B
 raw={'zones':[dict(name='legal',ring=R.tolist(),planes=P.tolist(),mode=mode,groups=groups,**params)],'nativeSampleCount':len(z),'allRoofP90':float(np.quantile(err,.9)),'allRoofMax':float(max(err))};(p/'roof-fit-east.json').write_text(json.dumps(raw,indent=2))
