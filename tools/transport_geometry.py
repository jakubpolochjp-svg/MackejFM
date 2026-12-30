"""Generate network materials, right-of-way geometry and rail strips from mapped lines."""
from district import *
from PIL import ImageDraw
from collections import defaultdict
import math
H=np.frombuffer(zlib.decompress((out/'region.fm').read_bytes()),'<f4').reshape(2017,2049)
def ground(x,z):
 u,v=np.clip(x-40,0,2047.99),np.clip(z-30,0,2015.99)
 i,j=int(u),int(v)
 return (H[j,i]*(1-u+i)+H[j,i+1]*(u-i))*(1-v+j)+(H[j+1,i]*(1-u+i)+H[j+1,i+1]*(u-i))*(v-j)
def network():
 mask=Image.new('L',(4096,4032))
 pen=ImageDraw.Draw(mask)
 def coords(points):return [(round((x-40)*2),round((z-30)*2)) for x,z in points]
 widths=dict(primary=8.2,primary_link=5.3,secondary=6.8,secondary_link=4.9,tertiary=6.1,tertiary_link=4.8,residential=5.1,living_street=4.2,unclassified=4.5,service=3.15,track=2.7,footway=1.65,path=1.15,cycleway=2.45,steps=1.6,pedestrian=3.1)
 for r in sorted(world['roads'],key=lambda r:widths.get(r[1],0)):
  name,kind,bridge,surface,line,width,lanes=r[:7]
  if kind not in widths or bridge or surface in ['ground','unpaved']:continue
  w=width or (max(2.65,min(18,lanes*(2.7 if kind=='service' else 3.05))) if lanes and kind not in ('path','footway','steps','cycleway') else widths[kind])
  value=90 if kind in ('footway','path','pedestrian','steps','cycleway') else 165
  if surface in ('sett','paving_stones') or name=='Zámecké náměstí':continue
  pen.line(coords(line),value,width=max(1,round(w*2)),joint='curve')
 for lake in world['water']:pen.polygon(coords(lake),255)
 mask.save(out/'network.fm','PNG')
def add(q,v,tex):
 p,ix,uv=q
 k=len(p);p.extend(v)
 ix.extend([k,k+1,k+2,k,k+2,k+3]);uv.extend(tex)
def batch(prefix,bins):
 keys=[]
 for (x,z),q in bins.items():
  p,ix,uv=q
  name=prefix+str(x)+'_'+str(z)
  write(name+'.fm',[(np.array(p)-[1110,0,1070],None,[1]*3,uv,ix,b'')])
  keys.append(name)
 (out/(prefix+'.fm')).write_text(json.dumps(keys))
def tracks():
 bins=defaultdict(lambda:([],[],[]))
 length=0
 for line in world['rails']:
  dist=0
  for (x,z),(u,v) in zip(line,line[1:]):
   L=math.hypot(u-x,v-z)
   if L<.02:continue
   nx,nz=(v-z)/L,(x-u)/L
   n=math.ceil(L/1.35)
   def side(t,o):
    a=x+(u-x)*t+nx*o;b=z+(v-z)*t+nz*o
    return (a,ground(a,b)+.085,b)
   last=[side(0,o) for o in (-1.59,0,1.59)]
   for j in range(1,n+1):
    a=x+(u-x)*j/n;b=z+(v-z)*j/n
    if 40<a<2088 and 30<b<2046:
     end=[side(j/n,o) for o in (-1.59,0,1.59)]
     q=bins[int(a/128),int(b/128)]
     for k in (0,1):
      l,r=(k-1)*1.59,k*1.59
      add(q,[last[k],end[k],end[k+1],last[k+1]],[(l,dist),(l,dist+L/n),(r,dist+L/n),(r,dist)])
     length+=L/n;last=end
    else:last=[side(j/n,o) for o in (-1.59,0,1.59)]
    dist+=L/n
 batch('track',bins)
 print('rail metres',round(length))
if __name__=='__main__':network();tracks()
