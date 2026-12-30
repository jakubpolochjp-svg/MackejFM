"""Bake the first central district using measured WebGL heights and source parcels."""
from pack import *
from PIL import Image
from scipy.spatial import Delaunay
region=root/'outputs/gd06'
world=json.loads(json.loads((src/'world.js').read_text().split('JSON.parse(')[1].split(');')[0]))
def landscape():
 coarse=np.fromfile(region/'terrain.bin','<i2').reshape(1009,1025)*.01-41
 h=np.empty((2017,2049),'<f4')
 h[::2,::2]=coarse
 h[::2,1::2]=(coarse[:,1:]+coarse[:,:-1])*.5
 h[1::2]=(h[::2][1:]+h[::2][:-1])*.5
 # Retain exact samples including the thresholds in the original high-detail area.
 core=np.fromfile(out/'height.fm','<f4').reshape(577,897)
 h[672:1249,896:1793]=core
 (out/'region.fm').write_bytes(zlib.compress(h.tobytes(),6))
 atlas=Image.open(region/'surface.jpg').convert('RGB')
 atlas.paste(Image.open(root/'outputs/gd04/land.jpg').resize((2688,1728),Image.Resampling.LANCZOS),(2688,2016))
 atlas.resize((3072,3024),Image.Resampling.LANCZOS).save(out/'district.fm','JPEG',quality=94)
 z,x=np.indices((97,129))
 for step in (2,6):
  keep=(x==0)|(x==128)|(z==0)|(z==96)|((x%step==0)&(z%step==0))
  pts=np.stack((x[keep],z[keep]),axis=-1)
  ix=Delaunay(pts).simplices[:,::-1]
  assert np.unique(ix).size==len(pts)
  p=np.column_stack([pts[:,0],np.zeros(len(pts)),pts[:,1]])
  write('region%d.fm'%step,[(p,np.broadcast_to([0,1,0],p.shape),[1]*3,pts/[128,96],ix,b'')])
 data=load(out/'nature.fm')
 data[2]=[t for t in world['trees'] if 40<=t[0]<=2088 and 30<=t[1]<=2046]
 (out/'nature.fm').write_text(json.dumps(data))
 print('Height range',h.min(),h.max(),'trees',len(data[2]))
 return h
if __name__=='__main__':landscape()
