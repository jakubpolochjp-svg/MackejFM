import json,numpy as np
from pathlib import Path
from scipy.optimize import least_squares
p=Path('3437');d=json.loads((p/'axes-rotated.json').read_text());S=np.array(json.loads((p/'sampleQA.json').read_text()));B=d['terrain_pivot'];uv=S[:,:2]@np.array([d['u'],d['v']]).T;x,y=uv.T;z=S[:,2]-B;A=np.c_[x,y,np.ones(len(x))]
lo=np.array([[.2,-.12,0],[-1.3,-.12,0],[-.12,.2,0],[-.12,-1.3,0]])
hi=np.array([[1.3,.12,20],[-.2,.12,20],[.12,1.3,20],[.12,-.2,20]])
init1=np.array([[.85,0,8.5],[-.85,0,7.5],[0,.60,8.8],[0,-.6,8.2]])
init2=np.array([[.65,0,4.7],[-.65,0,7.3],[0,.55,2.4],[0,-.55,9.3]])
def fit(v,m):
 return least_squares(lambda p:(A[m]@p.reshape(4,3).T).min(1)-z[m],v.ravel(),bounds=(lo.ravel(),hi.ravel()),loss='soft_l1',f_scale=.1,max_nfev=1000).x.reshape(4,3)
P1=fit(init1,y<1.8);P2=fit(init2,y>3)
def pred(q):
 a=A@q.reshape(8,3).T;return np.maximum(a[:,:4].min(1),a[:,4:].min(1))
p0=np.vstack([P1,P2]);f=least_squares(lambda q:pred(q)-z,p0.ravel(),bounds=(np.tile(lo.ravel(),2),np.tile(hi.ravel(),2)),loss='soft_l1',f_scale=.12,max_nfev=2000);p1=f.x.reshape(8,3)
q=np.quantile(abs(pred(p1.ravel())-z),[.5,.9,1]);print(np.round(p1,3),q);p1[:,2]+=B
r={'zones':[dict(name='legal',ring=d['ring'][:-1],planes=p1.tolist(),mode='maxminmulti',groups=[4,4])],'nativeSampleCount':len(z),'allRoofP90':float(q[1]),'allRoofMax':float(q[2])};(p/'roof-fit-east.json').write_text(json.dumps(r,indent=2))
