import json,numpy as np
from pathlib import Path
from scipy.optimize import least_squares
cp=2742;p=Path(str(cp));D=json.load(open(p/'axes-rotated.json'));S=np.array(json.load(open(p/'sampleQA.json')));B=D['terrain_pivot'];uv=S[:,:2]@np.array([D['u'],D['v']]).T;x,y=uv.T;z=S[:,2];A=np.c_[x,y,np.ones(len(x))];R=np.array(D['ring'][:-1])
def fitmin(P0,mask):
 a=A[mask];v=z[mask];return least_squares(lambda p:(a@p.reshape(-1,3).T).min(1)-v,np.array(P0).ravel(),loss='soft_l1',f_scale=.1,max_nfev=3000).x.reshape(-1,3)
P0=fitmin([[.55,0,B+9.1],[-.60,0,B+9.25]],(y<3.30)&(z>B+6.9));P1=fitmin([[.55,-.15,B+8.8],[-.6,-.15,B+7.8]],(y>4.1)&(z>B+5.9));P=np.vstack([P0,P1]);params={'thresholdY':3.70};mode='stepYPair';pred=np.where(y>params['thresholdY'],(A@P1.T).min(1),(A@P0.T).min(1));err=np.abs(pred-z);raw={'zones':[dict(name='legal',ring=R.tolist(),planes=P.tolist(),mode=mode,groups=[2,2],**params)],'nativeSampleCount':len(z),'allRoofP90':float(np.quantile(err,.9)),'allRoofMax':float(max(err))};(p/'roof-fit-east.json').write_text(json.dumps(raw,indent=2));print(cp,np.round(P-[0,0,B],3).tolist(),np.quantile(err,[.5,.9,1]))
