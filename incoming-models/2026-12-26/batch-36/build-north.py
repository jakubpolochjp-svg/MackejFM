import os,json,math,bpy,numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
D=json.load(open('axes-rotated.json'));cp=D['cp'];I=json.load(open(f'inventura{cp}.json'))[str(cp)];B=I['terrain_pivot'];U=Vector((*D['u'],0));V=Vector((*D['v'],0));R=[Vector(q)for q in D['ring'][:-1]]
def Q(q,z):return U*q[0]+V*q[1]+Vector((0,0,z-B))
def area(r):return abs(sum(a.cross(b)for a,b in zip(r,r[1:]+r[:1])))/2
assert abs(area(R)-I['area'])<.02
raw=json.load(open('roof-fit-east.json'))
Z=[]
for z in raw['zones']:
 z=z.copy();z['r']=[Vector(q)for q in z['ring']];z['P']=np.array(z['planes'])
 z['lines']=[z['P'][i]-z['P'][j]for i in range(len(z['P']))for j in range(i+1,len(z['P']))if np.linalg.norm(z['P'][i]-z['P'][j])>1e-8];Z.append(z)
assert abs(sum(area(z['r'])for z in Z)-area(R))<.025
def value(q,l):return float(l@np.array([q.x,q.y,1.]))
def which(z,q):
 vals=z['P']@np.array([q.x,q.y,1.])
 if z['mode']=='northDormer':
  ids=[int(np.argmin(vals[:4])),4+int(np.argmin(vals[4:8]))]
  if z['thresholdYHigh']<=q.y<=z['thresholdY']:ids.append(8+int(np.argmin(vals[8:])))
  return max(ids,key=lambda i:vals[i])
 if z['mode']=='garageGable':return 2+int(np.argmin(vals[2:4])) if q.x<z['thresholdX'] else int(np.argmin(vals[:2]))
 if z['mode']=='westTwo':return 0 if q.x>=z['thresholdX'] else 1 if q.y<z['thresholdY'] else 2
 if z['mode']=='stepXY':return 0 if q.y>z['thresholdY'] and q.x>z['thresholdX2'] else 1 if q.x>z['thresholdX'] else 2
 if z['mode']=='crossShed':
  ids=[int(np.argmin(vals[:2]))]
  if q.y>z['rearThreshold']:ids.append(2+int(np.argmin(vals[2:4])))
  if q.y>z['thresholdY']:ids.append(4+int(np.argmin(vals[4:])))
  return max(ids,key=lambda i:vals[i])
 if z['mode']=='stepXCross':
  a=int(np.argmin(vals[:2]));b=2+int(np.argmin(vals[2:4]));return max([a,b],key=lambda i:vals[i]) if q.x>z['thresholdX'] and (q.x>z['thresholdX2'] or z['thresholdY']<q.y<z['thresholdYHigh']) else 4+int(np.argmin(vals[4:]))
 if z['mode']=='stepXOne':return 0 if q.x>z['thresholdX'] else 1+int(np.argmin(vals[1:]))
 if z['mode']=='flatSteps':return 0 if q.x<z['thresholdX'] and q.y>z['thresholdY'] else 1
 if z['mode']=='stepXMulti':return int(np.argmin(vals[:2])) if q.x>z['thresholdX'] and (q.x>z['thresholdX2'] or z['thresholdY']<q.y<z['thresholdYHigh']) else 2+int(np.argmin(vals[2:]))
 if z['mode']=='stepXHigh':return 2 if q.x>z['thresholdX'] else int(np.argmin(vals[:2]))
 if z['mode']=='stepY':return 2 if q.y>z['thresholdY'] else int(np.argmin(vals[:2]))
 if z['mode'] in ('maxminmulti','annexX','annexY','annexYLow'):
  if z['mode']=='annexYLow' and q.y<z['thresholdY'] and q.x>z['thresholdX2']:return len(vals)-1
  if z['mode']=='annexX' and q.x<z['thresholdX'] and q.y>z['thresholdY']:return len(vals)-1
  if z['mode']=='annexY' and q.y>z['thresholdY']:return len(vals)-1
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
colors.update({'garagelight':(.80,.79,.74),'solarframe':(.37,.40,.42),'solarblue':(.055,.105,.17),'railblack':(.055,.06,.065),'woodwarm':(.49,.27,.12),'wooddark':(.22,.12,.07),'whitegarage':(.87,.86,.82),'steel':(.53,.56,.58)})
if cp in (3492,3453,3435):colors.update({'framebrown':(.32,.17,.08),'fascia':(.22,.12,.09),'brickfront':(.48,.22,.12),'woodface':(.25,.14,.08),'garagebrown':(.45,.24,.11)})
if cp==3454:colors.update({'framebrown':(.50,.29,.12),'garagebrown':(.52,.29,.11),'fascia':(.18,.19,.19),'woodface':(.43,.25,.12),'woodwarm':(.52,.31,.14)})
if cp==3830:colors.update({'framebrown':(.11,.12,.13),'garagebrown':(.13,.14,.15),'fascia':(.10,.12,.13),'darkwood':(.105,.115,.12),'groove':(.075,.08,.08),'wooddark':(.105,.12,.13)})
if cp==3804:colors.update({'framebrown':(.09,.11,.13),'fascia':(.13,.14,.15),'garagebrown':(.16,.18,.19),'darkwood':(.14,.16,.17)})
if cp==1785:colors.update({'framebrown':(.45,.26,.12),'fascia':(.15,.16,.15)})
if cp==3915:colors.update({'darkwood':(.05,.055,.06),'fascia':(.11,.12,.13)})
if cp==3303:colors.update({'framebrown':(.36,.20,.10),'fascia':(.11,.15,.18),'woodface':(.31,.17,.10),'soffit':(.35,.22,.13),'garagebrown':(.40,.23,.12)})
if cp==3259:colors.update({'framebrown':(.25,.15,.085),'fascia':(.22,.15,.10),'darkwood':(.19,.10,.045),'garagebrown':(.29,.16,.085),'soffit':(.30,.19,.12)})
if cp==1784:colors.update({'framebrown':(.14,.125,.11),'fascia':(.07,.08,.08),'soffit':(.22,.20,.18),'brick':(.38,.17,.13)})
if cp==1783:colors.update({'framebrown':(.27,.16,.10),'fascia':(.32,.17,.12),'soffit':(.39,.25,.18)})
if cp==3908:colors.update({'framebrown':(.09,.10,.12),'fascia':(.07,.08,.09),'darkwood':(.06,.07,.08),'garagebrown':(.07,.08,.10),'soffit':(.30,.29,.26)})
if cp==3447:colors.update({'framebrown':(.32,.18,.09),'fascia':(.30,.17,.10),'darkwood':(.40,.24,.13),'soffit':(.39,.23,.13),'woodwarm':(.39,.23,.13)})
if cp==1780:colors.update({'framebrown':(.39,.21,.10),'fascia':(.28,.11,.08),'darkwood':(.37,.21,.10),'soffit':(.38,.25,.13),'framewhite':(.89,.88,.84)})
if cp==3911:colors.update({'framebrown':(.85,.85,.82),'fascia':(.08,.09,.10),'darkwood':(.28,.14,.08),'soffit':(.39,.25,.16),'brickfront':(.13,.13,.14),'plinthwarm':(.12,.12,.12)})
if cp==1782:colors.update({'framebrown':(.80,.79,.74),'fascia':(.30,.22,.16),'brick':(.43,.20,.12),'soffit':(.39,.32,.27)})
if cp==3646:colors.update({'groove':(.58,.58,.56),'fascia':(.08,.09,.10),'framebrown':(.83,.82,.79)})
if cp in (2147,2385,3857):colors.update({'framebrown':(.32,.19,.12),'fascia':(.14,.11,.09)})
if cp==3857:colors.update({'fascia':(.32,.17,.09),'soffit':(.35,.22,.14)})
if cp==3429:colors.update({'fascia':(.46,.25,.13),'soffit':(.54,.36,.19),'framewhite':(.89,.88,.84),'steel':(.82,.83,.80)})
if cp==1807:colors.update({'fascia':(.31,.20,.13),'soffit':(.39,.28,.20),'framebrown':(.49,.27,.12)})
if cp==1814:colors.update({'fascia':(.12,.13,.14),'framewhite':(.88,.87,.82)})
if cp in (3495,3304):colors.update({'fascia':(.77,.76,.71),'soffit':(.77,.75,.70),'steel':(.86,.85,.82),'whitegarage':(.82,.80,.75),'framewhite':(.89,.88,.84)})
if cp==3427:colors.update({'fascia':(.11,.12,.13),'soffit':(.70,.65,.52),'woodwarm':(.59,.35,.15),'framebrown':(.18,.17,.16),'groove':(.36,.22,.11)})
if cp==3497:colors.update({'fascia':(.38,.19,.11),'soffit':(.42,.25,.15),'framebrown':(.19,.12,.075)})
if cp==1819:colors.update({'fascia':(.34,.45,.25),'soffit':(.47,.48,.39),'framebrown':(.38,.21,.10)})
if cp==1818:colors.update({'fascia':(.31,.38,.31),'soffit':(.48,.46,.41),'framebrown':(.33,.19,.10)})
if cp==2521:colors.update({'fascia':(.11,.12,.12),'soffit':(.50,.50,.45),'framewhite':(.88,.87,.82)})
if cp in (3464,3282):colors.update({'fascia':(.42,.17,.085),'soffit':(.49,.27,.12),'framebrown':(.30,.16,.075),'brick':(.49,.20,.12)})
if cp==3480:colors.update({'fascia':(.16,.12,.08),'soffit':(.29,.17,.10),'framebrown':(.29,.15,.07),'brick':(.48,.20,.12)})
if cp==3521:colors.update({'fascia':(.16,.13,.11),'framewhite':(.86,.85,.82),'brick':(.40,.39,.35),'soffit':(.35,.25,.19)})
if cp=='SO40329739':colors.update({'fascia':(.23,.18,.13),'soffit':(.31,.18,.10),'framebrown':(.18,.19,.20),'garagebrown':(.22,.23,.24),'groove':(.12,.13,.14)})
if cp==2481:colors.update({'fascia':(.36,.34,.30),'soffit':(.49,.47,.42),'framewhite':(.83,.82,.77),'brick':(.43,.28,.19),'trim':(.71,.61,.41)})
if cp in (3458,3448):colors.update({'fascia':(.22,.15,.095),'soffit':(.40,.27,.15),'framebrown':(.32,.16,.085),'brick':(.45,.22,.14)})
if cp==3432:colors.update({'fascia':(.17,.14,.10),'soffit':(.38,.25,.13),'framewhite':(.88,.87,.82),'framebrown':(.30,.18,.09)})
if cp==1787:colors.update({'fascia':(.12,.13,.14),'framewhite':(.91,.90,.86),'soffit':(.36,.26,.18),'brick':(.42,.22,.12),'trim':(.88,.87,.83)})
if cp==3519:colors.update({'fascia':(.33,.16,.08),'soffit':(.41,.25,.13),'framebrown':(.39,.21,.10),'brick':(.48,.21,.13)})
if cp==2910:colors.update({'fascia':(.11,.12,.12),'soffit':(.28,.20,.16),'framebrown':(.14,.11,.09),'garagebrown':(.12,.10,.08),'groove':(.075,.07,.07),'darkwood':(.12,.10,.08),'blockglass':(.24,.35,.37)})
if cp in (2912,2687):colors.update({'fascia':(.22,.16,.12),'soffit':(.32,.23,.17),'framebrown':(.30,.18,.10),'garagebrown':(.25,.15,.095),'brick':(.42,.27,.15)})
if cp==2368:colors.update({'fascia':(.26,.17,.10),'soffit':(.36,.25,.16),'framebrown':(.38,.22,.11),'brick':(.57,.30,.15)})
if cp==2708:colors.update({'fascia':(.13,.12,.10),'soffit':(.36,.29,.26),'framebrown':(.39,.21,.09),'garagebrown':(.29,.17,.10),'darkwood':(.28,.15,.08),'trim':(.83,.69,.61)})
if cp==2686:colors.update({'fascia':(.25,.22,.17),'framewhite':(.91,.90,.86),'garagebrown':(.22,.16,.11),'darkwood':(.22,.14,.08)})
if cp==2872:colors.update({'fascia':(.22,.31,.20),'soffit':(.32,.39,.27),'framewhite':(.88,.89,.83)})
if cp==1766:colors.update({'fascia':(.43,.21,.13),'soffit':(.43,.33,.28),'framewhite':(.93,.93,.91),'trim':(.83,.83,.80)})
if cp in (2111,2112,2355):colors.update({'fascia':(.14,.16,.17),'soffit':(.27,.29,.29),'framebrown':(.38,.21,.115),'glass2':(.23,.31,.34)})
if cp==2113:colors.update({'fascia':(.37,.40,.39),'soffit':(.61,.55,.42),'framebrown':(.31,.18,.10)})
if cp in (2115,2337):colors.update({'fascia':(.43,.20,.13),'soffit':(.45,.27,.15),'framebrown':(.37,.20,.12)})
if cp==2116:colors.update({'fascia':(.28,.18,.12),'soffit':(.35,.25,.18),'framebrown':(.38,.22,.11)})
if cp==2117:colors.update({'fascia':(.37,.23,.15),'soffit':(.38,.24,.14),'framebrown':(.38,.21,.115)})
if cp==2149:colors.update({'fascia':(.19,.22,.24),'soffit':(.35,.37,.36),'framewhite':(.88,.89,.86),'brick':(.52,.26,.15)})
if cp==2118:colors.update({'fascia':(.36,.20,.14),'soffit':(.41,.30,.23),'framebrown':(.34,.21,.13)})
if cp==2550:colors.update({'fascia':(.21,.21,.19),'soffit':(.32,.27,.25),'framewhite':(.88,.87,.82),'trim':(.53,.55,.53)})
if cp==3477:colors.update({'garagebrown':(.44,.15,.09),'framebrown':(.28,.15,.086),'soffit':(.30,.16,.11),'fascia':(.17,.14,.12),'darkwood':(.19,.13,.10),'brick':(.52,.25,.16)})
if cp==3488:colors.update({'framebrown':(.43,.23,.13),'fascia':(.25,.16,.10),'soffit':(.42,.25,.13)})
if cp==3665:colors.update({'framebrown':(.40,.23,.13),'garagebrown':(.48,.28,.13),'fascia':(.22,.15,.10),'soffit':(.37,.24,.14)})
if cp==2696:colors.update({'framewhite':(.87,.86,.81),'fascia':(.47,.45,.39),'garagebrown':(.32,.23,.17)})
if cp==2718:colors.update({'framebrown':(.38,.22,.11),'garagebrown':(.45,.28,.13),'fascia':(.45,.23,.14)})
if cp==2695:colors.update({'framewhite':(.89,.88,.84),'fascia':(.37,.32,.25),'garagebrown':(.33,.21,.12)})
if cp==2787:colors.update({'framewhite':(.91,.90,.86),'fascia':(.43,.26,.18),'garagebrown':(.34,.22,.16)})
if cp==2688:colors.update({'garagebrown':(.37,.21,.10),'framewhite':(.89,.88,.85),'fascia':(.34,.34,.31)})
if cp==2693:colors.update({'framebrown':(.34,.18,.09),'fascia':(.25,.21,.15)})
if cp==2710:colors.update({'framebrown':(.32,.23,.17),'fascia':(.22,.15,.10)})
if cp==2843:colors.update({'framebrown':(.38,.34,.27),'soffit':(.35,.22,.15),'fascia':(.34,.36,.33)})
if cp==2819:colors.update({'fascia':(.32,.23,.17),'framewhite':(.89,.88,.84)})
if cp==2729:colors.update({'garagebrown':(.24,.12,.08),'fascia':(.45,.17,.10),'framewhite':(.89,.88,.84)})
if cp=='SO50451588':colors.update({'garagebrown':(.46,.26,.12),'fascia':(.16,.15,.13)})
if cp==1856:colors.update({'framebrown':(.37,.21,.115),'fascia':(.22,.16,.12)})
if cp==1855:colors.update({'framebrown':(.13,.15,.16),'fascia':(.12,.13,.14)})
if cp==2743:colors.update({'framebrown':(.37,.23,.14),'fascia':(.18,.12,.08)})
if cp==1357:colors.update({'framewhite':(.89,.88,.84),'fascia':(.18,.17,.14)})
if cp==2497:colors.update({'fascia':(.26,.20,.13),'soffit':(.37,.24,.13),'framebrown':(.34,.19,.09),'brick':(.54,.25,.13)})
pal={};grp={}
for k,c in colors.items():
 m=bpy.data.materials.new(k);m.diffuse_color=(*c,1);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=.82
 if k in ('panelrim','panelbus','fascia'):bs.inputs['Metallic'].default_value=.35;bs.inputs['Roughness'].default_value=.42
 if k.startswith('glass')or k=='panelglass':bs.inputs['Roughness'].default_value=.21
 tex={'roofmetal':'roof.png','beige':'plaster.png','trim':'trim.png','neutral':'neutral.png','plinthwarm':'plinth.png','portal':'portal.png','woodface':'woodface.png','green':'green.png','roofother':'roofother.png','brickfront':'brickfront.png','woodwarm':'woodwarm.png'}.get(k)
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
 rr=[Vector(q) for q in item['ring']];j=item['plane'];z=Z[0];roof(rr,lambda q:value(q,z['P'][j]),item.get('material','roofmetal'));roof(rr,lambda q:value(q,z['P'][j])-.14,'soffit',False)
