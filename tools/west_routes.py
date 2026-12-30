"""Diagnostic centerlines on genuine western boundary roads, source directions retained."""
import argparse,json,hashlib,math
from pathlib import Path
import numpy as np
from south_routes import sample
IDS=['27718041','307032986','82877109','448007714','342723279']
def run(src,dst):
 raw=Path(src).read_bytes();data=json.loads(json.loads(raw.decode().split('JSON.parse(')[1].split(');')[0]))
 rows={r[-1]:r for r in data['r']};result=[]
 for id in IDS:
  r=rows[id]
  assert r[1] in ('residential','secondary') and not r[2] and not r[8] and r[9] not in ('private','no')
  p,length=sample(r[4]);p=np.asarray(p)
  good=(p[:,0]>=-1310)&(p[:,0]<=-950)&(p[:,1]>=1270)&(p[:,1]<=2026)
  sections=np.flatnonzero(np.diff(np.r_[False,good,False])).reshape(-1,2)
  matches=[p[a:b] for a,b in sections if p[a:b,0].min()<-1075 and p[a:b,0].max()>-1065]
  assert len(matches)==1
  points=matches[0]
  assert len(points)>=40
  result.append({'id':id,'name':r[0],'class':r[1],'oneway':r[13] in ('yes','1','-1'),'points':points.tolist()})
 Path(dst).write_text(json.dumps({'sourceSHA256':hashlib.sha256(raw).hexdigest(),'routes':result},ensure_ascii=False,separators=(',',':'))+'\n')
 print([(r['name'],r['id'],len(r['points']),r['oneway']) for r in result])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--source',required=True);p.add_argument('--out',required=True);a=p.parse_args();run(a.source,a.out)
