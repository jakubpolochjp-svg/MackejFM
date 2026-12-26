import os,json,math,bpy,numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
D=json.load(open('axes-rotated.json'));cp=D['cp'];I=json.load(open(f'inventura{cp}.json'))[str(cp)];B=I['terrain_pivot'];U=Vector((*D['u'],0));V=Vector((*D['v'],0));R=[Vector(q)for q in D['ring'][:-1]]
def Q(q,z):return U*q[0]+V*q[1]+Vector((0,0,z-B))
def area(r):return abs(sum(a.cross(b)for a,b in zip(r,r[1:]+r[:1])))/2
assert abs(area(R)-I['area'])<.02
raw=json.load(open('roof-fit-next.json'))
Z=[]
for z in raw['zones']:
 z=z.copy();z['r']=[Vector(q)for q in z['ring']];z['P']=np.array(z['planes'])
 z['lines']=[z['P'][i]-z['P'][j]for i in range(len(z['P']))for j in range(i+1,len(z['P']))if np.linalg.norm(z['P'][i]-z['P'][j])>1e-8];Z.append(z)
assert abs(sum(area(z['r'])for z in Z)-area(R))<.025
def value(q,l):return float(l@np.array([q.x,q.y,1.]))
def which(z,q):
 vals=z['P']@np.array([q.x,q.y,1.])
 if z['mode']=='maxminmulti':
  ids=[];i=0
  for n in z['groups']:
   ids.append(i+int(np.argmin(vals[i:i+n])));i+=n
  return max(ids,key=lambda i:vals[i])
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
colors.update({'whitegarage':(.065,.075,.09),'garagebrown':(.38,.23,.12),'framebrown':(.23,.13,.075),'darkwood':(.25,.13,.075),'fascia':(.11,.12,.13)})
if cp==3938:colors['framebrown']=(.10,.11,.12)
if cp==3620:colors['fascia']=(.28,.13,.07);colors['brick']=(.54,.20,.10)
if cp==3676:colors['framebrown']=(.30,.16,.12);colors['woodface']=(.36,.15,.09);colors['fascia']=(.22,.13,.09);colors['brick']=(.83,.81,.76)
if cp==132:colors['framebrown']=(.73,.73,.68);colors['fascia']=(.18,.21,.23)
if cp==1777:colors['framebrown']=(.35,.20,.11);colors['fascia']=(.20,.17,.15)
colors.update({'brickfront':(.43,.20,.14),'steel':(.53,.56,.58),'garagebrown':(.38,.23,.12),'framebrown':(.34,.19,.10),'darkwood':(.25,.13,.075),'fascia':(.13,.11,.095)})
colors.update({'garagered':(.48,.16,.11),'garagelight':(.80,.79,.74),'solarframe':(.37,.40,.42),'solarblue':(.055,.105,.17),'railblack':(.055,.06,.065)})
if cp==3451:colors.update({'framewhite':(.88,.87,.82),'fascia':(.67,.66,.62),'brickfront':(.48,.22,.12)})
if cp==3452:colors.update({'framebrown':(.38,.17,.08),'garagebrown':(.54,.22,.09),'fascia':(.24,.16,.11),'brickfront':(.43,.29,.12)})
if cp==3547:colors.update({'framebrown':(.28,.15,.08),'garagebrown':(.32,.19,.12),'fascia':(.16,.14,.12)})
if cp==3555:colors.update({'framebrown':(.28,.13,.08),'fascia':(.20,.11,.08),'brickfront':(.57,.30,.15)})
pal={};grp={}
for k,c in colors.items():
 m=bpy.data.materials.new(k);m.diffuse_color=(*c,1);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=.82
 if k in ('panelrim','panelbus','fascia'):bs.inputs['Metallic'].default_value=.35;bs.inputs['Roughness'].default_value=.42
 if k.startswith('glass')or k=='panelglass':bs.inputs['Roughness'].default_value=.21
 tex={'roofmetal':'roof.png','beige':'plaster.png','trim':'trim.png','neutral':'neutral.png','plinthwarm':'plinth.png','portal':'portal.png','woodface':'woodface.png','green':'green.png','roofother':'roofother.png','brickfront':'brickfront.png'}.get(k)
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
# Globally merged roof regions retain only actual winning planes; using the exact mitred eaves polygon.
assert len(Z)==1
for item in raw['mergedRoof']['triangles']:
 rr=[Vector(q) for q in item['ring']];j=item['plane'];z=Z[0];roof(rr,lambda q:value(q,z['P'][j]),roofmat(z));roof(rr,lambda q:value(q,z['P'][j])-.14,'soffit',False)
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
 xs=sorted(set(round(float(x),8) for x in xs));keep=[xs[0]]
 # Omit intersections of invisible/non-winning planes; same wall envelope without gratuitous wall triangles.
 for i in range(1,len(xs)-1):
  x=xs[i];left=(xs[i-1]+x)*.5;right=(x+xs[i+1])*.5
  ql=zoneat(a+t*left-N[k]*.01);qr=zoneat(a+t*right-N[k]*.01)
  if ql is not qr or which(ql,a+t*left)!=which(qr,a+t*right):keep.append(x)
 keep.append(xs[-1]);return keep
