"""Rebuild standalone exteriors. Use fm-data from 6b850305 and pass
bozana-capture.json exported by capture_sites.py --bozana. Reference
photos guide proportions only. All material pixels are generated here.
"""
import base64, io, json, sys, math
from collections import defaultdict
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from shapely import Polygon, constrained_delaunay_triangles
from shapely.geometry.polygon import orient
import pack

def extract(name):
    return json.loads(json.loads((pack.src/name).read_text().split('JSON.parse(')[1].split(');')[0]))
polys={r[0]:Polygon(r[2][0],r[2][1:]) for r in extract('world.js')['buildings']}
for a,h,_,_,name,i in extract('outer.js')['b']:
    if len(a)>=6:polys.setdefault('OB.'+str(i),Polygon(np.array(a).reshape(-1,2)/10.).buffer(0))
up=np.array([0.,1.,0.])
white='ede8dc'; wood='744332'; glass='395866'; grey='42494a'; red='973f2b'; stone='b9ac94'
parts=defaultdict(list)
def png(im):
    stream=io.BytesIO()
    im.save(stream,'PNG')
    return stream.getvalue()
@lru_cache(None)
def label(text,bg,fg):
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',54)
    im=Image.new('RGB',(int(font.getlength(text))+30,84),'#'+bg)
    ImageDraw.Draw(im).text((im.width/2,40),text,font=font,anchor='mm',fill='#'+fg)
    return png(im)
@lru_cache(None)
def brick():
    im=Image.new('RGB',(384,192),'#b28972')
    draw=ImageDraw.Draw(im)
    rng=np.random.default_rng(107)
    for j in range(12):
        for i in range(-1,8):
            x=i*48+j%2*24
            draw.rectangle((x,16*j,x+45,16*j+13),fill=tuple(int(c) for c in np.array([169,78,50])+rng.integers(-16,15)))
    return png(im)
def color(c):return (np.array(list(bytes.fromhex(c)))/255.)**2.2
def quad(pts,c,tex=b'',repeat=(1,1)):
    x,y=repeat
    ix=[0,1,2] if len(pts)==3 else [0,1,2,0,2,3]
    parts[tex].append((np.array(pts)[ix],np.tile(color(c),(len(ix),1)),np.array([[0,y],[x,y],[x,0],[0,0]])[ix]))
