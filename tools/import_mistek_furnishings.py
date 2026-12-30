"""Pack exact original HTML plaza furniture. Runtime positions use existing terrain."""
import argparse,pathlib,json,sys,hashlib,collections
import numpy as np
ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--capture',type=pathlib.Path,required=True);ap.add_argument('--project',type=pathlib.Path,required=True);a=ap.parse_args();r=a.capture;p=a.project;w=p/'world';sys.path.insert(0,str(p/'tools'));import pack;pack.out=w
sha=lambda b:hashlib.sha256(b).hexdigest()
raw=json.loads((r/'mistek-furnishings-capture.json').read_text());assert len(raw)==379 and sum(len(q['ix'])//3 for q in raw)==17546
by=collections.defaultdict(list);origin_records={}
for q in raw:
 x,y,z=q['origin'];key=(x,z)
 # registerLamp creates a separate glow globe 4.06m above the same lamp:
 # combine its original geometry with the corresponding fixture.
 by[key].append(q);origin_records[key]=min(y,origin_records.get(key,y))
assert len(by)==9
meta=[]
bench_angles=[.4,2.6,-1.1];lamp_angles=[.52,.54,.52,.46];bench=lamp=0
for serial,((x,z),records) in enumerate(by.items()):
 y=origin_records[(x,z)];name=records[0]['group']
 if 'kašna' in name:kind='fountain';radius=2.50
 elif 'Mariánský' in name:kind='column';radius=1.48
 elif len(records)==4:kind='bench';radius=0.;yaw=bench_angles[bench];bench+=1
 else:kind='lamp';radius=.245;yaw=lamp_angles[lamp];lamp+=1
 outid=f'mistek_prop_{serial:02}'
 groups=collections.defaultdict(list);material=[]
 for q in records:
  assert q['map'] is None
  point=np.asarray(q['p'],dtype=np.float64).reshape(-1,3)-[x,y,z]
  normal=np.asarray(q['n']).reshape(-1,3);uv=np.asarray(q['uv']).reshape(-1,2);ix=np.asarray(q['ix'],dtype=np.int32)
  col=np.broadcast_to(np.asarray(q['color'],dtype=float),point.shape).copy()
  if q['vc']:col*=np.asarray(q['vc']).reshape(-1,3)
  key=(q['transparent'],q['opacity'],q['roughness'],q['metallic'])
  groups[key].append((point,normal,col,uv,ix))
 parts=[]
 for key,rows in groups.items():
  values=[];indices=[];offset=0
  for point,normal,col,uv,ix in rows:
   values.append(np.column_stack([point,normal,col,uv]));indices.append(ix+offset);offset+=len(point)
  v,inv=np.unique(np.concatenate(values),axis=0,return_inverse=True);ix=inv[np.concatenate(indices)]
  parts.append((v[:,:3],v[:,3:6],v[:,6:9],v[:,9:11],ix,b''))
  alpha,opacity,rough,metal=key;material.append(dict(faces=len(ix)//3,vertices=len(v),transparent=alpha,opacity=opacity,roughness=rough,metallic=metal))
 pack.write(outid+'.fm',parts)
 meta.append(dict(id=outid,kind=kind,x=x-1110,z=z-1070,sourceY=y-41,radius=radius,yaw=yaw if kind=='bench' else 0.,materials=material,sha256=sha((w/(outid+'.fm')).read_bytes())))
assert bench==3 and lamp==4 and sum(m['faces'] for row in meta for m in row['materials'])==17546
runtime={'schema':1,'objects':meta}
(w/'mistek_props.fm').write_text(json.dumps(runtime,separators=(',',':')))
report=dict(runtime,legacyHTMLSHA256=sha((r/'Frydek-Mistek.html').read_bytes()),sourceMeshes=len(raw),sourceTriangles=17546,animatedInstancedDroplets='48 dynamic source particles excluded; original static water jets and pool preserved',kindCounts=dict(collections.Counter(m['kind'] for m in meta)),source='direct runtime extraction of mkFountain, mkMarian19, mkBench, mkOldLamp19 from original user HTML')
(p/'tools/mistek_props_qa.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
print(report['kindCounts'],sum(len(o['materials']) for o in meta),'surfaces')
