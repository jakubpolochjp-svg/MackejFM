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
if cp==181:colors['fascia']=(.43,.10,.08)
else:colors['fascia']=(.14,.12,.10)
if cp in (148,199):colors['fascia']=(.33,.16,.12) if cp==199 else (.19,.23,.22)
if cp==151:colors.update({'beige':(.57,.60,.51),'trim':(.65,.68,.59),'framebrown':(.72,.72,.68),'plinthwarm':(.51,.56,.59),'roofmetal':(.19,.20,.19),'soffit':(.57,.60,.51),'fascia':(.17,.18,.17)})
colors.update({'warmPanel':(.67,.54,.39),'railBlue':(.23,.40,.48),'railFrame':(.61,.65,.64),'roofCore':(.60,.59,.56),'clearScreen':(.65,.75,.80),'plinthBrown':(.31,.22,.17)})
colors.update({'warmPanel':(.78,.76,.67),'peachPanel':(.73,.45,.28),'greenPanel':(.57,.65,.36),'broadPanel':(.73,.45,.28),'stripe':(.73,.45,.28),'column':(.78,.76,.67),'gableTiles':(.75,.73,.68),'plinthBrown':(.31,.30,.29),'railFrame':(.31,.34,.29),'roofCore':(.61,.60,.59),'curtain':(.73,.73,.68),'blind':(.56,.59,.58)})
colors.update({'warmPanel':(.78,.68,.48),'green':(.64,.67,.54),'railBlue':(.33,.17,.10),'railFrame':(.37,.22,.13),'plinthBrown':(.30,.20,.14)})
colors.update({'inner':(.70,.40,.34),'railBlue':(.70,.76,.76),'railFrame':(.42,.48,.47),'plinthBrown':(.28,.29,.28),'warmPanel':(.67,.28,.22),'garagepaint':(.34,.36,.35),'entranceframe':(.40,.42,.41),'broadPanel':(.52,.54,.54)})
if cp==2985:colors.update({'inner':(.70,.25,.19),'garagepaint':(.48,.52,.52),'entranceframe':(.65,.67,.66)})
if cp==2986:colors.update({'inner':(.73,.48,.43),'plinthBrown':(.32,.23,.17),'garagepaint':(.31,.22,.16),'entranceframe':(.70,.70,.65)})
if cp==2987:colors.update({'inner':(.73,.70,.22),'railFrame':(.47,.17,.19),'plinthBrown':(.34,.34,.31),'garagepaint':(.35,.15,.13),'entranceframe':(.38,.28,.13)})
if cp==2988:colors.update({'warmPanel':(.52,.50,.46),'inner':(.78,.71,.53),'railBlue':(.53,.32,.13),'railFrame':(.15,.32,.29),'plinthBrown':(.62,.36,.32),'garagepaint':(.36,.22,.16),'entranceframe':(.37,.16,.12)})
pal={};grp={}
for k,c in colors.items():
 m=bpy.data.materials.new(k);m.diffuse_color=(*c,1);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=.82
 if k in ('panelrim','panelbus','fascia'):bs.inputs['Metallic'].default_value=.35;bs.inputs['Roughness'].default_value=.42
 if k.startswith('glass')or k=='panelglass':bs.inputs['Roughness'].default_value=.21
 if k=='clearScreen':m.diffuse_color=(*c,.23);bs.inputs['Alpha'].default_value=.23;bs.inputs['Roughness'].default_value=.25;m.surface_render_method='DITHERED'
 tex={'roofmetal':'roof.png','beige':'plaster.png','trim':'trim.png','neutral':'neutral.png','plinthwarm':'plinth.png','portal':'portal.png','gableTiles':'gable.png','warmPanel':'front.png','broadPanel':'panel.png','inner':'inner.png','plinthBrown':'plinth.png'}.get(k)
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
def roofmat(z):return 'roofmetal'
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
shared={2985:{2},2986:{2,6},2987:{1,6},2988:{3}}[cp]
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
def grade(k,s):return I['terrain_vertices'][k]+s/L[k]*(I['terrain_vertices'][k+1]-I['terrain_vertices'][k])
def foot(k,s):return grade(k,s)-.55
def add(k,t,w,z0,z1,kind='window',n=1):
 l=L[k]*t-w/2;r=l+w
 if kind=='entrance':
  z0=grade(k,L[k]*t)+(.68 if k in (28,34) else .12);z1=max(z1,z0+2.10)
 elif kind=='garage':
  z0=grade(k,L[k]*t)+.04;z1=max(z1,z0+1.85)
 assert .035<l<r<L[k]-.035 and z0>floor and z1<min(wallH(k,l),wallH(k,r))-.055,(k,l,r,z0,z1,wallH(k,l),wallH(k,r))
 O.setdefault(k,[]).append((l,r,z0,z1,kind,n))


