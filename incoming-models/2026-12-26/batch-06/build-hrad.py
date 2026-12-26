import os,json,math,bpy,numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
D=json.load(open('axes-rotated.json'));cp=D['cp'];I=json.load(open(f'inventura{cp}.json'))[str(cp)];B=I['terrain_pivot'];U=Vector((*D['u'],0));V=Vector((*D['v'],0));R=[Vector(q)for q in D['ring'][:-1]]
def Q(q,z):return U*q[0]+V*q[1]+Vector((0,0,z-B))
def area(r):return abs(sum(a.cross(b)for a,b in zip(r,r[1:]+r[:1])))/2
assert abs(area(R)-I['area'])<.02
raw=json.load(open('roof-fit.json'))
Z=[]
for z in raw['zones']:
 z=z.copy();z['r']=[Vector(q)for q in z['ring']];z['P']=np.array(z['planes'])
 z['lines']=[z['P'][i]-z['P'][j]for i in range(len(z['P']))for j in range(i+1,len(z['P']))if np.linalg.norm(z['P'][i]-z['P'][j])>1e-8];Z.append(z)
assert abs(sum(area(z['r'])for z in Z)-area(R))<.025
def value(q,l):return float(l@np.array([q.x,q.y,1.]))
def which(z,q):
 vals=z['P']@np.array([q.x,q.y,1.])
 if z['mode']=='maxmin':
  k=z['split'];a=int(np.argmin(vals[:k]));b=k+int(np.argmin(vals[k:]));return max([a,b],key=lambda i:vals[i])
 return int(np.argmin(vals))
def h(z,q):return value(q,z['P'][which(z,q)])
def clip(r,l,side):
 out=[]
 for p,q in zip(r,r[1:]+r[:1]):
  a=value(p,l)*side;b=value(q,l)*side
  if a<=1e-8:out.append(p)
  if a*b<-1e-12:out.append(p+(q-p)*a/(a-b))
 return out
def inside(r,q):
 x,y=q;res=False
 for a,b in zip(r,r[1:]+r[:1]):
  if (a.y>y)!=(b.y>y) and x<(b.x-a.x)*(y-a.y)/(b.y-a.y)+a.x:res=not res
 return res
def zoneat(q):
 for z in Z:
  if inside(z['r'],q):return z
 # for near-edge floating point, nearest segment
 return min(Z,key=lambda z:min((q-(a+(b-a)*max(0.,min(1.,(q-a).dot(b-a)/max((b-a).length_squared,1e-12))))).length for a,b in zip(z['r'],z['r'][1:]+z['r'][:1])))
colors={'white':(.86,.85,.82),'cream':(.75,.69,.56),'neutral':(.69,.66,.61),'trim':(.91,.89,.83),'brick':(.52,.43,.32),'lightbrick':(.69,.61,.49),'roofmetal':(.24,.23,.22),'shinglewhite':(.80,.79,.76),'beige':(.80,.74,.57),'plinthwarm':(.51,.44,.32),'whitegarage':(.87,.86,.81),'woodpost':(.29,.16,.09),'roofstrip':(.11,.17,.20),'dormer':(.20,.19,.18),'roofdark':(.10,.12,.13),'roofwarm':(.24,.22,.19),'soffit':(.58,.55,.49),'fascia':(.11,.12,.13),'woodtrim':(.60,.54,.46),'framebrown':(.32,.19,.10),'framewhite':(.88,.87,.82),'garagebrown':(.38,.23,.14),'groove':(.22,.15,.10),'glass':(.11,.17,.20),'glass2':(.23,.30,.32),'stone':(.40,.39,.36),'plinth':(.48,.45,.39),'panelglass':(.055,.085,.12),'panelbus':(.22,.25,.27),'panelrim':(.38,.41,.42),'black':(.06,.07,.07),'roofstrip':(.11,.17,.20)}
colors.update({'beige':(.69,.66,.63),'trim':(.65,.60,.56),'neutral':(.66,.65,.60),'framewhite':(.88,.87,.82),'framebrown':(.38,.25,.17),'roofmetal':(.23,.24,.25),'soffit':(.60,.59,.56),'fascia':(.22,.23,.23),'stone':(.40,.39,.35),'plinthwarm':(.39,.34,.30),'plaque':(.75,.70,.54),'black':(.08,.09,.11),'portal':(.44,.33,.23),'blockglass':(.24,.37,.38),'blockjoint':(.54,.56,.52),'green':(.57,.60,.51),'ivory':(.77,.77,.71),'darkwood':(.24,.16,.11)})
colors.update({'rafter':(.47,.28,.13),'roofvegetation':(.34,.38,.16),'satdish':(.77,.78,.70)})
colors.update({'gridrust':(.31,.14,.08),'rust':(.45,.17,.10),'darkglass':(.105,.12,.11),'mailbox':(.26,.26,.24),'plateGray':(.40,.41,.38)})
if cp==170:colors['fascia']=(.36,.16,.10)
else:colors['fascia']=(.14,.12,.10)
if cp in (148,199):colors['fascia']=(.33,.16,.12) if cp==199 else (.19,.23,.22)
if cp==151:colors.update({'beige':(.57,.60,.51),'trim':(.65,.68,.59),'framebrown':(.72,.72,.68),'plinthwarm':(.51,.56,.59),'roofmetal':(.19,.20,.19),'soffit':(.57,.60,.51),'fascia':(.17,.18,.17)})
colors.update({'ivy':(.24,.38,.16),'woodface':(.25,.17,.13),'beltred':(.46,.19,.12),'bricksock':(.44,.22,.11)})
colors.update({'beige':(.68,.30,.23),'neutral':(.66,.65,.61),'framewhite':(.56,.49,.39),'fascia':(.15,.16,.17),'roofmetal':(.22,.23,.24),'brick':(.55,.54,.51)})
colors.update({'brick':(.20,.20,.20),'framebrown':(.16,.18,.18),'fascia':(.13,.14,.15),'glass2':(.15,.19,.20)})
colors.update({'green':(.50,.62,.47),'roofother':(.4,.30,.24),'brick':(.54,.42,.33),'framebrown':(.27,.19,.13),'fascia':(.22,.19,.17),'glass2':(.17,.24,.25),'woodface':(.38,.28,.16)})
if cp in (1765,1771):colors['darkwood']=(.12,.11,.10)
colors.update({'stone':(.57,.53,.45),'boards':(.32,.27,.20),'roofdark':(.22,.20,.18),'beige':(.80,.78,.72),'fascia':(.15,.12,.10),'darkwood':(.19,.14,.10),'woodface':(.26,.22,.17),'glass2':(.15,.20,.20),'framebrown':(.24,.17,.10),'trim':(.65,.56,.42)})
pal={};grp={}
for k,c in colors.items():
 m=bpy.data.materials.new(k);m.diffuse_color=(*c,1);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=.82
 if k in ('panelrim','panelbus','fascia'):bs.inputs['Metallic'].default_value=.35;bs.inputs['Roughness'].default_value=.42
 if k.startswith('glass')or k=='panelglass':bs.inputs['Roughness'].default_value=.21
 tex={'roofmetal':'roof.png','beige':'plaster.png','trim':'trim.png','neutral':'neutral.png','plinthwarm':'plinth.png','portal':'portal.png','woodface':'woodface.png','green':'green.png','roofother':'roofother.png','stone':'stone.png','boards':'boards.png','roofdark':'roofdark.png'}.get(k)
 if tex:
  tx=m.node_tree.nodes.new('ShaderNodeTexImage');tx.image=bpy.data.images.load(os.path.abspath(f'../tex{cp}/'+tex));tx.image.pack();m.node_tree.links.new(tx.outputs['Color'],bs.inputs['Base Color'])
 pal[k]=m
