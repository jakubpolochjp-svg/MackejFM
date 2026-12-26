import json,numpy as np
from pathlib import Path
from scipy.optimize import least_squares
for cp in [2114,'SO147749832']:
 p=Path(str(cp));D=json.load(open(p/'axes-rotated.json'));S=np.array(json.load(open(p/'sampleQA.json')));B=D['terrain_pivot'];uv=S[:,:2]@np.array([D['u'],D['v']]).T;x,y=uv.T;z=S[:,2]-B;A=np.c_[x,y,np.ones(len(x))];R=np.array(D['ring'][:-1])
 if cp==2114:
  # Date-stamped imagery: symmetric steep main gable, long east shed dormer, smaller west shed dormer.
  init=np.array([.85,0,9.10,-.85,0,9.15,-.16,0,7.65,.18,0,7.65])
  lo=np.array([.65,-.08,8.75,-1.05,-.08,8.8,-.35,-.08,7.10,.07,-.12,7.1])
  hi=np.array([1.10,.08,9.60,-.65,.08,9.65,-.06,.08,8.25,.36,.12,8.15])
  def predict(q,a=A):
   P=q.reshape(4,3);v=a@P.T;base=v[:,:2].min(1)
   east=np.where((a[:,0]>.4)&(a[:,1]>=-4.05)&(a[:,1]<=4.46),v[:,2],-99)
   west=np.where((a[:,0]<-.5)&(a[:,1]>=-1.55)&(a[:,1]<=2.05),v[:,3],-99)
   return np.maximum.reduce([base,east,west])
  def residual(q):
   P=q.reshape(4,3);v=np.array([[-4.44,-3.3,1],[4.47,-4.56,1],[0,0,1]])@P[:2].T;base=v.min(1)
   return np.r_[predict(q)-z,np.repeat([base[0]-5.28,base[1]-5.30,base[2]-9.25],10),(q-init)*.05]
  q=least_squares(residual,init,bounds=(lo,hi),loss='soft_l1',f_scale=.1,max_nfev=1500).x;P=q.reshape(4,3);err=abs(predict(q)-z)
  mode='doubleShed2114';groups=[2,1,1];params={'eastX':.4,'eastYMin':-4.05,'eastYMax':4.46,'westX':-.5,'westYMin':-1.55,'westYMax':2.05}
 else:
  # White gabled ancillary building at the end of the space between 2337 and 2114; rear wing follows lower plane.
  init=np.array([[.94,.04,4.80],[-.91,.015,5.48]])
  q=least_squares(lambda v:(A@v.reshape(2,3).T).min(1)-z,init.ravel(),loss='soft_l1',f_scale=.08,max_nfev=1200).x
  P=q.reshape(2,3);err=abs((A@P.T).min(1)-z);mode='maxminmulti';groups=[2];params={}
 print(cp,'relative planes',np.round(P,3),'P50/90/max',np.quantile(err,[.5,.9,1]));P[:,2]+=B
 raw={'zones':[dict(name='legal',ring=R.tolist(),planes=P.tolist(),mode=mode,groups=groups,**params)],'nativeSampleCount':len(z),'allRoofP90':float(np.quantile(err,.9)),'allRoofMax':float(max(err))};(p/'roof-fit-east.json').write_text(json.dumps(raw,indent=2))