# Exact legal edge normals and wall endpoints.
S=sum(a.cross(b)for a,b in zip(R,R[1:]+R[:1]));L=[];T=[];N=[]
for a,b in zip(R,R[1:]+R[:1]):
 t=(b-a).normalized();L.append((b-a).length);T.append(t);N.append(Vector((t.y,-t.x))*(1 if S>0 else -1))
print('EDGES',cp,[(k,round(L[k],2),tuple(round(x,2)for x in R[k]),round(h(zoneat((R[k]+R[(k+1)%len(R)])/2-N[k]*.01),(R[k]+R[(k+1)%len(R)])/2),2))for k in range(len(R))])
def rawp(k,s,z,o=0):return Q(R[k]+T[k]*s+N[k]*o,z)
def porchOffset(k,s):return -.70 if cp==3608 and k==3 and L[k]*.08<s<L[k]*.92 else 0.
def p(k,s,z,o=0):return rawp(k,s,z,o+porchOffset(k,s))
def rect(k,l,r,z0,z1,o,mt):quad(p(k,l,z0,o),p(k,r,z0,o),p(k,r,z1,o),p(k,l,z1,o),mt)
def box(k,l,r,z0,z1,o0,o1,mt):
 if min(r-l,z1-z0,o1-o0)<1e-6:return
 vs=[p(k,s,z,o)for z in(z0,z1)for s,o in((l,o0),(r,o0),(r,o1),(l,o1))]
 mesh(vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mt)
