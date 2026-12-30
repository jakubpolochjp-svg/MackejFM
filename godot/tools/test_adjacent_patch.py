"""Reproduce a dual-seam extension, verify both immutable neighbours."""
import json,tempfile,pathlib,sys
import numpy as np
from adjacent_patch import run,load_grid
from extension_patch import orient,baked_seam
def verify(source,inner,world):
 world=pathlib.Path(world)
 expected=world/'patches/westnorth14'
 neighbor=world/'patches/west14'
 with tempfile.TemporaryDirectory() as td:
  dest=pathlib.Path(td)
  h,s=run(source,inner,world,dest,(-984,1566,40,2334),neighbor)
  assert h['exactOldSeamSamples']==385 and h['exactSharedTileEdges']==112
  assert h['neighbors'][0]['exactOldSeamSamples']==513 and h['neighbors'][0]['correctionMaxM']==0
  assert s['overlapMatchPercent']>99.9 and max(s['overlapChannelMaxDelta'])<=1
  n=s['neighbors'][0]
  assert n['overlapMatchPercent']>99.9 and max(n['overlapChannelMaxDelta'])<=1
  assert n['crossings']['road']=={'old':13,'new':13,'paired':13}
  assert n['crossings']['walk']=={'old':5,'new':5,'paired':5}
  assert n['crossings']['water']=={'old':4,'new':4,'paired':4}
  assert n['exactLandBoundaryPixels']==511 and n['landBoundaryPixels']==512
  assert n['sharedCornerColorMaxDelta']==29
  for p in dest.rglob('*'):
   if p.is_file():assert p.read_bytes()==(expected/p.relative_to(dest)).read_bytes(),str(p)
  print('PASS 69 byte-identical dual seam files; 898 exact heights, 511/512 neighbor color samples (one double-edge corner conflict documented)')
if __name__=='__main__':verify(sys.argv[1],sys.argv[2],sys.argv[3])