def mesh(vs,fs,mt):
 v,f=grp.setdefault(mt,([],[]));i=len(v);v.extend([tuple(a)for a in vs]);f.extend([tuple(i+j for j in rr)for rr in fs])
def quad(a,b,c,d,mt):mesh([a,b,c,d],[(0,1,2,3)],mt)
def roof(r,f,mt,up=True):
 if len(r)<3 or area(r)<1e-10:return
 vs=[Q(q,f(q))for q in r]
 for tri in tessellate_polygon([vs]):
  a,b,c=[vs[i] if isinstance(i,int)else i for i in tri]
  if ((b-a).cross(c-a).z>0)!=up:b,c=c,b
  mesh([a,b,c],[(0,1,2)],mt)
def prism(r,z0,z1,mt):
 roof(r,lambda q:z1,mt);roof(r,lambda q:z0,mt,False)
 for a,b in zip(r,r[1:]+r[:1]):quad(Q(a,z0),Q(b,z0),Q(b,z1),Q(a,z1),mt)
def boxUV(x0,x1,y0,y1,z0,z1,mt):prism([Vector(v)for v in [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]],z0,z1,mt)
def cylinder(a,b,rad,mt,seg=10):
 t=(b-a).normalized();f=t.cross(Vector((0,0,1)))
 if f.length<.05:f=t.cross(Vector((1,0,0)))
 f.normalize();g=t.cross(f).normalized();vs=[p+rad*(f*math.cos(2*math.pi*i/seg)+g*math.sin(2*math.pi*i/seg))for p in(a,b)for i in range(seg)]
 mesh(vs,[(i,(i+1)%seg,(i+1)%seg+seg,i+seg)for i in range(seg)],mt)
def roofmat(z):return 'roofdark' if z['name']=='tower' else 'roofmetal' if z['name'] in ('main','wing','north') else 'roofother'
allcells=[]
for z in Z:
 r=z['r'];cells=[]
 pts=[Vector((q.x,q.y,0))for q in r]
 for tri in tessellate_polygon([pts]):cells.append([r[i] if isinstance(i,int) else Vector((i.x,i.y))for i in tri])
 for l in z['lines']:
  new=[]
  for rr in cells:
   for s in (-1,1):
    q=clip(rr,l,s)
    if len(q)>=3 and area(q)>1e-8:new.append(q)
  cells=new
 assert abs(sum(area(rr)for rr in cells)-area(r))<.025,(cp,z['name'],sum(area(rr)for rr in cells),area(r))
 for rr in cells:
  j=which(z,sum(rr,Vector((0.,0.)))/len(rr))
  roof(rr,lambda q:value(q,z['P'][j]),roofmat(z));roof(rr,lambda q:value(q,z['P'][j])-.14,'soffit',False)
  allcells.append((rr,z,j))
# Exact legal edge normals and wall endpoints.
S=sum(a.cross(b)for a,b in zip(R,R[1:]+R[:1]));L=[];T=[];N=[]
for a,b in zip(R,R[1:]+R[:1]):
 t=(b-a).normalized();L.append((b-a).length);T.append(t);N.append(Vector((t.y,-t.x))*(1 if S>0 else -1))
