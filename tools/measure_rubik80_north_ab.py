"""Actual same-camera plan image A/B, use original documented material
mask footprint as ROI. Outside-verge ring must not be changed."""
from pathlib import Path
import numpy as np
from PIL import Image
import json,sys,hashlib
P=Path(__file__).resolve().parents[1]
a,b=[np.array(Image.open(p).convert("RGB")).astype(int) for p in sys.argv[1:3]]
assert a.shape==b.shape==(720,1280,3)
doc=json.loads((P/"tools/rubik80_north_road_mask_qa.json").read_text())
mask=np.array(Image.open(P/"world/rubik80_north_road_mask.fm"))
xx,yy=np.meshgrid(np.arange(1280)+.5,np.arange(720)+.5)
gx=538+(xx-640)*.25;gz=295+(yy-360)*.25
i=np.floor((gx-doc["originXZ"][0])/doc["pixelSizeM"]).astype(int)
j=np.floor((gz-doc["originXZ"][1])/doc["pixelSizeM"]).astype(int)
inside=(i>=0)&(i<mask.shape[1])&(j>=0)&(j<mask.shape[0])
cov=np.zeros_like(xx);cov[inside]=mask[j[inside],i[inside]]/255.
core=(cov>.90)&(gz>235.)&(gz<258.)
# nearby off-road zone on west side, deliberately outside source mask.
verge=(cov==0)&(gz>236)&(gz<252)&(gx>502)&(gx<509)
def n(im,selection):
    r,g,b=np.moveaxis(im,-1,0);green=(g>r+12)&(g>b+7)
    return int(np.count_nonzero(green&selection))
out={"beforeSHA256":hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest(),"afterSHA256":hashlib.sha256(Path(sys.argv[2]).read_bytes()).hexdigest(),"materialCorePixels":int(core.sum()),"greenInside":[n(a,core),n(b,core)],"outsideVergePixels":int(verge.sum()),"greenOutsideVerge":[n(a,verge),n(b,verge)],"absoluteDifferenceOutsideVerge":float(np.abs(a-b)[verge].mean())}
print(json.dumps(out,indent=2))
