from pack import *
cache=root/'outputs/gd04'
h=np.array(load(cache/'heights.json'),dtype='<f4').reshape(577,897)-41
(out/'height.fm').write_bytes(h.tobytes())
z,x=np.indices((97,129))
a=(x+z*129)[:-1,:-1].ravel()
i=np.column_stack((a,a+129,a+1,a+1,a+129,a+130))
# Keep each original 1 m edge vertex in both levels. The remote surface is
# coarser inside the tile, so transitions cannot open cracks between neighbours.
from PIL import Image
from scipy.spatial import Delaunay
atlas=Image.open(cache/'land.jpg').convert('RGB')
def jpeg(image):
 buf=io.BytesIO()
 image.save(buf,format='JPEG',quality=93,subsampling=0)
 return buf.getvalue()
overview=jpeg(atlas.resize((1792,1152),Image.Resampling.LANCZOS))
dz,dx=np.gradient(h)
norm=np.stack((-dx,np.ones_like(h),-dz),axis=-1)
norm/=np.linalg.norm(norm,axis=2,keepdims=True)
norm=np.rint(norm*256)/256
edge=(x==0)|(x==128)|(z==0)|(z==96)
keep=(edge|((x%4==0)&(z%4==0))).ravel()
far_ix=Delaunay(np.stack((x,z),axis=-1).reshape(-1,2)[keep]).simplices[:,::-1]
assert np.unique(far_ix).size==keep.sum()
for j in range(42):
 u,v=x+(j%7)*128,z+(j//7)*96
 p=np.stack((u-174,h[v,u],v-368),axis=-1).reshape(-1,3)
 uv=np.stack((u/896,v/576),axis=-1).reshape(-1,2)
 normals=norm[v,u].reshape(-1,3)
 write('far%d.fm'%j,[(p[keep],normals[keep],[1]*3,uv[keep],far_ix,overview if not j else b'')])
 # Eight texels of overlap for linear filtering and mip generation.
 pixels=uv*np.array(atlas.size)
 lo=np.maximum(0,np.floor(pixels.min(0)).astype(int)-8)
 hi=np.minimum(atlas.size,np.ceil(pixels.max(0)).astype(int)+8)
 patch=atlas.crop((*lo,*hi))
 write('land%s.fm'%(j or ''),[(p,normals,[1]*3,(pixels-lo)/(hi-lo),i,jpeg(patch))])
def merge(parts,off,which):
 pp=[];ii=[];cc=[];k=0
 for part in parts:
  v=np.asarray(part['pos']).reshape(-1,3)-off
  ix=np.asarray(part['ix'])
  for g in part['groups']:
   t=ix[g['start']:g['start']+g['count']]
   if len(t)==0:continue
   j,s=np.unique(t,return_inverse=True)
   col=np.array(part['colors'][g['materialIndex']])
   colors=np.ones((len(j),3))*col
   if part.get('rgb'):colors*=np.array(part['rgb']).reshape(len(v),-1)[j,:3]
   pp.extend(v[j]);ii.extend(s+k);cc.extend(colors);k+=len(j)
 print(which,len(pp),np.min(pp,0),np.max(pp,0))
 return (np.array(pp),None,np.array(cc),[],np.array(ii),b'')
world=json.loads(json.loads((src/'world.js').read_text().split('JSON.parse(')[1].split(');')[0]))
poly=np.array(world['fountain']);center=poly.mean(0)
X,Z=np.rint(center).astype(int);base=h[Z-702,X-936]+41
parts=load(cache/'props.json')
def ring(r,y):return np.array([[x,base+y,z] for x,z in center+(poly-center)*r])
def band(a,b,col):
 n=len(poly);t=np.arange(n);v=(t+1)%n
 parts.append(dict(pos=np.vstack([a,b]).tolist(),ix=np.column_stack([t,t+n,v,v,t+n,v+n]).ravel().tolist(),groups=[dict(start=0,count=n*6,materialIndex=0)],colors=[col]))
profile=[(1.08,-.28),(1.08,.16),(.96,.22),(.96,.74),(1.02,.78),(1.02,.94),(.86,.94),(.86,.69)]
for k,(a,b) in enumerate(zip(profile,profile[1:])):band(ring(*a),ring(*b),[.39,.38,.35] if k%2==0 else [.26,.25,.23])
band(ring(.86,.69),ring(0,.69),[.08,.26,.31])
def post(x,z,y,profile,col):
 angles=np.arange(len(poly))*2*np.pi/len(poly)
 def layer(r,h):return np.array([x+r*np.cos(angles),np.full(len(poly),y+h),z+r*np.sin(angles)]).T
 for a,b in zip(profile,profile[1:]):band(layer(*a),layer(*b),col)
iron=[.021,.034,.029]
for x,z in load(cache/'lamps.json'):
 y=h[round(z)-702,round(x)-936]+41
 post(x,z,y,[(.18,-.21),(.18,.09),(.135,.12),(.1,.56),(.065,.64),(.049,3.2),(.18,3.31)],iron)
 post(x,z,y,[(.13,3.31),(.21,3.77)],[.95,.86,.61])
 post(x,z,y,[(.25,3.77),(.24,3.81),(.047,3.94),(0,4.05)],iron)
write('props.fm' ,[merge(parts,[1110,41,1070],'props')])
surfaces=[]
for j,wheel in enumerate(load(cache/'car.json')[:4]):
 center_axle=[-.779 if j<2 else .779,.317,-1.343 if j%2==0 else 1.343]
 write('wheel%d.fm'%j,[merge([wheel],center_axle,'wheel')])
data=json.loads((src/'octavia_estate.js').read_text().split('.octaviaEstate=')[1].strip().rstrip(';'))
colors=dict(trim=[.016,.019,.02],paint=[.023,.137,.2],metal=[.24,.3,.31],glass=[.038,.081,.11],lamp=[.72,.84,.92],tail=[.58,.018,.024])
for part,(pos,n,ix) in data.items():
 surfaces.append((arr(pos,'<i2').reshape(-1,3)/2000,arr(n,'i1').reshape(-1,3)/127,colors[part],[],arr(ix,'<u2'),b''))
liner=[];faces=[]
for z,w,y in [(-2.13,.53,.58),(-1.85,.64,.78),(-.95,.67,.91),(-.25,.68,1.36),(.16,.68,1.442),(1.5,.68,1.426),(2.12,.64,1.24),(2.34,.65,.83)]:
 k=len(liner)
 liner.extend([[-w,.21,z],[w,.21,z],[.85*w,y,z],[-.85*w,y,z]])
 if k:
  for j in range(4):
   a,b=k+j,k+(j+1)%4
   faces.extend([a-4,b-4,b,a-4,b,a])
faces.extend([0,2,1,0,3,2,k,k+1,k+2,k,k+2,k+3])
surfaces.append((liner,None,[.011,.012,.014],[],faces,b''))
write('car.fm',surfaces)
(out/'nature.fm').write_text(json.dumps([center.tolist(),load(cache/'lamps.json'),load(cache/'trees.json')]))
rig=json.loads((src/'batch-rig-civilians.js').read_text().split('.batchRig=')[1].rstrip(';\n '))['models']['r97_13']
tex=base64.b64decode(rig['tex'].split(',')[1])
frames=load(cache/'frames.json')
print('frames',len(frames))
for i,parts in enumerate(frames):
 q=max(parts,key=lambda x:len(x['pos']))
 p=np.array(q['pos']).reshape(-1,3)
 p[:,1]-=p[:,1].min()
 uv=np.array(q['uv'],dtype=float).reshape(-1,2)
 if uv.max()>1:uv/=65535.
 if i<2:print(p.shape,p.min(0),p.max(0))
 write('walk%d.fm'%i,[(p,None,[1]*3,uv,q['ix'],tex)])
