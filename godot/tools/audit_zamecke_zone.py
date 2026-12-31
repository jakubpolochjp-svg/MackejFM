import json,re,pathlib,collections,argparse,hashlib
from shapely.geometry import Polygon,Point
from shapely.ops import unary_union
ap=argparse.ArgumentParser(description='Audit exact map-owner coverage of the Zamecke square/castle+250m zone');ap.add_argument('--legacy-dir',type=pathlib.Path,required=True);ap.add_argument('--project',type=pathlib.Path,required=True);ap.add_argument('--public-index',type=pathlib.Path,required=True);ap.add_argument('--output',type=pathlib.Path,required=True);a=ap.parse_args();base=a.legacy_dir;project=a.project
world=project/'world'
data=json.loads(json.loads((base/'fm-data/world.js').read_text().split('JSON.parse(',1)[1].rsplit(')',1)[0]))
html=(base/'Frydek-Mistek.html').read_text();m=re.search(r'\bsquare:(\[\[1075\.4,1046\].*?\]\])',html);assert m
square=Polygon(json.loads(m.group(1)))
rows={b[0]:b for b in data['buildings']}
polys={k:Polygon(b[2][0],b[2][1:]).buffer(0) for k,b in rows.items()}
castle=polys['BU.29274925'];zone=unary_union([square,castle]).buffer(250)
houses=json.load(open(world/'houses.fm'));neighborhood=json.load(open(world/'neighborhood.fm'))
active={r[0]:r for r in houses+neighborhood}
measured={}
if (world/'zamecke_measured_shells.fm').exists():
 measured={}
 for v in json.load(open(world/'zamecke_measured_shells.fm'))['blocks'].values():
  measured[v['id']]=v
  for extra in v.get('completeBlockRows',[]):measured[extra['id']]=extra
 for k,row in measured.items():
  assert k not in active and (world/(row['mesh']+'.fm')).exists()
  assert hashlib.sha256((world/(row['mesh']+'.fm')).read_bytes()).hexdigest()==row['meshSHA256']

registry=json.load(open(world/'detail.fm'));registry.update(json.load(open(world/'new_lod.fm')))
assert set(active)==set(registry)
public=json.load(open(a.public_index));pub_map=collections.defaultdict(list)
for p in public:
 for k in [p['mapId']]+p.get('fallbackIds',[]):pub_map[k].append(p)
out=[]
for k,poly in polys.items():
 if poly.is_empty or not zone.intersects(poly):continue
 b=rows[k];r=active.get(k);source=pub_map[k]
 actual=(world/('model_'+k+'.fm' if k.startswith('AUX.') else k+'.fm')).exists()
 out.append(dict(id=k,label=b[1],display=r[1] if r else None,distanceM=round(poly.distance(square),2),distanceFromCastleOrSquareM=round(poly.distance(unary_union([square,castle])),2),areaM2=round(poly.area,2),height=b[3],center=[round(poly.centroid.x-1110,3),round(poly.centroid.y-1070,3)],active=bool(r),asset=bool(actual),activeSourceId=r[6] if r and len(r)>6 else None,publicModels=[dict(modelId=x['modelId'],address=x['address'],gate=x.get('releaseGate'),path=x['path'],sha=x['sha256']) for x in source]))
for r in out:
 if r['id'] in measured:
  r['measuredShell']=measured[r['id']]['status']
out.sort(key=lambda r:(r['distanceFromCastleOrSquareM'],r['id']))
c=collections.Counter()
for r in out:
 c['total']+=1
 if r['active'] and r['asset']:c['detailed']+=1
 else:
  c['fallback']+=1
  if r.get('measuredShell'):c['measured_shell_pending_facade']+=1
  if r['publicModels']:c['fallback_public']+=1
  if r['areaM2']>=30:c['substantial_fallback']+=1
summary=dict(sourceHTMLSHA256=hashlib.sha256((base/'Frydek-Mistek.html').read_bytes()).hexdigest(),worldSHA256=hashlib.sha256((base/'fm-data/world.js').read_bytes()).hexdigest(),publicIndexSHA256=hashlib.sha256(a.public_index.read_bytes()).hexdigest(),publicIndexCount=len(public),scope='union of original exposed square outline and castle legal footprint buffered 250m; intersecting map owners, not arbitrary centroids',squareAreaM2=square.area,zoneAreaM2=zone.area,squarePolygon=json.loads(m.group(1)),castleId='BU.29274925',count=dict(c),records=out)
a.output.write_text(json.dumps(summary,ensure_ascii=False,indent=2))
print(c)
for r in out:
 if not r['active']:
  print(r['id'],r['label'],r['areaM2'],'distance',r['distanceFromCastleOrSquareM'],'public:',[(x['modelId'],x['gate']) for x in r['publicModels']])