def wallH(k,s):
 q=R[k]+T[k]*s;z=zoneat(q-N[k]*.01);v=h(z,q)-.14
 if cp==3477 and k in (6,7):v=min(z['P'][:4]@np.array([q.x,q.y,1.]))-.14
 return min(v,B+2.89) if cp==3447 and k in (0,1,2,3,4) else min(v,B+3.12) if cp==3492 and k in (6,7,8) else v
# Determine points where zones intersect registered edge: all zone vertices lying along it, plus roof-plane crossings.
def splitEdge(k):
 a=R[k];t=T[k];l=L[k];xs=[0.,l]
 for z in Z:
  for attr,idx in [('thresholdY',1),('thresholdYHigh',1),('rearThreshold',1),('thresholdX',0),('thresholdX2',0)]:
   if attr in z and abs(t[idx])>1e-8:
    xx=(z[attr]-a[idx])/t[idx]
    if 1e-7<xx<l-1e-7:xs.append(xx)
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
 for attr,idx in [('thresholdY',1),('thresholdYHigh',1),('rearThreshold',1),('thresholdX',0),('thresholdX2',0)]:
  if attr in z and abs(b[idx]-a[idx])>1e-8:
   tt=(z[attr]-a[idx])/(b[idx]-a[idx])
   if 0.<tt<1.:ts.append(tt)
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
  q,r=a.lerp(b,t0),a.lerp(b,t1);j=which(z,(q+r)/2);hq,hr=value(q,z['P'][j]),value(r,z['P'][j])
  quad(Q(q,hq-.14),Q(r,hr-.14),Q(r,hr+.005),Q(q,hq+.005),'fascia')
if cp in (3459,1782,1814):
 z=Z[0];yy=z['thresholdY'];xs=[]
 for aa,bb in zip(M,M[1:]+M[:1]):
  if (aa.y-yy)*(bb.y-yy)<0:
   xx=aa.x+(bb.x-aa.x)*(yy-aa.y)/(bb.y-aa.y);xs.append(xx)
 xs.sort()
 if cp==1814:xs=[.80,6.74]
 if cp==1782:xs=[-3.89,.62] # seam only across actual lower annex, not the exterior legal wall.
 for xx0,xx1 in zip(xs[::2],xs[1::2]):
  q,r=Vector((xx0,yy)),Vector((xx1,yy));hi0=min(value(q,k)for k in z['P'][:2]);hi1=min(value(r,k)for k in z['P'][:2]);lo0=value(q,z['P'][2]);lo1=value(r,z['P'][2]);quad(Q(q,lo0),Q(r,lo1),Q(r,hi1-.14),Q(q,hi0-.14),'neutral')
if cp in (3494,2500,3909):
 z=Z[0];xx=z['thresholdX'];ys=[]
 for aa,bb in zip(R,R[1:]+R[:1]):
  if (aa.x-xx)*(bb.x-xx)<0:ys.append(aa.y+(bb.y-aa.y)*(xx-aa.x)/(bb.x-aa.x))
 ys.sort()
 for y0,y1 in zip(ys[::2],ys[1::2]):
  if cp==3494:y0=max(y0,-5.1);y1=min(y1,2.4)
  if cp==3909:y0=max(y0,z['thresholdY'])
  if y1<=y0:continue
  q,r=Vector((xx,y0)),Vector((xx,y1))
  def f(q,j):return value(q,z['P'][j])
  if cp==3494:hi0=max(min(f(q,j)for j in range(2)),min(f(q,j)for j in range(2,4)));hi1=max(min(f(r,j)for j in range(2)),min(f(r,j)for j in range(2,4)));lo0=min(f(q,j)for j in range(4,8));lo1=min(f(r,j)for j in range(4,8))
  elif cp==2500:hi0=f(q,0);hi1=f(r,0);lo0=min(f(q,1),f(q,2));lo1=min(f(r,1),f(r,2))
  else:hi0=f(q,0);hi1=f(r,0);lo0=f(q,1);lo1=f(r,1)
  if cp==2500:
   ts=[0.,1.]
   for ln in z['lines']:
    a,b=value(q,ln),value(r,ln)
    if a*b<-1e-8:ts.append(a/(a-b))
   ts=sorted(set(ts))
   for ta,tb in zip(ts,ts[1:]):
    a,b=q.lerp(r,ta),q.lerp(r,tb);la=min(value(a,z['P'][1]),value(a,z['P'][2]));lb=min(value(b,z['P'][1]),value(b,z['P'][2]));ha=value(a,z['P'][0])-.14;hb=value(b,z['P'][0])-.14
    quad(Q(a,la),Q(b,lb),Q(b,hb),Q(a,ha),'neutral')
  else:quad(Q(q,lo0),Q(r,lo1),Q(r,hi1-.14),Q(q,hi0-.14),'neutral')
 if cp==3909:
  yy=z['thresholdY'];xs=[]
  for aa,bb in zip(R,R[1:]+R[:1]):
   if (aa.y-yy)*(bb.y-yy)<0:xs.append(aa.x+(bb.x-aa.x)*(yy-aa.y)/(bb.y-aa.y))
  xs.sort()
  for x0,x1 in zip(xs[::2],xs[1::2]):
   x1=min(x1,xx)
   if x1<=x0:continue
   q,r=Vector((x0,yy)),Vector((x1,yy));quad(Q(q,value(q,z['P'][1])),Q(r,value(r,z['P'][1])),Q(r,value(r,z['P'][0])-.14),Q(q,value(q,z['P'][0])-.14),'neutral')
if Z[0]['mode'] in ('annexX','annexY','annexYLow','westTwo','garageGable'):
 z=Z[0];thresholds=[(0,z['thresholdX'])] if z['mode']=='garageGable' else [(1,z['thresholdY'])]
 if z['mode'] in ('annexX','westTwo'):thresholds.append((0,z['thresholdX']))
 if z['mode']=='annexYLow':thresholds.append((0,z['thresholdX2']))
 for axis,t in thresholds:
  other=1-axis;vals=[q[other] for q in R]
  for aa,bb in zip(R,R[1:]+R[:1]):
   for off in (0.,):
    if (aa[axis]-t-off)*(bb[axis]-t-off)<0:vals.append(aa[other]+(bb[other]-aa[other])*(t+off-aa[axis])/(bb[axis]-aa[axis]))
  if z['mode'] in ('annexX','westTwo'):vals.append(z['thresholdY'] if axis==0 else z['thresholdX'])
  if z['mode']=='annexYLow':vals.append(z['thresholdY'] if axis==0 else z['thresholdX2'])
  # insert every plane intersection so the vertical wall follows the exact top profile.
  for ln in z['lines']:
   if abs(ln[other])>1e-8:
    for diff in (-.14,0,.14):vals.append((diff-ln[axis]*t-ln[2])/ln[other])
  vals=sorted(set(vals))
  def vv(x,off=0):return Vector((t+off,x) if axis==0 else (x,t+off))
  for a,b in zip(vals,vals[1:]):
   if b-a<1e-6:continue
   l,r=vv((a+b)/2,-.0005),vv((a+b)/2,.0005)
   if not (inside(R,l) and inside(R,r)):continue
   j,k=which(z,l),which(z,r)
   if j==k:continue
   q,w=vv(a),vv(b);ha,hb=value(q,z['P'][j]),value(w,z['P'][j]);la,lb=value(q,z['P'][k]),value(w,z['P'][k])
   aa,bb=min(ha,la),min(hb,lb);cc,dd=max(bb,max(hb,lb)-.14),max(aa,max(ha,la)-.14)
   if max(cc-bb,dd-aa)<1e-5:continue
   if cc-bb<1e-5:mesh([Q(q,aa),Q(w,bb),Q(q,dd)],[(0,1,2)],'neutral')
   elif dd-aa<1e-5:mesh([Q(q,aa),Q(w,bb),Q(w,cc)],[(0,1,2)],'neutral')
   else:quad(Q(q,aa),Q(w,bb),Q(w,cc),Q(q,dd),'neutral')
floor=min(I['terrain_vertices'])-.45;checks=[];O={}
def add(k,t,w,z0,z1,kind='window',n=1):
 l=L[k]*t-w/2;r=l+w;assert .035<l<r<L[k]-.035 and z0>floor and z1<min(wallH(k,l),wallH(k,r))-.055,(k,l,r,z0,z1,wallH(k,l),wallH(k,r))
 O.setdefault(k,[]).append((l,r,z0,z1,kind,n))


