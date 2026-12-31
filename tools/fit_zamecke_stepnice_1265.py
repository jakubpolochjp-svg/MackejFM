"""Reproduce measured roof geometry from exact public WFS geometry and native
0.5m DMP. No facade inferred. Source roof data kept privately, fit metrics
and measured polygons can be published separately."""
from pathlib import Path
import argparse
import numpy as np,xml.etree.ElementTree as ET,json,hashlib
from PIL import Image,ImageDraw
from scipy.optimize import least_squares
from shapely.geometry import Polygon,LineString
from shapely.ops import split,unary_union
from shapely import contains_xy
from pyproj import Transformer
ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--inputs',type=Path,required=True);ap.add_argument('--legacy-world',type=Path,required=True);a=ap.parse_args();P=a.inputs
xy=np.array(ET.parse(P/'1265-wfs.xml').find('.//{*}posList').text.split(),float).reshape(-1,2)[:-1];poly=Polygon(xy);c=np.array(poly.centroid.coords[0]);e=(xy[0]-xy[1]);e/=np.linalg.norm(e);s=np.array([e[1],-e[0]]);B=np.array([e,s]).T
local=Polygon((xy-c)@B);pts=np.array(local.exterior.coords)[:-1]
parts=[local]
for i,j in [(3,13),(6,11)]:
 p,q=pts[i],pts[j];u=(q-p)/np.linalg.norm(q-p);seg=LineString([p-u*30,q+u*30]);parts=[x for pp in parts for x in split(pp,seg).geoms if x.area>1e-8]
tiny=[p for p in parts if p.area<.02];parts=[p for p in parts if p.area>=.02]
for t in tiny:
 i=max(range(len(parts)),key=lambda i:parts[i].boundary.intersection(t.boundary).length)
 parts[i]=parts[i].union(t)
parts.sort(key=lambda x:x.centroid.y);assert len(parts)==3 and all(p.geom_type=='Polygon' and p.is_valid for p in parts)
assert unary_union(parts).symmetric_difference(local).area<1e-6
A=np.array(Image.open(P/'dmp.tif'));j,i=np.mgrid[:A.shape[0],:A.shape[1]];X=-467632+(i+.5)*.5;Y=-1118453-(j+.5)*.5
uv=(np.stack([X,Y],-1)-c)@B;u,v=uv[...,0],uv[...,1]
samples=[]
for part in parts:
 mask=contains_xy(part.buffer(-.25),u,v);samples.append(np.column_stack([u[mask],v[mask],A[mask]]))
N,C,S=samples
def gable(p,uv,v0):
 u,v=uv.T;dv=v-v0;ridge=p[0]+p[1]*dv;h=p[2]+p[3]*dv;du=u-ridge;return h-np.where(du<0,-du*p[4],du*p[5])
def hip(p,uv,v0):
 u,v=uv.T;dv=v-v0;ridge=p[0]+p[1]*dv;h=p[2]+p[3]*dv;du=u-ridge
 return np.minimum.reduce([h+p[4]*du,h-p[5]*du,h+p[8]*(v-p[6]),h+p[9]*(p[7]-v)])
nfit=least_squares(lambda p:gable(p,N[:,:2],-16)-N[:,2],[-.9,0,317.15,0,.7,.7],bounds=([-3,-.08,316,-.1,.2,.2],[1,.08,318,.1,1.3,1.3]),loss='soft_l1',f_scale=.18)
# Exclude DMP rim trees only with robust fit and retain their residual metrics.
sfit=least_squares(lambda p:hip(p,S[:,:2],8)-S[:,2],[.5,0,321.8,0,.8,.8,3.8,14.2,.7,.7],bounds=([-1.8,-.08,321,-.1,.2,.2,0.,10.,.15,.15],[2.5,.08,323,.1,1.4,1.4,7.,18.,1.4,1.4]),loss='soft_l1',f_scale=.20)
# A central low connector has a dominant horizontal cluster around 313.2 Bpv;
# keep native residuals for outliers; don't infer roof access.
ch=np.median(C[(C[:,2]>312.8)&(C[:,2]<313.6),2])
sg=least_squares(lambda p:gable(p,S[:,:2],8)-S[:,2],[.5,0,321.7,0,.8,.8],bounds=([-1.8,-.08,320.5,-.1,.2,.2],[2.5,.08,323,.1,1.4,1.4]),loss='soft_l1',f_scale=.20)
def metric(z,est):
 d=np.abs(z-est);return dict(samples=len(d),within20cm=int((d<=.2).sum()),within35cm=int((d<=.35).sum()),medianM=float(np.median(d)),p90M=float(np.percentile(d,90)),maxM=float(d.max()))