print('EDGES',cp,[(k,round(L[k],2),tuple(round(x,2)for x in R[k]),round(h(zoneat((R[k]+R[(k+1)%len(R)])/2-N[k]*.01),(R[k]+R[(k+1)%len(R)])/2),2))for k in range(len(R))])
def p(k,s,z,o=0):return Q(R[k]+T[k]*s+N[k]*o,z)
def rect(k,l,r,z0,z1,o,mt):quad(p(k,l,z0,o),p(k,r,z0,o),p(k,r,z1,o),p(k,l,z1,o),mt)
def box(k,l,r,z0,z1,o0,o1,mt):
 if min(r-l,z1-z0,o1-o0)<1e-6:return
 vs=[p(k,s,z,o)for z in(z0,z1)for s,o in((l,o0),(r,o0),(r,o1),(l,o1))]
 mesh(vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mt)
def wallH(k,s):
 q=R[k]+T[k]*s;z=zoneat(q-N[k]*.01);return h(z,q)-.14
# Determine points where zones intersect registered edge: all zone vertices lying along it, plus roof-plane crossings.
def splitEdge(k):
 a=R[k];t=T[k];l=L[k];xs=[0.,l]
 for z in Z:
  for q in z['r']:
   v=q-a;s=v.dot(t)
   if 1e-6<s<l-1e-6 and abs(v.cross(t))<1e-5:xs.append(s)
  for line in z['lines']:
   va=value(a,line);vb=value(a+t*l,line)
   if va*vb<-1e-9:xs.append(l*va/(va-vb))
 return xs
# Continuous mitred exterior eaves; non-overlapping strips exactly fill offset polygon.
shared=set()
offset=[0.0 if k in shared else .14 for k in range(len(R))]
M=[]
for k,q in enumerate(R):
 n0=N[k-1];n1=N[k];A=np.array([[n0.x,n0.y],[n1.x,n1.y]]);b=np.array([offset[k-1],offset[k]])
 try:delta=np.linalg.solve(A,b)
 except np.linalg.LinAlgError:delta=np.linalg.lstsq(A,b,rcond=None)[0]
 if np.linalg.norm(delta)>.42:delta=np.array(n0)*offset[k-1]
 M.append(q+Vector(delta))
for k in range(len(R)):
 if k in shared:continue
 xx=sorted(set(splitEdge(k)))
 for aa,bb in zip(xx,xx[1:]):
  if bb-aa<1e-7:continue
  a=R[k]+T[k]*aa;b=R[k]+T[k]*bb;z=zoneat((a+b)/2-N[k]*.01)
  A=M[k].lerp(M[(k+1)%len(R)],aa/L[k]);B0=M[k].lerp(M[(k+1)%len(R)],bb/L[k])
  cells=[[a,b,B0,A]]
  for line in z['lines']:
   nxt=[]
   for rr in cells:
    for side in (-1,1):
     v=clip(rr,line,side)
     if len(v)>=3 and area(v)>1e-8:nxt.append(v)
   cells=nxt
  for rr in cells:
   j=which(z,sum(rr,Vector((0.,0.)))/len(rr))
   roof(rr,lambda q:value(q,z['P'][j]),roofmat(z));roof(rr,lambda q:value(q,z['P'][j])-.14,'soffit',False)
  ts=[0.,1.]
  for line in z['lines']:
   va=value(A,line);vb=value(B0,line)
   if va*vb<-1e-9:ts.append(va/(va-vb))
  ts=sorted(set(ts))
  for t0,t1 in zip(ts,ts[1:]):
   if t1-t0<1e-8:continue
   c=A.lerp(B0,t0);d=A.lerp(B0,t1);hc,hd=h(z,c),h(z,d)
   quad(Q(c,hc-.14),Q(d,hd-.14),Q(d,hd+.005),Q(c,hc+.005),'fascia')
floor=min(I['terrain_vertices'])-.45;checks=[];O={}
def add(k,t,w,z0,z1,kind='window',n=1):
 l=L[k]*t-w/2;r=l+w;assert .035<l<r<L[k]-.035 and z0>floor and z1<min(wallH(k,l),wallH(k,r))-.055,(k,l,r,z0,z1,wallH(k,l),wallH(k,r))
 O.setdefault(k,[]).append((l,r,z0,z1,kind,n))


# 09/2025 verified west frontage, 06/2023 partly observed south wing; no guessed internal layout.
plinth=B+3.45;seen=set();arches={}
def arch(k,t,w,bottom,spring,peak,kind):
 l=L[k]*t-w/2;r=l+w;assert l>0 and r<L[k]; arches[k]=(l,r,bottom,spring,peak,kind)
if cp==1775:
 seen={0,3};arch(0,.82,2.85,B+.03,B+2.10,B+2.65,'gate')
 for t in (.36,.55,.72,.90):add(0,t,.27,B+3.31,B+3.91,'window',1)
 # Narrow timber entrance at the visible northwest corner; lower north side obscured by vegetation.
 add(3,.90,.82,B+.04,B+1.85,'entry',1)
else:
 seen={16,18,17,15}
 # west side: tower's two positively visible vertically aligned windows and wing's upper and lower fields
 add(16,.34,1.00,B+4.45,B+5.88,'window',1);add(16,.34,1.0,B+9.04,B+10.53,'window',1)
 for t in (.73,.90):
  add(16,t,.73,B+4.37,B+5.78,'window',1);add(16,t,.43,B+.93,B+2.10,'window',1)
 # 2023 documented south wall with two small openings and wide glazed arch, white wing upper three openings.
 for t in (.11,.26,.41):add(18,t,.87,B+4.12,B+5.82,'window',1)
 for t in (.11,.28):add(18,t,.52,B+.75,B+2.32,'window',1)
 arch(18,.72,2.32,B+.55,B+1.75,B+2.28,'glazed')
 # Upper wooden bay small positively visible openings.
 for k in (6,10):add(k,.50,.16,B+18.40,B+18.66,'window',1)