# Current public photos and where noted the latest accessible 2023 source.
if cp==3477:
 plinth=B+.11;seen={3,4,5,6,7}
 add(6,.54,4.01,floor+.003,B+3.16,'openarch',1)
 add(7,.50,2.77,B+.12,B+2.81,'garage',1)
 add(5,.44,4.76,floor+.003,B+3.14,'openarch',1)
 add(3,.25,.71,B+1.53,B+2.80,'window',1)
 add(3,.52,.86,B+1.47,B+2.80,'window',1)
 add(4,.80,.52,B+1.63,B+2.64,'window',1)
elif cp==3488:
 plinth=B+.18;seen={0,3}
 add(3,.25,1.32,B+1.51,B+3.21,'window',1)
 for t in (.47,.64):add(3,t,.53,B+1.53,B+3.06,'window',1)
 add(3,.82,1.00,B+2.01,B+2.88,'window',1)
 add(0,.47,.51,B+5.25,B+6.49,'window',1)
elif cp==3665:
 plinth=B+.16;seen={0,2}
 add(0,.20,.63,B+1.45,B+2.73,'window',1)
 add(0,.39,.45,B+1.57,B+2.74,'window',1)
 add(0,.53,.98,B+.35,B+2.74,'entry',1)
 add(0,.79,1.48,B+1.51,B+2.73,'window',1)
 add(2,.50,4.55,B+.12,B+2.43,'garage',1)
else:raise ValueError(cp)
def faceMat(k,s,z,base,pl):
 q=R[k]+T[k]*s
 if cp==3477 and ((k==6 and s<.66) or (k==5 and s>L[k]-.67)) and z<B+2.86:return 'brickfront'
 if cp==2696 and k==1 and z>pl:return 'trim'
 if cp==2718 and k==5 and s>L[k]*.49 and B+1.65<z<B+4.36:return 'trim'
 if cp==2695 and k in seen and z>wallH(k,s)-.55:return 'trim'
 if cp==2843 and k==4 and .39*L[k]<s<.53*L[k]:return 'woodface'
 if cp==2843 and k in (1,3) and z>B+2.75:return 'woodface'
 if cp==1855 and k in (10,11) and z<B+4.49:return 'trim'
 if cp==2115 and k==5 and L[k]*.38<s<L[k]*.59 and B+2.17<z<B+6.62:return 'trim'
 if cp==2912 and k in seen and z>wallH(k,s)-.50:return 'woodface'
 if cp==2708 and k==1 and z>pl:return 'trim'
 if cp==2687 and k==5 and z<pl:return 'brickfront'
 if cp==2687 and k==5 and (B+2.29<z<B+3.78 or B+4.96<z<B+6.45):return 'woodface'
 if cp==2910 and k in (0,2,3) and z>B+4.06:return 'woodface'
 if cp==2910 and k in (5,6) and z>B+2.84:return 'woodface'
 if cp==1787 and k in seen and z>B+.70 and z<B+2.15 and ((k==7 and s>L[k]*.22) or k==0):return 'trim'
 if cp=='SO40329739' and k==3 and z>B+3.75:return 'woodface'
 if cp==2481 and k in seen and (s<.19 or s>L[k]-.19) and z>pl:return 'trim'
 if cp==3686 and k==12 and .35*L[k]<s<.88*L[k] and z>pl:return 'brickfront'
 if cp==3909 and k==6 and s>.61*L[k] and B+.25<z<B+2.55:return 'woodface'
 if cp==1822 and k==4 and .22*L[k]<s<.44*L[k] and z>pl:return 'beltred'
 if cp==3717 and k==8:return 'brickfront'
 if cp==3738 and k==11 and .44*L[k]<s<.70*L[k]:return 'brickfront'
 if cp==3212 and k in (0,7,8,9,10) and z>B+3.02:return 'woodface'
 if cp==7 and (k==5 and s>L[k]*.48 or k==6 and s<L[k]*.49):return 'woodface'
 if cp==3873 and k==4 and z>B+3.1:return 'brickfront'
 if cp==3427 and k in seen and z<B+3.02:return 'brickfront'
 if cp==1818 and k in seen and z<pl:return 'brickfront'
 if cp==1780 and k in seen and B+3.02<z<B+4.36:return 'trim'
 if cp==1780 and k==9 and z<B+1.10 and abs(s-L[k]*.73)<.62 and z>pl:return 'trim'
 if cp==3911 and k in (3,4) and B+.91<z<B+2.34 and ((k==3 and .39*L[k]<s) or (k==4 and s<.31*L[k])):return 'brickfront'
 if cp==3911 and k==5:return 'brickfront'
 if cp==1783 and k in seen and z>B+3.60:return 'woodface'
 if cp==3804:
  if k in (0,2) and B+4.45<z<B+5.73:return 'trim'
  if k==3 and B<z<B+2.65 and s<L[k]*.44:return 'plinthwarm'
 if cp==1785 and k==1 and any(abs(s-L[k]*t)<.88 for t in (.20,.49,.78)) and z>pl:return 'trim'
 if cp==3459 and k in seen and z<B+2.85:return 'neutral'
 if cp==3574 and k==2 and z>B+5.13:return 'woodface'
 if cp==3830 and k==2 and z<pl:return 'plinthwarm'
 if cp==3454 and k in (4,5,6,7,8,9) and z>B+2.88:return 'woodface'
 if cp==3303 and k==7:return 'woodface'
 if k in seen and z<pl:return 'plinthwarm'
 return base
