"""Analytic road and sidewalk distance fields keep diagonal edges smooth at street level."""
from corridor import *
widths=dict(primary=8.2,primary_link=5.3,secondary=6.8,secondary_link=4.9,tertiary=6.1,tertiary_link=4.8,residential=5.1,living_street=4.2,unclassified=4.5,service=3.15,track=2.7,footway=1.65,path=1.15,cycleway=2.45,steps=1.6,pedestrian=3.1)
walk=('footway','path','pedestrian','steps','cycleway')
def build(inner):
 scale=2 if inner else 1
 z0=30 if inner else -738
 raw=np.asarray(Image.open(out/('network.fm' if inner else 'routes.fm')))
 height,width=raw.shape
 data=np.zeros((height,width,3),dtype='u1')
 data[:,:,0]=(raw==255)*255
 def paint(x,z,u,v,r,k):
  # Pixel centres correspond to the same UV positions on both region grids.
  x=(x-40)*scale-.5;z=(z-z0)*scale-.5
  u=(u-40)*scale-.5;v=(v-z0)*scale-.5
  margin=r+1.6
  left=max(0,int(min(x,u)-margin));top=max(0,int(min(z,v)-margin))
  right=min(width,math.ceil(max(x,u)+margin));bottom=min(height,math.ceil(max(z,v)+margin))
  if left>=right or top>=bottom:return
  dx=u-x;dz=v-z
  if abs(dx)+abs(dz)<.001:return
  xx=np.arange(left,right,dtype='f')-x
  zz=np.arange(top,bottom,dtype='f')[:,None]-z
  t=np.clip((xx*dx+zz*dz)/(dx*dx+dz*dz),0,1)
  dist=r-np.hypot(xx-t*dx,zz-t*dz)
  values=np.clip(127.5+dist*92.,0,255).astype('u1')
  field=data[top:bottom,left:right,k]
  np.maximum(field,values,out=field)
 for row in (world['roads'] if inner else world['roads']+O['r']):
  name,kind,bridge,surface,line,w,lanes=row[:7]
  if kind not in widths:continue
  if inner and (bridge or surface in ['ground','unpaved','sett','paving_stones'] or name=='Zámecké náměstí'):continue
  w=w or (max(2.65,min(18,lanes*(2.7 if kind=='service' else 3.05))) if lanes and kind not in walk else widths[kind])
  for (x,z),(u,v) in zip(line,line[1:]):
   paint(x,z,u,v,max(.68,w*.5*scale),2 if kind in walk else 1)
 dest=out/('streets.fm' if inner else 'roads.fm')
 if inner:
  from build_lane_paint import paint as bake_lanes
  data=bake_lanes(data)
 Image.fromarray(data).save(dest,'PNG',compress_level=4)
 print(dest,dest.stat().st_size,flush=True)
if __name__=='__main__':build(True);build(False)
