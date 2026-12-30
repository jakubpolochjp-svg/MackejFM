"""Reproduce the two-patch population and verify the actual route sources."""
import sys,json,struct,tempfile,shutil,pathlib
import numpy as np
from corridor_life import run
from south_life import KINDS,WALK
def verify(source,inner,world,patch="westnorth14"):
 world=pathlib.Path(world);expected=world/'patches'/patch/'life'
 with tempfile.TemporaryDirectory() as td:
  root=pathlib.Path(td)
  for n in ['height','surface','buildings']:shutil.copytree(expected.parent/n,root/n)
  out=root/'life'
  m=run(source,inner,world,out,world/'patches'/('west14' if patch=='westnorth14' else 'riviera14'))
  for name in ['manifest.json','trees.json','traffic.fm','footpaths.fm']:
   assert (out/name).read_bytes()==(expected/name).read_bytes(),name
  outer=json.loads(json.loads(pathlib.Path(source).read_text().split('JSON.parse(')[1].split(');')[0]))
  w=json.loads(json.loads(pathlib.Path(inner).read_text().split('JSON.parse(')[1].split(');')[0]))
  lookup={str(r[-1]):r for r in outer['r']+w['roads']}
  source_trees={tuple(r) for r in outer['t']+w['trees']}
  assert all(tuple(r) in source_trees for r in json.loads((out/'trees.json').read_text()))
  expected_counts=(51,908,68,5549) if patch=='westnorth14' else (73,1066,4,485)
  assert (m['trees']['accepted'],m['traffic']['samples'],m['footpaths']['count'],m['footpaths']['samples'])==expected_counts and m['traffic']['count']==1
  for r in m['traffic']['routes']:
   for id in r['sourceRows']:
    row=lookup[id]
    assert row[1] in KINDS and not row[2] and not row[8] and row[9] not in ('private','no')
  for r in m['footpaths']['routes']:
   row=lookup[r['sourceRow']]
   assert row[1] in WALK and row[1]==r['class'] and row[9] not in ('private','no')
  raw=(out/'traffic.fm').read_bytes();n=struct.unpack_from('<I',raw)[0]
  pts=np.frombuffer(raw,'<f4',count=n*3,offset=4).reshape(-1,3)
  axis,cross=(2,1264) if patch=='westnorth14' else (0,1490)
  assert len(raw)==4+n*12 and pts[:,axis].min()<cross and pts[:,axis].max()>cross
  assert np.all(np.isfinite(pts))
  print('PASS byte-identical corridor, exact source trees/road/path classes, actual two-seam-crossing loop')
if __name__=='__main__':verify(*sys.argv[1:])
