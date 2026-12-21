import json,pathlib,base64,numpy as np
root=pathlib.Path(__file__).resolve().parents[1]
# Reuse cross-section functions, without previous script's exported-scene dependency.
s=(root/'tools/check_square_seams03.py').read_text();exec(s[s.index('def shared'):s.index('for i in range(6):')])
w=json.loads(json.loads((root/'fm-data/world.js').read_text().split('JSON.parse(',1)[1].rsplit(')',1)[0]));W,S,E,N=w['bounds'];xy=lambda p: [(p[0]-W)*w['width']/(E-W),(N-p[1])*w['depth']/(N-S)]
manifest=json.loads((root/'square-block-source/manifest-20-12.json').read_text())['models'];rings=[np.array([xy(p) for p in m['footprintWGS84'][0]]) for m in manifest[:9]]
models=sum([json.loads((root/f'fm-data/square-block-0{i}.js').read_text().split('=',1)[1].rstrip(';\n')) for i in [3,4]],[])
mesh={}
for m in models:
 v=np.frombuffer(base64.b64decode(m['p']),'<f4').reshape(-1,3).astype(float);v[:,0]+=m['x'];v[:,2]+=m['z'];idx=np.frombuffer(base64.b64decode(m['i']),'<u2').reshape(-1,3);mesh[m['modelId']]=v[idx]
for i in [5,6]:
 L,a,b=shared(rings[i],rings[i+1]);d=(b-a)/L;n=np.array([d[1],-d[0]]);n*=1 if (rings[i+1].mean(0)-rings[i].mean(0))@n>0 else -1
 vals=[]
 for h in [2.5,4.5,6.5]:
  sa,sb=[sections(mesh[manifest[k]['modelId']],h) for k in [i,i+1]]
  for t in [.2,.35,.5,.65,.8]:
   p=a+t*(b-a);u,v=wall_at(sa,p,n,d),wall_at(sb,p,n,d)
   if u is not None and v is not None:vals.append(v-u)
 print(manifest[i]['address'],manifest[i+1]['address'], 'local-height sections',len(vals),np.round(vals,4).tolist())