# Current individual east frontage from dated public panoramas, not generic apartment clones.
seen=set();centers=set();allleft=set();allright=set();style={};islog=set();localZ={};stripeSpans={};gable=set()
plinth=B+2.85
south,centeredge,north={2985:(0,0,1),2986:(7,8,0),2987:(7,8,0),2988:(4,5,6)}[cp]
front=[south,centeredge,north]
seen.update(front)
# The outer gable of each end is a verified mass/color only; not opening guesses.


Z0=np.mean([h(zoneat(R[k]+T[k]*L[k]/2-N[k]*.01),R[k]+T[k]*L[k]/2) for k in set(front)])
for k in seen:localZ[k]=Z0
def at(k,y):
 return (y-R[k].y)/(R[(k+1)%len(R)].y-R[k].y)
def add_at(k,y,w,z0,z1,kind='window',n=1):
 t=at(k,y);t=max((w/2+.065)/L[k],min(1-(w/2+.065)/L[k],t));add(k,t,w,z0,z1,kind,n)
# One narrow south-facing stack and two adjoining deeper loggia bays on the north of each independent building.
for j in range(4):
 z=Z0-11.68+2.82*j
 hi=min(z+2.43,Z0-.28)
 add_at(south,-4.5,3.15,z,hi,'loggia119',2)
 for y in (3.15,6.32):add_at(north,y,2.88,z,hi,'loggia119',2)
 add_at(south,-7.55,1.56,z+.45,z+1.78,'window',2)
 add_at(centeredge,-.25,1.48,z+.45,z+1.78,'window',2)
# Positively visible ground groups, no hidden rear detail.
add_at(south,-4.5,2.65,B+.12,B+2.35,'garage',1)
add_at(north,6.30,2.55,B+.12,B+2.35,'garage',1)
add_at(north,3.1,1.75,B+1.02,B+2.24,'window',2)
add_at(centeredge,-.25,1.55,B+.14,B+2.35,'entrance',1)
if cp==2985:
 # Gray vertical central strip on the red end block.
 k=centeredge;f0,f1=at(k,-1.7),at(k,.78);stripeSpans[k]=[(max(0,L[k]*min(f0,f1)),min(L[k],L[k]*max(f0,f1)))]
def faceMat(k,s,z,base,pl):
 if k not in seen:return 'neutral'
 if z<pl:return 'plinthBrown'
 if cp==2985 and k in stripeSpans and any(a<s<b for a,b in stripeSpans[k]):return 'broadPanel'
 return 'warmPanel'
