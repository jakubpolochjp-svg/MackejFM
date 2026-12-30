import argparse,json,hashlib
from pathlib import Path
import numpy as np
from south_routes import sample
CHOSEN=[('282499049','north'),('728022430','west'),('728022431','west')]
def run(src,dst):
 raw=Path(src).read_bytes();d=json.loads(json.loads(raw.decode().split('JSON.parse(')[1].split(');')[0]))
 rows={r[-1]:r for r in d['r']};out=[]
 for id,seam in CHOSEN:
  r=rows[id];assert r[1] in ('tertiary','primary') and not r[2] and not r[8] and r[9] not in ('private','no')
  p=np.asarray(sample(r[4])[0])
  if seam=='west':
   good=(p[:,0]>=2394)&(p[:,0]<=2714)&(p[:,1]>=2037)&(p[:,1]<=2795);axis=0;cross=2514
  else:
   good=(p[:,0]>=2519)&(p[:,0]<=3533)&(p[:,1]>=1910)&(p[:,1]<=2220);axis=1;cross=2032
  sec=np.flatnonzero(np.diff(np.r_[False,good,False])).reshape(-1,2)
  m=[p[a:b] for a,b in sec if p[a:b,axis].min()<cross-5 and p[a:b,axis].max()>cross+5]
  assert len(m)==1
  out.append({'id':id,'seam':seam,'name':r[0],'class':r[1],'oneway':r[13] in ('yes','1','-1') or r[1]=='primary','points':m[0].tolist()})
 Path(dst).write_text(json.dumps({'sourceSHA256':hashlib.sha256(raw).hexdigest(),'routes':out},ensure_ascii=False,separators=(',',':'))+'\n')
 print([(r['name'],r['id'],r['seam'],len(r['points']),r['oneway']) for r in out])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--source',required=True);p.add_argument('--out',required=True);a=p.parse_args();run(a.source,a.out)