fits=dict(north=metric(N[:,2],gable(nfit.x,N[:,:2],-16)),connector=metric(C[:,2],np.full(len(C),ch)),south=metric(S[:,2],hip(sfit.x,S[:,:2],8)),alternateSouthGable=metric(S[:,2],gable(sg.x,S[:,:2],8)))
print('parts areas', [p.area for p in parts]);print('north',nfit.x,fits['north']);print('connector',ch,fits['connector']);print('south',sfit.x,fits['south'],'alternate',fits['alternateSouthGable'])
# Expand roof planes as h=a*u+b*v+c to exact linear partition via pairwise
# clipping; min determines the physically dominant roof. Ridge and seam are
# shared equal-height edges, not independent clipped fit planes.
def gableplanes(p,v0):
 r,rv,h,hv,l,rr=p;return np.array([[l,hv-l*rv,h-hv*v0-l*r+l*rv*v0],[-rr,hv+rr*rv,h-hv*v0+rr*r-rr*rv*v0]])
def hipplanes(p,v0):
 return np.vstack([gableplanes(p[:6],v0),[0,p[3]+p[8],p[2]-p[3]*v0-p[8]*p[6]],[0,p[3]-p[9],p[2]-p[3]*v0+p[9]*p[7]]])
planes=[gableplanes(nfit.x,-16),np.array([[0,0,ch]]),hipplanes(sfit.x,8)]
def halfplane(a,b,c):
 n=np.array([a,b]);l=np.linalg.norm(n)
 if l<1e-9:return Polygon([(-100,-100),(100,-100),(100,100),(-100,100)]) if c<=0 else Polygon()
 nc=n/l;on=-c*n/(l*l);t=np.array([-nc[1],nc[0]])
 return Polygon([on+t*100,on-t*100,on-t*100-nc*200,on+t*100-nc*200])
region=[]
for k,part in enumerate(parts):
 pp=planes[k]
 for i,pl in enumerate(pp):
  cell=part
  for j,other in enumerate(pp):
   if i!=j:cell=cell.intersection(halfplane(*(pl-other)))
  for piece in (list(cell.geoms) if cell.geom_type=='MultiPolygon' else [cell]):
   if piece.is_empty or piece.area<1e-6:continue
   assert piece.geom_type=='Polygon'
   region.append({'volume':['north','connector','south'][k],'planeIndex':i,'planeBpvUV':pl.tolist(),'ringUV':[list(p) for p in list(piece.exterior.coords)[:-1]],'areaM2':piece.area})
u_region=unary_union([Polygon(r['ringUV']) for r in region]);assert u_region.symmetric_difference(local).area<1e-4
legacy=json.loads(json.loads(a.legacy_world.read_text().split('JSON.parse(',1)[1].rsplit(')',1)[0]));old=np.array(next(b for b in legacy['buildings'] if b[0]=='BU.29274926')[2][0]);t=Transformer.from_crs(5514,4326,always_xy=True);lon,lat=t.transform(*xy.T);a,b,cmax,d=legacy['bounds']
def game(epsg):
 lon,lat=t.transform(*np.asarray(epsg).T);return np.column_stack([(lon-a)/(cmax-a)*legacy['width'],(d-lat)/(d-b)*legacy['depth']])