def faceMat(k,s,z,base,pl):
 if cp==1775:
  if k==0:return 'stone'
  if k==3:return 'boards' if z>B+1.20 else 'neutral'
  return base
 q=R[k]+T[k]*s
 istower=(q.x<.13566159*q.y-3.97631509 and q.y>-.10071408*q.x-1.17053389)
 if istower and z>B+16.60:return 'woodface'
 if k in (16,18,17) and z<B+3.45:return 'beige' if (k==16 and istower) else 'stone'
 return 'beige' if k in seen or istower else base
for k0 in range(len(R)):
 items=O.get(k0,[]);ar=arches.get(k0);arcpts=[] if ar is None else list(np.linspace(ar[0],ar[1],19));pts=sorted(set(splitEdge(k0)+[v for a,b,*_ in items for v in (a,b)]+arcpts));m='beige' if k0 in seen else 'neutral'
 if cp==165 and k0==5:pts=sorted(set(pts+[L[k0]*.04,L[k0]*.70]))
 if cp==2757 and k0==1:pts=sorted(set(pts+[L[k0]*.80]))
 for a1,b1 in zip(pts,pts[1:]):
  if b1-a1<1e-7:continue
  mid=(a1+b1)/2;z=zoneat(R[k0]+T[k0]*mid-N[k0]*.01);j=which(z,R[k0]+T[k0]*mid);ta=value(R[k0]+T[k0]*a1,z['P'][j])-.14;tb=value(R[k0]+T[k0]*b1,z['P'][j])-.14;top=min(ta,tb)
  low=floor
  if cp==46460004 and 1<=k0<=13:low=B+16.60
  if ar is not None and ar[0]<mid<ar[1]:
   l,r,bot,spring,peak,kind=ar
   def ah(ss):return spring+(peak-spring)*math.sqrt(max(0.,1-((ss-(l+r)/2)/((r-l)/2))**2))
   ha,hb=ah(a1),ah(b1);low=max(ha,hb)
   if bot>floor:rect(k0,a1,b1,floor,bot,0,faceMat(k0,mid,(floor+bot)/2,m,plinth))
   if abs(ha-hb)>1.e-6:quad(p(k0,a1,ha),p(k0,b1,hb),p(k0,b1,low),p(k0,a1,low),'stone')
  if low>=top:continue
  zz=sorted(set([low,top]+[x for x in [plinth,B+1.20,B+16.60]+([B+3.58,B+3.82] if cp==1765 else [])+([B+1.20,B+3.04,B+5.36,B+7.32,B+.65,B+.75] if cp==170 else [B+.75,B+.83,B+6.35] if cp==165 else [B+3.25] if cp==2757 else [])+[z for _,_,c0,d0,*_ in items for z in(c0,d0)]if low<x<top]))
  for c0,d0 in zip(zz,zz[1:]):
   if any(a<mid<b and lo<(c0+d0)/2<hi for a,b,lo,hi,*_ in items):continue
   rect(k0,a1,b1,c0,d0,0,faceMat(k0,mid,(c0+d0)/2,m,plinth))
  if abs(ta-tb)>1e-6:quad(p(k0,a1,top),p(k0,b1,top),p(k0,b1,tb),p(k0,a1,ta),faceMat(k0,mid,(ta+tb)/2,m,plinth))
 for l,r,c,d,kind,n in items:
  dep=.82 if kind=='loggia' else .22 if kind in ('grille','vent','garage','entry') else .19
  for a in(l,r):quad(p(k0,a,c),p(k0,a,d),p(k0,a,d,-dep),p(k0,a,c,-dep),'trim' if kind in ('portal','balcony') else m)
  for zz in(c,d):quad(p(k0,l,zz),p(k0,r,zz),p(k0,r,zz,-dep),p(k0,l,zz,-dep),'trim' if kind in ('portal','balcony')else m)
  frame='trim' if cp==46460004 and k0 in (16,18) and c>B+3.5 else 'framebrown'
  if kind in ('entry','garage'):
   rect(k0,l,r,c,d,-dep,'framewhite' if cp==1773 else 'framebrown')
   rect(k0,l+.035,r-.035,c+.04,d-.04,-dep+.014,'framewhite' if cp==1773 else 'garagebrown' if kind=='garage' and cp==165 else 'whitegarage' if kind=='garage' else 'darkwood')
   if kind=='garage':
    for zz in np.linspace(c+.13,d-.14,6)[1:-1]:rect(k0,l+.05,r-.05,zz-.008,zz+.008,-dep+.020,'trim')
   elif cp==2757:
    m0=l+(r-l)*.62
    rect(k0,l+.075,m0-.045,c+.20,d-.15,-dep+.024,'glass2')
    for t0 in (.27,.71):
     ss=m0+(r-m0)*t0;rect(k0,ss-.075,ss+.075,c+.91,d-.20,-dep+.024,'glass2')
    box(k0,m0-.025,m0+.025,c+.04,d-.04,-dep+.026,-dep+.045,'darkwood')
   elif cp==1773:
    # white glazed grid door documented at green facade.
    for i in range(2):
     for j in range(5):
      aa=l+.08+i*(r-l-.16)/2;bb=l+.08+(i+1)*(r-l-.16)/2;cc=c+.12+j*(d-c-.24)/5;dd=c+.12+(j+1)*(d-c-.24)/5;rect(k0,aa+.025,bb-.025,cc+.025,dd-.025,-dep+.028,'glass2')
   else:pass
   checks.append((p(k0,l+(r-l)*.29,c+(d-c)*.33,.34),-(U*N[k0].x+V*N[k0].y),dep-.014,kind,.34))
  elif kind=='loggia':
   rect(k0,l,r,c,d,-dep,'woodface')
   dl=l+.14;dr=r-.14;zl=c+.78;zh=d-.12
   rect(k0,dl,dr,zl,zh,-dep+.014,'framewhite')
   for j in range(3):
    a=dl+(dr-dl)*j/3;b=dl+(dr-dl)*(j+1)/3
    rect(k0,a+.045,b-.045,zl+.045,zh-.045,-dep+.022,'glass2')
   box(k0,l,r,c-.12,c+.025,-dep,.035,'trim')
   box(k0,l+.025,r-.025,c+.83,c+.90,-.025,.035,'darkwood')
   for ss in np.linspace(l+.06,r-.06,19):box(k0,ss-.018,ss+.018,c+.08,c+.86,-.02,.022,'darkwood')
   checks.append((p(k0,dl+(dr-dl)/6,(zl+zh)/2,.34),-(U*N[k0].x+V*N[k0].y),dep-.022,'loggia',.34))
  elif kind=='portal':
   rect(k0,l,r,c,d,-dep,'trim');dl=r-1.28;dr=r-.18;dh=min(c+2.30,d-.12)
   rect(k0,dl,dr,c+.08,dh,-dep+.014,'darkwood')
   rect(k0,dl+.10,dr-.10,c+.94,dh-.17,-dep+.029,'glass')
   checks.append((p(k0,(dl+dr)/2,c+1.42,.34),-(U*N[k0].x+V*N[k0].y),dep-.029,'portal',.34))
   # Public visible mailbox/notice rectangles inside the recess; no private text.
   for j in range(2):
    ss=l+.51+j*.78;rect(k0,ss-.28,ss+.28,c+1.38,c+1.91,-dep+.018,'mailbox')
   box(k0,l-.20,r+.20,d-.02,d+.18,-.02,.52,'trim');box(k0,l-.24,r+.24,d+.15,d+.21,-.02,.56,'rust' if cp==148 else 'fascia')
   for j in range(2):box(k0,l+.02,r-.02,c-.14*(j+1),c-.14*j,-dep,.16+.14*j,'stone')
  elif kind=='vent' and cp in (105,1773):
   rect(k0,l,r,c,d,-dep,'darkglass')
   checks.append((p(k0,l+(r-l)*.31,c+(d-c)*.37,.34),-(U*N[k0].x+V*N[k0].y),dep,kind,.34))
  elif kind in ('grille','vent'):
   rect(k0,l,r,c,d,-dep,'darkglass')
   for zz in np.linspace(c+.09,d-.09,max(2,round((d-c)/.19))):box(k0,l+.04,r-.04,zz-.010,zz+.010,-dep+.12,-dep+.15,'gridrust' if kind=='grille' else 'fascia')
   for ss in np.linspace(l+.06,r-.06,3 if kind=='grille' else 4):box(k0,ss-.01,ss+.01,c+.035,d-.035,-dep+.12,-dep+.15,'gridrust' if kind=='grille' else 'fascia')
   checks.append((p(k0,l+(r-l)*.27,c+(d-c)*.37,.34),-(U*N[k0].x+V*N[k0].y),dep,kind,.34))
  elif kind=='glassblock':
   rect(k0,l,r,c,d,-dep,'framebrown')
   cols=max(1,round((r-l)/.20));rows=max(2,round((d-c)/.20))
   rect(k0,l+.025,r-.025,c+.025,d-.025,-dep+.014,'blockjoint')
   for i in range(cols):
    for j in range(rows):
     a=l+(r-l)*i/cols;b=l+(r-l)*(i+1)/cols;lo=c+(d-c)*j/rows;hi=c+(d-c)*(j+1)/rows
     rect(k0,a+.015,b-.015,lo+.015,hi-.015,-dep+.026,'blockglass')
   xx=l+(r-l)/(cols*2);yy=c+(d-c)/(rows*2)
   checks.append((p(k0,xx,yy,.34),-(U*N[k0].x+V*N[k0].y),dep-.026,'glassblock',.34))
  else:
   rect(k0,l,r,c,d,-dep,frame)
   for i in range(n):
    a=l+(r-l)*i/n;b=l+(r-l)*(i+1)/n
    rect(k0,a+.045,b-.045,c+.045,d-.045,-dep+.015,'glass2')
    if kind=='wide' and d-c>1.3:rect(k0,a+.045,b-.045,c+.70*(d-c)-.012,c+.70*(d-c)+.012,-dep+.025,frame)
   xx=l+(r-l)/(n*3)
   if kind=='balcony':
    # Positively documented gentle bow of the stone balcony slab and black wrought rail.
    def o(s):return .10+.24*math.sin(math.pi*(s-l)/(r-l))
    rr=[R[k0]+T[k0]*s+N[k0]*o(s)for s in np.linspace(l,r,20)]
    rr += [R[k0]+T[k0]*r-N[k0]*.08,R[k0]+T[k0]*l-N[k0]*.08]
    prism(rr,c-.11,c+.05,'trim')
    for s0,s1 in zip(np.linspace(l,r,19),np.linspace(l,r,19)[1:]):
     cylinder(p(k0,s0,c+.99,o(s0)-.02),p(k0,s1,c+.99,o(s1)-.02),.021,'black',8)
     cylinder(p(k0,s0,c+.14,o(s0)-.02),p(k0,s1,c+.14,o(s1)-.02),.015,'black',8)
    for s0 in np.linspace(l+.06,r-.06,17):
     # Curved thin upright stylization, not traced individual historic ornament.
     pts=[p(k0,s0+.055*math.sin(2*math.pi*t),c+.14+.85*t,o(s0)-.02+.037*math.sin(math.pi*t))for t in np.linspace(0,1,7)]
     for a,b in zip(pts,pts[1:]):cylinder(a,b,.012,'black',7)
    for s0 in (l,r):cylinder(p(k0,s0,c+.99,-.08),p(k0,s0,c+.99,o(s0)-.02),.02,'black',8)
   else:box(k0,l-.035,r+.035,c-.045,c-.012,-.02,.04,'trim')
   checks.append((p(k0,xx,c+(d-c)*(.73 if kind=='balcony' else .36),.34),-(U*N[k0].x+V*N[k0].y),dep-.015,kind,.34))
