"""Reproduce the dry track source bundle and independently compare source alignment."""
import json,sys,tempfile
from pathlib import Path
import numpy as np
from riviera_rail_visual import run,js
def verify(source,inner,world):
 world=Path(world)
 target=world/'patches/riviera14/rail_visual.json'
 with tempfile.TemporaryDirectory() as td:
  out=Path(td)/'rail_visual.json'
  d=run(source,inner,world,out)
  assert out.read_bytes()==target.read_bytes()
 _,src=js(source)
 length=0.
 count=0
 for span in d['spans']:
  r=src['rl'][span['sourceLineIndex']]
  assert r[0]==0
  line=np.array(r[1]).reshape(-1,2)/10.
  a=line[:-1]; v=np.diff(line,axis=0); ds=np.linalg.norm(v,axis=1)
  good=ds>1e-8; a=a[good]; v=v[good]; ds=ds[good]
  prefix=np.r_[0,np.cumsum(ds)[:-1]]
  p=np.array(span['points'])
  offsets=p[:,None,:]-a
  t=np.clip(np.sum(offsets*v,axis=2)/ds**2,0,1)
  delta=np.linalg.norm(offsets-t[:,:,None]*v,axis=2)
  closest=np.argmin(delta,axis=1)
  assert delta[np.arange(len(p)),closest].max()<.00001
  along=prefix[closest]+t[np.arange(len(p)),closest]*ds[closest]
  steps=np.linalg.norm(np.diff(p,axis=0),axis=1)
  assert steps.min()>.15 and steps.max()<1.001
  length+=steps.sum()
  count+=len(p)
  assert np.all(np.diff(along)>.15)
 assert len(d['spans'])==4 and abs(length-979.744)<.01
 print(f'PASS byte-identical mapped rail visual, {length:.3f} m, {count} centerline samples, no new service')
if __name__=='__main__':verify(*sys.argv[1:4])