# The roof surface and soffit already include the continuous mitred exterior eaves; only seal the fascia.
shared=set();M=[Vector(q) for q in raw['mergedRoof']['outerRing']]
for k,(a,b) in enumerate(zip(M,M[1:]+M[:1])):
 z=Z[0];ts=[0.,1.]
 for ln in z['lines']:
  va,vb=value(a,ln),value(b,ln)
  if va*vb<-1.e-10:ts.append(va/(va-vb))
 ts=sorted(set(round(t,9) for t in ts));keep=[ts[0]]
 for i in range(1,len(ts)-1):
  l=(ts[i-1]+ts[i])/2;r=(ts[i]+ts[i+1])/2
  if which(z,a.lerp(b,l))!=which(z,a.lerp(b,r)):keep.append(ts[i])
 keep.append(ts[-1])
 for t0,t1 in zip(keep,keep[1:]):
  if t1-t0<1.e-8:continue
  q,r=a.lerp(b,t0),a.lerp(b,t1);hq,hr=h(z,q),h(z,r)
  quad(Q(q,hq-.14),Q(r,hr-.14),Q(r,hr+.005),Q(q,hq+.005),'fascia')
floor=min(I['terrain_vertices'])-.45;checks=[];O={}
def add(k,t,w,z0,z1,kind='window',n=1):
 l=L[k]*t-w/2;r=l+w;assert .035<l<r<L[k]-.035 and z0>floor and z1<min(wallH(k,l),wallH(k,r))-.055,(k,l,r,z0,z1,wallH(k,l),wallH(k,r))
 O.setdefault(k,[]).append((l,r,z0,z1,kind,n))


# Current public photos: only documented openings. No inferred unseen apertures.
if cp==3451:
 plinth=B+.39;seen={0,3,4}
 add(3,.63,.63,B+1.00,B+2.10,'window',1)
 add(3,.80,1.22,B+1.00,B+2.13,'window',1)
 add(0,.52,2.38,B+.06,B+2.12,'garage',1)
elif cp==3452:
 plinth=B+.24;seen={6,7,8,9,10}
 for t in (.26,.50,.75):add(6,t,.51,B+.98,B+2.14,'window',1)
 add(7,.16,1.23,B+.91,B+2.10,'window',2)
 add(7,.38,.96,B+.09,B+2.14,'entry',1)
 add(7,.61,.57,B+1.00,B+2.01,'window',1)
 add(7,.81,1.00,B+.92,B+2.06,'window',2)
 add(9,.52,4.52,B+.05,B+2.30,'garage',1)
elif cp==3547:
 plinth=B+.14;seen={0,1,2,3,4,5,9,10,11}
 add(9,.52,2.50,B+.03,B+2.18,'garage',1)
 add(1,.50,.84,B+.79,B+2.09,'window',1)
 add(2,.50,.58,B+.22,B+2.16,'window',1)
 add(3,.52,.78,B+.22,B+2.16,'window',1)