# Sandstone surrounds documented on the white tower and upper wing. Frames project only a few centimetres.
if cp==46460004:
 for k in (16,18):
  for l,r,c,d0,kind,n in O.get(k,[]):
   if kind!='window' or c<B+3.5:continue
   w=.12;box(k,l-w,l,c-w,d0+w,.002,.035,'trim');box(k,r,r+w,c-w,d0+w,.002,.035,'trim');box(k,l,r,c-w,c,.002,.035,'trim');box(k,l,r,d0,d0+w,.002,.035,'trim')
# Real arched opening, dark wood/three-pane back face; no inferred walkthrough/interior.
for k0,ar in arches.items():
 l,r,bot,spring,peak,kind=ar;dep=.30
 def ah(ss):return spring+(peak-spring)*math.sqrt(max(0.,1-((ss-(l+r)/2)/((r-l)/2))**2))
 for ss in (l,r):quad(p(k0,ss,bot),p(k0,ss,spring),p(k0,ss,spring,-dep),p(k0,ss,bot,-dep),'stone')
 quad(p(k0,l,bot),p(k0,r,bot),p(k0,r,bot,-dep),p(k0,l,bot,-dep),'stone')
 xs=np.linspace(l,r,19)
 for aa,bb in zip(xs,xs[1:]):
  ha,hb=ah(aa),ah(bb);quad(p(k0,aa,ha),p(k0,bb,hb),p(k0,bb,hb,-dep),p(k0,aa,ha,-dep),'stone')
  mat='woodface' if kind=='gate' else 'glass2'
  quad(p(k0,aa,bot,-dep),p(k0,bb,bot,-dep),p(k0,bb,hb,-dep),p(k0,aa,ha,-dep),mat)
  # Stone voussoirs rise in an arch outline, individually separated by subtle mortar slits.
  t=(aa+bb)/2;gap=.023;a=aa+gap/2;b=bb-gap/2;aaH=ah(a);bbH=ah(b)
  # Outer arc slightly wider/rising; common wedge thickness 0.23 m.
  extend=lambda ss:ss+(ss-(l+r)/2)*.10
  quad(p(k0,a,aaH,.025),p(k0,b,bbH,.025),p(k0,extend(b),bbH+.23,.025),p(k0,extend(a),aaH+.23,.025),'stone')
 if kind=='gate':
  for ss in np.linspace(l+.13,r-.13,12):box(k0,ss-.018,ss+.018,bot,ah(ss)-.03,-dep+.014,-dep+.029,'darkwood')
  rect(k0,l+.12,r-.12,bot+.28,bot+.40,-dep+.035,'darkwood');rect(k0,l+.12,r-.12,bot+1.40,bot+1.52,-dep+.035,'darkwood')
  # Visible narrow dark opening is represented as neutral recess, not traversable interior.
  rect(k0,l+(r-l)*.53,l+(r-l)*.74,bot+.08,bot+1.60,-dep+.045,'black')
 else:
  rect(k0,l,r,bot,bot+.57,-dep+.035,'beige')
  for ss in (l+(r-l)/3,l+(r-l)*2/3):box(k0,ss-.048,ss+.048,bot+.57,ah(ss)-.04,-dep+.02,-dep+.05,'framebrown')
 checks.append((p(k0,l+(r-l)*.37,spring-.25,.36),-(U*N[k0].x+V*N[k0].y),dep,'arched-'+kind,.36))
