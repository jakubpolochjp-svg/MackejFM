import json,numpy as np
from pathlib import Path
from scipy.optimize import least_squares
cp=2841;p=Path(str(cp));D=json.load(open(p/'axes-rotated.json'));S=np.array(json.load(open(p/'sampleQA.json')));B=D['terrain_pivot'];uv=S[:,:2]@np.array([D['u'],D['v']]).T;x,y=uv.T;z=S[:,2];A=np.c_[x,y,np.ones(len(x))];R=np.array(D['ring'][:-1])
mask=y<3.80
q=least_squares(lambda v:(A[mask]@v.reshape(2,3).T).min(1)-z[mask],np.array([[.91,0,B+10.0],[-.96,0,B+10.25]]).ravel(),loss='soft_l1',f_scale=.1,max_nfev=1000).x.reshape(2,3)
# Distinct legal low north annex and terrain-height projecting platform supported by native points.
m2=(y>4.40)&(x<.55);pr=least_squares(lambda v:A[m2]@v-z[m2],np.array([0,-.17,B+6]),loss='soft_l1',f_scale=.07,max_nfev=1000).x
m3=(y>4.40)&(x>.80);pl=np.array([0.,0.,float(np.median(z[m3]))])
P=np.vstack([q,pr,pl]);v=A@P.T;thresholdY=4.14;thresholdX=.55;pred=np.where(y>thresholdY,np.where(x<thresholdX,v[:,2],v[:,3]),v[:,:2].min(1));err=abs(pred-z)
raw={'zones':[dict(name='legal',ring=R.tolist(),planes=P.tolist(),mode='northAnnex2841',groups=[2,1,1],thresholdX=thresholdX,thresholdY=thresholdY)],'nativeSampleCount':len(z),'allRoofP90':float(np.quantile(err,.9)),'allRoofMax':float(max(err))};(p/'roof-fit-east.json').write_text(json.dumps(raw,indent=2));print(cp,np.round(P-np.array([0,0,B]),3).tolist(),np.quantile(err,[.5,.9,1]))