elif cp==3555:
 plinth=B+.14;seen={7,8,9,10,11,12}
 add(7,.42,4.28,B+.07,B+2.38,'garage',1)
 # Upper border and partially visible entrance/adjacent glazing; only the positively seen glazed field.
 add(9,.17,1.02,B+.14,B+2.25,'entry',1)
 add(9,.42,1.24,B+.92,B+2.10,'window',2)
else:raise ValueError(cp)
def faceMat(k,s,z,base,pl):
 if cp==3451 and k in seen:
  if z<pl:return 'brickfront'
  if k==3 and L[k]*.22<s<L[k]*.45:return 'brickfront'
 if cp==3555 and k in seen:return 'brickfront'
 if k in seen and z<pl:return 'plinthwarm'
 return base
for k0 in range(len(R)):
 items=O.get(k0,[]);pts=sorted(set(splitEdge(k0)+[v for a,b,*_ in items for v in (a,b)]));m=('brickfront' if cp==3590 and k0==8 else 'trim' if cp==3588 and k0==8 else 'beige') if k0 in seen else 'neutral'
 if cp==3451 and k0==3:pts=sorted(set(pts+[L[k0]*.22,L[k0]*.45]))
 if cp==1777 and k0==0:pts=sorted(set(pts+[L[k0]*.22,L[k0]*.62]))
 if cp==165 and k0==5:pts=sorted(set(pts+[L[k0]*.04,L[k0]*.70]))
 if cp==2757 and k0==1:pts=sorted(set(pts+[L[k0]*.80]))
 for a1,b1 in zip(pts,pts[1:]):
  if b1-a1<1e-7:continue
  mid=(a1+b1)/2;z=zoneat(R[k0]+T[k0]*mid-N[k0]*.01);j=which(z,R[k0]+T[k0]*mid);ta=value(R[k0]+T[k0]*a1,z['P'][j])-.14;tb=value(R[k0]+T[k0]*b1,z['P'][j])-.14;top=min(ta,tb)
  zz=sorted(set([floor,top]+[x for x in [plinth]+([B+4.43,B+6.03] if cp==1777 else [])+([B+1.20,B+3.04,B+5.36,B+7.32,B+.65,B+.75] if cp==170 else [B+.75,B+.83,B+6.35] if cp==165 else [B+3.25] if cp==2757 else [])+[z for _,_,c0,d0,*_ in items for z in(c0,d0)]if floor<x<top]))
  for c0,d0 in zip(zz,zz[1:]):
   if any(a<mid<b and lo<(c0+d0)/2<hi for a,b,lo,hi,*_ in items):continue
   rect(k0,a1,b1,c0,d0,0,faceMat(k0,mid,(c0+d0)/2,m,plinth))
  if abs(ta-tb)>1e-6:quad(p(k0,a1,top),p(k0,b1,top),p(k0,b1,tb),p(k0,a1,ta),faceMat(k0,mid,(ta+tb)/2,m,plinth))
 for l,r,c,d,kind,n in items:
  dep=.82 if kind=='loggia' else .22 if kind in ('grille','vent','garage','entry') else .19
  if kind=='attic':
   sh=.23;poly=[(l,c),(r,c),(r,d-sh),(r-sh,d),(l+sh,d),(l,d-sh)]
   mesh([p(k0,r,d-sh),p(k0,r,d),p(k0,r-sh,d)],[(0,1,2)],m);mesh([p(k0,l,d-sh),p(k0,l+sh,d),p(k0,l,d)],[(0,1,2)],m)
   for (aa,zz),(bb,z1) in zip(poly,poly[1:]+poly[:1]):quad(p(k0,aa,zz),p(k0,bb,z1),p(k0,bb,z1,-dep),p(k0,aa,zz,-dep),m)
   vv=[p(k0,ss,zz,-dep)for ss,zz in poly];mesh(vv,[(0,1,2,3,4,5)],'framebrown')
   for aa,bb in [(l+.055,(l+r)/2-.025),((l+r)/2+.025,r-.055)]:
    lo=c+.055;hi=d-.06;za=hi-max(0.,l+sh-aa-sh*.2);zb=hi-max(0.,bb-(r-sh)-sh*.2)
    mesh([p(k0,aa,lo,-dep+.014),p(k0,bb,lo,-dep+.014),p(k0,bb,min(hi,zb),-dep+.014),p(k0,aa,min(hi,za),-dep+.014)],[(0,1,2,3)],'glass2')
   checks.append((p(k0,l+(r-l)*.29,c+(d-c)*.33,.34),-(U*N[k0].x+V*N[k0].y),dep-.014,'attic',.34));continue
  for a in(l,r):quad(p(k0,a,c),p(k0,a,d),p(k0,a,d,-dep),p(k0,a,c,-dep),'trim' if kind in ('portal','balcony') else m)
  for zz in(c,d):quad(p(k0,l,zz),p(k0,r,zz),p(k0,r,zz,-dep),p(k0,l,zz,-dep),'trim' if kind in ('portal','balcony')else m)
  frame='framewhite' if cp in (3451,1773,1772) else 'framebrown'
  if kind in ('entry','garage'):
   rect(k0,l,r,c,d,-dep,'framewhite' if cp==1773 else 'framebrown')
   rect(k0,l+.035,r-.035,c+.04,d-.04,-dep+.014,('garagelight' if cp==3451 else 'garagered' if cp==3555 else 'garagebrown') if kind=='garage' else 'darkwood')
   if kind=='garage':
    for zz in np.linspace(c+.13,d-.14,15 if cp==3451 else 7)[1:-1]:rect(k0,l+.05,r-.05,zz-.007,zz+.007,-dep+.020,'groove' if cp in (3452,3547,3555) else 'trim')
    if cp==3452:
     for zz in np.linspace(c+.22,d-.22,5):
      for ss0 in np.linspace(l+.36,r-.36,7):
       rect(k0,ss0-.22,ss0+.22,zz-.11,zz-.095,-dep+.023,'groove')
       rect(k0,ss0-.22,ss0-.205,zz-.11,zz+.13,-dep+.023,'groove')
   elif cp==3620:
    for i in range(3):
     zz=c+.37+i*.43;rect(k0,l+.32,r-.32,zz,zz+.19,-dep+.028,'glass2')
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
   elif cp in (3452,3555):
    rect(k0,l+.10,r-.10,c+.48,d-.14,-dep+.020,'glass2')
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
def hfull(q):return h(zoneat(q),q)
# Observed roof ornaments / details; hidden walls remain neutral.
def chimney(x,y,w,d,h):
 q=Vector((x,y));z=hfull(q);boxUV(x-w/2,x+w/2,y-d/2,y+d/2,z-.10,z+h,'brick');boxUV(x-w/2-.055,x+w/2+.055,y-d/2-.055,y+d/2+.055,z+h,z+h+.10,'fascia')