for k0 in range(len(R)):
 items=O.get(k0,[]);pts=sorted(set(splitEdge(k0)+[v for a,b,*_ in items for v in (a,b)]));m=('brickfront' if cp==3590 and k0==8 else 'trim' if cp==3588 and k0==8 else 'beige') if k0 in seen else 'neutral'
 if cp==3477 and k0 in (5,6):pts=sorted(set(pts+[.66 if k0==6 else L[k0]-.67]))
 if cp==2115 and k0==5:pts=sorted(set(pts+[L[k0]*.38,L[k0]*.59]))
 if cp==1787 and k0==7:pts=sorted(set(pts+[L[k0]*.22]))
 if cp==2481 and k0 in seen:pts=sorted(set(pts+[.19,L[k0]-.19]))
 if cp==3686 and k0==12:pts=sorted(set(pts+[L[k0]*.35,L[k0]*.88]))
 if cp==3909 and k0==6:pts=sorted(set(pts+[L[k0]*.61]))
 if cp==2718 and k0==5:pts=sorted(set(pts+[L[k0]*.49]))
 if cp==2843 and k0==4:pts=sorted(set(pts+[L[k0]*.39,L[k0]*.53]))
 if cp==1822 and k0==4:pts=sorted(set(pts+[L[k0]*.22,L[k0]*.44]))
 if cp==3738 and k0==11:pts=sorted(set(pts+[L[k0]*.44,L[k0]*.70]))
 if cp==7 and k0 in (5,6):pts=sorted(set(pts+[L[k0]*(.48 if k0==5 else .49)]))
 if cp==1780 and k0==9:pts=sorted(set(pts+[L[k0]*.73-.62,L[k0]*.73+.62]))
 if cp==3911 and k0 in (3,4):pts=sorted(set(pts+[L[k0]*(.39 if k0==3 else .31)]))
 if cp==3804 and k0==3:pts=sorted(set(pts+[L[k0]*.44]))
 if cp==1785 and k0==1:pts=sorted(set(pts+[L[k0]*t+off for t in (.20,.49,.78) for off in (-.88,.88)]))
 if cp==3608 and k0==3:pts=sorted(set(pts+[L[k0]*.08,L[k0]*.92]))
 if cp==1777 and k0==0:pts=sorted(set(pts+[L[k0]*.22,L[k0]*.62]))
 if cp==165 and k0==5:pts=sorted(set(pts+[L[k0]*.04,L[k0]*.70]))
 if cp==2757 and k0==1:pts=sorted(set(pts+[L[k0]*.80]))
 for a1,b1 in zip(pts,pts[1:]):
  if b1-a1<1e-7:continue
  mid=(a1+b1)/2;z=zoneat(R[k0]+T[k0]*mid-N[k0]*.01);j=which(z,R[k0]+T[k0]*mid);ta=value(R[k0]+T[k0]*a1,z['P'][j])-.14;tb=value(R[k0]+T[k0]*b1,z['P'][j])-.14
  if cp==3477 and k0 in (6,7):
   ta=min(z['P'][:4]@np.array([*(R[k0]+T[k0]*a1),1.]))-.14;tb=min(z['P'][:4]@np.array([*(R[k0]+T[k0]*b1),1.]))-.14
  if cp==3492 and k0 in (6,7,8):ta=min(ta,B+3.12);tb=min(tb,B+3.12)
  if cp==3447 and k0 in (0,1,2,3,4):ta=min(ta,B+2.89);tb=min(tb,B+2.89)
  top=min(ta,tb)
  zz=sorted(set([floor,top]+[x for x in [plinth]+([B+2.86] if cp==3477 and k0 in (5,6) else [])+([B+4.36] if cp==2718 else [B+6.65] if cp==2695 else [B+2.75] if cp==2843 else [B+4.49] if cp==1855 else [B+2.17,B+6.62] if cp==2115 else [])+([B+2.29,B+3.78,B+4.96,B+6.45] if cp==2687 else [B+3.36,B+4.04,B+4.55] if cp==2912 else [])+([B+4.06,B+2.84] if cp==2910 else [B+.70,B+2.15] if cp==1787 else [])+([B+3.75] if cp=='SO40329739' else [])+([B+3.02] if cp in (3427,3212) else [B+3.1] if cp==3873 else [B+.25,B+2.55] if cp==3909 else [])+([B+4.45,B+5.73,B+2.65] if cp==3804 else [B+3.02,B+4.36,B+1.10] if cp==1780 and k0 in seen else [B+.91,B+2.34] if cp==3911 and k0 in (3,4) else [])+([B+2.85] if cp==3459 else [B+5.13] if cp==3574 else [B+2.88] if cp==3454 else [])+([B+4.43,B+6.03] if cp==1777 else [])+([B+1.20,B+3.04,B+5.36,B+7.32,B+.65,B+.75] if cp==170 else [B+.75,B+.83,B+6.35] if cp==165 else [B+3.25] if cp==2757 else [])+[z for _,_,c0,d0,*_ in items for z in(c0,d0)]if floor<x<top]))
  for c0,d0 in zip(zz,zz[1:]):
   if any(a<mid<b and lo<(c0+d0)/2<hi for a,b,lo,hi,*_ in items):continue
   o=porchOffset(k0,mid);quad(rawp(k0,a1,c0,o),rawp(k0,b1,c0,o),rawp(k0,b1,d0,o),rawp(k0,a1,d0,o),faceMat(k0,mid,(c0+d0)/2,m,plinth))
  if abs(ta-tb)>1e-6:
   o=porchOffset(k0,mid);quad(rawp(k0,a1,top,o),rawp(k0,b1,top,o),rawp(k0,b1,tb,o),rawp(k0,a1,ta,o),faceMat(k0,mid,(ta+tb)/2,m,plinth))
 for l,r,c,d,kind,n in items:
  dep=.92 if kind=='porch' else .82 if kind=='loggia' else .53 if cp==3646 and kind=='entry' else .43 if cp==3536 and kind=='entry' else .22 if kind in ('grille','vent','garage','entry') else .19
  if kind=='sidevoid':
   # Exterior side opening visible behind the brick pier; no unsupported internal scene.
   for aa in (l,r):quad(p(k0,aa,c),p(k0,aa,d),p(k0,aa,d,-.18),p(k0,aa,c,-.18),'beige')
   quad(p(k0,l,d),p(k0,r,d),p(k0,r,d,-.18),p(k0,l,d,-.18),'beige')
   continue
  if kind=='openarch':
   mid=(l+r)/2;rad=(r-l)/2;rise=.35
   curve=[(ss,d-rise*((ss-mid)/rad)**2) for ss in np.linspace(l,r,19)]
   for (aa,zz),(bb,z1) in zip(curve,curve[1:]):
    if max(d-zz,d-z1)>1e-8:quad(p(k0,aa,zz),p(k0,bb,z1),p(k0,bb,d),p(k0,aa,d),m)
    quad(p(k0,aa,zz),p(k0,bb,z1),p(k0,bb,z1,-.28),p(k0,aa,zz,-.28),'beige')
   for aa,zz in (curve[0],curve[-1]):quad(p(k0,aa,c),p(k0,aa,zz),p(k0,aa,zz,-.28),p(k0,aa,c,-.28),'beige')
   continue
  if kind=='round':
   mid=(l+r)/2;cz=(c+d)/2;rad=min(r-l,d-c)/2
   poly=[(mid+rad*math.cos(2*math.pi*j/24),cz+rad*math.sin(2*math.pi*j/24)) for j in range(24)]
   for j,(aa,zz) in enumerate(poly):
    bb,z1=poly[(j+1)%24];a=math.atan2(zz-cz,aa-mid);b=math.atan2(z1-cz,bb-mid)
    def outer(t):
     v=min((r-mid)/max(abs(math.cos(t)),1e-10),(d-cz)/max(abs(math.sin(t)),1e-10));return mid+v*math.cos(t),cz+v*math.sin(t)
    ao,zo=outer(a);bo,wo=outer(b)
    quad(p(k0,ao,zo),p(k0,bo,wo),p(k0,bb,z1),p(k0,aa,zz),m)
    quad(p(k0,aa,zz),p(k0,bb,z1),p(k0,bb,z1,-dep),p(k0,aa,zz,-dep),'framebrown')
    mesh([p(k0,mid,cz,-dep+.014),p(k0,aa,zz,-dep+.014),p(k0,bb,z1,-dep+.014)],[(0,1,2)],'glass2')
   checks.append((p(k0,mid,cz,.34),-(U*N[k0].x+V*N[k0].y),dep-.014,'round',.34));continue
  if kind=='triangle':
   mid=(l+r)/2
   fm=faceMat(k0,mid,(c+d)/2,m,plinth);mesh([p(k0,l,c),p(k0,l,d),p(k0,mid,d)],[(0,1,2)],fm);mesh([p(k0,r,c),p(k0,mid,d),p(k0,r,d)],[(0,1,2)],fm)
   poly=[(l,c),(r,c),(mid,d)]
   for (aa,zz),(bb,z1) in zip(poly,poly[1:]+poly[:1]):quad(p(k0,aa,zz),p(k0,bb,z1),p(k0,bb,z1,-dep),p(k0,aa,zz,-dep),m)
   mesh([p(k0,ss,zz,-dep) for ss,zz in poly],[(0,1,2)],'framebrown')
   mesh([p(k0,l+.075,c+.048,-dep+.014),p(k0,r-.075,c+.048,-dep+.014),p(k0,mid,d-.10,-dep+.014)],[(0,1,2)],'glass2')
   checks.append((p(k0,mid,c+(d-c)*.3,.34),-(U*N[k0].x+V*N[k0].y),dep-.014,'triangle',.34));continue
  if kind=='arch':
   mid=(l+r)/2;rad=(r-l)/2;spring=d-rad
   curve=[(mid+rad*np.cos(t),spring+rad*np.sin(t)) for t in np.linspace(0,np.pi,13)]
   for (aa,zz),(bb,z1) in zip(curve,curve[1:]):
    quad(p(k0,aa,zz),p(k0,bb,z1),p(k0,bb,d),p(k0,aa,d),m)
   poly=[(l,c),(r,c)]+curve
   for (aa,zz),(bb,z1) in zip(poly,poly[1:]+poly[:1]):quad(p(k0,aa,zz),p(k0,bb,z1),p(k0,bb,z1,-dep),p(k0,aa,zz,-dep),'trim')
   mesh([p(k0,ss,zz,-dep) for ss,zz in poly],[tuple(range(len(poly)))],'framebrown')
   inner=[(l+.055,c+.055),(r-.055,c+.055)]+[(mid+(rad-.055)*np.cos(t),spring+(rad-.055)*np.sin(t)) for t in np.linspace(0,np.pi,13)]
   mesh([p(k0,ss,zz,-dep+.014) for ss,zz in inner],[tuple(range(len(inner)))],'glass2')
   checks.append((p(k0,mid,c+(d-c)*.4,.34),-(U*N[k0].x+V*N[k0].y),dep-.014,'arch',.34));continue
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
  frame='framewhite' if cp in (2696,2695,2787,2688,2819,2729,1357,2149,2550,2872,1766,2686,1787,3432,2481,3521,3645,3686,2500,7,1822,3437,3212,1821,3495,3304,2521,3446,3520) or (cp==1780 and k0==9 and (c<B+3. or l>L[k0]*.5)) else 'framebrown'
  if kind in ('entry','garage'):
   rect(k0,l,r,c,d,-dep,'framewhite' if cp==1773 else 'framebrown')
   rect(k0,l+.035,r-.035,c+.04,d-.04,-dep+.014,('whitegarage' if cp in (3494,3686,3435,3646,3495) else 'woodwarm' if cp in (3454,3427) else 'garagebrown') if kind=='garage' else 'framewhite' if cp==3646 else 'woodwarm' if cp==3454 else 'darkwood')
   if kind=='garage':
    if cp==3830:rect(k0,l+.045,r-.045,c+.055,c+.50,-dep+.016,'darkglass')
    for zz in np.linspace(c+.13,d-.14,15 if cp in (3435,3454,3830,3646) else 7)[1:-1]:rect(k0,l+.05,r-.05,zz-.007,zz+.007,-dep+.020,'groove' if cp in (3454,3830,3646) else 'trim') if cp!=3830 or zz>c+.51 else None
    if cp==3477:
     for zz in np.linspace(c+.34,d-.33,4):
      for ss0 in np.linspace(l+.49,r-.49,3):
       rect(k0,ss0-.28,ss0+.28,zz-.19,zz+.19,-dep+.017,'wooddark')
       rect(k0,ss0-.25,ss0+.25,zz-.16,zz+.16,-dep+.024,'garagebrown')
    if cp==3452:
     for zz in np.linspace(c+.22,d-.22,5):
      for ss0 in np.linspace(l+.36,r-.36,7):
       rect(k0,ss0-.22,ss0+.22,zz-.11,zz-.095,-dep+.023,'groove')
       rect(k0,ss0-.22,ss0-.205,zz-.11,zz+.13,-dep+.023,'groove')
   elif cp in (3495,):
    rect(k0,l+.12,r-.12,d-.56,d-.13,-dep+.028,'glass2');rect(k0,l+.13,l+.26,c+.67,d-.68,-dep+.028,'glass2')
   elif cp==3908:
    for i in range(3):
     zz=c+.56+i*.42;rect(k0,l+.14,r-.36,zz,zz+.05,-dep+.028,'glass2')
    rect(k0,r-.25,r-.07,c+.17,d-.13,-dep+.028,'glass2')
   elif cp==3447:
    rect(k0,l+.18,r-.18,d-.59,d-.18,-dep+.028,'glass2');rect(k0,l+.39,r-.39,c+.77,d-.64,-dep+.028,'glass2')
   elif cp==1780:
    rect(k0,l+.11,r-.11,d-.66,d-.11,-dep+.028,'glass2')
   elif cp==3259:
    mid=(l+r)/2
    for ss in (l+.15,r-.15):rect(k0,ss-.085,ss+.085,c+.21,d-.14,-dep+.028,'glass2')
    for i in range(4):
     zz=c+.51+i*.38;rect(k0,mid-.17,mid+.17,zz,zz+.19,-dep+.028,'glass2')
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
   elif cp==3453:
    for i in range(2):
     for j in range(5):
      aa=l+.08+i*(r-l-.16)/2;bb=l+.08+(i+1)*(r-l-.16)/2;cc=c+.12+j*(d-c-.24)/5;dd=c+.12+(j+1)*(d-c-.24)/5;rect(k0,aa+.025,bb-.025,cc+.025,dd-.025,-dep+.028,'glass2')
   elif cp==3454:
    rect(k0,l+.04,l+.15,c+.08,d-.08,-dep+.020,'glass2')
   elif cp in (3608,3830,3459):
    rect(k0,l+.08,l+.24,c+.14,d-.12,-dep+.020,'glass2')
   elif cp==3630 and l>L[k0]*.45:
    for zz in np.linspace(c+.39,d-.35,3):rect(k0,l+.32,r-.32,zz-.095,zz+.095,-dep+.028,'glass2')
   elif cp==3574:
    rect(k0,l+.13,r-.14,c+.82,d-.15,-dep+.020,'glass2')
   else:pass
   checks.append((p(k0,l+(r-l)*.29,c+(d-c)*.33,.34),-(U*N[k0].x+V*N[k0].y),dep-.014,kind,.34))
  elif kind=='porch':
   rect(k0,l,r,c,d,-dep,'neutral')
   # actual open porch with a low white parapet and two supports; shadow recess, no interior.
   box(k0,l+.025,r-.025,c-.27,c-.005,-dep+.025,.04,'beige')
   for ss in (l+.075,r-.075):box(k0,ss-.07,ss+.07,c,d,-.08,.035,'beige')
   checks.append((p(k0,(l+r)/2,(c+d)/2,.34),-(U*N[k0].x+V*N[k0].y),dep,'porch',.34))
  elif kind=='loggia':
   rect(k0,l,r,c,d,-dep,'woodface')
   dl=l+.14;dr=r-.14;zl=c+.78;zh=d-.12
   rect(k0,dl,dr,zl,zh,-dep+.014,'framewhite')
   for j in range(n):
    a=dl+(dr-dl)*j/n;b=dl+(dr-dl)*(j+1)/n
    rect(k0,a+.045,b-.045,zl+.045,zh-.045,-dep+.022,'glass2')
   box(k0,l+.012,r-.012,c-.12,c-.003,-dep+.014,.035,'trim')
   if cp==2718:
    box(k0,l+.025,r-.025,c+.05,c+.90,-.06,.07,'trim')
   else:
    box(k0,l+.025,r-.025,c+.83,c+.90,-.025,.035,'darkwood')
    for ss in np.linspace(l+.06,r-.06,19):box(k0,ss-.018,ss+.018,c+.08,c+.86,-.02,.022,'darkwood')
   checks.append((p(k0,dl+(dr-dl)/(2*n),(zl+zh)/2,.34),-(U*N[k0].x+V*N[k0].y),dep-.022,'loggia',.34))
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
  elif kind=='vent' and cp in (2481,105,1773,1782,3254):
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
  elif kind=='shutter':
   rect(k0,l,r,c,d,-dep,'black')
   rect(k0,l+.05,r-.05,c+.055,d-.05,-dep+.014,'darkwood')
   for zz in np.linspace(c+.10,d-.10,max(3,round((d-c)/.075))):
    rect(k0,l+.065,r-.065,zz-.007,zz+.007,-dep+.019,'fascia')
   checks.append((p(k0,l+(r-l)*.31,c+(d-c)*.37,.34),-(U*N[k0].x+V*N[k0].y),dep-.014,'shutter',.34))
  else:
   rect(k0,l,r,c,d,-dep,frame)
   for i in range(n):
    a=l+(r-l)*i/n;b=l+(r-l)*(i+1)/n
    rect(k0,a+.045,b-.045,c+.045,d-.045,-dep+.015,'glass2')
    if kind=='gridwhite':
     for zz in (c+(d-c)/3,c+2*(d-c)/3):rect(k0,a+.045,b-.045,zz-.013,zz+.013,-dep+.024,frame)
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
   elif kind=='french':
    for zz in (c+.12,c+.96):box(k0,l-.07,r+.07,zz-.025,zz+.025,.095,.15,'railblack')
    for ss in np.linspace(l-.065,r+.065,9):box(k0,ss-.012,ss+.012,c+.09,c+1.0,.085,.16,'railblack')
   else:box(k0,l-.035,r+.035,c-.045,c-.012,-.02,.04,'trim')
   checks.append((p(k0,xx,c+(d-c)*(.73 if kind in ('balcony','french') or (cp in (3495,3304) and c>B+3.) else .36),.34),-(U*N[k0].x+V*N[k0].y),dep-.015,kind,.34))
