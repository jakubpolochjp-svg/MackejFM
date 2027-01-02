"""Bake ground contact masks and tag the original HTML panes without altering meshes."""
import struct,zlib,json
import numpy as np
from pathlib import Path
w=Path(__file__).resolve().parents[1] / "world"
def read(f):
 b=(w/(f+'.fm')).read_bytes();n=struct.unpack_from('<I',b,4)[0];d=zlib.decompress(b[8:]);i=0
 for k in range(n):
  a=[]
  for t,lshape in [('<f4',3),('<f4',3),('u1',4),('<f4',2),('<i4',3),('u1',1)]:
   l=struct.unpack_from('<I',d,i)[0];i+=4
   a.append(np.frombuffer(d[i:i+l],t).reshape(-1,lshape));i+=l
  yield a
rows=json.load(open(w/'houses.fm'))+json.load(open(w/'neighborhood.fm'))
from PIL import Image,ImageDraw,ImageFilter
from scipy.ndimage import distance_transform_edt
import hashlib

# Original filled() and panel() in Frydek-Mistek.html. Require whole
# vertical quads and pair the four panes of a storefront before tagging.
palette=['30404a','4c6069','465256','384b50','59686b','384449']
def windows(p,n,c,ix):
    colors=c[:,:3].copy().view('S3').ravel()
    tags={}
    for col in palette:
        mask=colors==bytes.fromhex(col)
        faces=ix[mask[ix].all(1)]
        for a,b in zip(faces[::2],faces[1::2]):
            ids=np.unique([a,b])
            if len(ids)!=4 or abs(n[ids,1]).max()>.01:continue
            pts=p[ids]
            if not np.allclose(n[ids],n[ids[0]],atol=.001):continue
            lo,hi=pts[:,1].min(),pts[:,1].max()
            if not .13<hi-lo<4.2 or not .1<np.linalg.norm(np.ptp(pts[:,[0,2]],axis=0))<3.2:continue
            if len(np.unique(pts[:,1]))!=2:continue
            tags[int(ids.min())]=(ids,pts.mean(0),col,lo,hi)
    output={}
    groups=0
    for key,(ids,mid,col,lo,hi) in tags.items():
        if col in ['4c6069','59686b']:continue
        group=[ids]
        shop=col in ['465256','384b50']
        if col!='384449':
            # Left and right lights are separated by a narrow central mullion.
            v=p[ids][:,[0,2]]
            width=np.linalg.norm(np.ptp(v,axis=0))
            right=mid[[0,2]]+np.array([n[ids[0],2],-n[ids[0],0]])*(width+.06324)
            sides=[m for a,m,k,l,h in tags.values() if k==col and abs(l-lo)<.01 and np.linalg.norm(m[[0,2]]-right)<.025]
            if not sides:continue
            group=[a for a,m,k,l,h in tags.values() if (k==col and abs(l-lo)<.01 or k==('59686b' if shop else '4c6069') and abs(l-hi-(.144 if shop else .098))<.01) and min(np.linalg.norm(m[[0,2]]-q[[0,2]]) for q in [mid,sides[0]])<.02]
            if len(group)!=4:continue
        idx=np.concatenate(group)
        if any(int(i) in output for i in idx):continue
        top=p[idx,1].max()
        seed=hashlib.sha256(mid.tobytes()).digest()[0]
        if shop:seed=120+seed%135
        groups+=1
        for i in idx:output[int(i)]=[max(seed,1),round(float(255*(p[i,1]-lo)/(top-lo)))]
    return groups,[v for i,t in output.items() for v in [i,*t]]

def bake(name,cx,cz):
    # Four samples per metre, one extra pixel border implicit in the fade.
    center=np.array([cx,cz])
    res=1024
    def pixel(point):return tuple(np.rint((np.asarray(point)-center)*4+res/2).astype(int))
    walls=Image.new('L',(res,res))
    brush=ImageDraw.Draw(walls)
    covered=Image.new('L',walls.size)
    roof=ImageDraw.Draw(covered)
    contacts=Image.new('L',walls.size)
    stamp=ImageDraw.Draw(contacts)
    band=Image.new('L',walls.size)
    trim=ImageDraw.Draw(band)
    def circle(pos,r):
        x,z=pixel(pos)
        a=round(4*r)
        stamp.ellipse((x-a,z-a,x+a,z+a),fill=235)
    if name=='mistek':
        for poly in json.load(open(w/'arcade_paving.fm'))['polygons']:
            roof.polygon([pixel(q) for q in poly],fill=240)
        boundary=json.load(open(w/'mistek_square.json'))['polygon']
        trim.polygon([pixel(q) for q in boundary],fill=255)
        for obj in json.load(open(w/'mistek_props.fm'))['objects']:
            circle([obj['x'],obj['z']],max(.38,obj['radius']))
    else:
        pos,lamps,*_=json.load(open(w/'nature.fm'))
        circle(np.array(pos)-[1110,1070],3.05)
        for pos in lamps:circle(np.array(pos)-[1110,1070],.37)
    count=0
    for f,label,x,y,z,*_ in rows:
        if max(abs(x-cx),abs(z-cz))>153:continue
        path=w/((('model_' if f.startswith('AUX.') else '')+f)+'.fm')
        if not path.exists():continue
        count+=1
        for part,(p,n,c,uv,ix,t) in enumerate(read(path.stem)):
            if not len(t) and name=='mistek' and abs(x-cx)<120 and abs(z-cz)<110:
                num,data=windows(p,n,c,ix)
                if data:
                    record=lights.setdefault(f,dict(sha=hashlib.sha256(path.read_bytes()).hexdigest(),parts={}))
                    record['parts'][part]=dict(count=num,data=data)
            tri=p[ix]
            lo=tri[:,:,1].min(1)
            hi=tri[:,:,1].max(1)
            # Project wall segments only; no roof silhouettes across streets.
            mask=(lo<3.)&(hi>1.3)&(hi-lo>1.)&(abs(n[ix[:,0],1])<.18)
            for face in tri[mask]:
                brush.polygon([pixel(pt[[0,2]]+[x,z]) for pt in face],fill=255)
    def blur(img,r):return np.array(img.filter(ImageFilter.GaussianBlur(r)),float)/255
    a=1.-.33*np.minimum(1,blur(walls,2.1)*4)-.21*np.minimum(1,blur(walls,9)*9)-.3*blur(covered,2.5)-.38*blur(contacts,1.9)
    b=distance_transform_edt(np.asarray(band)>0)*.25
    out=np.stack([a,np.minimum(1,b/6)],axis=2)
    Image.fromarray(np.rint(np.clip(out,0,1)*255).astype('u1'),'LA').save(w/(name+'_shade.fm'),format='PNG')
    print(name,count,'buildings')

lights={}
if __name__=='__main__':
    bake('frydek',16,0)
    bake('mistek',-453,1143)
    print(len(lights),'models',sum(s['count'] for v in lights.values() for s in v['parts'].values()),'windows')
    (w/'mistek_glass.fm').write_text(json.dumps(lights,separators=(',',':')))
