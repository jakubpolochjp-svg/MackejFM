from pathlib import Path
import numpy as np,json,xml.etree.ElementTree as ET,struct,zlib,hashlib
from pyproj import Transformer
from shapely.geometry import Polygon
from shapely import contains_xy
from PIL import Image,ImageDraw
import argparse
parser=argparse.ArgumentParser(description='Audit public exterior legal footprint and native 0.5m DMP against original packed castle model (no geometry edit).')
parser.add_argument('--evidence-dir',type=Path,required=True,help='Folder with castle-wfs.xml, castle-dmp.tif, castle-ortho.jpg')
parser.add_argument('--world-js',type=Path,required=True,help='Exact original HTML world.js')
parser.add_argument('--godot',type=Path,required=True,help='Exact Godot project folder')
args=parser.parse_args();P=args.evidence_dir;W=args.godot/'world'
legacy=json.loads(json.loads(args.world_js.read_text().split('JSON.parse(',1)[1].rsplit(')',1)[0]))
a,b,c,e=legacy['bounds'];t=Transformer.from_crs(5514,4326,always_xy=True)
evidence=json.loads((args.godot/'tools/zamecke_stepnice_1265_evidence.json').read_text())
offset=evidence['mapRegistrationOffsetM'];datum=-evidence['bpvToGameYOffsetM']
def game(x):
 lon,lat=t.transform(*x.T);return np.column_stack([(lon-a)/(c-a)*legacy['width'],(e-lat)/(e-b)*legacy['depth']])+offset