# Close only the recessed porch returns and leave the visible exterior bay open.
if cp==3608:
 k=3
 for ss in (L[k]*.08,L[k]*.92):
  for lo,hi,mat in ((floor,plinth,'plinthwarm'),(plinth,wallH(k,ss),'beige')):
   quad(rawp(k,ss,lo,0),rawp(k,ss,lo,-.70),rawp(k,ss,hi,-.70),rawp(k,ss,hi,0),mat)
def hfull(q):return h(zoneat(q),q)
# Observed roof ornaments / details; hidden walls remain neutral.
def chimney(x,y,w,d,h):
 q=Vector((x,y));z=hfull(q);boxUV(x-w/2,x+w/2,y-d/2,y+d/2,z-.10,z+h,'brick');boxUV(x-w/2-.055,x+w/2+.055,y-d/2-.055,y+d/2+.055,z+h,z+h+.10,'fascia')
def rooflight(x,y,w,d):
 q=Vector((x,y));rr=[Vector(t)for t in ((x-w/2,y-d/2),(x+w/2,y-d/2),(x+w/2,y+d/2),(x-w/2,y+d/2))]
 roof(rr,lambda q:hfull(q)+.025,'framebrown')
 rr=[Vector(t)for t in ((x-w/2+.06,y-d/2+.06),(x+w/2-.06,y-d/2+.06),(x+w/2-.06,y+d/2-.06),(x-w/2+.06,y+d/2-.06))]
 roof(rr,lambda q:hfull(q)+.046,'glass' if cp==3477 else 'glass2')

# Original geometric details supported by the current street and ortho images.
def dish(x,y):
 q=Vector((x,y));z=hfull(q);a=Q(q,z+.04);b=Q(q,z+.54);cylinder(a,b,.027,'steel',8)
 ctr=b+V*.06;normal=(U*.86+Vector((0,0,.5))).normalized();ax=normal.cross(Vector((0,0,1))).normalized();ay=normal.cross(ax).normalized();vs=[ctr+normal*.065]+[ctr+ax*(.24*math.cos(2*math.pi*i/16))+ay*(.32*math.sin(2*math.pi*i/16)) for i in range(16)]
 mesh(vs,[(0,i+1,(i+1)%16+1) for i in range(16)],'satdish')
def metalFlue(x,y,r=.11,h0=.55):
 q=Vector((x,y));z=hfull(q);cylinder(Q(q,z),Q(q,z+h0),r,'steel',12);cylinder(Q(q,z+h0),Q(q,z+h0+.055),r*1.17,'fascia',12)
def antenna(x,y):
 q=Vector((x,y));z=hfull(q);cylinder(Q(q,z),Q(q,z+.91),.018,'steel',8)
 for i in range(3):
  zz=z+.39+i*.18;cylinder(Q(q,zz)-U*.38,Q(q,zz)+U*.38,.010,'steel',8)
def steps(k,l,r,z0):
 for i in range(2):box(k,l,r,z0-.09*(i+1),z0-.09*i,.01,.16+i*.18,'trim')
