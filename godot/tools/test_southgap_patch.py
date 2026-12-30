"""Reproduce the 512m-wide gap with three verified immutable seams."""
import sys,tempfile,pathlib
from adjacent_patch import run
def verify(source,inner,world):
 world=pathlib.Path(world)
 expected=world/'patches/southgap14'
 neighbors=[world/'patches/southcentral14',world/'patches/south14']
 with tempfile.TemporaryDirectory() as td:
  dest=pathlib.Path(td)
  h,s=run(source,inner,world,dest,(4648,3102,5160,3870),neighbors)
  assert h['tileCount']==32 and h['exactOldSeamSamples']==257 and h['exactSharedTileEdges']==52
  assert [r['exactOldSeamSamples'] for r in h['neighbors']]==[385,385]
  assert all(r['correctionMaxM']==0 for r in h['neighbors'])
  assert s['exactOverlapPixels']==4095 and s['generatedOldOverlapPixels']==4096 and s['exactLandBoundaryPixels']==256
  a,b=s['neighbors']
  assert a['exactOverlapPixels']==6143 and b['exactOverlapPixels']==6144
  assert a['generatedOldOverlapPixels']==b['generatedOldOverlapPixels']==6144
  assert max(a['overlapChannelMaxDelta'])<=1 and max(b['overlapChannelMaxDelta'])==0
  assert a['crossings']=={'road':{'old':4,'new':4,'paired':4},'walk':{'old':4,'new':3,'paired':3},'water':{'old':2,'new':2,'paired':2}}
  assert b['crossings']=={'road':{'old':4,'new':4,'paired':4},'walk':{'old':0,'new':0,'paired':0},'water':{'old':0,'new':0,'paired':0}}
  assert all(r['exactLandBoundaryPixels']==384 and r['sharedCornerColorMaxDelta']==0 for r in s['neighbors'])
  count=0
  for p in dest.rglob('*'):
   if p.is_file():assert p.read_bytes()==(expected/p.relative_to(dest)).read_bytes(),str(p);count+=1
  assert count==37
  print('PASS 37 byte-identical half-width files, 1027 exact triple seam samples, both neighbor color boundaries exact')
if __name__=='__main__':verify(*sys.argv[1:4])
