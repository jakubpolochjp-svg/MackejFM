"""Numerical prep only for 5 unmodeled Zátiší legal objects. Facades need dated sources."""
import json,numpy as np,math
from pathlib import Path
from pyproj.transformer import TransformerGroup
from pyproj import Geod
import rasterio
from shapely import Polygon,Point,STRtree
from scipy.optimize import least_squares
I=json.load(open('inventory-zatisi-dale.json'));g=Geod(ellps='WGS84');tr=next(t for t in TransformerGroup(5514,4326,always_xy=True).transformers if '(1)' in t.description)
p=Path('../../../next-source');world=json.loads(json.loads((p/'fm-data/world.js').read_text().split('JSON.parse(',1)[1].rsplit(')',1)[0]));w,s,e,n=world['bounds']
def xy(lon,lat):return [(lon-w)*world['width']/(e-w),(n-lat)*world['depth']/(n-s)]
outer=json.loads(json.loads((p/'fm-data/outer.js').read_text().split('JSON.parse(',1)[1].rsplit(')',1)[0]));items=[('OB.'+str(b[5]),list(zip([i/10 for i in b[0][::2]],[i/10 for i in b[0][1::2]]))) for b in outer['b']]
polys=[Polygon(a[1]).buffer(0) for a in items];tree=STRtree(polys);used={v['id'] for f in ('tools/square-import-registry.json','tools/city-stream-registry.json') for v in json.load(open(p/f))['models'].values()}|{v['id'] for v in json.load(open(p/'tools/staged-map-plan.json'))['models']}
M=json.load(open('map-preflight.json'));results={}
with rasterio.open('gis/dmp.tif') as ds,rasterio.open('gis/dmr.tif') as dm:
 a=ds.read(1);b=dm.read(1);t=ds.transform;assert t.a==.5 and t.e==-.5
 for cp in [3536,3804,1785,3630,3610]:
  q=I[str(cp)];r=np.array(q['epsg5514']);pg=Polygon(r);pivot=q['pivot'];rr=np.array(q['enu']);ee=np.diff(rr,axis=0);u=ee[np.argmax(np.linalg.norm(ee,axis=1))];u=u/np.linalg.norm(u);u=np.array([u[1],-u[0]]) if abs(u[1])>abs(u[0]) else u;u=u if u[0]>0 else -u;v=np.array([-u[1],u[0]]);axes=np.stack([u,v],axis=1);uvR=rr@axes
  x0,y0,x1,y1=pg.bounds;is0,js0=~t*(x0,y1);is1,js1=~t*(x1,y0);samples=[]
  for j in range(max(0,int(js0)-1),min(a.shape[0],int(js1)+2)):
   for i in range(max(0,int(is0)-1),min(a.shape[1],int(is1)+2)):
    x,y=t*(i+.5,j+.5)
    if pg.contains(Point(x,y)):
     az,_,r0=g.inv(*pivot,*tr.transform(x,y));samples.append([r0*math.sin(math.radians(az)),r0*math.cos(math.radians(az)),float(a[j,i]),float(b[j,i])])
  S=np.array(samples); assert len(S)==q['n'],(cp,len(S),q['n'])
  d=Path(str(cp));d.mkdir(exist_ok=True);(d/f'inventura{cp}.json').write_text(json.dumps({str(cp):q},indent=2));(d/'sampleQA.json').write_text(json.dumps(samples));(d/'axes-rotated.json').write_text(json.dumps(dict(cp=cp,so=q['so'],u=u.tolist(),v=v.tolist(),ring=uvR.tolist(),origin=[0,0],area=q['area'],terrain_pivot=q['terrain_pivot']),indent=2))
  pg=Polygon([xy(*v) for v in q['wgs84']]);cand=[]
  for idx in tree.query(pg):
   z=polys[idx];inter=pg.intersection(z).area
   if inter>0:cand.append((inter/(pg.area+z.area-inter),items[idx][0]))
  cand.sort(reverse=True);iou,id=cand[0];M[str(cp)]=dict(status='new' if iou>.85 and id not in used and (len(cand)==1 or cand[1][0]<.75) else 'review',id=id,iou=round(iou,5));results[cp]={'pivot':pivot,'Bpv':q['terrain_pivot'],'nativeSamples':len(S),'map':M[str(cp)]};print(cp,results[cp])
  # Initial roof envelope candidates in both axes; choose only after facade evidence.
  uv=S[:,:2]@axes;T=np.c_[uv,np.ones(len(uv))];z=S[:,2];peak=np.quantile(z,.95);fits=[]
  for name,k in [('mono',[[0,0,peak]]),('gableX',[[.5,0,peak],[-.5,0,peak]]),('gableY',[[0,.5,peak],[0,-.5,peak]]),('hip',[[.5,0,peak],[-.5,0,peak],[0,.5,peak],[0,-.5,peak]])]:
   init=np.array(k);p0=least_squares(lambda aa:(T@aa.reshape(-1,3).T).min(axis=1)-z,init.ravel(),loss='soft_l1',f_scale=.12,max_nfev=250).x.reshape(-1,3);q0=np.quantile(abs((T@p0.T).min(axis=1)-z),[.5,.9,1]);fits.append(dict(type=name,planes=p0.tolist(),P50=float(q0[0]),P90=float(q0[1]),max=float(q0[2])))
  (d/'roof-preliminary-candidates.json').write_text(json.dumps(dict(candidateOnly=True,ring=uvR[:-1].tolist(),models=fits),indent=2))
Path('map-preflight-next-east.json').write_text(json.dumps({str(k):M[str(k)] for k in results},indent=2));Path('next-east-summary.json').write_text(json.dumps(results,indent=2))