def simpleCanopy(k,l,r,z0,depth=.7,cols=2):
 a=p(k,l,z0,.02);b=p(k,r,z0,.02);c=p(k,r,z0-.34*depth,depth);d=p(k,l,z0-.34*depth,depth);quad(a,b,c,d,'roofmetal');quad(a-Vector((0,0,.10)),b-Vector((0,0,.10)),c-Vector((0,0,.10)),d-Vector((0,0,.10)),'soffit')
 for ss in np.linspace(l+.06,r-.06,cols):box(k,ss-.045,ss+.045,B+.10,z0-.34*depth-.08,depth-.075,depth+.005,'wooddark')
def solar(x,y,w,d,nx,ny):
 # panels are original geometry, segmented approximate pattern derived from official ortho; roof follows the fitted plane.
 for i in range(nx):
  for j in range(ny):
   x0=x-w/2+w*i/nx+.035;x1=x-w/2+w*(i+1)/nx-.035;y0=y-d/2+d*j/ny+.035;y1=y-d/2+d*(j+1)/ny-.035
   rr=[Vector(t)for t in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))];roof(rr,lambda q:hfull(q)+.055,'panelrim')
   ri=[Vector(t)for t in ((x0+.025,y0+.025),(x1-.025,y0+.025),(x1-.025,y1-.025),(x0+.025,y1-.025))];roof(ri,lambda q:hfull(q)+.068,'panelglass')
   for a in range(1,6):
    xx=x0+(x1-x0)*a/6;rr=[Vector(t)for t in ((xx-.004,y0+.03),(xx+.004,y0+.03),(xx+.004,y1-.03),(xx-.004,y1-.03))];roof(rr,lambda q:hfull(q)+.073,'panelbus')
if cp==3477:
 # Recessed exposed exterior entrance wall, approximately 3.15 m behind the open bay.
 # Three actual visible openings; no interior scene.
 Y=3.48;XL=-1.05;XR=3.74;Z0=B+.06;Z1=B+3.17
 def P(x,z,o=0):return Q(Vector((x,Y+o)),z)
 wins=[(-.54,.35,B+.08,B+2.51,'darkwood'),(.65,1.20,B+1.50,B+2.06,'glass2'),(2.12,2.72,B+1.57,B+2.17,'glass2')]
 xx=sorted(set([XL,XR]+[q for a,b,*_ in wins for q in (a,b)]))
 for a,b in zip(xx,xx[1:]):
  mid=(a+b)/2;w=next((v for v in wins if v[0]<mid<v[1]),None)
  if w:
   _,_,lo,hi,_=w
   if lo>Z0:quad(P(a,Z0),P(b,Z0),P(b,lo),P(a,lo),'beige')
   quad(P(a,hi),P(b,hi),P(b,Z1),P(a,Z1),'beige')
  else:quad(P(a,Z0),P(b,Z0),P(b,Z1),P(a,Z1),'beige')
 for l,r,lo,hi,mat in wins:
  dep=.14
  for x in (l,r):quad(P(x,lo),P(x,hi),P(x,hi,-dep),P(x,lo,-dep),'beige')
  for zz in (lo,hi):quad(P(l,zz),P(r,zz),P(r,zz,-dep),P(l,zz,-dep),'beige')
  quad(P(l,lo,-dep),P(r,lo,-dep),P(r,hi,-dep),P(l,hi,-dep),'framebrown')
  quad(P(l+.04,lo+.04,-dep+.014),P(r-.04,lo+.04,-dep+.014),P(r-.04,hi-.04,-dep+.014),P(l+.04,hi-.04,-dep+.014),mat)
  checks.append((P((l+r)/2,(lo+hi)/2,.34),-V,.126,'porch-door' if mat=='darkwood' else 'porch-window',.34))
 # Recess return along the garage-side shared wall and external tiled ground, not interior details.
 quad(Q(Vector((XL,Y)),Z0),Q(Vector((XL,6.40)),Z0),Q(Vector((XL,6.40)),Z1),Q(Vector((XL,Y)),Z1),'beige')
 quad(Q(Vector((XL,.92)),Z0),Q(Vector((XL,Y-.001)),Z0),Q(Vector((XL,Y-.001)),Z1),Q(Vector((XL,.92)),Z1),'neutral')
 prism([Vector((XL+.008,.93)),Vector((XR-.01,.93)),Vector((XR-.01,6.49)),Vector((XL+.008,6.55))],floor+.012,Z0-.005,'plinthwarm')
 # Camera ray through actual front arch must reach recessed façade, not phantom glazing.
 checks.append((Q(Vector((1.63,6.67)),B+1.22),-V,6.67-Y-.34,'open-arch-backwall',.34))
 # Wide dormer face recessed from its projecting roof edge. The roof mesh is fitted to DMP;
 # vertical trapezoid has two positively seen brown windows and deep sloping cheeks.
 YD=6.49;PD=Z[0]['P']
 def base(x,y=YD):return min(PD[:4]@np.array([x,y,1.]))
 def top(x,y=YD):return min(PD[8:]@np.array([x,y,1.]))-.142
 from math import isclose
 # Find outer boundaries where dormer rises above the base — fit actual trapezoid.
 xs=np.linspace(-5.3,3.55,2500);span=[x for x in xs if top(x)>base(x)+.015]
 a,b=min(span),max(span)
 def D(x,z,o=0):return Q(Vector((x,YD+o)),z)
 dw=[(-2.31,-1.23,B+5.02,B+5.77),(-.78,.31,B+5.02,B+5.77)]
 breaks=sorted(set([a,b]+[v for l,r,*_ in dw for v in(l,r)]+[(PD[8,1]*YD+PD[8,2]-PD[i,2])/PD[i,0] for i in (9,10) if a<(PD[8,1]*YD+PD[8,2]-PD[i,2])/PD[i,0]<b]+[x for i in range(4) for j in range(i+1,4) if abs(PD[i,0]-PD[j,0])>1e-8 for x in [((PD[j,1]-PD[i,1])*YD+PD[j,2]-PD[i,2])/(PD[i,0]-PD[j,0])] if a<x<b]))
 for x0,x1 in zip(breaks,breaks[1:]):
  mm=(x0+x1)/2;win=next((w for w in dw if w[0]<mm<w[1]),None)
  l0,l1=base(x0),base(x1);h0,h1=top(x0),top(x1)
  if win:
   _,_,lo,hi=win
   assert min(h0,h1)>hi and max(l0,l1)<lo,(x0,x1,l0,l1,h0,h1,lo,hi)
   quad(D(x0,l0),D(x1,l1),D(x1,lo),D(x0,lo),'beige')
   quad(D(x0,hi),D(x1,hi),D(x1,h1),D(x0,h0),'beige')
  else:quad(D(x0,l0),D(x1,l1),D(x1,h1),D(x0,h0),'beige')
 for l,r,lo,hi in dw:
  dep=.13
  for x in (l,r):quad(D(x,lo),D(x,hi),D(x,hi,-dep),D(x,lo,-dep),'beige')
  for zz in (lo,hi):quad(D(l,zz),D(r,zz),D(r,zz,-dep),D(l,zz,-dep),'beige')
  quad(D(l,lo,-dep),D(r,lo,-dep),D(r,hi,-dep),D(l,hi,-dep),'framebrown')
  quad(D(l+.055,lo+.05,-dep+.014),D(r-.055,lo+.05,-dep+.014),D(r-.055,hi-.05,-dep+.014),D(l+.055,hi-.05,-dep+.014),'glass2')
  checks.append((D((l+r)/2,(lo+hi)/2,.34),-V,.116,'dormer-window',.34))
 # Tile apron below the exposed window plane — lower main hipped roof continues below dormer.
 for x0,x1 in zip(breaks,breaks[1:]):
  rr=[Vector((x0,YD)),Vector((x1,YD)),Vector((x1,6.679)),Vector((x0,6.679))]
  roof(rr,lambda q:base(q.x,q.y)+.001,'roofmetal')
 # Fascia caps the front edge of the dormer roof, no wall across the recessed daylight area.
 ax=np.linspace(-5.1,3.45,180);yy=6.68
 for x0,x1 in zip(ax,ax[1:]):
  if top((x0+x1)/2,yy)+.142<=base((x0+x1)/2,yy):continue
  q,r=Vector((x0,yy)),Vector((x1,yy));z0,z1=top(x0,yy)+.142,top(x1,yy)+.142
  quad(Q(q,z0-.14),Q(r,z1-.14),Q(r,z1),Q(q,z0),'fascia')
 # Positively documented four střešní světlíky on the eastern viewed roof fields; one vertically paired.
 for xx,yy,w,d in ((5.85,-3.35,.75,.91),(5.85,-1.72,.75,.91),(.82,-.37,.62,.75),(2.05,3.55,.88,1.30)):
  rooflight(xx,yy,w,d)
 # Brick chimney, black rain cap and antenna on observed roof ridge.
 cx,cy=2.95,-2.16;cz=hfull(Vector((cx,cy)))
 boxUV(cx-.32,cx+.32,cy-.29,cy+.29,cz-.10,cz+1.08,'brickfront')
 boxUV(cx-.39,cx+.39,cy-.36,cy+.36,cz+1.08,cz+1.18,'fascia')
 for dx in (-.29,.29):
  boxUV(cx+dx-.026,cx+dx+.026,cy-.28,cy-.23,cz+1.19,cz+1.34,'fascia')
  boxUV(cx+dx-.026,cx+dx+.026,cy+.23,cy+.28,cz+1.19,cz+1.34,'fascia')
 for a,b in zip(np.linspace(-.42,.42,9),np.linspace(-.42,.42,9)[1:]):
  q0,q1=Vector((cx+a,cy-.39)),Vector((cx+b,cy-.39));q2,q3=Vector((cx+b,cy+.39)),Vector((cx+a,cy+.39));z0=cz+1.34+.20*math.sqrt(max(0,1-(a/.42)**2));z1=cz+1.34+.20*math.sqrt(max(0,1-(b/.42)**2))
  quad(Q(q0,z0),Q(q1,z1),Q(q2,z1),Q(q3,z0),'black')
  quad(Q(q0,z0-.035),Q(q1,z1-.035),Q(q2,z1-.035),Q(q3,z0-.035),'black')
  quad(Q(q0,z0-.035),Q(q1,z1-.035),Q(q1,z1),Q(q0,z0),'black')
  quad(Q(q3,z0-.035),Q(q2,z1-.035),Q(q2,z1),Q(q3,z0),'black')
 antenna(-.28,-.45)
 # Black exterior rainwater downpipe at the documented re-entrant east corner.
 q=Vector((3.83,.98));cylinder(Q(q,B+.18),Q(q,B+3.68),.054,'fascia',10)
 cylinder(Q(q,B+3.68),Q(Vector((4.00,1.03)),B+4.41),.054,'fascia',10)
 cylinder(Q(Vector((4.00,1.03)),B+4.41),Q(Vector((4.15,1.12)),B+4.60),.054,'fascia',10)
