import json,numpy as np
from pathlib import Path
from scipy.optimize import least_squares
# Preliminary only. Reconcile each roof against actual street references and orthophoto before meshing.
for cp in [3492,3453,3454,3435,3303]:
 p=Path(str(cp));D=json.load(open(p/'axes-rotated.json'));S=np.array(json.load(open(p/'sampleQA.json')));x,y=(S[:,:2]@np.array([D['u'],D['v']]).T).T;z=S[:,2];M=np.c_[x,y,np.ones(len(x))];R=np.array(D['ring'][:-1]);groups=[]
 if cp in (3454,3303):
  sel=(x<8.05)&(z>337.8) if cp==3454 else x>-3.35
  a=least_squares(lambda a:M[sel]@a-z[sel],[.02,-.04,338.9] if cp==3454 else [.12,0,339.6],loss='soft_l1',f_scale=.1).x
  P=np.array([a]);pred=M@a;groups=[1];mode='min'
 elif cp==3492:
  # Main gable along U, lower extension towards the covered eastern balcony.
  a0=np.array([[0,.64,341.5],[0,-.64,341.5],[-.65,0,344.1]])
  lo=np.array([[-.10,.2,340],[-.10,-1.2,340],[-1.2,-.18,342]])
  hi=np.array([[.10,1.2,343],[.10,-.2,343],[-.12,.18,347]])
  P=least_squares(lambda a:(M@a.reshape(-1,3).T).min(axis=1)-z,a0.ravel(),bounds=(lo.ravel(),hi.ravel()),loss='soft_l1',f_scale=.14).x.reshape(-1,3);pred=(M@P.T).min(axis=1);groups=[3];mode='min'
 else:
  rects=[(-9.04,7.17,-2.30,5.35),(-1.48,7.17,-7,5.35)] if cp==3453 else [(-5.94,3.51,-6.43,5.87),(-5.88,6.50,-3.58,5.87)]
  def planes(a):
   out=[]
   for (x0,x1,y0,y1),f in zip(rects,a.reshape(-1,8)):
    s=f[:4];h=f[4:];out.extend([[s[0],0,h[0]-s[0]*x0],[-s[1],0,h[1]+s[1]*x1],[0,s[2],h[2]-s[2]*y0],[0,-s[3],h[3]+s[3]*y1]])
   return np.array(out)
  def predicted(a):return (M@planes(a).T).reshape(len(x),len(rects),4).min(axis=2).max(axis=1)
  e=np.quantile(z,.1);sl=.45 if cp==3453 else .85
  ini=np.tile([sl]*4+[e]*4,len(rects));lo=np.tile([.10]*4+[e-1.6]*4,len(rects));hi=np.tile([1.5]*4+[e+1.5]*4,len(rects));res=least_squares(lambda a:predicted(a)-z,ini,bounds=(lo,hi),loss='soft_l1',f_scale=.16,max_nfev=160);P=planes(res.x);pred=predicted(res.x);groups=[4]*len(rects);mode='maxminmulti'
 err=abs(pred-z);qs=np.quantile(err,[.5,.9,1]);print(cp,'preliminary roof P50/P90/MAX',qs.tolist(),P.tolist())
 data={'candidateOnly':True,'zones':[dict(name='preliminary',ring=R.tolist(),planes=P.tolist(),mode=mode,groups=groups)],'seams':[],'fit':{'p50':float(qs[0]),'p90':float(qs[1]),'max':float(qs[2]),'nativeSamples':len(x)}};json.dump(data,open(p/'roof-preliminary.json','w'),indent=2)
