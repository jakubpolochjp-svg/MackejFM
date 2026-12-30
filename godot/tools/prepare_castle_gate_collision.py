"""Repair the original public castle passage's low foundation lip ONLY.
Keep the original visible model and AO/glass data byte-identical.
"""
import argparse,pathlib,json,sys,hashlib,struct,zlib
import numpy as np
ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--project',type=pathlib.Path,required=True);ap.add_argument('--legacy-dir',type=pathlib.Path,required=True);a=ap.parse_args();p=a.project;w=p/'world';r=a.legacy_dir
sha=lambda b:hashlib.sha256(b).hexdigest()
html=(r/'Frydek-Mistek.html').read_text();assert 'const ZM_MODEL_ENTRY=[[[1051.6,1052.97],[1039.7,1051.09]],3.4,3.04];' in html
id='BU.29274925';blob=(w/(id+'.fm')).read_bytes();size,parts=struct.unpack_from('<II',blob);raw=zlib.decompress(blob[8:]);cursor=0
anchor=np.array(next(row[2:5] for row in json.loads((w/'houses.fm').read_text()) if row[0]==id))
A=np.array([1051.6-1110,1052.97-1070]);B=np.array([1039.7-1110,1051.09-1070]);direction=(B-A)/np.linalg.norm(B-A);normal=np.array([-direction[1],direction[0]])
length=float(np.linalg.norm(B-A));half=3.04/2
def st(v):
 q=v[[0,2]]+anchor[[0,2]]-A
 return float(q@direction),float(q@normal)
def split(poly,key):
 inside=[];outside=[]
 for x,y in zip(poly,poly[1:]+poly[:1]):
  ax,bx=key(x),key(y)
  (inside if ax>=-1e-8 else outside).append(x)
  if (ax>=-1e-8)!=(bx>=-1e-8):
   z=x+(y-x)*(ax/(ax-bx));inside.append(z);outside.append(z)
 return inside,outside
def tri_area(t):return float(np.linalg.norm(np.cross(t[1]-t[0],t[2]-t[0]))*.5)
planes=[lambda v:st(v)[0]-10.35,lambda v:length-st(v)[0],lambda v:st(v)[1]+half,lambda v:half-st(v)[1]]
patch={};removed_area=0.;source_faces=0;fragments=0
for k in range(parts):
 f=[]
 for _ in range(6):
  n=struct.unpack_from('<I',raw,cursor)[0];cursor+=4;f.append(raw[cursor:cursor+n]);cursor+=n
 verts=np.frombuffer(f[0],'<f4').reshape(-1,3);indices=np.frombuffer(f[4],'<i4').reshape(-1,3)
 for i,t in enumerate(verts[indices]):
  cross=np.cross(t[1]-t[0],t[2]-t[0]);l=np.linalg.norm(cross)
  if t[:,1].min()>5. or l*l<.09 or abs(cross[1]/l)>.85:continue
  # Only the low crossing foundation lip at the courtyard end.
  if abs(cross[[0,2]]@direction/l)<.9 or (t[:,1]+anchor[1]).max()>3.205:continue
  coord=np.asarray([st(x) for x in t]);minv=coord.min(0);maxv=coord.max(0)
  if maxv[0]<10.35 or minv[0]>length or maxv[1]<-half or minv[1]>half:continue
  inner=[x.astype(float) for x in t];outer=[]
  for plane in planes:
   if len(inner)<3:break
   inner,out=split(inner,plane)
   if len(out)>=3:
    for j in range(1,len(out)-1):
     v=np.array([out[0],out[j],out[j+1]])
     if tri_area(v)>1e-7:outer.append(v)
  if len(inner)<3:continue
  area=sum(tri_area(np.array([inner[0],inner[j],inner[j+1]])) for j in range(1,len(inner)-1))
  if area<1e-6:continue
  removed_area+=area;source_faces+=1;fragments+=len(outer)
  patch.setdefault(str(k),{})[str(i)]={'original':t.astype(float).reshape(-1).tolist(),'replacement':np.asarray(outer).reshape(-1).tolist()}
assert source_faces>0 and source_faces<100 and removed_area>1 and removed_area<50
meta={'schema':1,'id':id,'sourcePackedSHA256':sha(blob),'sourceHTMLSHA256':sha(html.encode()),'sourceGate':{'line':[[1051.6,1052.97],[1039.7,1051.09]],'widthM':3.04,'heightM':3.4},'reason':'Original below-ground foundation lip is .33m above local terrain in the last public castle aperture. Clip ONLY transverse foundation collision, preserve visual mesh and all other original walls.','sourceFaces':source_faces,'retainedFragments':fragments,'removedCollisionM2':removed_area,'parts':patch}
(w/'castle_gate_collision_patch.fm').write_text(json.dumps(meta,separators=(',',':')))
print('Castle aperture patch',source_faces,'source triangles,',fragments,'retained fragments,',round(removed_area,4),'m2 collision cut, visual remains byte-identical')
