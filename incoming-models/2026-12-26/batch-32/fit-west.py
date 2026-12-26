import json,numpy as np
from pathlib import Path
from scipy.optimize import least_squares
cp=2917;p=Path(str(cp));d=json.load(open(p/'axes-rotated.json'));S=np.array(json.load(open(p/'sampleQA.json')));B=d['terrain_pivot'];uv=S[:,:2]@np.array([d['u'],d['v']]).T;x,y=uv.T;z=S[:,2];A=np.c_[x,y,np.ones(len(x))];R=np.array(d['ring'][:-1])
def robust(mask):
 a=A[mask];v=z[mask];q=np.linalg.lstsq(a,v,rcond=None)[0];return least_squares(lambda q:a@q-v,q,loss='soft_l1',f_scale=.1).x
main=robust(x>-5.45)
# Native low western samples agree with visible projecting canopy, not a second high facade.
lo=np.array([.01,.01,B+4.55]);a=A[(x<-6.04)&(y>.18)];v=z[(x<-6.04)&(y>.18)];lo=least_squares(lambda q:a@q-v,lo,bounds=(lo-[.08,.08,.28],lo+[.08,.08,.28]),loss='soft_l1',f_scale=.12).x
P=np.array([main,lo]);params={'thresholdX':-5.73,'thresholdY':.10};pred=np.where((x<params['thresholdX'])&(y>params['thresholdY']),A@lo,A@main);err=np.abs(pred-z);raw={'zones':[dict(name='legal',ring=R.tolist(),planes=P.tolist(),mode='annexX',groups=[1],**params)],'nativeSampleCount':len(z),'allRoofP90':float(np.quantile(err,.9)),'allRoofMax':float(max(err))};(p/'roof-fit-east.json').write_text(json.dumps(raw,indent=2));print(cp,np.round(P,2).tolist(),np.quantile(err,.9),max(err))
