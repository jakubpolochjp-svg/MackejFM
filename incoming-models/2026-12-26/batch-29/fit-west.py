import json,numpy as np
from pathlib import Path
for cp in [2843,2819,2729,'SO50451588']:
 p=Path(str(cp));d=json.load(open(p/'axes-rotated.json'));S=np.array(json.load(open(p/'sampleQA.json')));B=d['terrain_pivot'];uv=S[:,:2]@np.array([d['u'],d['v']]).T;x,y=uv.T;z=S[:,2];A=np.c_[x,y,np.ones(len(x))];R=np.array(d['ring'][:-1])
 pre=json.load(open(p/'roof-preliminary-candidates.json'))['models'];m=next(t for t in pre if t['type']=='gableX');P=np.array(m['planes'])
 if cp=='SO50451588':
  from scipy.optimize import least_squares
  start=np.vstack([P,[[.68,0,B+9.0],[-.65,0,B+9.0]]]);lo=start-np.array([.18,.12,.32]);hi=start+np.array([.18,.12,.32]);P=least_squares(lambda q:(A@q.reshape(-1,3).T).min(1)-z,start.ravel(),bounds=(lo.ravel(),hi.ravel()),loss='soft_l1',f_scale=.1).x.reshape(-1,3)
 err=np.abs((A@P.T).min(1)-z)
 raw={'zones':[dict(name='legal',ring=R.tolist(),planes=P.tolist(),mode='maxminmulti',groups=[len(P)])],'nativeSampleCount':len(z),'allRoofP90':float(np.quantile(err,.9)),'allRoofMax':float(max(err))};(p/'roof-fit-east.json').write_text(json.dumps(raw,indent=2));print(cp,np.quantile(err,.9),max(err))
