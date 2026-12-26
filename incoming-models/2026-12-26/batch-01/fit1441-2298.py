import json,numpy as np
from scipy.optimize import least_squares
from pathlib import Path
for cp in [1441,2298]:
 d=Path(str(cp));a=json.loads((d/'axes-rotated.json').read_text());S=np.array(json.loads((d/'sampleQA.json').read_text()));UV=S[:,:2]@np.array([a['u'],a['v']]).T;x,y=UV.T;z=S[:,2]
 # continuous asymmetric gable:
 if cp==2298: init=[0,332.2,0.65,-0.23,0.]
 else:init=[2.1,330.15,.22,-.28,0.]
 def pred(p):
  x0,z0,k1,k2,tilt=p
  return z0+np.minimum(k1*(x-x0),k2*(x-x0))+tilt*y
 p=least_squares(lambda p:pred(p)-z,init,bounds=([-2,328,.03,-1.7,-.08],[3.5,334,1.7,-.02,.08]),loss='soft_l1',f_scale=.13).x
 x0,z0,k1,k2,t=p;planes=[[k1,t,z0-k1*x0],[k2,t,z0-k2*x0]]
 print(cp,p,'err',np.quantile(abs(pred(p)-z),[.5,.9,1]))
 r=a['ring'][:-1]; print('heights',[(i,round(min(np.array(planes)@np.r_[q,1]),2)) for i,q in enumerate(r)])
 json.dump({'zones':[{'name':'main','ring':r,'planes':planes,'mode':'min'}]},open(d/'roof-fit.json','w'),indent=2)
