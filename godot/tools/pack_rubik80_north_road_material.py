"""Existing public C401.02 outer-line boundaries delimit the north approach
surface, after the exact earlier CAD registration. The north transition was
visibly green because generic road raster lacked road coverage. No geometry,
lane mark, path, collision, original road atlas, or unverified road extension
is changed. The raster here is an asphalt only material overlay bounded by
the documented outer marking edges and their common support range."""
from pathlib import Path
import numpy as np
from PIL import Image
import struct,zlib,json,hashlib
P=Path(__file__).resolve().parents[1]
src=P/"tools/rubik50_cad_evidence.json";cad=json.loads(src.read_text())
reference=json.loads((P/"tools/rubik49_user_evidence.json").read_text())
mat=np.array(reference["orthoGrid"]["gameToEPSG5514"]);inv=np.linalg.inv(mat[:2])
def game(p):return (np.array(p)-mat[2])@inv
a,b=[game(cad["polygons"][i]["ring"]) for i in [13,45]]
def intersections(poly,z):
    p,q=poly[:-1],poly[1:]
    valid=(np.minimum(p[:,1],q[:,1])<=z)&(np.maximum(p[:,1],q[:,1])>z)
    p,q=p[valid],q[valid]
    return np.sort(p[:,0]+(q[:,0]-p[:,0])*(z-p[:,1])/(q[:,1]-p[:,1]))
# In the north straight/transition, each actual outer marking is present
# from z=233 onward; before that the west outer line ends obliquely, and
# no guessed continuation is included. South area overlaps exact earlier
# traced paving. All bounds below come from the source line polygons.
z0,z1=233.0,260.0
scale=8
origin=np.array([501.,232.]);size=np.array([30.,29.]);w,h=(size*scale).astype(int)
x=origin[0]+(np.arange(w)+.5)/scale
z=origin[1]+(np.arange(h)+.5)/scale
mask=np.zeros((h,w));bounds=[]
def smooth(t):
    t=np.clip(t,0.,1.);return t*t*(3.-2.*t)
for j,zz in enumerate(z):
    if not z0<=zz<=z1:continue
    left,right=intersections(a,zz),intersections(b,zz)
    assert len(left)>=2 and len(right)>=2,zz
    lo,hi=float(left.min()),float(right.max())
    assert 13.5<hi-lo<17.0,(zz,lo,hi)
    # No pixel outside both source outer edges gets material. 0.20m
    # antialias inside edge; gently blend at the documented range ends.
    edge=np.minimum(x-lo,hi-x)
    end=min(zz-z0,z1-zz)
    coverage=smooth(edge/.20)*smooth(end/1.1)
    # Pixel centers with a negative signed edge remain exactly zero.
    mask[j]=coverage;bounds.append([float(zz),lo,hi])
path=P/"world/rubik80_north_road_mask.fm"
Image.fromarray(np.rint(mask*255).astype("uint8"),"L").save(path,format="PNG")
road=(P/"world/rubik52_surface.fm").read_bytes()
raw=zlib.decompress(road[8:]);q=0
for i in range(6):
    n=struct.unpack_from("<I",raw,q)[0];q+=4;f=raw[q:q+n];q+=n
assert f[:8]==b"\x89PNG\r\n\x1a\n" and len(f)==28295
sections=np.array(bounds)
doc={"source":"Registered public C401.02 gray marking polygons 13 and 45, visually identified actual outer road edges in north approach, only common support range. No as-built or extrapolated road claim.","cadEvidenceSHA256":hashlib.sha256(src.read_bytes()).hexdigest(),"sourcePDFSHA256":cad["sources"]["C401.02SHA256"],"sourceSurfaceSHA256":hashlib.sha256(road).hexdigest(),"asphaltTextureSHA256":hashlib.sha256(f).hexdigest(),"maskSHA256":hashlib.sha256(path.read_bytes()).hexdigest(),"originXZ":origin.tolist(),"sizeM":size.tolist(),"pixels":[int(w),int(h)],"pixelSizeM":1/scale,"zRange":[z0,z1],"crossSections":len(bounds),"minHorizontalMarkedWidthM":float(np.min(sections[:,2]-sections[:,1])),"maxHorizontalMarkedWidthM":float(np.max(sections[:,2]-sections[:,1])),"weightedMaterialAreaM2":float(mask.sum()/scale**2),"nonzeroPixels":int((mask>0).sum()),"bounds":bounds}
(P/"tools/rubik80_north_road_mask_qa.json").write_text(json.dumps(doc,indent=2)+"\n")
print({k:v for k,v in doc.items() if k!="bounds"})
for r in json.loads((P/"tools/rubik80_north_green_probe.json").read_text())["rows"]:
    xx,yy,zz=r["hit"];i,j=np.floor((np.array([xx,zz])-origin)*scale).astype(int)
    print(r["pixel"],float(mask[j,i]) if 0<=i<w and 0<=j<h else 0.)