root=ET.parse(P/'castle-wfs.xml').getroot()
bu=next(b for b in root.findall('.//{*}Building') if b.attrib['{http://www.opengis.net/gml/3.2}id']=='BU.1826236')
rings=[np.array(p.text.split(),float).reshape(-1,2) for p in bu.findall('.//{*}posList')]
legal=Polygon(rings[0],[r for r in rings[1:]]);gamelegal=Polygon(game(rings[0]),[game(r) for r in rings[1:]])
id='BU.29274925'; row=next(r for r in json.loads((W/'houses.fm').read_text()) if r[0]==id); oldrings=next(q for q in legacy['buildings'] if q[0]==id)[2]
old=Polygon(oldrings[0],oldrings[1:]).buffer(0); print('legal area, old area, IoU',legal.area,old.area,gamelegal.intersection(old).area/gamelegal.union(old).area,'rings',len(oldrings))
im=np.array(Image.open(P/'castle-dmp.tif'));j,k=np.mgrid[:im.shape[0],:im.shape[1]]
X=-467550+(k+.5)*.5;Y=-1118510-(j+.5)*.5
mask=contains_xy(legal.buffer(-.25),X,Y);xypts=np.column_stack([X[mask],Y[mask]]);Z=im[mask]
anchor=np.array([row[2],row[3],row[4]]);allp=game(np.column_stack([X.ravel(),Y.ravel()]))-[1110,1070]-anchor[[0,2]]
grid=allp.reshape(*X.shape,2); xaxis=grid[im.shape[0]//2,:,0];zaxis=grid[:,im.shape[1]//2,1]
skew_x=float(np.abs(grid[...,0]-xaxis[None,:]).max());skew_z=float(np.abs(grid[...,1]-zaxis[:,None]).max());margin=max(skew_x,skew_z)+1e-4
print('row',row[:5], 'samples',len(Z),'grid',grid.shape,'cross axis skew',skew_x,skew_z,'conservative margin',margin)
raw=(W/(id+'.fm')).read_bytes();size,count=struct.unpack_from('<II',raw);buf=zlib.decompress(raw[8:]);off=0
full=np.full(X.shape,-1e9);per=[]
def metrics(v,dmask=mask):
 m=dmask&(v>-1e8);dif=v[m]+datum-im[m];absd=np.abs(dif)
 return dict(hits=int(m.sum()),medianSignedM=float(np.median(dif)) if len(dif) else None,medianAbsM=float(np.median(absd)) if len(dif) else None,p90AbsM=float(np.percentile(absd,90)) if len(dif) else None,within20cm=int((absd<=.2).sum()),within35cm=int((absd<=.35).sum()),within50cm=int((absd<=.5).sum()))
# x/z grid nearly rectilinear, explicit 7m conservative margin (observed grid skew 4.657m x and 6.139m z), actual projected position used for barycentric hit
for part in range(count):
 f=[]
 for k in range(6):
  z=struct.unpack_from('<I',buf,off)[0];off+=4;f.append(buf[off:off+z]);off+=z
 p=np.frombuffer(f[0],'<f4').reshape(-1,3);indices=np.frombuffer(f[4],'<i4').reshape(-1,3)
 roof=np.full(X.shape,-1e9)
 for tri in p[indices].astype(float):
  a0,b0,c0=tri;mat=np.column_stack([(b0-a0)[[0,2]],(c0-a0)[[0,2]]])
  if abs(np.linalg.det(mat))<1e-8:continue
  # grid skew and sign accounted for via min/max and actual grid coordinates
  xs=np.flatnonzero((xaxis>=tri[:,0].min()-margin)&(xaxis<=tri[:,0].max()+margin))
  zs=np.flatnonzero((zaxis>=tri[:,2].min()-margin)&(zaxis<=tri[:,2].max()+margin))
  if not len(xs) or not len(zs):continue
  jj,kk=np.meshgrid(zs,xs,indexing='ij')
  uv=(grid[jj,kk]-a0[[0,2]])@np.linalg.inv(mat).T
  hit=(uv[...,0]>=-1e-6)&(uv[...,1]>=-1e-6)&(uv.sum(-1)<=1+1e-6)
  y=a0[1]+uv[...,0]*(b0[1]-a0[1])+uv[...,1]*(c0[1]-a0[1])+anchor[1]
  ry,rx=jj[hit],kk[hit];roof[ry,rx]=np.maximum(roof[ry,rx],y[hit])
 full=np.maximum(full,roof)
 q=dict(part=part,triangles=len(indices),nativeRoofHits=metrics(roof));per.append(q);print(q,flush=True)
d=metrics(full);print('full',d)
np.savez_compressed(P/'castle_native_roof_hits.npz',allRoof=full,legalMask=mask,dmp=im)
o=Image.open(P/'castle-ortho.jpg');dr=ImageDraw.Draw(o)
for ring in rings:dr.line([((x+467550)*8,(-1118510-y)*8) for x,y in ring],fill='#ffff00',width=3)
o.save(P/'castle-legal-outline.png')
meta={'source':'Public exterior only','sourceMapSHA256':hashlib.sha256(args.world_js.read_bytes()).hexdigest(),'sourceRawSHA256':{f:hashlib.sha256((P/f).read_bytes()).hexdigest() for f in ['castle-wfs.xml','castle-dmp.tif','castle-ortho.jpg']},'owner':id,'wfs':'BU.1826236','ruian':'20194552','legalAreaM2':legal.area,'gameAreaM2':old.area,'legalMapIoU':gamelegal.intersection(old).area/gamelegal.union(old).area,'legalOuterVertices':len(rings[0])-1,'legalHoleVertices':[len(r)-1 for r in rings[1:]],'originalMapRings':len(oldrings),'nativeInteriorSamples':int(mask.sum()),'partAudit':per,'topAllParts':d,'sourceOriginalModelSha256':hashlib.sha256(raw).hexdigest(),'datumApproxBpvToGameOffsetM':-datum,'projectedGridCrossAxisSkewM':[skew_x,skew_z],'conservativeTriangleBoundingMarginM':margin,'nativeSourceBBoxEPSG5514':[-467550,-1118620,-467405,-1118510],'nativeResolutionM':{'DMP':.5,'ortho':.125},'hold':'Mixed-source roof geometry; no blind flip. Not a current as-built survey.'}
(P/'castle_native_audit.json').write_text(json.dumps(meta,indent=2))