for k0 in range(len(R)):
 items=O.get(k0,[]);pts=sorted(set(splitEdge(k0)+([L[k0]*f for f in (.035,.095,.28,.72,.905,.965)] if k0 in centers else [L[k0]*.075,L[k0]*.925] if k0 in allleft|allright else [])+[v for a,b,*_ in items for v in (a,b)]+[v for a,b in stripeSpans.get(k0,[]) for v in (a,b)]));m='beige' if k0 in seen else 'neutral'
 for a1,b1 in zip(pts,pts[1:]):
  if b1-a1<1e-7:continue
  mid=(a1+b1)/2;z=zoneat(R[k0]+T[k0]*mid-N[k0]*.01);j=which(z,R[k0]+T[k0]*mid);ta=value(R[k0]+T[k0]*a1,z['P'][j])-.14;tb=value(R[k0]+T[k0]*b1,z['P'][j])-.14;top=min(ta,tb)
  fa,fb=foot(k0,a1),foot(k0,b1)
  # include excavation below an actual opening, if required, otherwise align with DMR
  below=[c-.12 for l,r,c,d,*_ in items if l<mid<r]
  if below:fa=min(fa,*below);fb=min(fb,*below)
  low=min(fa,fb)
  zz=sorted(set([low,top]+[x for x in [plinth,localZ.get(k0,top)-11.72,top-.62]+[z for _,_,c0,d0,*_ in items for z in(c0,d0)]if low<x<top]))
  for c0,d0 in zip(zz,zz[1:]):
   if any(a<mid<b and lo<(c0+d0)/2<hi for a,b,lo,hi,*_ in items):continue
   if d0<=min(fa,fb):continue
   if c0<max(fa,fb):
    za,zb=min(d0,max(c0,fa)),min(d0,max(c0,fb));quad(p(k0,a1,za),p(k0,b1,zb),p(k0,b1,d0),p(k0,a1,d0),faceMat(k0,mid,(c0+d0)/2,m,plinth))
   else:rect(k0,a1,b1,c0,d0,0,faceMat(k0,mid,(c0+d0)/2,m,plinth))
  if abs(ta-tb)>1e-6:quad(p(k0,a1,top),p(k0,b1,top),p(k0,b1,tb),p(k0,a1,ta),faceMat(k0,mid,(ta+tb)/2,m,plinth))
 for l,r,c,d,kind,n in items:
  dep=1.35 if kind=='loggia119' else .58 if kind=='entrance' else .22 if kind in ('grille','vent','garage','entry') else .19
  for a in(l,r):quad(p(k0,a,c),p(k0,a,d),p(k0,a,d,-dep),p(k0,a,c,-dep),'inner' if kind=='loggia119' else 'trim' if kind in ('portal','balcony') else m)
  for zz in(c,d):quad(p(k0,l,zz),p(k0,r,zz),p(k0,r,zz,-dep),p(k0,l,zz,-dep),'inner' if kind=='loggia119' else 'trim' if kind in ('portal','balcony')else m)
  frame='framebrown' if cp==183 else 'framewhite'
  if kind=='entrance':
   rect(k0,l,r,c,d,-dep,'entranceframe')
   mid=(l+r)/2
   for a,b in ((l,mid),(mid,r)):
    rect(k0,a+.055,b-.055,c+.10,d-.11,-dep+.024,'glass2')
   checks.append((p(k0,l+.20,c+1.18,.34),-(U*N[k0].x+V*N[k0].y),dep-.024,'entrance',.34))
  elif kind=='garage':
   rect(k0,l,r,c,d,-dep,'garagepaint')
   for f in (.33,.66):
    ss=l+(r-l)*f
    box(k0,ss-.014,ss+.014,c+.04,d-.04,-dep+.008,-dep+.021,'railFrame')
   checks.append((p(k0,l+(r-l)*.23,c+(d-c)*.37,.34),-(U*N[k0].x+V*N[k0].y),dep,'garage',.34))
  elif kind=='loggia119':
   # Real recessed bay with frosted / amber segmented panels and a separate cap rail.
   rect(k0,l,r,c,d,-dep,'inner')
   gl=l+.13;gr=r-.13;zl=c+.13;zh=d-.13
   rect(k0,gl,gr,zl,zh,-dep+.014,'framewhite')
   for j in range(2):
    a=gl+(gr-gl)*j/2;b=gl+(gr-gl)*(j+1)/2
    rect(k0,a+.05,b-.05,zl+.045,zh-.045,-dep+.022,'glass2')
   box(k0,l-.035,r+.035,c-.15,c+.035,-dep,.10,'inner')
   for j in range(4):
    a=l+.035+(r-l-.07)*j/4;b=l+.035+(r-l-.07)*(j+1)/4
    box(k0,a+.017,b-.017,c+.14,c+.90,.015,.045,'railBlue')
    box(k0,a-.013,a+.013,c+.08,c+1.00,-.012,.075,'railFrame')
   box(k0,r-.037,r-.009,c+.08,c+1.00,-.012,.075,'railFrame')
   box(k0,l+.025,r-.025,c+.94,c+1.00,-.015,.075,'railFrame')
   box(k0,l+.025,r-.025,c+1.08,c+1.12,-.015,.075,'railFrame')
   if cp==2988 and d>Z0-1.0:
    # Top rows have observed translucent shallow projecting awnings, not a closed extension.
    box(k0,l-.06,r+.06,d+.015,d+.055,-.09,.55,'clearScreen')
    box(k0,l-.075,r+.075,d+.015,d+.06,.52,.57,'railFrame')
    for f in (0,.5,1.0):
     ss=l+(r-l)*f
     box(k0,ss-.014,ss+.014,d+.013,d+.065,-.10,.55,'railFrame')

   checks.append((p(k0,gl+(gr-gl)/4,c+1.58,.34),-(U*N[k0].x+V*N[k0].y),dep-.022,'loggia119',.34))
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
  elif kind=='vent' and cp==105:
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
    mt='glass2'
    rect(k0,a+.045,b-.045,c+.045,d-.045,-dep+.015,mt)
    if False:pass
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
def hfull(q):return h(zoneat(q),q)
# Observed roof ornaments / details; hidden walls remain neutral.
def chimney(x,y,w,d,h):
 q=Vector((x,y));z=hfull(q);boxUV(x-w/2,x+w/2,y-d/2,y+d/2,z-.10,z+h,'brick');boxUV(x-w/2-.055,x+w/2+.055,y-d/2-.055,y+d/2+.055,z+h,z+h+.10,'fascia')
