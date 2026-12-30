"""Reproduce the two-source footprint bundle and exact map coordinates."""
import json,tempfile,pathlib,sys,shutil
import numpy as np
from patch_buildings import clean
from mixed_patch_buildings import run
def verify(outer,inner,world):
 world=pathlib.Path(world);expected=world/'patches/westnorth14/buildings'
 with tempfile.TemporaryDirectory() as td:
  root=pathlib.Path(td)
  for name in ['height','surface']:shutil.copytree(expected.parent/name,root/name)
  doc=run(outer,inner,world,root/'buildings')
  for name in ['manifest.json','footprints.json']:
   assert (root/'buildings'/name).read_bytes()==(expected/name).read_bytes()
  o=json.loads(json.loads(pathlib.Path(outer).read_text().split('JSON.parse(')[1].split(');')[0]))
  w=json.loads(json.loads(pathlib.Path(inner).read_text().split('JSON.parse(')[1].split(');')[0]))
  om={'OB.'+str(r[-1]):r for r in o['b']};wm={r[0]:r for r in w['buildings']}
  counts={'OB':0,'BU':0}
  for id,h,flat in doc['rows']:
   kind=id[:2];counts[kind]+=1
   if kind=='OB':
    p=clean(om[id][0]);assert flat==[v*10 for a,b in p for v in (a,b)] and h==om[id][1]
   else:
    r=wm[id];p=clean(np.rint(np.array(r[2][0])*100).astype(int).reshape(-1).tolist())
    assert flat==[v for a,b in p for v in (a,b)] and h==round((r[4]-r[3])*10,4)
  assert counts=={'OB':151,'BU':14}
  assert doc['centroidCandidates']==175 and len(doc['held'])==10 and len(doc['innerBoundaryOwners'])==9
  print('PASS 165 exact source records, including 14 inner BU at centimetre precision; 10 source holds; byte-identical rebuild')
if __name__=='__main__':verify(*sys.argv[1:4])
