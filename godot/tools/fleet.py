"""Combine the credited traffic exteriors, interior liners, lamps and wheels into one draw per car."""
from pack import *
def read(file):
 line=(src/file).read_text().split('\n')[1]
 return json.loads('{'+line.split('={')[-1].rstrip(';'))
specs={'octestate':(2.686,.779,.317),'brok':(2.55,.713,.340),'prach':(2.933,.824,.374),'mlada':(2.686,.766,.315)}
full=read('batch-car-exteriors.js')
full.update(octestate=read('octavia_estate.js'),mlada=read('batch-car-oct14.js'))
low=read('traffic-fleet174.js')
profiles=(root/'Frydek-Mistek.html').read_text().split('function fleet174Liner(kind,cabin){')[1].split('};')[0]
colors={'paint':'ffffff','glass':'445e70','metal':'919a9f','head':'e3f2ff','lamp':'e3f2ff','tail':'aa2131','rim':'969b9d','tire':'1e2125','liner':'181c1e'}
def build(kind,exterior,near):
 pts=[];ix=[];uv=[];rgb=[];norm=[];offset=0
 def add(name,v,indices,normals=None):
  nonlocal offset
  v=np.asarray(v);indices=np.asarray(indices).reshape(-1,3)
  pts.extend(v);ix.extend(indices+offset);offset+=len(v)
  if normals is None:
   a,b,c=v[indices].transpose(1,0,2);cross=np.cross(b-a,c-a)
   normals=np.zeros_like(v,dtype=float)
   for col in indices.T:np.add.at(normals,col,cross)
  normals/=np.maximum(1e-8,np.linalg.norm(normals,axis=1,keepdims=True))
  norm.extend(normals)
  tint=(np.array(list(bytes.fromhex(colors.get(name,'25282b'))))/255.)**2.2
  rgb.extend([tint]*len(v))
  uv.extend([(1 if name=='paint' else 0,2 if name=='tail' else 1 if name in ['head','lamp'] else 0)]*len(v))
 for name,row in exterior.items():
  v=arr(row[0],'<i2').reshape(-1,3)/2000.
  indices=arr(row[2 if near else 1],'<u2')
  normals=arr(row[1],'i1').reshape(-1,3)/127. if near else None
  add(name,v,indices,normals)
 profile=json.loads(re.search(kind+r':(\[\[.*\]\])',profiles)[1].replace(',.',',0.').replace('-.','-0.').replace('[.','[0.'))
 v=[];faces=[]
 for z,w,h in profile:
  bottom=.28 if kind=='prach' else .21
  v.extend([[-w,bottom,z],[w,bottom,z],[w*.85,h,z],[-w*.85,h,z]])
 for i in range(4,len(v),4):
  for j in range(4):
   a=i+j;b=i+(j+1)%4;faces.extend([[a-4,b-4,b],[a-4,b,a]])
 n=len(v)-4
 faces.extend([[0,2,1],[0,3,2],[n,n+1,n+2],[n,n+2,n+3]])
 add('liner',v,faces)
 wheelbase,half,r=specs[kind]
 for side in (-1,1):
  for z in (-wheelbase/2,wheelbase/2):
   for name,radius,width,x in [('tire',r,.212,side*half),('rim',r*.68,.02,side*(half+.111))]:
    v=[];faces=[]
    steps=16 if near else 10
    for i in range(steps):
     angle=2*np.pi*i/steps
     for sign in (-1,1):v.append([x+sign*width/2,r+radius*np.cos(angle),z+radius*np.sin(angle)])
     a=2*i;b=(a+2)%(steps*2)
     faces.extend([[a,b,b+1],[a,b+1,a+1]])
     if i and i+1<steps:faces.extend([[0,b,a],[1,a+1,b+1]])
    add(name,v,faces)
 print(kind,near,len(ix),np.min(pts,axis=0),np.max(pts,axis=0))
 write('fleet_'+kind+('_near' if near else '')+'.fm',[(pts,norm,rgb,uv,ix,b'')])
for kind in specs:
 build(kind,full[kind],True)
 build(kind,low[kind]['hi'],False)
