"""Generate one shared deciduous tree and a separate close-range leaf layer."""
from pack import np, write
rng=np.random.default_rng(864)
rand=rng.uniform
up=np.array([0.,1.,0.])
def unit(d):
 return d/np.linalg.norm(d)
def radial(angle):
 return np.array([np.cos(angle),0,np.sin(angle)])
def surface():
 return [],[],[]
wood=surface()
leaves=surface()
def twig(a,b,r,s):
 p,c,ix=wood
 axis=unit(b-a)
 u=unit(np.cross(axis,[1,0,0]))
 v=np.cross(axis,u)
 k=len(p)
 for i in range(7):
  angle=i*np.pi*2/7
  d=np.cos(angle)*u+np.sin(angle)*v
  p.extend([a+r*d,b+s*d])
  c.extend([np.array([.094,.055,.029])*rand(.65,1.3)]*2)
  j=k+i*2;l=k+(i+1)%7*2
  ix.extend([j,l,j+1,j+1,l,l+1])
def crown(center,size):
 p,c,ix=wood
 k=len(p)
 color=np.array([.067,.14,.026])*rand(.67,1.14)
 radii=np.array([size,size*1.1,size])
 for i in range(6):
  phi=np.pi*(i/5-.5)
  for j in range(9):
   d=up*np.sin(phi)+radial((j+i*.5)*2*np.pi/9)*np.cos(phi)
   pos=center+radii*d*(rand(.79,1.08) if 0<i<5 else 1)
   p.append(pos)
   c.append(color*(.68+d[1]*.39)*rand(.72,1.16))
   if i:
    a=k+i*9+j;b=k+i*9+(j+1)%9
    ix.extend([a-9,a,b,b,b-9,a-9])
 p,c,ix=leaves
 for i in range(98):
  d=unit(rng.normal(size=3))
  point=center+radii*d*rand(.88,1.14)
  shade=color*(1.16+d[1]*.55)*rand(.63,1.48)
  for j in range(3):
   u=unit(rng.normal(size=3))*.014
   v=unit(rng.normal(size=3))*.026
   a=len(p)
   p.extend([point-u,point+v,point+u,point-v])
   c.extend([shade*.67,shade,shade,shade*.82])
   ix.extend([a,a+1,a+2,a,a+2,a+3])
fork=up*.34
twig(-up*.05,up*.1,.031,.021)
twig(up*.1,fork,.021,.015)
twig(fork,up*.82,.015,.006)
for i in range(14):
 angle=i*2.4
 start=up*(.3+i*.027)
 elbow=start+radial(angle)*.1+up*.095
 end=elbow+radial(angle+rand(-.45,.45))*rand(.053,.133)+up*rand(.06,.14)
 twig(start,elbow,.011,.007)
 twig(elbow,end,.007,.003)
 crown(end,rand(.117,.169))
crown(up*.84,.154)
for name,(p,c,ix) in [('tree',wood),('leaves',leaves)]:
 print(name,len(ix)//3)
 write(name+'.fm',[(p,None,c,[],ix,b'')])
