"""Rasterize only the exact existing lower shoulder plan polygon, never
paint outside it or alter geometry. This is a material mask to stop green
terrain protruding through the already physically verified paved strip."""
from pathlib import Path
import numpy as np,json,zlib,struct,hashlib
from shapely import Polygon,Point,union_all,contains_xy
from PIL import Image
P=Path(__file__).resolve().parents[1]
src=(P/'world/rubik50_shoulders.fm').read_bytes();raw=zlib.decompress(src[8:]);q=0;mesh=[]
for s in range(struct.unpack_from('<I',src,4)[0]):
 fs=[]
 for _ in range(6):
  c=struct.unpack_from('<I',raw,q)[0];q+=4;fs.append(raw[q:q+c]);q+=c
 v=np.frombuffer(fs[0],'<f4').reshape(-1,3)
 ix=np.frombuffer(fs[4],'<i4').reshape(-1,3);mesh.extend(v[ix])
poly=union_all([Polygon(t[:,[0,2]]) for t in mesh if Polygon(t[:,[0,2]]).area>1e-10])
bounds=poly.bounds;x0,z0=np.floor(bounds[:2])-1;x1,z1=np.ceil(bounds[2:])+1
scale=8;w=int((x1-x0)*scale);h=int((z1-z0)*scale)
x=x0+(np.arange(w)+.5)/scale;z=z0+(np.arange(h)+.5)/scale
xx,zz=np.meshgrid(x,z);mask=contains_xy(poly,xx,zz)
# Binary exact pixel-centre coverage; bilinear texture filters only at the
# 0.125m raster border, with no shape expansion beyond half a texel.
im=Image.fromarray((mask*255).astype('uint8'),'L');path=P/'world/rubik75_shoulder_visual_mask.fm';im.save(path,format='PNG')
doc={'source':'Exact original rendered stage50 shoulder triangles union (not photo or synthetic expansion), material treatment only, 0.125m pixel centers. No collision or terrain geometry change.','shouldersSHA256':hashlib.sha256(src).hexdigest(),'maskSHA256':hashlib.sha256(path.read_bytes()).hexdigest(),'originXZ':[float(x0),float(z0)],'sizeM':[float(x1-x0),float(z1-z0)],'pixels':[w,h],'sourceAreaM2':poly.area,'rasterAreaM2':float(mask.sum()/scale**2),'coveragePixels':int(mask.sum())}
(P/'tools/rubik75_shoulder_visual_mask_qa.json').write_text(json.dumps(doc,indent=2)+'\n');print(doc)
