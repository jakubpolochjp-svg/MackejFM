import argparse,json,hashlib
from pathlib import Path
import numpy as np
from south_routes import sample
CHOSEN=[('303497953','west'),('39370218','internal'),('41571959','internal'),('434825120','internal')]
def run(src,dst):
 raw=Path(src).read_bytes();d=json.loads(json.loads(raw.decode().split('JSON.parse(')[1].split(');')[0]))
 rows={r[-1]:r for r in d['r']};out=[]
 for id,kind in CHOSEN:
  r=rows[id];assert r[1] in ('residential','tertiary','service') and not r[2] and not r[8] and r[9] not in ('private','no')
  p=np.asarray(sample(r[4])[0])
  if kind=='west':
   good=(p[:,0]>=5210)&(p[:,0]<=5540)&(p[:,1]>=-267)&(p[:,1]<=491)
  else:good=(p[:,0]>=5335)&(p[:,0]<=6349)&(p[:,1]>=-267)&(p[:,1]<=491)
  sec=np.flatnonzero(np.diff(np.r_[False,good,False])).reshape(-1,2)
  if kind=='west':m=[p[a:b] for a,b in sec if p[a:b,0].min()<5325 and p[a:b,0].max()>5335]
  else:m=[p[a:b] for a,b in sec if b-a>35]
  assert len(m)==1
  out.append({'id':id,'seam':kind,'name':r[0],'class':r[1],'oneway':r[13] in ('yes','1','-1'),'points':m[0].tolist()})
 Path(dst).write_text(json.dumps({'sourceSHA256':hashlib.sha256(raw).hexdigest(),'routes':out},ensure_ascii=False,separators=(',',':'))+'\n')
 print([(r['name'],r['id'],r['class'],r['seam'],len(r['points'])) for r in out])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--source',required=True);p.add_argument('--out',required=True);a=p.parse_args();run(a.source,a.out)