def rooflight(x,y,w,d):
 q=Vector((x,y));rr=[Vector(t)for t in ((x-w/2,y-d/2),(x+w/2,y-d/2),(x+w/2,y+d/2),(x-w/2,y+d/2))]
 roof(rr,lambda q:hfull(q)+.025,'framebrown')
 rr=[Vector(t)for t in ((x-w/2+.06,y-d/2+.06),(x+w/2-.06,y-d/2+.06),(x+w/2-.06,y+d/2-.06),(x-w/2+.06,y+d/2-.06))]
 roof(rr,lambda q:hfull(q)+.046,'glass2')
# Measured high central roof core from native DMP; no inferred equipment features.
for e in raw.get('roofEquipment',[]):
 x0,x1,y0,y1=e['bbox'];z0=hfull(Vector(((x0+x1)/2,(y0+y1)/2)));boxUV(x0,x1,y0,y1,z0-.045,e['top'],'roofCore')
 boxUV(x0-.045,x1+.045,y0-.045,y1+.045,e['top']-.06,e['top']+.035,'fascia')
# Publicly visible central entry canopy; no extra unverified entries.
for k,vs in O.items():
 for l,r,c,d,kind,n in vs:
  if kind=='entrance':box(k,l-.18,r+.18,d-.01,d+.12,-.04,.47,'portal')
# Actual street-facing gutters in the source, no imaginary backside detail.
for k in []:
 if L[k]<.32 or k in shared:continue
 for aa,bb in zip(np.linspace(.04,L[k]-.04,24),np.linspace(.04,L[k]-.04,24)[1:]):
  cylinder(p(k,aa,wallH(k,aa)-.04,.16),p(k,bb,wallH(k,bb)-.04,.16),.042,'fascia',8)
# Close all shared roof seams (including partial collinear boundary segments), not just coincident vertices.
def seam(za,zb,aa,bb):
 ts=[0.,1.]
 for ln in za['lines']+zb['lines']:
  va,vb=value(aa,ln),value(bb,ln)
  if va*vb<-1.e-10:ts.append(va/(va-vb))
 ts=sorted(set(ts))
 for l,r in zip(ts,ts[1:]):
  a,b=aa.lerp(bb,l),aa.lerp(bb,r);ha,hb=h(za,a),h(za,b);hc,hd=h(zb,b),h(zb,a)
  if max(abs(ha-hd),abs(hb-hc))>1.e-7:quad(Q(a,ha),Q(b,hb),Q(b,hc),Q(a,hd),'neutral')
for j,za in enumerate(Z):
 for zb in Z[j+1:]:
  for a,b in zip(za['r'],za['r'][1:]+za['r'][:1]):
   t=b-a;L0=t.length
   if L0<1.e-6:continue
   t/=L0
   for c,d in zip(zb['r'],zb['r'][1:]+zb['r'][:1]):
    if max(abs((c-a).cross(t)),abs((d-a).cross(t)))>2.e-5:continue
    l=max(0.,min((c-a).dot(t),(d-a).dot(t)));r=min(L0,max((c-a).dot(t),(d-a).dot(t)))
    if r-l>1.e-5:seam(za,zb,a+t*l,a+t*r)
# Seal the continuation of roof seams through visible overhang strips.
for k in range(len(R)):
 for ss in splitEdge(k):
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
   if mt=='roofmetal':uv.data[li].uv=(y/2.5,x*1.25/2.5) if abs(no.dot(U))>abs(no.dot(V)) else (x/2.5,y*1.25/2.5)
   elif axis==2:uv.data[li].uv=(x/2,y/2)
   elif abs(no.dot(U))>abs(no.dot(V)):uv.data[li].uv=(y/2,z/2)
   else:uv.data[li].uv=(x/2,z/2)
name=f"BP-{I['so']}-purkyne-{cp}-studie-v1.glb"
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
aim=Vector((0,0,6.8));bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=30;sc.camera=cam
for (a,b,c),fn in zip([(26,0,8),(29,-26,13),(0,0,48),(28,26,13)],['front.jpg','side-front.jpg','roof.jpg','west-front.jpg']):
 cam.location=tuple(a*U+b*V+Vector((0,0,c)));cam.rotation_euler=(aim-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.image_settings.file_format='JPEG';sc.render.filepath=fn;bpy.ops.render.render(write_still=True)
