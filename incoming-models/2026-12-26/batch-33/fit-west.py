import json,numpy as np
from pathlib import Path
from scipy.optimize import least_squares
cp=3902;p=Path(str(cp));d=json.load(open(p/'axes-rotated.json'));S=np.array(json.load(open(p/'sampleQA.json')));B=d['terrain_pivot'];uv=S[:,:2]@np.array([d['u'],d['v']]).T;x,y=uv.T;z=S[:,2];A=np.c_[x,y,np.ones(len(x))];R=np.array(d['ring'][:-1])
params={'thresholdX':-3.20,'thresholdX2':1.26,'thresholdY':2.13,'entryThresholdX':9.90}
def robust(mask):
 a=A[mask];v=z[mask];q=np.linalg.lstsq(a,v,rcond=None)[0];return least_squares(lambda q:a@q-v,q,loss='soft_l1',f_scale=.1).x
shaft=(x>params['thresholdX'])&(x<params['thresholdX2'])&(y>params['thresholdY']);entry=x>params['entryThresholdX'];main=~(shaft|entry)
P=np.array([robust(main),robust(shaft),robust(entry)]);pred=np.where(entry,A@P[2],np.where(shaft,A@P[1],A@P[0]));err=np.abs(pred-z)
raw={'zones':[dict(name='legal',ring=R.tolist(),planes=P.tolist(),mode='clinic',groups=[1,1,1],**params)],'nativeSampleCount':len(z),'allRoofP90':float(np.quantile(err,.9)),'allRoofMax':float(max(err))};(p/'roof-fit-east.json').write_text(json.dumps(raw,indent=2));print(cp,np.round(P,2).tolist(),np.quantile(err,.9),max(err))
