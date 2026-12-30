"""Map the original web LOD to runs of triangles within Godot surfaces."""
from pack import *
d={}
for f in src.glob('square-block-lod*.js'):d.update(js(f))
d.update({a['id']:a for a in js(src/'zamecka-lod.js').values()})
special={'BP-'+str(q['ids'][0]):q for q in js(src/'zamecka.js')['models']}
res={}
for f in sorted(src.glob('square-block-??.js')):
 for m in js(f):
  key=m['id'];m=special.get(m['modelId'],m)
  ix=arr(m['i'],'<u4' if 'ids' in m or m.get('indexType')=='u32' else '<u2')
  lod=d[key]
  far=arr(lod['i'],'<u2' if len(base64.b64decode(lod['i']))==6*lod['triangles'] else '<u4')
  assert len(far)==3*lod['triangles']
  groups=[]
  j=0
  for s,n,_ in m.get('groups',[(0,len(ix),0)]):
   if n==0:continue
   runs=[]
   for a in range(s,s+n,3):
    if j<len(far) and ix[a]==far[j] and ix[a+1]==far[j+1] and ix[a+2]==far[j+2]:
     j+=3
     if runs and runs[-2]+runs[-1]==a-s:runs[-1]+=3
     else:runs.extend([a-s,3])
   groups.append(runs if runs!=[0,n] else [])
  assert j==len(far),key
  res[key]=groups
assert len(res)==len(load(out/'houses.fm'))
(out/'detail.fm').write_text(json.dumps(res,separators=(',',':')))