def rooflight(x,y,w,d):
 q=Vector((x,y));rr=[Vector(t)for t in ((x-w/2,y-d/2),(x+w/2,y-d/2),(x+w/2,y+d/2),(x-w/2,y+d/2))]
 roof(rr,lambda q:hfull(q)+.025,'framebrown')
 rr=[Vector(t)for t in ((x-w/2+.06,y-d/2+.06),(x+w/2-.06,y-d/2+.06),(x+w/2-.06,y+d/2-.06),(x-w/2+.06,y+d/2-.06))]
 roof(rr,lambda q:hfull(q)+.046,'glass2')

# Original geometric details supported by street views and orthophoto.
def shortRail(k,l,r,z):
 for zz in (z+.04,z+.22):cylinder(p(k,l-.04,zz,.12),p(k,r+.04,zz,.12),.013,'railblack',8)
 for ss in np.linspace(l-.04,r+.04,5):cylinder(p(k,ss,z+.01,.12),p(k,ss,z+.27,.12),.012,'railblack',8)
 for ss in (l-.04,r+.04):cylinder(p(k,ss,z+.05,.012),p(k,ss,z+.05,.12),.012,'railblack',8)
def dish(x,y):
 q=Vector((x,y));z=hfull(q);a=Q(q,z+.04);b=Q(q,z+.54);cylinder(a,b,.027,'steel',8)
 # Small oval dish visible above the ridge, stylized without extra hardware.
 ctr=b+V*.06;normal=(U*.86+Vector((0,0,.5))).normalized();ax=normal.cross(Vector((0,0,1))).normalized();ay=normal.cross(ax).normalized();vs=[ctr+normal*.065]+[ctr+ax*(.24*math.cos(2*math.pi*i/16))+ay*(.32*math.sin(2*math.pi*i/16)) for i in range(16)]
 mesh(vs,[(0,i+1,(i+1)%16+1) for i in range(16)],'satdish')