def write(name):
    surfaces=[]
    for tex,items in parts.items():
        p,c,uv=[np.vstack(arr) for arr in zip(*items)]
        v=p.reshape(-1,3,3)
        normal=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
        normal/=np.maximum(1e-8,np.linalg.norm(normal,axis=1)[:,None])
        q,ix=np.unique(np.column_stack([p,np.repeat(normal,3,axis=0),c,uv]),axis=0,return_inverse=True)
        surfaces.append((q[:,:3],q[:,3:6],q[:,6:9],q[:,9:],ix,tex))
    pack.write('site_'+name+'.fm',surfaces)
    print(name,len(surfaces),sum(t[4].size for t in surfaces)//3)
    parts.clear()
def point(a,h):return np.array([a[0]-1110,h,a[1]-1070])
class Wall:
    def __init__(self,a,b,base):
        self.a=point(a,base)
        delta=point(b,base)-self.a
        self.l=np.linalg.norm(delta)
        self.u=delta/self.l
        self.n=np.cross(self.u,up)
    def p(self,u,y,z):return self.a+u*self.u+y*up+z*self.n
    def panel(self,x,y,z,w,h,c,tex=b'',repeat=(1,1)):
        quad([self.p(x+w*i/2,y+h*j/2,z) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],c,tex,repeat)
    def box(self,x,y,z,w,h,d,c):
        v=[self.p(x+i*w/2,y+j*h/2,z+k*d/2) for k in [-1,1] for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        for face in [[3,2,1,0],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]]:quad([v[i] for i in face],c)
    def sign(self,x,y,z,w,h,text,bg,fg):
        self.box(x,y,z-.065,w+.06,h+.06,.12,bg)
        self.panel(x,y,z+.004,w,h,'ffffff',label(text,bg,fg))
    def window(self,x,y,w,h,trim=white,arched=False,door=False):
        self.box(x,y,.045,w+.24,h+.24,.15,trim)
        self.panel(x,y,.13,w,h,'233840' if door else glass)
        self.panel(x,y+.24*h,.136,w-.09,.43*h,'68848d')
        self.box(x,y,.15,.062,h,.055,trim)
        self.box(x,y+.12*h,.15,w,.066,.055,trim)
        self.box(x,y-h/2-.1,.13,w+.4,.12,.33,trim)
        if arched:
            for j in range(12):
                def arc(k,r):
                    t=math.pi*k/12
                    return self.p(x+r*math.cos(t),y+h/2+r*.66*math.sin(t),.16)
                quad([arc(j,0),arc(j,w/2),arc(j+1,w/2)],glass)
                quad([arc(j,w/2),arc(j,w/2+.18),arc(j+1,w/2+.18),arc(j+1,w/2)],trim)
def shell(key,datum,h,c,roof='595754',masonry=False):
    poly=orient(polys[key],-1)
    walls=[Wall(a,b,datum) for a,b in zip(poly.exterior.coords,list(poly.exterior.coords)[1:])]
    for w in walls:
        w.panel(w.l/2,(h-2)/2,0,w.l,h+2,'ffffff' if masonry else c,brick() if masonry else b'',(w.l/2.5,(h+2)/1.25))
        w.box(w.l/2,h-.07,.035,w.l+.025,.16,.24,roof)
    for tri in constrained_delaunay_triangles(poly).geoms:
        quad([point(p,datum+h) for p in list(orient(tri,-1).exterior.coords)[:3]],roof)
    return walls

# Hala Polárka. Continuous offset from the same 77 point arena ring.
ring=orient(polys['BU.31208792'].buffer(.28,join_style=2),-1)
for a,b in zip(ring.exterior.coords,list(ring.exterior.coords)[1:]):
    w=Wall(a,b,-16.47)
    w.panel(w.l/2,0,0,w.l,.135,'ffffff')
write('polarka_led')

# 2025 restaurant, glazed entries, timber brise-soleil and fenced patio.
walls=shell('BU.31111331',-32.98,5.9,'c5beb0')
for i,w in enumerate(walls):
    L=w.l
    if L<6:continue
    for j in range(int(L/1.6)):
        x=(j+.5)*L/int(L/1.6)
        door=i in (9,10) and j in [1,2]
        w.window(x,1.42 if door else 1.8,L/int(L/1.6)-.16,2.77 if door else 1.93,'353630',False,door)
    w.box(L/2,3.38,.55,L,.14,1.4,grey)
    if i in (9,10,11):
        for j in range(16):
            w.box(L/2,3.52+j*.16,1.19-j*.065,L,.086,.10,'925c3a')
        for x in np.linspace(.1,L-.1,int(L/3)+1):
            quad([w.p(x+dx,y,z) for dx,y,z in [(-.06,3.4,1.3),(.06,3.4,1.3),(.06,6.1,.22),(-.06,6.1,.22)]],wood)
        w.sign(2.2,4.91,1.32,2.1,1.85,'M','353733','ffbf14')
        w.sign(7,4.88,1.33,4.8,1.22,'McCafé',wood,white)
    if i==10:w.sign(20,4.78,1.34,9.3,1.52,'McDonald’s','303833',white)
w=walls[10]
for x in [5,10,15]:
    for dx in [-.96,.96]:
        w.box(x+dx,.41,4.25,.52,.11,1.65,wood)
        for z in [3.6,4.9]:w.box(x+dx,.19,z,.1,.5,.1,grey)
    w.box(x,.8,4.25,1.1,.11,1.95,'b27a4b')
    w.box(x,1.29,4.25,.12,2.85,.12,'b27a4b')
    for a,b in zip(range(8),range(1,9)):
        def rim(j):return w.p(x+2*math.cos(j*math.pi/4),2.52,4.25+2*math.sin(j*math.pi/4))
        quad([rim(a),rim(b),w.p(x,3.14,4.25)],'514237')
for x in np.arange(2,18,.24):w.box(x,.48,6.58,.032,1.02,.04,grey)
for y in [.12,.95]:w.box(10,y,6.58,16,.08,.09,'a3714a')
write('mcd')

# HTML street-level details, original canvas lettering and windows.
shell('OB.91708451',-20.35,8.18,'cfc8bb')
for m in json.loads(open(sys.argv[1]).read()):
    tex=base64.b64decode(m['map'].split(',')[1]) if m['map'] else b''
    p=np.array(m['p']).reshape(-1,3)-[1110,41,1070]
    uv=np.array(m['uv'],float).reshape(-1,2)
    uv[:,1]=1-uv[:,1]
    ix=m['ix']
    parts[tex].append((p[ix],np.tile(m['color'],(len(ix),1)),uv[ix]))
for w in shell('OB.216581190',-20.25,4.42,'704633',wood):
    for x in np.arange(.24,w.l,.34):w.box(x,2.16,.045,.04,4.38,.08,'462f24')
    if w.l>3:
        for x in np.arange(1,w.l-.6,1.65):w.window(x,2,1.12,1.6,wood)
write('kovarna')
# Tenant at Slezská 3201, retain the installed mall.
w=Wall([2238.2,2015.6],[2214.1,2011.7],-20.465)
w.sign(12,3.4,.74,6.5,.9,"ADRIA BURGER’S",'24201c','f4bb63')
w.box(12,2.84,.53,6.8,.12,1.25,'4a3027')
for x,t in [(9.9,'BURGER'),(14.1,'CATERING')]:
    w.sign(x,1.64,.53,1.6,.6,t,'41261b','ffdc95')
write('adria')

# Former Richtr printing works. Tall arched ground floor, white recessed
# panels between masonry piers, attic windows and stepped cornices.
walls=shell('BU.29274795',-30.38,15.25,'e9dec9',red)
for i,w in enumerate(walls):
    L=w.l
    if L<2:continue
    w.box(L/2,.13,.025,L,2.4,.15,'796e60')
    for y,h in [(1.27,.23),(5.27,.26),(5.63,.12),(10.38,.29),(13.96,.28),(14.6,.33),(15.37,.28)]:
        w.box(L/2,y,.125,L+.13,h,.33,red)
    count=max(1,round(L/3.15))
    for j in range(count):
        x=(j+.5)*L/count
        entry=i==1 and j==2
        w.window(x,1.87 if entry else 2.71,1.97 if entry else 1.53,3.8 if entry else 2.23,red,True,entry)
        w.window(x,7.86,1.6,2.96,white,True)
        w.window(x,12.12,1.56,1.83,red)
        w.box(x,9.82,.11,2.06,.17,.27,red)
        if not entry:w.panel(x,.65,.16,.96,.53,'383937')
        if j%2==0:w.box(j*L/count,7.6,.123,.36,15.2,.27,red)
    for x in np.arange(.3,L,.57):w.box(x,14.23,.17,.24,.31,.3,red)
    if i in (0,1):
        x=2.5*L/count if i==1 else L*.5
        w.sign(x,6.14,.42,6.6,.94,'HOTEL RICHTR',red,white)
        w.sign(x,10.48,.41,4.4,.59,'WELLNESS',white,red)
        if i==1:w.box(x,4.46,.95,4.8,.17,2,grey)
write('richtr')

# KB. Original L-shaped lot, stone public floor and three office tiers.
walls=shell('BU.29274793',-30.98,15.45,'d6cdb9')
for i,w in enumerate(walls):
    L=w.l
    w.box(L/2,.97,.014,L,6,.12,'8d857b')
    if L<4:continue
    count=max(1,round(L/3.45))
    for j in range(count):
        x=L*(j+.5)/count
        w.window(x,1.97,1.85,2.26,'aba194')
        w.box(x,1.11,.16,1.83,.11,.11,'b41d26')
        for y in [5.82,9.18,12.54]:w.window(x,y,1.15,1.87,'f3eee1')
    for y in [3.91,14.39,15.3]:w.box(L/2,y,.12,L+.09,.23,.36,'b3ab9b')
    if i==9:
        for y in [4.48,7.85,11.19,14.63]:w.box(L*.57,y,.32,L*.73,.23,.82,'bcb6ac')
        for x in [L*.19,L*.91]:w.box(x,9.53,.17,.28,10.4,.31,'dedbd1')
    if i==8:
        w.box(L/2,1.55,.29,5.1,3.25,.25,'263637')
        for x in np.arange(L/2-2.4,L/2+2.6,.81):w.box(x,1.54,.46,.072,3.27,.09,'aaa59d')
        w.box(L/2,3.34,1.4,L+.6,.54,3.1,'d7d2c8')
        for x in [.34,L-.34]:w.box(x,1.5,2.64,.15,3.3,.15,'918c83')
        w.sign(L/2,3.45,3.01,L,.76,'KB   KOMERČNÍ BANKA',white,'201d21')
        w.box(.38,3.76,3.09,.73,.11,.08,'d01e2c')
write('kb')

# Historic station. Distinct wings and lower entrance bay on the real
# stepped outline, timber gables, dormers and platform colonnade.
walls=shell('BU.31937136',-30.78,9.94,red,'474247',True)
green='264d3e'
for i,w in enumerate(walls):
    L=w.l
    for y,h in [(.42,.85),(4.79,.25),(9.83,.32)]:
        w.box(L/2,y,.07,L+.04,h,.23,stone)
    if L<3.6:continue
    if i in (11,12):continue  # continuous entrance across both halves
    count=max(1,round(L/3.42))
    for j in range(count):
        x=L*(j+.5)/count
        door=i==27 and j%5==2
        w.window(x,1.85 if door else 2.57,1.86 if door else 1.39,3.76 if door else 2.64,green if door else stone,False,door)
        w.window(x,7.01,1.46,2.43,stone)
        for y in [4.08,8.52]:w.box(x,y,.155,1.9,.2,.3,stone)
    if i in (2,8,15):
        for x in [.36,L-.36]:
            for y in np.arange(.96,9.6,.62):w.box(x,y,.145,.71,.44,.28,'b77252')
        # Projecting gable with a short hipped crown.
        for z in [0,-11.8]:
            quad([w.p(x,y,z) for x,y in [(0,9.95),(L,9.95),(.76*L,12.58),(.24*L,12.58)]],wood)
            for x in np.arange(1,L-.6,.45):
                h=min(2.58,x*.87,(L-x)*.87)
                w.box(x,9.95+h/2,z+.04,.07,h,.12,'573326')
        for x in [L*.45,L*.55]:w.window(x,11.15,.63,1.32,'563527')
        for (u,y),(v,t) in zip([(-.47,9.96),(L*.24,12.79),(L*.76,12.79)],[(L*.24,12.79),(L*.76,12.79),(L+.47,9.96)]):
            quad([w.p(u,y,.52),w.p(v,t,.52),w.p(v,t,-12.1),w.p(u,y,-12.1)],'523e38')
        w.box(L/2,9.95,.27,L+.84,.27,.54,'503329')
    if i==27:
        w.box(L/2,4.92,2.75,L,.26,5.74,'4d5550')
        for x in np.arange(1,L-1,4.18):
            w.box(x,2.32,5.24,.17,5.17,.17,green)
            w.box(x,4.45,5.24,.37,.56,.37,green)
            w.box(x,4.73,2.65,.135,.18,5.6,green)
        for x in [20,45,68]:w.sign(x,4.18,5.31,7.6,.9,'Frýdek-Místek','254b81',white)
w=Wall([1587.6,1923.5],[1578.4,1909.4],-30.78)
for x in [w.l/2-3.8,w.l/2,w.l/2+3.8]:
    w.window(x,1.88,2.1,3.8,green,False,True)
    w.window(x,7.01,1.46,2.43,stone)
    w.box(x,8.52,.155,1.9,.2,.3,stone)
    for dx in [-1.23,1.23]:w.box(x+dx,1.98,.19,.24,4.15,.39,stone)
w.box(w.l/2,4.71,1.84,w.l+.65,.28,4.0,'3b4e43')
for x in [.4,2.7,6.5,10.3,14.1,16.3]:
    w.box(x,2.31,3.53,.21,4.8,.21,green)
    w.box(x,4.36,3.53,.44,.45,.45,green)
w.sign(w.l/2,5.46,3.89,8.76,1.14,'Frýdek-Místek','234a87',white)
write('nadrazi')
