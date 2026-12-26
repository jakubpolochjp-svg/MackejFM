"""Initial fits for next six Zátiší studies; reconcile with street/ortho before mesh construction."""
import json,numpy as np
from pathlib import Path
from scipy.optimize import least_squares
for cp in [3446,3915,3529,3822,3520,3522]:
 p=Path(str(cp));D=json.load(open(p/'axes-rotated.json'));S=np.array(json.load(open(p/'sampleQA.json')));x,y=(S[:,:2]@np.array([D['u'],D['v']]).T).T;z=S[:,2];M=np.c_[x,y,np.ones(len(x))];R=np.array(D['ring'][:-1]);peak=np.quantile(z,.97)
 def minfit(sel,ini,lo,hi):
  return least_squares(lambda v:(M[sel]@v.reshape(-1,3).T).min(axis=1)-z[sel],np.array(ini).ravel(),bounds=(np.array(lo).ravel(),np.array(hi).ravel()),loss='soft_l1',f_scale=.1,max_nfev=700).x.reshape(-1,3)
 def mono(sel,i):
  return least_squares(lambda a:M[sel]@a-z[sel],i,loss='soft_l1',f_scale=.1).x.reshape(1,3)
 allsel=np.ones(len(x),dtype=bool)
 if cp==3446: # steep ridge along V and clipped ends
  P=minfit(allsel,[[.75,0,343],[-.75,0,343],[0,.35,345],[0,-.35,345]],[[.25,-.1,341],[-1.8,-.1,341],[-.1,.05,343],[-.1,-1.3,343]],[[1.6,.1,345],[-.25,.1,345],[.1,1.3,348],[.1,-.05,348]]);groups=[4];mode='min';pred=(M@P.T).min(axis=1)
 elif cp==3915:
  P=mono(allsel,[.14,0,339.7]);groups=[1];mode='min';pred=M@P[0]
 elif cp==3529:
  # Lower attached garage at left (photo and DMP). Fit two roofs separated at true height step.
  cutoff=-4.5;sel=x>cutoff;F=minfit(sel,[[0,.72,342],[0,-.72,342]], [[-.12,.2,340],[-.12,-1.5,340]],[[.12,1.5,344],[.12,-.2,344]])
  G=minfit(~sel,[[0,.65,340],[0,-.65,340]],[[-.15,.15,338],[-.15,-1.5,338]],[[.15,1.5,342],[.15,-.15,342]])
  P=np.vstack((F,G));groups=[2,2];mode='stepX';pred=np.where(sel,(M@F.T).min(axis=1),(M@G.T).min(axis=1))
 elif cp==3822:
  cutoff=-5.7;sel=y>cutoff;F=minfit(sel,[[0,.30,339.7],[0,-.30,339.7]],[[-.08,.06,338.0],[-.08,-.85,338]],[[.08,.85,341], [.08,-.06,341]]);G=mono(~sel,[.02,.08,337.]);P=np.vstack((F,G));groups=[2,1];mode='stepY';pred=np.where(sel,(M@F.T).min(axis=1),M@G[0])
 elif cp==3520:
  P=minfit(allsel,[[0,.73,342],[0,-.73,342],[.4,0,343],[-.4,0,343]],[[-.10,.15,340],[-.10,-1.4,340],[.1,-.1,341],[-1.2,-.1,341]],[[.10,1.5,344],[.10,-.15,344],[1.3,.1,347],[-.1,.1,347]]);groups=[4];mode='min';pred=(M@P.T).min(axis=1)
 else:
  P=minfit(allsel,[[.66,0,340.5],[-.69,0,342.5]],[[.2,-.1,339],[-1.5,-.1,340]],[[1.3,.1,343],[-.2,.1,345]]);groups=[2];mode='min';pred=(M@P.T).min(axis=1)
 err=abs(pred-z);qs=np.quantile(err,[.5,.9,1]); data={'candidateOnly':True,'zones':[dict(name='preliminary',ring=R.tolist(),planes=P.tolist(),groups=groups,mode=mode)],'seams':[],'fit':dict(p50=float(qs[0]),p90=float(qs[1]),max=float(qs[2]),nativeSamples=len(x))}
 if mode.startswith('step'):data['zones'][0]['threshold'+mode[-1]]=cutoff
 (p/'roof-preliminary-next.json').write_text(json.dumps(data,indent=2)); print(cp,mode,qs.tolist(),P.tolist())
