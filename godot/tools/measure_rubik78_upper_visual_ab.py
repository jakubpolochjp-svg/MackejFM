"""Both inputs must be actual identical stage77/78 northMain camera JPEGs.
This is pixel evidence of a small green artifact, not proof of entire zone."""
import hashlib,sys,json
from pathlib import Path
import numpy as np
from PIL import Image
files=[Path(p) for p in sys.argv[1:]]
assert len(files)==2
pics=[np.asarray(Image.open(p).convert("RGB")).astype(int) for p in files]
assert pics[0].shape==pics[1].shape==(720,1280,3)
out={"inputHashes":[hashlib.sha256(p.read_bytes()).hexdigest() for p in files],"rois":{}}
for name,(x0,y0,x1,y1) in {"interior":(730,480,850,520),"outer_verge":(570,525,650,575)}.items():
  values=[]
  for x in pics:
    a=x[y0:y1,x0:x1];r,g,b=np.moveaxis(a,-1,0)
    values.append({"dominantGreen5_12":int(((g>r+5)&(g>b+12)).sum()),"dominantGreen15":int(((g>r+15)&(g>b+15)).sum())})
  out["rois"][name]={"boundsXYXY":[x0,y0,x1,y1],"counts":values}
print(json.dumps(out,indent=2))
