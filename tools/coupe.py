"""Repack the project's existing '69 coupe and seal its six glass openings."""
from pack import *
d=json.loads(json.loads((src/'camaro.js').read_text().split('JSON.parse(')[1].split(');')[0]))
s=d['lods']['hi']
p=arr(s['p'],'<u2').reshape(-1,3)*s['scale']+s['min']
n=arr(s['n'],'<i2').reshape(-1,3)/32767.
colors=np.array(d['pal'])[arr(s['c'],'u1')]
c=colors[:,:3].copy()
c[colors[:,5]>.5]=[.012,.22,.33]
ix=arr(s['ix'],'<u4' if s.get('i32') else '<u2').reshape(-1,3)
glass=[[[-.69,.87,-.82],[.69,.87,-.82],[.53,1.25,-.34],[-.53,1.25,-.34]],
 [[-.64,.88,1.12],[.64,.88,1.12],[.52,1.25,.60],[-.52,1.25,.60]]]
for side in [-1,1]:
 glass.extend([[[side*.72,.90,-.73],[side*.72,.90,.12],[side*.56,1.23,.10],[side*.56,1.23,-.30]],
 [[side*.72,.90,.16],[side*.72,.90,.94],[side*.57,1.22,.60],[side*.56,1.23,.18]]])
g=np.array(glass).reshape(-1,3)
tri=np.vstack([np.array([[0,1,2],[0,2,3]])+4*i for i in range(len(glass))])
print(p.min(0),p.max(0),len(ix))
write('coupe.fm',[(p,n,c,colors[:,5:7],ix,b''),(g,None,[.019,.044,.061],np.zeros((len(g),2)),tri,b'')])