def panelarray(x0,x1,y0,y1,nx,ny):
 for i in range(nx):
  for j in range(ny):
   a=x0+(x1-x0)*i/nx;b=x0+(x1-x0)*(i+1)/nx;c=y0+(y1-y0)*j/ny;d=y0+(y1-y0)*(j+1)/ny
   outer=[Vector(t)for t in ((a+.025,c+.025),(b-.025,c+.025),(b-.025,d-.025),(a+.025,d-.025))]
   inner=[Vector(t)for t in ((a+.065,c+.065),(b-.065,c+.065),(b-.065,d-.065),(a+.065,d-.065))]
   # PV panels are parallel to the visible local roof pitch.
   roof(outer,lambda q:hfull(q)+.10,'solarframe');roof(inner,lambda q:hfull(q)+.117,'solarblue')
   for ss in np.linspace(a+.09,b-.09,5):
    g=[Vector(t)for t in ((ss-.006,c+.07),(ss+.006,c+.07),(ss+.006,d-.07),(ss-.006,d-.07))];roof(g,lambda q:hfull(q)+.123,'panelbus')
if cp==3451:
 chimney(.15,.55,.18,.18,.34)
 for l,r,z0,z1,kind,_ in O[3]:shortRail(3,l,r,z0)
 # Entry brick panel already included; door behind tall shrubs is not fabricated.
 # White garage roller and visible side light are separate documented elements.
 k=0;ss=L[k]*.13;box(k,ss-.085,ss+.085,B+2.24,B+2.37,.009,.08,'trim')
elif cp==3452:
 chimney(3.05,.20,.43,.45,.68);q=Vector((3.05,.20));z=hfull(q);cylinder(Q(q,z+.68),Q(q,z+1.27),.065,'black',12);dish(.15,.80)
 k=7;ss=L[k]*.38;l=ss-.82;r=ss+.82;z0=B+2.30
 for i in range(2):
  a,b=((l,ss),(ss,r))[i];zz=lambda s:z0+.21*(1-abs(s-ss)/.82)
  quad(p(k,a,zz(a),.02),p(k,b,zz(b),.02),p(k,b,zz(b)-.08,.72),p(k,a,zz(a)-.08,.72),'roofmetal')
 for t in (l,r):cylinder(p(k,t,B+.07,.66),p(k,t,z0-.12,.66),.039,'darkwood',8)
elif cp==3547:
 rooflight(-4.3,1.10,.54,.67);dish(.32,1.45)
