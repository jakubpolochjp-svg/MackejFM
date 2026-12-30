import argparse,json,hashlib
from pathlib import Path
import numpy as np
from south_routes import sample
CHOSEN=[('27610506','east'),('27610506','south'),('30000347','east'),('30000344','east')]
def run(outer,inner,dst):
 raw=Path(outer).read_bytes();wraw=Path(inner).read_bytes()
 d=json.loads(json.loads(wraw.decode().split('JSON.parse(')[1].split(');')[0]))
 rows={r[-1]:r for r in d['roads']};out=[]
 for id,seam in CHOSEN:
  r=rows[id];assert r[1]=='residential' and not r[2] and not r[8] and r[9] not in ('private','no')
  p=np.asarray(sample(r[4])[0])
  if seam=='east':
   good=(p[:,0]>=-1310)&(p[:,0]<=-950)&(p[:,1]>=-267)&(p[:,1]<=491);axis=0;cross=-1070
  else:
   good=(p[:,0]>=-2089)&(p[:,0]<=-1075)&(p[:,1]>=376)&(p[:,1]<=616);axis=1;cross=496
  sec=np.flatnonzero(np.diff(np.r_[False,good,False])).reshape(-1,2)
  m=[p[a:b] for a,b in sec if p[a:b,axis].min()<cross-5 and p[a:b,axis].max()>cross+5]
  assert len(m)==1
  out.append({'id':id+'_'+seam,'sourceRow':id,'seam':seam,'name':r[0],'class':r[1],'oneway':r[13] in ('yes','1','-1'),'points':m[0].tolist()})
 Path(dst).write_text(json.dumps({'sourceSHA256':hashlib.sha256(raw).hexdigest(),'worldSourceSHA256':hashlib.sha256(wraw).hexdigest(),'routes':out},ensure_ascii=False,separators=(',',':'))+'\n')
 print([(r['name'],r['id'],len(r['points'])) for r in out])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--source',required=True);p.add_argument('--world-source',required=True);p.add_argument('--out',required=True);a=p.parse_args();run(a.source,a.world_source,a.out)
