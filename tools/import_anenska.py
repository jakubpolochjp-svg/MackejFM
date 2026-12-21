import json,struct,base64,sys,pathlib,collections
import numpy as np
from shapely.geometry import Polygon,shape
from shapely.ops import unary_union,transform
root=pathlib.Path(__file__).resolve().parents[1]; src=root/'panelaky-anenska'
def load(n):return json.loads(json.loads((root/'fm-data'/f'{n}.js').read_text().split('JSON.parse(',1)[1].rsplit(')',1)[0]))
w,o=load('world'),load('outer'); r=json.loads((root/'fm-data/riviera.js').read_text().split('=',1)[1].rstrip(';\n')); oldn=len(r['models']); lon,lat,_,north=w['bounds']; sx=w['width']/(w['bounds'][2]-lon); sz=w['depth']/(north-lat)
def xy(a,b):return ((a-lon)*sx,(north-b)*sz)
def poly(rings):return Polygon(rings[0],rings[1:]).buffer(0)
def enc(a,d):return base64.b64encode(np.asarray(a,dtype=d).tobytes()).decode()
features=json.loads((src/'pudorysy-a-pivoty.geojson').read_text())['features']; meta=json.loads((src/'umisteni.json').read_text())['modely']; polys={}; models=[]
for m in meta:
 fs=[f for f in features if f['properties'].get('modelId')==m['modelId'] and f['geometry']['type']=='Polygon']; ps=[transform(xy,shape(f['geometry'])) for f in fs]; u=unary_union(ps).buffer(0); polys[m['modelId']]=u
 rings=[[[list(p) for p in v.exterior.coords[:-1]]]+[[list(p) for p in h.coords[:-1]] for h in v.interiors] for v in ([u] if u.geom_type=='Polygon' else u.geoms)]
 b=(src/m['model']).read_bytes(); n=struct.unpack_from('<I',b,12)[0]; j=json.loads(b[20:20+n]); raw=b[28+n:]; pp=[]; nn=[]; cc=[]; ii=[]; off=0
 def acc(i):
  a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; dt={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']]; k={'VEC3':3,'SCALAR':1}[a['type']]; assert 'byteStride' not in v; return np.frombuffer(raw,dt,a['count']*k,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
 for node in j['nodes']:
  assert not(set(node)&{'matrix','translation','rotation','scale','children'})
  for p in j['meshes'][node['mesh']]['primitives']:
   assert p.get('mode',4)==4; a=acc(p['attributes']['POSITION']); normal=acc(p['attributes']['NORMAL']); idx=acc(p['indices']).ravel().astype('uint32'); assert idx.max()<len(a); col=j['materials'][p['material']]['pbrMetallicRoughness']['baseColorFactor'][:3]; pp.append(a); nn.append(normal); cc.append(np.tile(col,(len(a),1))); ii.append(idx+off); off+=len(a)
 p=np.concatenate(pp); n=np.concatenate(nn); c=np.concatenate(cc); i=np.concatenate(ii); x,z=xy(*m['pivotWgs84']); assert np.isfinite(p).all(); assert abs(p[:,1].max()-m['nejvyssiBodNadPivotem_m'])<2,(m['model'],p[:,1].max(),m['nejvyssiBodNadPivotem_m']); models.append(dict(name=m['model'],x=x,z=z,h=float(p[:,1].max()),rings=rings,p=enc(p,'<f4'),n=enc(n,'<f4'),c=enc(c,'<f4'),i=enc(i,'<u4'),old=[],ids=[a['ruianId'] for a in m['ruianCasti']]))
removedW=[]; removedO=[]; partial=[]
for typ, rows in [('world',w['buildings']),('outer',o['b'])]:
 for row in rows:
  if typ=='world': id=row[0]; p=poly(row[2])
  else: id=row[5]; p=Polygon(np.array(row[0]).reshape(-1,2)/10).buffer(0) if len(row[0])>=6 else Polygon()
  if not p.area:continue
  for m,u in zip(models,polys.values()):
   if not p.intersects(u):continue
   frac=p.intersection(u).area/p.area
   if frac>=.8:
    (removedW if typ=='world' else removedO).append(id); m['old'].append(id); break
   elif frac>.12:partial.append((typ,id,m['name'],round(frac,2)))
print('matches',[(m['name'],m['old']) for m in models]); print('partial',partial); print('counts',len(removedW),len(removedO),sum(len(base64.b64decode(m['i']))//12 for m in models));
(root/'fm-data/anenska.js').write_text('window.FM_DATA.anenska='+json.dumps(dict(models=models,remove=removedO,removeWorld=removedW),separators=(',',':'))+';\n')
(root/'IMPORT_ANENSKA.txt').write_text(f'21 bloků, 34 RÚIAN, 62 adres. Odstraněné původní objekty: základní mapa {len(removedW)}, rozšířená mapa {len(removedO)}.\nČástečné překryvy ponechány: {partial}\n'+ '\n'.join(str((m['name'],m['old'])) for m in models)+'\n')
