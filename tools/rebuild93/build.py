"""Reconstruct street exteriors from version 92 parcel buffers and aggregate colour swatches.
Run only in an isolated copy of Godot 92 with the version 93 tools/rebuild93 folder.
Uses numpy, Pillow, shapely 2 and the original world.js and outer.js in ../fm-data.
The inputs include exact offsets checked against the complete original block geometry.
"""
from pathlib import Path
import numpy as np,json,hashlib,zlib,struct,math
from shapely import Polygon,Point,STRtree,LineString
from collections import Counter
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pack
folder=Path(__file__).resolve().parent
assert Path.cwd()==folder.parents[1], "Run from godot/ in an isolated copy of version 92"
w=Path('world')
read=lambda p:json.loads(Path(p).read_text())
base=lambda n:read(w/(n+'.fm'))
for fn,sha in read(folder/'inputs.json').items():
 assert hashlib.sha256(Path(fn).read_bytes()).hexdigest()==sha,fn
rows=base('neighborhood')
assert len(rows)==883
have={r[0] for r in rows}
targets={r[0]:r for r in read('tools/audit216.json')['rows'] if r[0] not in have}
starts=read(folder/'starts.json')
groups=dict(read(w/'blocks.fm')+read(w/'suburbs.fm'))
raw=json.loads(json.loads(Path('../fm-data/world.js').read_text().split('JSON.parse(')[1].split(');')[0]))
outer=json.loads(json.loads(Path('../fm-data/outer.js').read_text().split('JSON.parse(')[1].split(');')[0]))
polys={r[0]:Polygon(r[2][0],r[2][1:]).buffer(0) for r in raw['buildings']}
for a,h,_,_,name,i in outer['b']:
 if len(a)>=6:polys.setdefault('OB.'+str(i),Polygon(np.array(a).reshape(-1,2)/10.).buffer(0))
keys=list(polys);tree=STRtree(list(polys.values()))
def block(id):
 k=targets[id][4];l=groups[k];o=l.index(id)
 data=zlib.decompress((w/(k+'.fm')).read_bytes()[8:]);arr=[]
 for d,n in [('f',3),('f',3),('B',4),('f',2),('i',3)]:
  size=struct.unpack_from('<I',data)[0];arr.append(np.frombuffer(data[4:4+size],d).reshape(-1,n));data=data[4+size:]
 p,n,c,uv,ix=arr
 lo=starts[id];hi=starts[l[o+1]] if o+1<len(l) else len(p)
 t=ix[(ix[:,0]>=lo)&(ix[:,0]<hi),::-1]-lo
 assert t.min()>=0 and t.max()<hi-lo
 return p[lo:hi].astype(float),c[lo:hi,:3],uv[lo:hi],t

from PIL import Image
import io
pal=read(folder/'palette.json')
lod=base('new_lod');props=base('legacy_import_pbr');maps=read('../../base93/legacy_map_index.fm')
slots={};report=[]
def finish(name,amount):
 src=np.asarray(Image.open(w/(name+'.fm')).convert('L'),dtype=float)
 a=np.clip(243+(src-src.mean())*amount,145,255).astype('uint8')
 data=io.BytesIO();Image.fromarray(a).save(data,'PNG');blob=data.getvalue()
 sha=hashlib.sha256(blob).hexdigest();key=sha[:24]
 maps['images'][key]=dict(sha256=sha,bytes=len(blob))
 (w/'legacy_maps'/(key+'.fm')).write_bytes(blob)
 return key
textures=[finish('plaster_grain',.55),finish('roof_tiles',.86),None]
region=np.frombuffer(zlib.decompress((w/'region.fm').read_bytes()),'<f4').reshape(2017,2049)
east=np.frombuffer(zlib.decompress((w/'outer.fm').read_bytes()),'<f4').reshape(1921,3201)
def grade(pt):
 x,z=pt+[1110,1070]
 if 40<=x<2088 and 30<=z<2046:a,u,v=region,x-40,z-30
 else:a,u,v=east,(x-40)/2,(z+738)/2
 i,j=int(u),int(v);u-=i;v-=j
 return float((a[j,i]*(1-u)+a[j,i+1]*u)*(1-v)+(a[j+1,i]*(1-u)+a[j+1,i+1]*u)*v)
