"""Pack the two original Regionova coaches into small shared material batches."""
from pack import *
from collections import defaultdict
data=load(root/'outputs/gd07/train.json')
for kind,parts in data['models'].items():
 surfaces=[]
 batches=defaultdict(list)
 for r in parts:
  key=r['key']
  p=np.array(r['p']).reshape(-1,3)
  n=np.array(r['n']).reshape(-1,3)
  sign=[-1,1,-1] if r['flip'] else [1,1,1]
  pos=p*sign*r['scale']+r['offset']
  color=np.array(r['color'])
  if key=='glass':color=np.array([.032,.073,.092])
  if key=='doorR' and key not in data['tex']:color=np.array([.89,.43,.01])
  c=np.array(r['c']).reshape(len(p),-1)[:,:3]*color if r['c'] else np.broadcast_to(color,p.shape)
  uv=np.array(r['uv']).reshape(-1,2) if r['uv'] else np.zeros((len(p),2))
  if r.get('flipY') or key=='doorR':uv[:,1]=1-uv[:,1]
  ix=np.array(r['ix'] if r['ix'] else np.arange(len(p)))
  batches[key if key in data['tex'] else 'solid'].append([pos,n*sign,c,uv,ix])
 for key,parts in batches.items():
  indices=[];offset=0
  for p,n,c,uv,ix in parts:
   indices.append(ix+offset);offset+=len(p)
  surfaces.append([*(np.concatenate(q) for q in list(zip(*parts))[:4]),np.concatenate(indices),base64.b64decode(data['tex'].get(key,''))])
 write('unit'+kind+'.fm',surfaces)
 print(kind,len(surfaces),sum(len(s[4])//3 for s in surfaces))
