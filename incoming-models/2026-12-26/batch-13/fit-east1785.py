import numpy as np,json
from scipy.optimize import least_squares
from pathlib import Path
p=Path('1785');D=json.load(open(p/'axes-rotated.json'));S=np.array(json.load(open(p/'sampleQA.json')));x,y=(S[:,:2]@np.array([D['u'],D['v']]).T).T;z=S[:,2];M=np.c_[x,y,np.ones(len(x))]
# main gable fit from outer, front sides and central non-dormer sections; rear cross gable and shed dormer photo/DMP fit.
sel=(abs(x)>5.5)&(y<3.0)
init=np.array([[0,.8,343.6],[0,-.8,341.7]])
def opt(X,z1,P,lo,hi):return least_squares(lambda p:(X@p.reshape(-1,3).T).min(axis=1)-z1,P.ravel(),bounds=(np.array(lo).ravel(),np.array(hi).ravel()),loss='soft_l1',f_scale=.12,max_nfev=700).x.reshape(-1,3)
main=opt(M[sel],z[sel],init,[[-.1,.2,341],[-.1,-1.5,338]],[ [.1,1.5,346],[.1,-.2,345]])
sel=y>3.5;rear=opt(M[sel],z[sel],np.array([[.9,0,343],[-.9,0,343]]),[[.15,-.1,340],[-1.8,-.1,340]],[[1.8,.1,346],[-.15,.1,346]])
# Roof dormer front set back on main slope, timber vertical face; slope toward ridge.
# fit front shed plane (near planar) robustly around width observed, excluding main outer wings.
sel=(abs(x)<3.0)&(y<-2.8)&(y>-5.0)
sh=opt(M[sel],z[sel],np.array([[0,.22,343]]),[[-.15,.0,340]],[[.15,.7,346]])[0]
print('main',main,'rear',rear,'shed',sh)
# restrict shed x with both side planes matching sloping roof wings, and y setback:
p0=np.vstack([main,rear,sh,[1.10,0,346.7],[-1.10,0,346.3]])
def pred(P,front):
 mainH=(M@P[:2].T).min(axis=1);rearH=(M@P[2:4].T).min(axis=1);shedH=(M@P[4:].T).min(axis=1)
 return np.where(y>front,np.maximum(mainH,np.maximum(np.where(y>-1.9,rearH,-1e9),shedH)),mainH)
# use 2 roof regions max(main, rear) above ridge; shed restricted negative y via max; use 4th plane caps behind actual front dormer.
p0=np.vstack([p0,[0,-.8,341.8]])
def pred(P,front):
 mainH=(M@P[:2].T).min(axis=1);rearH=(M@P[2:4].T).min(axis=1);shedH=(M@P[4:].T).min(axis=1)
 return np.maximum(mainH,np.maximum(np.where(y>-1.9,rearH,-1e9),np.where(y>front,shedH,-1e9)))
best=[]
for front in (-5.05,-4.75,-4.5,-4.25):
 lo=np.array([[-.1,.2,341],[-.1,-1.5,338],[.15,-.1,340],[-1.8,-.1,340],[-.15,.0,340],[.3,-.1,344],[-2,-.1,344],[-.1,-1.7,340]])
 hi=np.array([[.1,1.5,346],[.1,-.2,345],[1.8,.1,346],[-.15,.1,346],[.15,.7,346],[2,.1,350],[-.3,.1,350],[.1,-.1,344]])
 init=np.clip(p0,lo+.000001,hi-.000001);f=least_squares(lambda k:pred(k.reshape(-1,3),front)-z,init.ravel(),bounds=(lo.ravel(),hi.ravel()),loss='soft_l1',f_scale=.15,max_nfev=1000).x.reshape(-1,3)
 R=np.quantile(abs(pred(f,front)-z),[.5,.9,1]);best.append((R[1],front,R.tolist(),f.tolist()));print('candidate',front,R)
_,front,R,P=min(best,key=lambda t:t[0]);out=dict(candidateOnly=True,thresholdY=front,rearThreshold=-1.9,planes=P,p50=R[0],p90=R[1],max=R[2]);(p/'roof-dormer-east.json').write_text(json.dumps(out,indent=2));print(out)
