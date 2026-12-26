import json,numpy as np
from pathlib import Path
from scipy.optimize import least_squares
# Fit photographically evidenced planar roof families; DMP discontinuities not assumed to be architectural.
for cp in [3608,3574,3459,3876]:
 p=Path(str(cp));D=json.load(open(p/'axes-rotated.json'));S=np.array(json.load(open(p/'sampleQA.json')));x,y=(S[:,:2]@np.array([D['u'],D['v']]).T).T;z=S[:,2];M=np.c_[x,y,np.ones(len(x))];R=np.array(D['ring'][:-1]);peak=np.quantile(z,.97)
 if cp==3608:
  rects=[(-2.2,7.09,-5.45,5.8),(-9.43,2.1,-4.43,5.8)]
  def planes(a):
   out=[]
   for (x0,x1,y0,y1),f in zip(rects,a.reshape(-1,8)):
    s=f[:4];h=f[4:];out.extend([[s[0],0,h[0]-s[0]*x0],[-s[1],0,h[1]+s[1]*x1],[0,s[2],h[2]-s[2]*y0],[0,-s[3],h[3]+s[3]*y1]])
   return np.array(out)
  groups=[4,4];e=339.1;ini=np.tile([.45]*4+[e]*4,2);lo=np.tile([.12]*4+[e-1.6]*4,2);hi=np.tile([1.2]*4+[e+1.6]*4,2)
 elif cp==3574:
  # Raised photographed south cross-gable & long roof behind; west garage has lower hipped end.
  def planes(a):return a.reshape(-1,3)
  groups=[3,3];ini=np.array([[.92,0,340.8],[-.92,0,344.6],[0,-.8,346.2],[0,.8,343.7],[0,-.83,343.3],[.75,0,344.0]]).ravel()
  lo=np.array([[.25,-.08,338.5],[-1.8,-.08,342.],[ -.08,-1.8,343.5],[-.08,.25,341.5],[-.08,-1.8,341.5],[.15,-.08,342.]]).ravel()
  hi=np.array([[1.8,.08,344.],[-.25,.08,348.],[.08,-.15,350.],[.08,1.8,346.5],[.08,-.2,346.5],[1.5,.08,348.5]]).ravel()
 elif cp==3459:
  # Main shallow gable. Narrow north extension is roof under the same slope but distinctly lower.
  def planes(a):return a.reshape(-1,3)
  groups=[3];ini=np.array([[0,.24,342.4],[0,-.24,341.8],[0,-.55,343.2]]).ravel()
  lo=np.array([[-.10,.08,341.],[-.10,-.6,340.8],[-.15,-1.0,341.5]]).ravel()
  hi=np.array([[.10,.65,344.],[.10,-.08,344.],[.15,-.25,346.]]).ravel()
 else:
  # L-shaped intersecting roofs from ortho. Main southern ridge runs west-east, right wing south-north.
  def planes(a):return a.reshape(-1,3)
  groups=[2,2];ini=np.array([[0,.72,342.0],[0,-.72,339.7],[.55,0,339.7],[-.61,0,342.0]]).ravel()
  lo=np.array([[-.10,.23,340.0],[-.10,-1.5,337.5],[.15,-.12,338.],[ -1.4,-.12,340.0]]).ravel()
  hi=np.array([[.10,1.4,345.],[.10,-.25,342.5],[1.4,.12,342.],[-.15,.12,345.]]).ravel()
 def pred(a):
  PP=planes(a);v=M@PP.T;offset=0;vals=[]
  for n in groups:vals.append(v[:,offset:offset+n].min(axis=1));offset+=n
  return np.stack(vals,axis=1).max(axis=1)
 fit=least_squares(lambda a:pred(a)-z,ini,bounds=(lo,hi),loss='soft_l1',f_scale=.14,max_nfev=500);P=planes(fit.x);err=abs(pred(fit.x)-z);qs=np.quantile(err,[.5,.9,1]);print(cp,'P50,P90,MAX',qs.tolist(),P.tolist())
 result=dict(zones=[dict(name='roof',ring=R.tolist(),planes=P.tolist(),mode='maxminmulti' if len(groups)>1 else 'min',groups=groups)],seams=[],fit=dict(p50=float(qs[0]),p90=float(qs[1]),max=float(qs[2]),nativeSamples=len(x)))
 (p/'roof-fit-east.json').write_text(json.dumps(result,indent=2))