elif cp==3555:
 chimney(5.58,-4.29,.49,.50,.76)
 # Independent original geometry matched to the two visible 2023 arrays / ČÚZK roof imagery; individual cell grid is approximate.
 panelarray(-9.02,-5.07,-5.70,-4.14,4,1)
 panelarray(.12,4.19,-5.90,-4.01,4,1)
 panelarray(-.93,5.97,-7.42,-6.29,7,1)
 # The separate 2023 thermal collector is silver-grey, not a fourth dark photovoltaic panel.
 rr=[Vector(t)for t in ((-4.73,-3.56),(-2.95,-3.56),(-2.95,-2.37),(-4.73,-2.37))];roof(rr,lambda q:hfull(q)+.15,'solarframe');
 for ss in np.linspace(-4.63,-3.05,14):
  a=Vector((ss,-3.50));b=Vector((ss,-2.44));cylinder(Q(a,hfull(a)+.21),Q(b,hfull(b)+.21),.024,'steel',8)
 k=7;ss=L[k]*.42;l=ss-2.14;r=ss+2.14;box(k,l-.02,r+.02,B+2.40,B+2.68,-.02,.04,'trim')
for k in ({3451:[3,4,0],3452:[6,7,9],3547:[1,2,3,9],3555:[7,9]}[cp]):
 for aa,bb in zip(np.linspace(.04,L[k]-.04,12),np.linspace(.04,L[k]-.04,12)[1:]):cylinder(p(k,aa,wallH(k,aa)-.04,.16),p(k,bb,wallH(k,bb)-.04,.16),.037,'fascia',8)
 ss=L[k]-.09
 if L[k]>.60:cylinder(p(k,ss,B+.14,.06),p(k,ss,wallH(k,ss)-.10,.06),.033,'fascia',8)
# Close all shared roof seams (including partial collinear boundary segments), not just coincident vertices.
def seam(za,zb,aa,bb):
 ts=[0.,1.]
 for ln in za['lines']+zb['lines']+[pa-pb for pa in za['P'] for pb in zb['P']]:
  va,vb=value(aa,ln),value(bb,ln)
  if va*vb<-1.e-10:ts.append(va/(va-vb))
 ts=sorted(set(ts))
 for l,r in zip(ts,ts[1:]):
  a,b=aa.lerp(bb,l),aa.lerp(bb,r);ha,hb=h(za,a),h(za,b);hc,hd=h(zb,b),h(zb,a)
  if max(abs(ha-hd),abs(hb-hc))>1.e-7:quad(Q(a,ha),Q(b,hb),Q(b,hc),Q(a,hd),'neutral')
def dormerface(za,zb,aa,bb,east=False):
 x=(aa.x+bb.x)/2;yl,yh=sorted((aa.y,bb.y));low=zb if za['name'].startswith('dormer') else za;high=za if za['name'].startswith('dormer') else zb
 def lo(y):return h(low,Vector((x,y)))
 def hi(y):return h(high,Vector((x,y)))-.14
 def P(y,z,o=0):return Q(Vector((x+(-1 if east else 1)*o,y)),z)
 wins=[]
 for t in ((.50,) if east else (.28,.72)):
  yc=yl+(yh-yl)*t;half=.70 if east else .44;l=yc-half;r=yc+half;zl=max(lo(l),lo(r))+.08;zh=min(hi(l),hi(r))-.09
  if zh-zl>.36:wins.append((l,r,zl,zh))
 xs=sorted(set([yl,yh]+[a for l,r,_,_ in wins for a in (l,r)]))
 for a,b in zip(xs,xs[1:]):
  mid=(a+b)/2;win=next((v for v in wins if v[0]<mid<v[1]),None)
  if win:
   _,_,zl,zh=win
   quad(P(a,lo(a)),P(b,lo(b)),P(b,zl),P(a,zl),'beige');quad(P(a,zh),P(b,zh),P(b,hi(b)),P(a,hi(a)),'beige')
  else:quad(P(a,lo(a)),P(b,lo(b)),P(b,hi(b)),P(a,hi(a)),'beige')
 for l,r,zl,zh in wins:
  dep=.14
  for y in (l,r):quad(P(y,zl),P(y,zh),P(y,zh,dep),P(y,zl,dep),'beige')
  for zz in (zl,zh):quad(P(l,zz),P(r,zz),P(r,zz,dep),P(l,zz,dep),'beige')
  quad(P(l,zl,dep),P(r,zl,dep),P(r,zh,dep),P(l,zh,dep),'framebrown')
  for aa,bb in ([(l+.04,(l+r)/2-.025),((l+r)/2+.025,r-.04)] if east else [(l+.04,r-.04)]):quad(P(aa,zl+.04,dep-.014),P(bb,zl+.04,dep-.014),P(bb,zh-.04,dep-.014),P(aa,zh-.04,dep-.014),'glass2')
  checks.append((P(l+(r-l)*(.27 if east else .5),(zl+zh)/2,-.34),-U if east else U,.126,'dormer-window',.34))
 assert len(wins)==(1 if east else 2),('dormer windows',wins)
