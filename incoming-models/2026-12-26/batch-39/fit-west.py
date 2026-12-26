import json,numpy as np
from pathlib import Path
from scipy.optimize import least_squares
cp=2853;p=Path(str(cp));D=json.load(open(p/'axes-rotated.json'));S=np.array(json.load(open(p/'sampleQA.json')));B=D['terrain_pivot'];uv=S[:,:2]@np.array([D['u'],D['v']]).T;x,y=uv.T;z=S[:,2]-B;A=np.c_[x,y,np.ones(len(x))];R=np.array(D['ring'][:-1])
# Main north/south half-hip, west cross-gable half-hip and east small raised dormer.
init=np.array([.68,9.52,-.69,9.81,-.65,13.07,.65,12.58,.65,9.23,-.64,6.83,.55,11.50,-.17,9.05,.86,9.43,-.85,8.48])
lo=np.array([.48,8.9,-.85,9.35,-1.15,10.8,.30,10.5,.4,8.5,-.9,6.25,.25,9.8,-.4,8.3,.55,8.8,-1.3,7.85])
hi=np.array([.84,10.,-.5,10.4,-.23,16.0,1.15,16.,.9,10.2,-.4,7.35,.9,13.7,.1,9.7,1.25,10.6,-.5,9.4])
def planes(q):
 return np.array([[q[0],0,q[1]],[q[2],0,q[3]],[0,q[4],q[5]],[0,q[6],q[7]],[0,q[8],q[9]],[0,q[10],q[11]],[q[12],0,q[13]],[q[14],0,q[15]],[0,q[16],q[17]],[0,q[18],q[19]]])
def predict(q,a=A):
 P=planes(q);v=a@P.T;base=v[:,:4].min(1);wing=np.where(a[:,0]<-.5,v[:,4:7].min(1),-99);dorm=np.where((a[:,0]>1.8)&(a[:,0]<=5.60)&(a[:,1]>=-2.1)&(a[:,1]<=1.35),v[:,7:].min(1),-99);return np.maximum.reduce([base,wing,dorm])
def residual(q):
 P=planes(q);a=np.array([[0,6.1,1],[0,-5.65,1],[-4.5,4,1],[5.59,4,1],[-6.45,-1.65,1]])
 v=a@P.T;base=v[:,:4].min(1);wing=v[:,4:7].min(1);return np.r_[predict(q)-z,np.repeat([base[0]-9.02,base[1]-8.95,base[2]-6.35,base[3]-6.26,wing[4]-7.65],8),(q-init)*.045]
q=least_squares(residual,init,bounds=(lo,hi),loss='soft_l1',f_scale=.10,max_nfev=3000).x;q[13]=min(q[13],11.25);P=planes(q);err=abs(predict(q)-z);print('relative planes',np.round(P,3),'P50/90/max',np.quantile(err,[.5,.9,1]));P[:,2]+=B
raw={'zones':[dict(name='legal',ring=R.tolist(),planes=P.tolist(),mode='crossDormer2853',groups=[4,3,3],thresholdX=-.5,thresholdX2=1.8,thresholdYHigh=5.60,dormerYMin=-2.10,dormerYMax=1.35)],'nativeSampleCount':len(z),'allRoofP90':float(np.quantile(err,.9)),'allRoofMax':float(max(err))};(p/'roof-fit-east.json').write_text(json.dumps(raw,indent=2))
