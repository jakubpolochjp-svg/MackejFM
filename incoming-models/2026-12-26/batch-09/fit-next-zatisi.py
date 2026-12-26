import json,numpy as np
from pathlib import Path
from scipy.optimize import least_squares
# Constrained original hip roofs: exact legal footprint, native DMP samples, robust piecewise planar fit.
# Each rectangle hip is fitted as minimum of four planes. Intersections retain the highest of the component surfaces.
configs={
 3451:[(-5.36,5.36,-3.87,3.86)],
 3452:[(-11.97,1.43,-3.20,4.29),(-5.98,9.40,-4.92,6.05),(2.68,9.40,-7.68,6.05)],
 3547:[(-6.71,5.41,-1.50,6.95),(-3.10,5.41,-7.59,6.95),(-.81,3.14,-9.33,-5.7)],
 3555:[(-10.77,10.17,-5.96,2.95),(-3.93,6.34,-7.86,8.90)]}
for cp,rects in configs.items():
 p=Path(str(cp)) if cp!=3555 else Path('../zatisi-south/3555');d=json.load(open(p/'axes-rotated.json'));S=np.array(json.load(open(p/'sampleQA.json')));x,y=(S[:,:2]@np.array([d['u'],d['v']]).T).T;z=S[:,2];M=np.c_[x,y,np.ones(len(x))];R=np.array(d['ring'][:-1]);
 # Parameterize four eave heights on the observed footprint and positive hip slopes.
 def planes(a):
  out=[]
  for (x0,x1,y0,y1),f in zip(rects,a.reshape(-1,8)):
   s=f[:4];h=f[4:];out.extend([[s[0],0,h[0]-s[0]*x0],[-s[1],0,h[1]+s[1]*x1],[0,s[2],h[2]-s[2]*y0],[0,-s[3],h[3]+s[3]*y1]])
  return np.array(out)
 def predicted(a):return (M@planes(a).T).reshape(len(x),len(rects),4).min(axis=2).max(axis=1)
 q=np.quantile(z,[.1,.3,.9]);e=float(q[0]); slope=.30 if cp in (3451,3452,3555) else .42
 initial=np.tile([slope]*4+[e]*4,len(rects));lo=np.tile([.08]*4+[e-1.1]*4,len(rects));hi=np.tile([.9]*4+[e+.7]*4,len(rects))
 res=least_squares(lambda a:predicted(a)-z,initial,bounds=(lo,hi),loss='soft_l1',f_scale=.15,max_nfev=160)
 P=planes(res.x);pred=predicted(res.x);err=abs(pred-z)
 print(cp,'fit P50/P90/MAX',np.quantile(err,[.5,.9,1]),'parameters',res.x.tolist(),'max/min',pred.min(),pred.max(),'R',R.tolist())
 data={'zones':[dict(name='roof',ring=R.tolist(),planes=P.tolist(),mode='min' if len(rects)==1 else 'maxminmulti',groups=[4]*len(rects))], 'seams':[], 'fit':{'p50':float(np.quantile(err,.5)),'p90':float(np.quantile(err,.9)),'max':float(err.max()),'nativeSamples':len(x),'rects':rects}}
 json.dump(data,open(p/'roof-fit-next.json','w'),indent=2)
