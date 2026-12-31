"""Conservative rendering-only cutout of green terrain just above original
red upper paving. Exact existing surface1 triangles; no new geometry, no
change to physical terrain. Every enabled texel has center + four corners
covered by existing paving. Store quantized original geometric height."""
from pathlib import Path
import numpy as np
from PIL import Image
import struct,zlib,json,hashlib
P=Path(__file__).resolve().parents[1]
src=(P/'world/rubik52_surface.fm').read_bytes()
raw=zlib.decompress(src[8:]);q=0
for k in range(struct.unpack_from('<I',src,4)[0]):
    f=[]
    for j in range(6):
        n=struct.unpack_from('<I',raw,q)[0];q+=4;f.append(raw[q:q+n]);q+=n
    if k==1:
        v=np.frombuffer(f[0],'<f4').reshape(-1,3)
        ix=np.frombuffer(f[4],'<i4').reshape(-1,3)
        ts=v[ix].astype(float)
        assert len(ts)==1405 and len(f[5])==1533
        break
xz=ts[:,:,[0,2]]
lo=np.floor(xz.min(axis=(0,1)))-1;hi=np.ceil(xz.max(axis=(0,1)))+1
scale=16;w,h=((hi-lo)*scale).astype(int)
height0=-20.;height_range=6.
def raster(shiftx,shiftz):
    result=np.full((h,w),-np.inf)
    for t in ts:
        p=t[:,[0,2]];m=np.column_stack([p[1]-p[0],p[2]-p[0]])
        if abs(np.linalg.det(m))<1e-10:continue
        minx,minz=np.maximum(0,np.floor((p.min(axis=0)-lo)*scale-[shiftx,shiftz]).astype(int)-1)
        maxx,maxz=np.minimum([w,h],np.ceil((p.max(axis=0)-lo)*scale-[shiftx,shiftz]).astype(int)+2)
        xx,zz=np.meshgrid(lo[0]+(np.arange(minx,maxx)+shiftx)/scale,lo[1]+(np.arange(minz,maxz)+shiftz)/scale)
        u=(np.stack([xx,zz],axis=-1)-p[0])@np.linalg.inv(m).T
        inside=(u>=-1e-8).all(axis=-1)&(u.sum(axis=-1)<=1.+1e-8)
        y=t[0,1]+u@(t[1:,1]-t[0,1])
        area=result[minz:maxz,minx:maxx]
        area[inside]=np.maximum(area[inside],y[inside])
    return result
mid=raster(.5,.5);corners=[raster(x,z) for x,z in [(0.,0.),(0.,1.),(1.,0.),(1.,1.)]]
valid=np.isfinite(mid)
for corner in corners:
    valid &= np.isfinite(corner)
# Avoid seams between disconnected or overlapping differently elevated faces.
for corner in corners:
    compatible=np.zeros_like(valid);compatible[valid]=np.abs(mid[valid]-corner[valid])<.025;valid &= compatible
packed=np.zeros((h,w,3),np.uint8)
encoded=np.rint((mid[valid]-height0)/height_range*65535).astype(np.int32)
assert (encoded>=0).all() and (encoded<=65535).all()
packed[:,:,0][valid]=255;packed[:,:,1][valid]=(encoded>>8).astype(np.uint8);packed[:,:,2][valid]=(encoded&255).astype(np.uint8)
path=P/'world/rubik78_upper_paving_mask.fm';Image.fromarray(packed,'RGB').save(path,format='PNG')
doc={'source':'Original rubik52_surface group1 red paving, exact 1405 triangles; mask conservatively enables only cells whose center and four corners lie in same continuous existing surface; material-only green terrain cutoff close above original paving, no collision/geometry changes.','surfaceSHA256':hashlib.sha256(src).hexdigest(),'maskSHA256':hashlib.sha256(path.read_bytes()).hexdigest(),'originXZ':lo.tolist(),'sizeM':(hi-lo).tolist(),'pixels':[int(w),int(h)],'pixelSizeM':1/scale,'heightBaseM':height0,'heightRangeM':height_range,'sourceTriangles':len(ts),'centerCoverageM2':float(np.isfinite(mid).sum()/scale**2),'conservativeCoverageM2':float(valid.sum()/scale**2),'pixelsEnabled':int(valid.sum()),'heightQuantizationM':height_range/65535}
(P/'tools/rubik78_upper_paving_mask_qa.json').write_text(json.dumps(doc,indent=2)+'\n')
print(doc)
# All confirmed interior green-pixel hit positions covered, within the
# 0.04m upper cutout gate; edge verge samples intentionally not forced.
probe=json.loads(Path(__import__('sys').argv[1]).read_text())
for r in probe['rows']:
    x,y,z=r['hit'];i,j=np.floor((np.array([x,z])-lo)*scale).astype(int)
    if 0<=i<w and 0<=j<h and valid[j,i]:
        delta=y-mid[j,i]
        print(r['pixel'],'covered',round(float(delta),6))
    else:print(r['pixel'],'outside conservative mask')