def linear(c):return (np.clip(c,0,255)/255.)**2.2
for id,r in targets.items():
 p,c,uv,t=block(id);poly=polys[id];anchor=(p.min(0)+p.max(0))*.5
 color,roof,name=pal[id];color=np.array(color,dtype=float)
 historic=id=='BU.29274623';green=id=='BU.29274575'
 if id=='BU.29274825':color=np.array([239.,217.,157.])
 if not historic and color.mean()<95:color=.45*color+np.array([111,104,96])
 roof=roof or [125,99,81]
 shell=[];tiles=[];glass=[];trim=[]
 def emit(dst,pts,c,tex=None):
  if tex is None:
   a=np.array(pts);b=a-a[0];axis=b[1]/max(np.linalg.norm(b[1]),.00001)
   tex=np.stack([b@axis,np.linalg.norm(np.cross(axis,b),axis=1)],1)/4.
  dst.append((pts,c,tex))
 for face in t:
  pts=p[face];v=np.cross(pts[1]-pts[0],pts[2]-pts[0])
  top=abs(v[1])>.1*np.linalg.norm(v)
  if top:emit(tiles,pts,roof,pts[:,[0,2]]/3)
  else:emit(shell,pts,color,np.stack([(pts[:,0]+pts[:,2])/4,pts[:,1]/4],1))
 bare='SIMPLIFIED' in r[6] or 'RECONSTRUCTION' in r[6]
 walls=0;windows=0;door=None;best=-1
 for i in range(len(p)-3):
  if not (uv[i,0]==0 and uv[i,1]<0 and uv[i+1,1]>0 and uv[i+2,1]==uv[i+1,1]):continue
  a=p[i,[0,2]];b=p[i+2,[0,2]];L=np.linalg.norm(b-a)
  if L<.65:continue
  D=(b-a)/L;N=np.array([D[1],-D[0]])
  line=LineString([a+D*.22+[1110,1070],b-D*.22+[1110,1070]])
  if any(keys[j]!=id and polys[keys[j]].distance(line)<.18 for j in tree.query(line.buffer(.2))):continue
  if poly.contains(Point((a+b)*.5+N*.09+[1110,1070])):continue
  walls+=1;h=p[i+1,1];ground=grade((a+b)*.5)
  def point(u,y,d):
   x,z=a+D*u+N*d;return [x,y,z]
  def rect(dst,x1,x2,y1,y2,d,col):
   emit(dst,[point(x1,y1,d),point(x1,y2,d),point(x2,y2,d),point(x2,y1,d)],col)
  def ledge(x1,x2,y1,y2,d,col):
   rect(trim,x1,x2,y1,y2,d,col)
   emit(trim,[point(x1,y2,0),point(x2,y2,0),point(x2,y2,d),point(x1,y2,d)],col)
   emit(trim,[point(x1,y1,d),point(x2,y1,d),point(x2,y1,0),point(x1,y1,0)],np.asarray(col)*.65)
  frame=np.array([238,228,203] if historic else [225,222,210])
  ledge(.01,L-.01,h-.22,h-.06,.105,frame*.92)
  rect(shell,0,L,p[i,1],ground+.38,.012,color*.64)
  if L<2 or h-ground<2.1:continue
  front=historic and i in (4,8)
  if front:ground=grade(np.array([526.1,238.3]))
  levels=4 if front else max(1,min(15,round((h-ground)/3.12)))
  if bare:levels=max(1,int(uv[i+1,1]))
  if green and i==16:levels=3
  H=(h-ground)/levels
  bays=(4 if i==4 else 3) if front else max(1,round(L/(3.45 if green else 2.98)))
  if bare:bays=max(1,int(uv[i+2,0]))
  if front:
   rect(shell,.01,L-.01,p[i,1],ground+H,.019,frame)
   rect(shell,.01,L-.01,h-H,h-.23,.019,[199,158,92])
   for f in range(1,levels):ledge(.01,L-.01,ground+f*H-.07,ground+f*H+.08,.14,frame)
  elif levels>2:
   rect(shell,.01,L-.01,ground+H-.13,ground+H,.023,color*.8)
  if not bare and not historic and L>best and L>4 and h-ground>2.65:
   best=L;door=(a.copy(),D.copy(),N.copy(),L/(2*bays),min(H*.82,2.38))
  for f in range(levels):
   n=(2 if i==4 else 1) if front and f==0 else bays
   if front and f==3:n=2
   for j in range(n):
    mid=L*(j+.5)/n;wide=front and f==0
    width=min(L/n*(.76 if wide else .57),3.35 if wide else 1.65)
    left=mid-width/2;right=mid+width/2
    g=grade(a+D*mid)
    bottom=ground+H*f+min(.88,H*.27)
    if f==0:bottom=max(bottom,g+.32)
    top=ground+H*(f+.79)
    if wide:bottom=g+.08;top-=.48
    if top-bottom<.6:continue
    windows+=1
    tint=[54+8*((f+j)%3),73+6*(j%3),83+7*(f%3)]
    rect(shell,left-.09,right+.09,bottom-.09,top+.085,.042,frame)
    rect(glass,left,right,bottom,top,.06,tint)
    rect(trim,mid-.032,mid+.032,bottom,top,.075,frame*.90)
    rect(trim,left,right,top-.39,top-.335,.08,frame*.9)
    ledge(left-.125,right+.125,bottom-.14,bottom-.056,.13,frame)
    if wide:
     for step in range(12):
      t0,t1=np.arange(step,step+2)*math.pi/12
      def arc(t,s):return point(mid+math.cos(t)*s,top+math.sin(t)*s*.52,.067)
      emit(glass,[point(mid,top,.067),arc(t1,width/2),arc(t0,width/2)],tint)
 if door:
  a,D,N,mid,height=door
  g=grade(a+D*mid+N*.18)
  rect(shell,mid-.9,mid+.9,g-.12,g+height+.32,.142,color)
  rect(shell,mid-.69,mid+.69,g-.11,g+height+.14,.147,frame)
  rect(glass,mid-.58,mid+.58,g-.12,g+height,.16,[63,55,47])
  rect(trim,mid-.43,mid+.43,g+.85,g+height-.15,.165,[70,88,96])
  rect(trim,mid+.32,mid+.39,g+.83,g+1.13,.171,[209,183,119])
  ledge(mid-.75,mid+.75,g+height+.14,g+height+.24,.18,frame)
 parts=[];runs=[];mats={}
 for part,items in enumerate([shell+trim,tiles,glass]):
  if not items:continue
  points=[];colors=[];tex=[];ix=[];far=0
  for j,(verts,col,coords) in enumerate(items):
   offset=len(points);points.extend(verts);colors.extend([col]*len(verts));tex.extend(coords if coords is not None else [[0.,0.]]*len(verts))
   ix.append([offset,offset+1,offset+2])
   if len(verts)==4:ix.append([offset,offset+2,offset+3])
   if part==0 and j+1==len(shell):far=len(ix)*3
  key=textures[part]
  mats[str(len(parts))]=dict(imageKey=key,roughness=[.87,.78,.28][part],metallic=0)
  parts.append((np.array(points)-anchor,None,linear(np.array(colors)),tex,np.array(ix),b'@'+key.encode() if key else b''))
  runs.append([0,far] if far and trim else [])
 assert len(parts)>=2
 slot=884+len(slots);slots[id]=slot
 pack.write(id+'.fm',parts);lod[id]=runs;props['models'][id]=mats
 count=sum(len(q[4]) for q in parts)
 rows.append([id,r[2].split(',')[0],*anchor.tolist(),count,'REBUILT_'+r[1],slot])
 pt=poly.representative_point()
 report.append(dict(id=id,slot=slot,triangles=count,block=r[4],roof=[pt.x-1110,pt.y-1070],windows=windows,fronts=walls,source=r[1],simple=bare))
for prefix in ['block','suburb']:
 owners=base(prefix+'_owners')
 for k,l in groups.items():
  if not k.startswith(prefix+'_') or not set(l)&slots.keys():continue
  old=owners.get(k,[]);prior=dict(zip(old[::2],old[1::2]));new=[]
  for key in l:
   v=starts[key];assert key not in slots or not prior.get(v)
   code=slots.get(key,prior.get(v,0))
   if code or new:new.extend([v,code])
  assert set(prior)<=set(new[::2])
  owners[k]=new
 (w/(prefix+'_owners.fm')).write_text(json.dumps(owners,separators=(',',':')))
for n,obj in [('neighborhood',rows),('new_lod',lod),('legacy_import_pbr',props),('legacy_map_index',maps)]:
 (w/(n+'.fm')).write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':')))
Path('tools/rebuilt93.json').write_text(json.dumps(report,indent=1))
print(len(report),sum(m['triangles'] for m in report),sum(m['windows'] for m in report),sum(not m['windows'] for m in report))
