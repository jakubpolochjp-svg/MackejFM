import json,numpy as np
from pathlib import Path
from scipy.optimize import least_squares
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
I=json.load(open('inventory-horni-north-2.json'))
for cp in I: 
 cp=int(cp)
 d=Path(str(cp));a=json.loads((d/'axes.json').read_text());s=np.array(json.loads((d/'sampleQA.json').read_text()));r=np.array(I[str(cp)]['enu']);e=np.diff(r,axis=0);u=e[np.argmax(np.linalg.norm(e,axis=1))];u=u/np.linalg.norm(u);u=np.array([u[1],-u[0]]) if abs(u[1])>abs(u[0]) else u;u=u if u[0]>0 else -u;v=np.array([-u[1],u[0]]);axes=np.column_stack([u,v]);rr=r@axes;ss=s[:,:2]@axes;x,y=ss.T;z=s[:,2];M=np.c_[ss,np.ones(len(s))];print(cp,'ring',rr.round(2).tolist(),'quantiles',np.quantile(z,[.1,.5,.9,1]));
 fig,ax=plt.subplots(figsize=(7,7));p=ax.scatter(x,y,c=z,cmap='turbo',s=90);ax.plot(rr[:,0],rr[:,1],'k-');fig.colorbar(p,ax=ax);ax.set_aspect('equal')
 for i,q in enumerate(rr[:-1]):ax.text(*q,str(i),size=10)
 fig.savefig(d/'dmp-height.png');plt.close(fig)
 a.update(u=u.tolist(),v=v.tolist(),ring=rr.tolist());(d/'axes-rotated.json').write_text(json.dumps(a,indent=2))
 if False:
  peak=np.quantile(z,.97);p=np.array([[0,.3,peak],[0,-.3,peak]]);fit=least_squares(lambda p:(M@p.reshape(-1,3).T).min(axis=1)-z,p.ravel(),loss='soft_l1',f_scale=.18).x.reshape(-1,3);print('candidate',fit.tolist(),'p90',np.quantile(abs((M@fit.T).min(axis=1)-z),.9));(d/'candidate-roof-fit.json').write_text(json.dumps({'candidateOnly':True,'zones':[{'name':'shallow gable candidate; corroborate orientation','ring':rr[:-1].tolist(),'planes':fit.tolist(),'mode':'min'}]},indent=2))
