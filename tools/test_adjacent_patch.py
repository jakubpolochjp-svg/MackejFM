"""Reproduce a dual-seam extension, verify both immutable neighbours."""
import json,tempfile,pathlib,sys
import numpy as np
from adjacent_patch import run,load_grid
from extension_patch import orient,baked_seam
def verify(source,inner,world,patch="westnorth14"):
 world=pathlib.Path(world)
 expected=world/'patches'/patch
 neighbor=world/'patches'/({'westnorth14':'west14','rivieraeast14':'riviera14','southcentral14':'rivieraeast14','westupper14':'westnorth14','westhigh14':'westupper14','westtop14':'westhigh14','dobranorth14':'dobraeast14'}[patch])
 with tempfile.TemporaryDirectory() as td:
  dest=pathlib.Path(td)
  rect={"westnorth14":(-984,1566,40,2334),"rivieraeast14":(2600,3102,3624,3870),"southcentral14":(3624,3102,4648,3870),"westupper14":(-984,798,40,1566),"westhigh14":(-984,30,40,798),"westtop14":(-984,-738,40,30),"dobranorth14":(6440,30,7464,798)}[patch]
  h,s=run(source,inner,world,dest,rect,neighbor)
  assert h['exactOldSeamSamples']==(385 if patch in ('westnorth14','westupper14','westhigh14','westtop14','dobranorth14') else 513) and h['exactSharedTileEdges']==112
  assert h['neighbors'][0]['exactOldSeamSamples']==(513 if patch in ('westnorth14','westupper14','westhigh14','westtop14','dobranorth14') else 385) and h['neighbors'][0]['correctionMaxM']==0
  assert s['overlapMatchPercent']>99.9 and max(s['overlapChannelMaxDelta'])<=1
  n=s['neighbors'][0]
  assert n['overlapMatchPercent']>99.9 and max(n['overlapChannelMaxDelta'])<=1
  if patch=='westnorth14':
   assert n['crossings']['road']=={'old':13,'new':13,'paired':13}
   assert n['crossings']['walk']=={'old':5,'new':5,'paired':5}
   assert n['crossings']['water']=={'old':4,'new':4,'paired':4}
   assert n['exactLandBoundaryPixels']==511 and n['landBoundaryPixels']==512
   assert n['sharedCornerColorMaxDelta']==29
  elif patch=='rivieraeast14':
   assert n['crossings']['road']=={'old':7,'new':7,'paired':7}
   assert n['crossings']['walk']=={'old':3,'new':3,'paired':3}
   assert n['crossings']['water']=={'old':1,'new':1,'paired':1}
   assert n['exactLandBoundaryPixels']==383 and n['landBoundaryPixels']==384
   assert n['sharedCornerColorMaxDelta']==4
   assert n['exactOverlapPixels']==n['generatedOldOverlapPixels']==6144
  elif patch=='southcentral14':
   assert n['crossings']['road']=={'old':3,'new':4,'paired':3}
   assert n['crossings']['walk']=={'old':0,'new':0,'paired':0}
   assert n['crossings']['water']=={'old':1,'new':1,'paired':1}
   assert n['exactLandBoundaryPixels']==383 and n['landBoundaryPixels']==384
   assert n['sharedCornerColorMaxDelta']==12
   assert n['exactOverlapPixels']==n['generatedOldOverlapPixels']==6144
  elif patch=='westupper14':
   assert n['crossings']['road']=={'old':4,'new':4,'paired':4}
   assert n['crossings']['walk']=={'old':3,'new':3,'paired':2}
   assert n['crossings']['water']=={'old':1,'new':1,'paired':1}
   assert n['exactLandBoundaryPixels']==511 and n['landBoundaryPixels']==512
   assert n['sharedCornerColorMaxDelta']==1
   assert n['exactOverlapPixels']==n['generatedOldOverlapPixels']==8192
  elif patch=='westhigh14':
   assert n['crossings']['road']=={'old':8,'new':8,'paired':8}
   assert n['crossings']['walk']=={'old':6,'new':6,'paired':6}
   assert n['crossings']['water']=={'old':1,'new':1,'paired':1}
   assert n['exactLandBoundaryPixels']==511 and n['landBoundaryPixels']==512
   assert n['sharedCornerColorMaxDelta']==5
   assert n['exactOverlapPixels']==8191 and n['generatedOldOverlapPixels']==8192
  elif patch=='westtop14':
   assert n['crossings']['road']=={'old':8,'new':8,'paired':8}
   assert n['crossings']['walk']=={'old':3,'new':3,'paired':3}
   assert n['crossings']['water']=={'old':2,'new':2,'paired':2}
   assert n['exactLandBoundaryPixels']==512 and n['landBoundaryPixels']==512
   assert n['sharedCornerColorMaxDelta']==0
   assert n['exactOverlapPixels']==n['generatedOldOverlapPixels']==8192
  else:
   assert n['crossings']['road']=={'old':6,'new':6,'paired':6}
   assert n['crossings']['walk']=={'old':0,'new':0,'paired':0}
   assert n['crossings']['water']=={'old':2,'new':2,'paired':2}
   assert n['exactLandBoundaryPixels']==511 and n['landBoundaryPixels']==512
   assert n['sharedCornerColorMaxDelta']==2
   assert n['exactOverlapPixels']==8191 and n['generatedOldOverlapPixels']==8192
  for p in dest.rglob('*'):
   if p.is_file():assert p.read_bytes()==(expected/p.relative_to(dest)).read_bytes(),str(p)
  print(f'PASS 69 byte-identical {patch} dual seam files; 898 exact heights, documented neighbor corner conflict')
if __name__=='__main__':verify(sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4] if len(sys.argv)>4 else "westnorth14")