eastsegments=[]
for shared in raw.get('seams',[]):
 za,zb=Z[shared['a']],Z[shared['b']];aa,bb=Vector(shared['p']),Vector(shared['q'])
 if cp==3752 and 'dormer' in (za['name'],zb['name']) and abs(aa.x+3.85)<1e-5 and abs(bb.x+3.85)<1e-5:dormerface(za,zb,aa,bb)
 elif cp==3752 and 'dormer-east' in (za['name'],zb['name']) and abs(aa.x-3.8)<1e-5 and abs(bb.x-3.8)<1e-5:eastsegments.append((za,zb,aa,bb))
 else:seam(za,zb,aa,bb)
if eastsegments:
 za,zb,_,_=eastsegments[0];yys=[q.y for _,_,aa,bb in eastsegments for q in (aa,bb)];dormerface(za,zb,Vector((3.8,min(yys))),Vector((3.8,max(yys))),True)
# Seal the continuation of roof seams through visible overhang strips.
for k in range(len(R)):
 for ss in sorted(set(round(q,6) for q in splitEdge(k))):
  if not .001<ss<L[k]-.001:continue
  q=R[k]+T[k]*ss;za=zoneat(q-T[k]*.001-N[k]*.015);zb=zoneat(q+T[k]*.001-N[k]*.015)
  if za is zb:continue
  r=M[k].lerp(M[(k+1)%len(R)],ss/L[k]);seam(za,zb,q,r)
# Export source meshes and UVs, no terrain in exported assets.
for mt,(vs,fs) in grp.items():
 me=bpy.data.meshes.new(mt);me.from_pydata(vs,[],fs);me.update()
 o=bpy.data.objects.new(mt,me);bpy.context.collection.objects.link(o);me.materials.append(pal[mt]);uv=me.uv_layers.new(name='UVMap')
 for poly in me.polygons:
  no=poly.normal;axis=int(max(range(3),key=lambda j:abs(no[j])))
  for li in poly.loop_indices:
   p0=me.vertices[me.loops[li].vertex_index].co;x=p0.dot(U);y=p0.dot(V);z=p0.z
   if mt=='ivy':uv.data[li].uv=((x+6.45)/9.45,(z+.55)/7.65)
   elif mt=='roofmetal':uv.data[li].uv=(y/2.5,x*1.25/2.5) if abs(no.dot(U))>abs(no.dot(V)) else (x/2.5,y*1.25/2.5)
   elif axis==2:uv.data[li].uv=(x/2,y/2)
   elif abs(no.dot(U))>abs(no.dot(V)):uv.data[li].uv=(y/2,z/2)
   else:uv.data[li].uv=(x/2,z/2)
name=f"BP-{I['so']}-zatisi-{cp}-studie-v1.glb"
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
aim=Vector((0,0,3.5));bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.type='ORTHO';cam.data.ortho_scale={3451:18,3452:33,3547:26,3555:33}[cp];sc.camera=cam
for (a,b,c),fn in zip(([(0,36,12),(-27,28,12),(0,0,65),(25,28,12)] if cp in (3451,3452) else [(0,-36,12),(-25,-26,13),(0,0,65),(25,-26,13)]),['front.jpg','side-front.jpg','roof.jpg','west-front.jpg']):
 cam.location=tuple(a*U+b*V+Vector((0,0,c)));cam.rotation_euler=(aim-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.image_settings.file_format='JPEG';sc.render.filepath=fn;bpy.ops.render.render(write_still=True)
