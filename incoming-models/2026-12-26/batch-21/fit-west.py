import json,numpy as np
from pathlib import Path
from scipy.optimize import least_squares
CPS=[3464,3480,3282,3521,'SO40329739',2481]
for cp in CPS:
 p=Path(str(cp));d=json.loads((p/'axes-rotated.json').read_text());S=np.array(json.loads((p/'sampleQA.json').read_text()));B=d['terrain_pivot'];uv=S[:,:2]@np.array([d['u'],d['v']]).T;x,y=uv.T;z=S[:,2]-B;A=np.c_[x,y,np.ones(len(x))];R=np.array(d['ring'][:-1]);mode='maxminmulti'
 def prelim(typ):
  f=next(m for m in json.loads((p/'roof-preliminary-candidates.json').read_text())['models'] if m['type']==typ);P=np.array(f['planes']);P[:,2]-=B;return P
 if cp in (3480,'SO40329739'):P=prelim('gableX');groups=[2]
 elif cp==3521:P=prelim('hip');groups=[4]
 elif cp==3464:
  # Source roof: main steep ridge along u; partial west-end slope and smaller south-facing hip.
  P=np.array([[0,.80,9.9],[0,-.96,10.15],[.78,0,13.2],[.98,0,8.0],[-.98,0,7.2],[0,.90,10.85],[0,-.20,7.5]])
  groups=[3,4]
 elif cp==3282:
  # Main broad gabled ridge with half hips; perpendicular north wing with smaller roof.
  P=np.array([[0,.72,9.15],[0,-.62,7.8],[.8,0,12.5],[-.83,0,11.8],[.72,0,5.7],[-.7,0,9.8],[0,-.55,9.2],[0,.62,5.0]])
  groups=[4,4]
 elif cp==2481:
  # Main north-south gable and east-facing cross gable (observed), no full hip.
  P=np.array([[.91,0,9.48],[-.87,0,10.30],[0,.95,7.55],[0,-.95,9.8],[.8,0,8.0]])
  groups=[2,3]
 def pred(q):
  vals=A@q.reshape(-1,3).T;i=0;vv=[]
  for n in groups:vv.append(vals[:,i:i+n].min(1));i+=n
  return np.stack(vv,1).max(1)
 if len(groups)>1:
  lo=np.tile([-1.5,-1.5,0],len(P));hi=np.tile([1.5,1.5,25],len(P))
  P=least_squares(lambda q:pred(q)-z,P.ravel(),bounds=(lo,hi),loss='soft_l1',f_scale=.1,max_nfev=1000).x.reshape(-1,3)
 err=np.abs(pred(P.ravel())-z);print(cp,np.round(P,2),'P50/90/max',np.percentile(err,[50,90,100]));P[:,2]+=B
 raw={'zones':[dict(name='legal',ring=R.tolist(),planes=P.tolist(),mode=mode,groups=groups)],'nativeSampleCount':len(z),'allRoofP90':float(np.quantile(err,.9)),'allRoofMax':float(max(err))};(p/'roof-fit-east.json').write_text(json.dumps(raw,indent=2))
