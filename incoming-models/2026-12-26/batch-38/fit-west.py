import json,numpy as np
from pathlib import Path
from scipy.optimize import least_squares
cp=1086;p=Path(str(cp));d=json.load(open(p/'axes-rotated.json'));S=np.array(json.load(open(p/'sampleQA.json')));B=d['terrain_pivot'];uv=S[:,:2]@np.array([d['u'],d['v']]).T;x,y=uv.T;z=S[:,2]-B;A=np.c_[x,y,np.ones(len(x))];R=np.array(d['ring'][:-1])
# Steeper high flanks and shallower lower flare, with the low legal balcony base represented separately.
init=np.array([.48,.0,9.0,1.35,.02,10.15,-.48,.0,9.82,-1.5,.02,12.3])
lo=np.array([.25,-.08,8.2,1.0,-.08,9.3,-.75,-.08,9.,-1.65,-.08,10.9])
hi=np.array([.75,.08,9.55,1.55,.08,11.1,-.25,.08,10.6,-1.2,.08,14.7])
def predict(q,a=A):
 P=q.reshape(4,3);v=a@P.T;return np.minimum(v[:,:2].max(1),v[:,2:].max(1))
mask=x>-3.95
def resid(q):
 return np.r_[predict(q,A[mask])-z[mask],(q-init)*.035]
q=least_squares(resid,init,bounds=(lo,hi),loss='soft_l1',f_scale=.1,max_nfev=2000).x;P=q.reshape(4,3);print('flare planes',np.round(P,3))
low=np.array([0.,0.,float(np.median(z[x<-5.]))])
# min(max(L...),max(R...)) = max of four pairwise minima.
planes=np.array([P[i] for i in [0,2,0,3,1,2,1,3]]+[low]);planes[:,2]+=B
t=-4.08;ty=1.35;pred=np.where((x<t)&(y>ty),A@low,predict(q));err=abs(pred-z)
raw={'zones':[dict(name='legal',ring=R.tolist(),planes=planes.tolist(),mode='annexX',groups=[2,2,2,2],thresholdX=t,thresholdY=ty)],'nativeSampleCount':len(z),'allRoofP90':float(np.quantile(err,.9)),'allRoofMax':float(max(err))};(p/'roof-fit-east.json').write_text(json.dumps(raw,indent=2));print('annex plane',np.round(low,3),'P50/90/max',np.quantile(err,[.5,.9,1]))
