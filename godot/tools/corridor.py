"""Extend the measured inner district to the east and south on a two-metre grid."""
from transport_geometry import *
from scipy.ndimage import map_coordinates
from shapely import LineString, Point
O=json.loads(json.loads((src/'outer.js').read_text().split('JSON.parse(')[1].split(');')[0]))
def pairs(row):return np.array(row).reshape(-1,2)/10.
def relief():
 data=arr(O['h'],'<i2').reshape(O['gr'],O['gc']).astype('f')*.01-41
 z,x=np.indices((1921,3201),dtype='f')
 y=map_coordinates(data,[(2*z-738-O['box'][1])/10,(2*x+40-O['box'][0])/10],order=1)
 # Match the exact district boundary and feather to the outer survey.
 w=np.clip(1.-np.hypot(np.maximum(x-1024,0),np.maximum(np.maximum(z-1392,384-z),0))/20,0,1)
 base=np.pad(H[::2,::2],((384,528),(0,2176)),mode='edge')
 y+=(base-y)*w
 y[384:1393,:1025]=base[384:1393,:1025]
 print('height',y.min(),y.max(),np.abs(np.diff(y)).max(),flush=True)
 (out/'outer.fm').write_bytes(zlib.compress(y.astype('<f4').tobytes(),4))
 return y
def maps():
 base=Image.new('RGB',(6400,3840),'#99ab72')
 mask=Image.new('L',base.size)
 pen=ImageDraw.Draw(mask);land=ImageDraw.Draw(base)
 def px(points):return [(round(x-40),round(z+738)) for x,z in points]
 area=dict(g='#87a457',k='#aaa99e',r='#b8b2a1',a='#b7ad76',f='#537338',p='#8da060',s='#89ae70',i='#a19d94',o='#819952',c='#76914f',h='#969d72',y='#b2a994')
 for k,row in O['a']:
  land.polygon(px(pairs(row)),area[k])
 for row in O['w']:pen.polygon(px(pairs(row)),255)
 for w,row in O['l']:pen.line(px(pairs(row)),255,width=max(1,round(w)))
 for row in world['water']:pen.polygon(px(row),255)
 widths=dict(primary=8,primary_link=5,secondary=7,secondary_link=5,tertiary=6,tertiary_link=5,residential=5,living_street=4,unclassified=4,service=3,track=3,footway=2,path=1,cycleway=2,steps=1,pedestrian=3)
 for r in sorted(O['r']+world['roads'],key=lambda r:widths.get(r[1],0)):
  _,kind,bridge,surface,line,width,lanes=r[:7]
  if kind not in widths:continue
  w=width or (max(3,min(18,lanes*3)) if lanes else widths[kind])
  pen.line(px(line),90 if kind in ('footway','path','pedestrian','steps','cycleway') else 165,width=max(1,round(w)),joint='curve')
 mask.save(out/'routes.fm','PNG')
 base.resize((3200,1920),Image.Resampling.LANCZOS).save(out/'fields.fm','JPEG',quality=91)
 overview=base.copy()
 for val,col in [(90,'#c9c1b2'),(165,'#686664'),(255,'#3b829c')]:
  overview.paste(col,(0,0,*base.size),mask.point(lambda x:255 if x==val else 0))
 overview.paste(Image.open(out/'district.fm').resize((2048,2016)),(0,768))
 overview.resize((1600,960),Image.Resampling.LANCZOS).save(out/'overview.fm','JPEG',quality=92)
def railway(y):
 line=LineString(load(region/'transport.json')['rail'])
 start,end=[line.project(Point(*p)) for p in [(1585,1945),(5945,2724.6)]]
 points=np.array([line.interpolate(i).coords[0] for i in range(math.ceil(line.length))])
 x,z=points.T
 alt=map_coordinates(y,[(z+738)/2,(x-40)/2],order=1)
 v=np.column_stack([x-1110,alt+.1,z-1070]).astype('<f4')
 (out/'service.fm').write_bytes(v.tobytes())
 print('train',start,end,points[round(end)],np.abs(np.diff(alt)).max())
 (out/'stops.fm').write_text(json.dumps([start,end]))
if __name__=='__main__':
 y=relief();maps();railway(y)
