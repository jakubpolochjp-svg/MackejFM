import os,json,numpy as np,math
from xml.etree import ElementTree as E
from pyproj.transformer import TransformerGroup
from pyproj import Geod
from osgeo import ogr,gdal
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
gdal.UseExceptions()
xx=E.parse('gis/wfs.xml')
tr=next(t for t in TransformerGroup(5514,4326,always_xy=True).transformers if '(1)' in t.description);geo=Geod(ellps='WGS84')
dmp=gdal.Open('gis/dmp.tif');g=dmp.GetGeoTransform();a=dmp.ReadAsArray();b=gdal.Open('gis/dmr.tif').ReadAsArray();assert g[1]==.5 and g[5]==-.5
ids={1777:(20197039,'BU.368808','20433051'),3620:(50884859,'BU.1783022','40577295'),3938:(148274145,'BU.4322329','86316117'),130:(20242191,'BU.2427013','20478305'),131:(20242204,'BU.2399975','20478313'),147:(20242361,'BU.2399972','20478470'),3676:(51843269,'BU.844086','41496434'),132:(20242212,'BU.1816949','20478321')}
def poly(rr):
 p=ogr.Geometry(ogr.wkbPolygon);l=ogr.Geometry(ogr.wkbLinearRing)
 for q in rr:l.AddPoint_2D(*q)
 p.AddGeometry(l);assert p.IsValid();return p
P={}
for cp,(so,bu,am) in ids.items():
 node=next(x for x in xx.findall('.//{*}Building') if x.findtext('.//{*}localId')==bu)
 rr=np.array(node.findtext('.//{*}posList').split(),float).reshape(-1,2);P[cp]=rr
g0=np.array(poly(next(iter(P.values()))).Centroid().GetPoint()[:2]);gp=tr.transform(*g0)
def groupenu(q):
 az,_,r=geo.inv(*gp,*tr.transform(*q));return np.array([r*math.sin(math.radians(az)),r*math.cos(math.radians(az))])
u=np.array([1.,0.]);u/=np.linalg.norm(u);v=np.array([-u[1],u[0]]);axes=np.stack([u,v],axis=1)
fields={}
plt.figure(figsize=(14,7))
for cp,(so,bu,am) in ids.items():
 rr=P[cp];p=poly(rr);c=np.array(p.Centroid().GetPoint()[:2]);pivot=list(tr.transform(*c))
 def enu(q):
  az,_,r=geo.inv(*pivot,*tr.transform(*q));return [r*math.sin(math.radians(az)),r*math.cos(math.radians(az))]
 def pick(q,A=b):
  x=int((q[0]-g[0])/.5);y=int((g[3]-q[1])/.5);return float(A[y,x])
 e=p.GetEnvelope()
 if e[0]<g[0] or e[1]>=g[0]+a.shape[1]*.5 or e[3]>g[3] or e[2]<=g[3]-a.shape[0]*.5:print('outside',cp);continue
 ring=np.array([enu(q)for q in rr]);uvR=ring@axes;S=[]
 for J in range(max(0,int((g[3]-e[3])/.5)-1),min(a.shape[0],int((g[3]-e[2])/.5)+2)):
  for I in range(max(0,int((e[0]-g[0])/.5)-1),min(a.shape[1],int((e[1]-g[0])/.5)+2)):
   q=np.array([g[0]+(I+.5)*.5,g[3]-(J+.5)*.5]);pt=ogr.Geometry(ogr.wkbPoint);pt.AddPoint_2D(*q)
   if p.Contains(pt):S.append([I,J,*enu(q),float(a[J,I]),float(b[J,I])])
 S=np.array(S);uvS=S[:,2:4]@axes;Z=S[:,4];anchor=pick(c)
 f=dict(so=so,am=am,bu=bu,pivot=pivot,area=p.GetArea(),epsg5514=rr.tolist(),enu=ring.tolist(),wgs84=[tr.transform(*r)for r in rr],terrain_vertices=[pick(r)for r in rr],terrain_pivot=anchor,dmpQuantiles=np.quantile(Z,[.1,.5,.9,1]).tolist(),n=len(S))
 q=dict(u=u.tolist(),v=v.tolist(),ring=uvR.tolist(),so=so,cp=cp,group=groupenu(c).tolist(),origin=[0,0],area=p.GetArea(),terrain_pivot=anchor)
 os.makedirs(str(cp),exist_ok=True)
 json.dump({str(cp):f},open(f'{cp}/inventura{cp}.json','w'),indent=2);json.dump(S[:,2:6].tolist(),open(f'{cp}/sampleQA.json','w'));json.dump(q,open(f'{cp}/axes.json','w'))
 print(cp,pivot,round(anchor,3),len(S),np.quantile(Z,[.1,.5,.9,1]),p.GetArea())
 print('UV ring',[(i,x.round(3).tolist())for i,x in enumerate(uvR[:-1])])
 off=groupenu(c)@axes;plt.scatter(*(uvS+off).T,c=Z,s=15,cmap='turbo',vmin=320,vmax=365);plt.plot(*(uvR+off).T,c='black');plt.text(*off,str(cp),color='white',ha='center')
 fields[str(cp)]=f
plt.colorbar();plt.axis('equal');plt.grid();plt.savefig('dmp-check-horni-north-2.png',dpi=130);plt.close()
json.dump(fields,open('inventory-horni-north-2.json','w'),indent=2)