# Curved upper bay is supported above a flat white shaft, rather than a fictitious ground-level cylinder.
if cp==46460004:
 a,b=R[1],R[14];tt=(b-a).normalized();normal=Vector((tt.y,-tt.x));
 if normal.y<0:normal=-normal
 ll=(b-a).length;zbot=floor;zt=B+16.60
 # Two small true north shaft apertures, vertical alignment, no inferred hidden window row.
 for zl,zh in [(B+10.50,B+11.00),(B+13.68,B+14.17)]:
  pass
 def ch(s,z,o=0):return Q(a+tt*s+normal*o,z)
 l=ll*.56-.145;r=l+.29;levels=[floor,B+10.50,B+11.00,B+13.68,B+14.17,zt]
 for aa,bb in [(0,l),(l,r),(r,ll)]:
  for za,zb in zip(levels,levels[1:]):
   if aa==l and za in (B+10.50,B+13.68):continue
   quad(ch(aa,za),ch(bb,za),ch(bb,zb),ch(aa,zb),'beige')
 for za,zb in [(B+10.50,B+11.00),(B+13.68,B+14.17)]:
  for ss in (l,r):quad(ch(ss,za),ch(ss,zb),ch(ss,zb,-.15),ch(ss,za,-.15),'trim')
  for zz in (za,zb):quad(ch(l,zz),ch(r,zz),ch(r,zz,-.15),ch(l,zz,-.15),'trim')
  quad(ch(l,za,-.15),ch(r,za,-.15),ch(r,zb,-.15),ch(l,zb,-.15),'glass2')
  checks.append((ch((l+r)/2,(za+zb)/2,.34),-(U*normal.x+V*normal.y),.15,'north-slit',.34))
 # Underside of the actual documented wooden projection at bay base and supporting dark brackets.
 bay=R[1:15];roof(bay,lambda q:B+16.60,'woodface',False)
 for i in [2,4,6,8,10,12]:
  q=R[i];s=(q-a).dot(tt);p0=a+tt*s
  cylinder(Q(p0,B+15.10),Q(q,B+16.61),.065,'darkwood',8)