unshift=game(xy);offset=(old-unshift).mean(0);g=unshift+offset
residual=np.max(np.linalg.norm(old-g,axis=1));iou=Polygon(g).intersection(Polygon(old)).area/Polygon(g).union(Polygon(old)).area
print('legal area',poly.area,'game area',Polygon(g).area,'IoU',iou,'max residual',residual)
for r in region:
 coord=np.array(r['ringUV']);r['ringEPSG5514']=(coord@B.T+c).tolist();r['ringGameAbsolute']=(game(coord@B.T+c)+offset).tolist();r['vertexBpv']=(coord@np.asarray(r['planeBpvUV'][:2])+r['planeBpvUV'][2]).tolist()
print('roof regions',[(r['volume'],r['planeIndex'],round(r['areaM2'],3)) for r in region])
# DMR bilinear centroid
H=np.array(Image.open(P/'dmr.tif'));x=(c[0]+467632)/2-.5;y=(-1118452-c[1])/2-.5;ix,iy=int(np.floor(x)),int(np.floor(y));tx,ty=x-ix,y-iy;dmr=float((1-ty)*((1-tx)*H[iy,ix]+tx*H[iy,ix+1])+ty*((1-tx)*H[iy+1,ix]+tx*H[iy+1,ix+1]))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
report={'schema':1,'mapId':'BU.29274926','ruianSO':'20194561','cuzkId':'BU.2443503','scope':'Legal footprint and measured 2024 roof partition only. No unseen façade or structural/interior detail inferred. Approx roof geometry, not surveyed/as-built.','sources':{'legal':'https://services.cuzk.gov.cz/wfs/inspire-bu-wfs.asp','roof':'https://ags.cuzk.gov.cz/arcgis2/rest/services/dmp/ImageServer','ground':'https://ags.cuzk.gov.cz/arcgis2/rest/services/dmr5g/ImageServer','ortho':'https://ags.cuzk.gov.cz/arcgis1/rest/services/ORTOFOTO/MapServer','orthoOfficialSheet':'OSTR79','orthoYear':2024,'orthoUpdateDateField':'2024-04-29','roofOfficialLayerYear':2024,'roofNativeM':.5,'groundNativeM':2,'orthoNativeM':.125,'roofRawSHA256':sha(P/'dmp.tif'),'groundRawSHA256':sha(P/'dmr.tif'),'orthoRawSHA256':sha(P/'ortho.jpg')},'centerEPSG5514':c.tolist(),'basisUV':B.tolist(),'legalAreaEPSGM2':poly.area,'legalAreaGameM2':Polygon(g).area,'legalIoU':iou,'mapRegistrationOffsetM':offset.tolist(),'mapRegistrationMaxResidualM':float(residual),'legalRingEPSG5514':xy.tolist(),'legalRingGameAbsolute':g.tolist(),'centroidGameAbsolute':(game(c.reshape(1,2))+offset)[0].tolist(),'dmrBilinearBpv':dmr,'fits':fits,'regions':region,'volumeRingsUV':[np.array(p.exterior.coords)[:-1].tolist() for p in parts]}
(P/'1265-roofs.json').write_text(json.dumps(report,indent=2)+'\n')
im=Image.open(P/'ortho.jpg');d=ImageDraw.Draw(im);colors=['#e4ff18','#64ffcc','#ff924d','#ff2880','#b1a9ff','#48a9ff','#edc939']
for i,r in enumerate(region):
 xy=np.array(r['ringEPSG5514']);v=np.column_stack([(xy[:,0]+467632)*8,(-1118453-xy[:,1])*8]);d.line([tuple(x) for x in v]+[tuple(v[0])],fill=colors[i],width=2)
 m=v.mean(0);d.text(tuple(m),f"{r['volume'][0]}{r['planeIndex']}",fill=colors[i],stroke_width=1,stroke_fill='black')
im.save(P/'1265-partitions-ortho.png')
