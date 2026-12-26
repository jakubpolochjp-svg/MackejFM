import json,numpy as np
from pathlib import Path
from scipy.optimize import least_squares
cp=3477;p=Path(str(cp));d=json.load(open(p/'axes-rotated.json'));S=np.array(json.load(open(p/'sampleQA.json')));B=d['terrain_pivot'];uv=S[:,:2]@np.array([d['u'],d['v']]).T;x,y=uv.T;z=S[:,2]-B;A=np.c_[x,y,np.ones(len(x))];R=np.array(d['ring'][:-1])
# Three actual overlapping masses: hipped main body, east wing, wide low-slope north dormer.
init=np.array([.64,8.29,-.64,7.3,.27,7.55,-.57,8.50,.65,4.7,-.65,9.18,.5,7.65,-.84,5.48,-.26,7.78,.93,8.65,-.93,6.85])
lo=np.array([.5,7.5,-.83,6.8,.18,7.1,-.8,7.8,.1,3.8,-1.0,8.0,.3,7.0,-1.2,4.9,-.45,7.3,.5,7.5,-1.25,6.25])
hi=np.array([.82,9.,-.45,8.0,.48,8.2,-.4,10.,1.,5.6,-.4,10.8,.9,9.3,-.4,6.4,-.14,8.6,1.3,9.8,-.5,7.6])
def planes(q):
 return np.array([[q[0],0,q[1]],[q[2],0,q[3]],[0,q[4],q[5]],[0,q[6],q[7]],[q[8],0,q[9]],[q[10],0,q[11]],[0,q[12],q[13]],[0,q[14],q[15]],[0,q[16],q[17]],[q[18],0,q[19]],[q[20],0,q[21]]])
def predict(q,a=A):
 P=planes(q);v=a@P.T;main=v[:,:4].min(1);wing=v[:,4:8].min(1);dorm=np.where((a[:,1]<=6.68)&(a[:,1]>=2.55),v[:,8:].min(1),-99)
 return np.maximum.reduce([main,wing,dorm])
def residual(q):
 P=planes(q);a=np.array([[0,6.67,1],[-5.57,0,1],[3.74,5.7,1],[6.92,-2,1],[-1.2,0,1]])
 base=(a@P[:4].T).min(1);wing=(a@P[4:8].T).min(1)
 # weak geometric constraints: measured perimeter eaves and no false raised north main plane.
 return np.r_[predict(q)-z, np.repeat([base[0]-4.75,base[1]-4.75,base[2]-4.75,wing[3]-4.75,base[4]-7.55],8), (q-init)*.06]
sol=least_squares(residual,init,bounds=(lo,hi),loss='soft_l1',f_scale=.1,max_nfev=3000);q=sol.x;P=planes(q);err=np.abs(predict(q)-z)
print('parameters',np.round(q,3));print('relative planes',np.round(P,3));print('P50,90,max',np.quantile(err,[.5,.9,1]));P[:,2]+=B
raw={'zones':[dict(name='legal',ring=R.tolist(),planes=P.tolist(),mode='northDormer',groups=[4,4,3],thresholdY=6.68,thresholdYHigh=2.55)],'nativeSampleCount':len(z),'allRoofP90':float(np.quantile(err,.9)),'allRoofMax':float(max(err))};(p/'roof-fit-east.json').write_text(json.dumps(raw,indent=2))