def hfull(q):return h(zoneat(q),q)
# Observed roof ornaments / details; hidden walls remain neutral.
def chimney(x,y,w,d,h):
 q=Vector((x,y));z=hfull(q);boxUV(x-w/2,x+w/2,y-d/2,y+d/2,z-.10,z+h,'brick');boxUV(x-w/2-.055,x+w/2+.055,y-d/2-.055,y+d/2+.055,z+h,z+h+.10,'fascia')
def rooflight(x,y,w,d):
 q=Vector((x,y));rr=[Vector(t)for t in ((x-w/2,y-d/2),(x+w/2,y-d/2),(x+w/2,y+d/2),(x-w/2,y+d/2))]
 roof(rr,lambda q:hfull(q)+.025,'framebrown')
 rr=[Vector(t)for t in ((x-w/2+.06,y-d/2+.06),(x+w/2-.06,y-d/2+.06),(x+w/2-.06,y+d/2-.06),(x-w/2+.06,y+d/2-.06))]
 roof(rr,lambda q:hfull(q)+.046,'glass2')

# Observed chimneys and rough masonry parapet, timber gallery.
if cp==1775:
 for x,y,w,d,h0 in [(-3.9,2.4,.78,.72,341.45),(.55,-4.2,.60,.58,340.80)]:
  z0=hfull(Vector((x,y)));boxUV(x-w/2,x+w/2,y-d/2,y+d/2,z0-.08,h0,'stone')
 # Irregular raised stone crown above the thin north portion of the street-facing roof line.
 k=0
 for j in range(12):
  aa=L[k]*.0+j*L[k]*.43/12;bb=aa+L[k]*.43/12;ha=wallH(k,aa)+.22+.46*(1-j/12);hb=wallH(k,bb)+.22+.46*(1-(j+1)/12)
  quad(p(k,aa,wallH(k,aa)-.03,.026),p(k,bb,wallH(k,bb)-.03,.026),p(k,bb,hb,.026),p(k,aa,ha,.026),'stone')
else:
 # South wing stone chimney visible in 2023 and DMP high return at center.
 q=Vector((-1.2,-3.3));z=hfull(q);boxUV(q.x-.35,q.x+.35,q.y-.35,q.y+.35,z-.08,z+1.28,'stone')
 # Wooden upper section's exposed framing along visible street side, bracket with diagonal.
 k=16
 for ss in np.linspace(.20,L[k]*.59,6):
  cylinder(p(k,ss,B+15.16,.06),p(k,ss,B+16.72,.43),.075,'darkwood',8)
  box(k,ss-.075,ss+.075,B+16.58,B+18.72,-.015,.075,'darkwood')
# Visible eave and downspout on 2298's street-facing long slope, no guesses about hidden parts.
if cp==2298:
 for kf in (1,2):
  for aa,bb in zip(np.linspace(.04,L[kf]-.04,20),np.linspace(.04,L[kf]-.04,20)[1:]):
   cylinder(p(kf,aa,wallH(kf,aa)-.04,.16),p(kf,bb,wallH(kf,bb)-.04,.16),.042,'fascia',8)
 ss=L[2]*.08
 cylinder(p(2,ss,B+.18,.05),p(2,ss,wallH(2,ss)-.10,.05),.038,'fascia')
# Close all shared roof seams (including partial collinear boundary segments), not just coincident vertices.
def seam(za,zb,aa,bb):
 ts=[0.,1.]
 for ln in za['lines']+zb['lines']:
  va,vb=value(aa,ln),value(bb,ln)
  if va*vb<-1.e-10:ts.append(va/(va-vb))
 ts=sorted(set(ts))
 for l,r in zip(ts,ts[1:]):
  a,b=aa.lerp(bb,l),aa.lerp(bb,r);ha,hb=h(za,a),h(za,b);hc,hd=h(zb,b),h(zb,a)
  if max(abs(ha-hd),abs(hb-hc))>1.e-7:
   if cp==46460004 and ('tower' in (za['name'],zb['name'])):
    lo1,hi1=sorted((ha,hd));lo2,hi2=sorted((hb,hc));split=B+16.60;mid1=max(lo1,min(hi1,split));mid2=max(lo2,min(hi2,split))
    if max(mid1-lo1,mid2-lo2)>1.e-6:quad(Q(a,lo1),Q(b,lo2),Q(b,mid2),Q(a,mid1),'beige')
    if max(hi1-mid1,hi2-mid2)>1.e-6:quad(Q(a,mid1),Q(b,mid2),Q(b,hi2),Q(a,hi1),'woodface')
   else:quad(Q(a,ha),Q(b,hb),Q(b,hc),Q(a,hd),'neutral')
