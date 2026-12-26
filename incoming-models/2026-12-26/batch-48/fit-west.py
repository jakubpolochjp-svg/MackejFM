import json,numpy as np
from pathlib import Path
from scipy.optimize import least_squares
cp=1873;p=Path(str(cp));D=json.load(open(p/'axes-rotated.json'));S=np.array(json.load(open(p/'sampleQA.json')));B=D['terrain_pivot'];uv=S[:,:2]@np.array([D['u'],D['v']]).T;x,y=uv.T;z=S[:,2];A=np.c_[x,y,np.ones(len(x))];R=np.array(D['ring'][:-1])
def fitmin(P0,mask):
 a=A[mask];v=z[mask];return least_squares(lambda p:(a@p.reshape(-1,3).T).min(1)-v,np.array(P0).ravel(),loss='soft_l1',f_scale=.1,max_nfev=3000).x.reshape(-1,3)
P0=fitmin([[.65,0,B+5.9],[-.65,0,B+8.8]],(x>-.7)&(z>B+4.4));P1=fitmin([[0,.60,B+7.7],[0,-.61,B+5.7]],(x<-2.45)&(y<1.85)&(z>B+4.2));P2=np.array([0.,0.,float(np.median(z[(x<-5.0)&(y>2.25)]))]);P=np.vstack([P0,P1,P2]);params={'thresholdX':1.20,'thresholdX2':-4.9,'thresholdY':1.85};mode='crossLimited1873';a=(A@P0.T).min(1);b=(A@P1.T).min(1);pred=np.where((x<params['thresholdX2'])&(y>params['thresholdY']),A@P2,np.where(x<params['thresholdX'],np.maximum(a,b),a));err=np.abs(pred-z);raw={'zones':[dict(name='legal',ring=R.tolist(),planes=P.tolist(),mode=mode,groups=[2,2,1],**params)],'nativeSampleCount':len(z),'allRoofP90':float(np.quantile(err,.9)),'allRoofMax':float(max(err))};(p/'roof-fit-east.json').write_text(json.dumps(raw,indent=2));print(cp,np.round(P-[0,0,B],3).tolist(),np.quantile(err,[.5,.9,1]))
