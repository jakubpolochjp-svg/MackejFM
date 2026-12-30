"""Diagnostic actual public centre lines across both new patch seams."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
from south_routes import sample
CHOSEN=[('world','9623879','east'),('world','27610397','east'),('world','27610400','east'),('outer','27562763','south'),('outer','164328380','south'),('outer','1003899652','south'),('outer','1003899653','south')]
def run(outer,inner,dst):
 raw=Path(outer).read_bytes();wraw=Path(inner).read_bytes()
 source=json.loads(json.loads(raw.decode().split('JSON.parse(')[1].split(');')[0]))
 world=json.loads(json.loads(wraw.decode().split('JSON.parse(')[1].split(');')[0]))
 rows={'outer':{r[-1]:r for r in source['r']},'world':{r[-1]:r for r in world['roads']}}
 results=[]
 for origin,id,seam in CHOSEN:
  r=rows[origin][id]
  assert r[1] in ('residential','secondary') and not r[2] and not r[8] and r[9] not in ('private','no')
  p=np.asarray(sample(r[4])[0])
  if seam=='east':
   good=(p[:,0]>=-1310)&(p[:,0]<=-950)&(p[:,1]>=505)&(p[:,1]<=1259)
   axis=0;cross=-1070
  else:
   good=(p[:,0]>=-2089)&(p[:,0]<=-1075)&(p[:,1]>=1144)&(p[:,1]<=1384)
   axis=1;cross=1264
  sections=np.flatnonzero(np.diff(np.r_[False,good,False])).reshape(-1,2)
  matches=[p[a:b] for a,b in sections if p[a:b,axis].min()<cross-5 and p[a:b,axis].max()>cross+5]
  assert len(matches)==1,(id,len(matches))
  points=matches[0]
  assert len(points)>=24
  results.append({'id':id,'source':origin,'name':r[0],'class':r[1],'seam':seam,'oneway':r[13] in ('yes','1','-1'),'points':points.tolist()})
 Path(dst).write_text(json.dumps({'sourceSHA256':hashlib.sha256(raw).hexdigest(),'worldSourceSHA256':hashlib.sha256(wraw).hexdigest(),'routes':results},ensure_ascii=False,separators=(',',':'))+'\n')
 print([(r['name'],r['id'],r['seam'],len(r['points']),r['oneway']) for r in results])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--source',required=True);p.add_argument('--world-source',required=True);p.add_argument('--out',required=True);a=p.parse_args();run(a.source,a.world_source,a.out)