# Exact shared zone interfaces derived from the native polygon partition. Stringing nearly-collinear exterior segments caused coplanar duplicates, so only these true interior segments generate seams.
for shared in raw.get('seams',[]):seam(Z[shared['a']],Z[shared['b']],Vector(shared['p']),Vector(shared['q']))
# Seal the continuation of roof seams through visible overhang strips.
for k in range(len(R)):
 for ss in sorted(set(round(q,6) for q in splitEdge(k))):
  if not .001<ss<L[k]-.001:continue
  q=R[k]+T[k]*ss;za=zoneat(q-T[k]*.001-N[k]*.015);zb=zoneat(q+T[k]*.001-N[k]*.015)
  if za is zb:continue
  r=M[k].lerp(M[(k+1)%len(R)],ss/L[k]);seam(za,zb,q,r)
# Export source meshes and UVs, no terrain in exported assets.
for mt,(vs,fs) in grp.items():
 me=bpy.data.meshes.new(mt);me.from_pydata(vs,[],fs);me.update();o=bpy.data.objects.new(mt,me);bpy.context.collection.objects.link(o);me.materials.append(pal[mt]);uv=me.uv_layers.new(name='UVMap')
 for poly in me.polygons:
  no=poly.normal;axis=int(max(range(3),key=lambda j:abs(no[j])))
  for li in poly.loop_indices:
   p0=me.vertices[me.loops[li].vertex_index].co;x=p0.dot(U);y=p0.dot(V);z=p0.z
   if mt=='ivy':uv.data[li].uv=((x+6.45)/9.45,(z+.55)/7.65)
   elif mt=='roofmetal':uv.data[li].uv=(y/2.5,x*1.25/2.5) if abs(no.dot(U))>abs(no.dot(V)) else (x/2.5,y*1.25/2.5)
   elif axis==2:uv.data[li].uv=(x/2,y/2)
   elif abs(no.dot(U))>abs(no.dot(V)):uv.data[li].uv=(y/2,z/2)
   else:uv.data[li].uv=(x/2,z/2)
name=f"BP-{I['so']}-penzion-hrad-{cp}-studie-v1.glb"
bpy.ops.export_scene.gltf(filepath=os.path.abspath(name),export_format='GLB',export_extras=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False);bpy.ops.import_scene.gltf(filepath=os.path.abspath(name));objs=[o for o in bpy.context.scene.objects if o.type=='MESH'];deps=bpy.context.evaluated_depsgraph_get();bpy.context.view_layer.update()
passed=[];bad=[]
for pt,normal,expected,t,start in checks:
 ok,p0,*_=bpy.context.scene.ray_cast(deps,pt,normal,distance=2.8);dist=(p0-pt).length-start if ok else -99
 if abs(dist-expected)<.052:passed.append([t,round(dist,4)])
 else:bad.append([t,round(dist,4),expected,list(pt)])
errs=[];miss=0;boundaryShift=[]
for x,y,z,_ in json.load(open('sampleQA.json')):
 q=Vector((x,y,0.));uv=Vector((q.dot(U),q.dot(V)));pt=Vector((x,y,45))
 ok,p0,*_=bpy.context.scene.ray_cast(deps,pt,Vector((0,0,-1)),distance=60)
 if not ok:
  ds=[]
  for k,(a,b) in enumerate(zip(R,R[1:]+R[:1])):
   t=max(0.,min(L[k],(uv-a).dot(T[k])));ds.append(((uv-(a+T[k]*t)).length,k))
  dist,k=min(ds)
  if dist<.00002:
   shift=(U*N[k].x+V*N[k].y)*.00005
   ok,p0,*_=bpy.context.scene.ray_cast(deps,pt-shift,Vector((0,0,-1)),distance=60)
   if ok:boundaryShift.append(dict(point=[x,y],edge=k,distance=dist,inwardShiftM=.00005))
 if ok:errs.append(abs(p0.z+B-z))
 else:miss+=1
out=dict(cp=cp,so=I['so'],areaENU=area(R),roofZoneArea=area(R),openingChecks=len(passed),unresolved=bad,roofSamples=len(errs),roofMiss=miss,boundaryPrecisionShift=boundaryShift,roofP90=float(np.quantile(errs,.9)),roofMax=float(max(errs)),triangles=sum(len(o.data.polygons)for o in objs))
json.dump(out,open('qa.json','w'),indent=2);print('QA',out);assert not bad and miss==0
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=8;sc.cycles.use_denoising=False;sc.world.use_nodes=True;sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.51,.59,.72,1);sc.world.node_tree.nodes['Background'].inputs[1].default_value=.68;sc.render.resolution_x=850;sc.render.resolution_y=565;sc.render.resolution_percentage=100
bpy.ops.object.light_add(type='SUN');bpy.context.object.rotation_euler=(.45,.42,.12);bpy.context.object.data.energy=2.7
aim=Vector((0,0,4.0 if cp==1775 else 11.0));bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=35 if cp==1775 else 43;sc.camera=cam
for (a,b,c),fn in zip(([(-42,0,13),(-38,28,17),(0,0,65),(-38,-28,17)] if cp==199 else [(-40,0,20),(-35,-30,19),(0,0,70),(-38,30,22)]),['front.jpg','side-front.jpg','roof.jpg','west-front.jpg']):
 cam.location=tuple(a*U+b*V+Vector((0,0,c)));cam.rotation_euler=(aim-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.image_settings.file_format='JPEG';sc.render.filepath=fn;bpy.ops.render.render(write_still=True)
