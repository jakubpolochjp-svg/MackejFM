"""Diagnostic real public roads crossing the new Riviera seam."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
from south_routes import sample
IDS=['28089181','28036659','28089185','9623289']
def run(src,dst):
 raw=Path(src).read_bytes();data=json.loads(json.loads(raw.decode().split('JSON.parse(')[1].split(');')[0]))
 rows={r[-1]:r for r in data['r']};result=[]
 for id in IDS:
  r=rows[id];assert r[1] in ('residential','secondary') and not r[2] and not r[8] and r[9] not in ('private','no')
  p=np.asarray(sample(r[4])[0])
  good=(p[:,0]>=471)&(p[:,0]<=1485)&(p[:,1]>=1910)&(p[:,1]<=2154)
  sections=np.flatnonzero(np.diff(np.r_[False,good,False])).reshape(-1,2)
  matches=[p[a:b] for a,b in sections if p[a:b,1].min()<2027 and p[a:b,1].max()>2037]
  assert len(matches)==1,(id,len(matches))
  result.append({'id':id,'name':r[0],'class':r[1],'oneway':r[13] in ('yes','1','-1'),'points':matches[0].tolist()})
 Path(dst).write_text(json.dumps({'sourceSHA256':hashlib.sha256(raw).hexdigest(),'routes':result},ensure_ascii=False,separators=(',',':'))+'\n')
 print([(r['name'],r['id'],len(r['points'])) for r in result])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--source',required=True);p.add_argument('--out',required=True);a=p.parse_args();run(a.source,a.out)