elif cp==3488:
 for x in (-3.4,-.2,3.3):rooflight(x,2.85,.74,.96)
 k=3;ss=L[k]*.25; l=ss-.66;r=ss+.66; c=B+1.51;d=B+3.21
 for aa,bb in ((l-.23,l),(r,r+.23)):box(k,aa,bb,c-.055,d-.001,.008,.035,'trim')
 box(k,l-.23,r+.23,d,d+.18,.008,.035,'trim')
 k=2;ss=L[k]*.53;box(k,ss-.92,ss+.92,B+4.79,B+4.96,.008,.80,'trim')
 for h0 in (5.18,5.52,5.87):box(k,ss-.92,ss+.92,B+h0,B+h0+.025,.76,.81,'steel')
 for t in (-.88,0,.88):box(k,ss+t-.02,ss+t+.02,B+4.97,B+5.88,.75,.81,'steel')
elif cp==3665:
 chimney(.9,.1,.56,.58,.72)
 for x in (-.4,2.65,5.5):rooflight(x,2.53,.76,.90)
elif cp==2718:
 k=2;l=.12;r=L[k]-.12;za=B+2.42;zb=B+3.89
 quad(p(k,l,za,.02),p(k,r,zb,.02),p(k,r,zb,.96),p(k,l,za,.96),'roofother')
 quad(p(k,l,za-.09,.02),p(k,r,zb-.09,.02),p(k,r,zb-.09,.96),p(k,l,za-.09,.96),'soffit')
 for ss,z in ((l,za),(r,zb)):quad(p(k,ss,z-.09,.02),p(k,ss,z-.09,.96),p(k,ss,z,.96),p(k,ss,z,.02),'fascia')
 quad(p(k,l,za-.09,.96),p(k,r,zb-.09,.96),p(k,r,zb,.96),p(k,l,za,.96),'fascia')
elif cp==2695:
 k=7;ss=L[k]*.27
 for off in (-.17,.17):box(k,ss+off-.018,ss+off+.018,B+.92,B+7.78,.11,.15,'steel')
 for z in np.arange(B+1.00,B+7.60,.31):box(k,ss-.18,ss+.18,z,z+.025,.11,.145,'steel')
 k=6;ss=L[k]*.73;box(k,ss-.86,ss+.86,B+2.19,B+2.29,.01,.59,'darkwood')
elif cp==2787:
 k=2;ss=L[k]*.20;box(k,ss-.82,ss+.94,B+3.49,B+3.65,.008,.72,'woodtrim')
 for t in (-.73,.85):box(k,ss+t-.025,ss+t+.025,B+1.23,B+3.48,.61,.68,'steel')
 for j in range(3):box(k,ss-.52,ss+.52,B+1.22-(j+1)*.23,B+1.22-j*.23,.02,.28*(j+1),'stone')
elif cp==2688:
 chimney(-2.20,1.80,.62,.58,.67)
elif cp==2693:
 chimney(-.4,.7,.63,.54,.51)
elif cp==2843:
 chimney(-.80,-1.7,.58,.55,.72)
 k=5;box(k,.08,2.38,B+2.70,B+2.90,.01,.95,'trim')
 for h0 in (3.01,3.21,3.41,3.61):box(k,.12,2.34,B+h0,B+h0+.04,.90,.96,'steel')
 for ss in (.15,1.20,2.30):box(k,ss-.025,ss+.025,B+2.89,B+3.66,.89,.97,'steel')
elif cp==2819:
 chimney(-.5,1.5,.65,.60,.63)
elif cp==2729:
 chimney(-1.5,-1.05,.48,.50,.70)
 k=7;ss=L[k]*.5;box(k,ss-.81,ss+.81,B+3.54,B+3.66,.03,.80,'rust')
 for j in range(3):box(k,ss-.73,ss+.73,B+1.23-(j+1)*.23,B+1.23-j*.23,.02,.30*(j+1),'stone')
elif cp==1856:
 chimney(-.50,-.45,.42,.48,.67)
elif cp==1855:
 chimney(.27,.40,.49,.50,.65)
elif cp==2743:
 k=3;box(k,.08,L[k]-.08,B+5.37,B+5.58,.01,.95,'woodtrim')
 for h0 in (5.70,5.94,6.18,6.42):box(k,.12,L[k]-.12,B+h0,B+h0+.055,.90,.96,'darkwood')
 for t in (.025,.25,.5,.75,.975):
  ss=L[k]*t;box(k,ss-.035,ss+.035,B+5.57,B+6.48,.89,.97,'darkwood')
 chimney(1.0,1.15,.42,.48,.74);chimney(1.8,.85,.42,.48,.74)
elif cp==1357:
 chimney(-2.2,.40,.65,.60,.92)
elif cp==2117:
 k=2;ss=L[k]*.22
 box(k,ss-.39,ss+.39,B+4.00,B+4.53,.07,.29,'framewhite')
 cylinder(p(k,ss-.07,B+4.26,.291),p(k,ss-.07,B+4.26,.310),.184,'steel',16)
 for i in range(-4,5):
  half=max(0.,.169**2-(i*.035)**2)**.5
  box(k,ss-.07-half,ss-.07+half,B+4.26+i*.035-.003,B+4.26+i*.035+.003,.31,.322,'black')
elif cp==2149:
 chimney(-.10,-1.30,.55,.58,.77);chimney(1.05,1.65,.43,.48,.65)
elif cp==2550:
 for k in (4,5):
  for l,r,c,d,kind,n in O[k]:
   for aa,bb in ((l-.10,l),(r,r+.10)):box(k,aa,bb,c-.055,d,.006,.035,'trim')
   box(k,l-.10,r+.10,d,d+.095,.006,.035,'trim')
   box(k,l-.10,r+.10,c-.085,c-.055,.006,.035,'trim')
elif cp==2497:
 chimney(-1.6,-.75,.57,.60,.83)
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
name=f"BP-{I['so']}-{I['street'].lower().replace(' ','-').replace('á','a').replace('í','i').replace('š','s')}-{cp}-studie-v1.glb"
bpy.ops.export_scene.gltf(filepath=os.path.abspath(name),export_format='GLB',export_extras=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False);bpy.ops.import_scene.gltf(filepath=os.path.abspath(name));objs=[o for o in bpy.context.scene.objects if o.type=='MESH'];deps=bpy.context.evaluated_depsgraph_get();bpy.context.view_layer.update()
passed=[];bad=[]
for pt,normal,expected,t,start in checks:
 ok,p0,*_=bpy.context.scene.ray_cast(deps,pt,normal,distance=5.0 if t=='open-arch-backwall' else 2.8);dist=(p0-pt).length-start if ok else -99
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
aim=Vector((0,0,3.5));bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.type='ORTHO';cam.data.ortho_scale={3477:24}[cp];sc.camera=cam
for (a,b,c),fn in zip(([(0,35,12),(26,23,14),(0,0,65),(-26,23,14)]),['front.jpg','side-front.jpg','roof.jpg','west-front.jpg']):
 cam.location=tuple(a*U+b*V+Vector((0,0,c)));cam.rotation_euler=(aim-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.image_settings.file_format='JPEG';sc.render.filepath=fn;bpy.ops.render.render(write_still=True)

if cp==3477:
 aim=Vector((0,0,3.10));cam.location=tuple(V*21+Vector((0,0,2.4)));cam.rotation_euler=(aim-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=17;sc.render.filepath='street-eye.jpg';bpy.ops.render.render(write_still=True)
