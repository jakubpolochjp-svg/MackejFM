"""Pack exact original public-exterior HTML overlays, not new building proxies."""
import argparse,pathlib,json,sys,hashlib,collections,base64
import numpy as np
ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--capture',type=pathlib.Path,required=True);ap.add_argument('--project',type=pathlib.Path,required=True);a=ap.parse_args();r=a.capture;p=a.project;w=p/'world';sys.path.insert(0,str(p/'tools'));import pack;pack.out=w
sha=lambda b:hashlib.sha256(b).hexdigest()
raw=json.loads((r/'csob-capture.json').read_text());assert len(raw)==87 and sum(len(q['ix'])//3 for q in raw)==984
clusters=collections.defaultdict(list)
for q in raw:
 v=np.array(q['p']).reshape(-1,3)
 clusters['frydek' if v[:,0].mean()>1000 else 'mistek'].append(q)
meta=[]
for where,rows in clusters.items():
 allp=np.concatenate([np.asarray(q['p']).reshape(-1,3)-[1110,41,1070] for q in rows])
 anchor=(allp.min(0)+allp.max(0))/2;anchor[1]=allp.min(0)[1]
 groups=collections.defaultdict(list)
 for q in rows:
  point=np.asarray(q['p']).reshape(-1,3)-[1110,41,1070]-anchor
  normal=np.asarray(q['n']).reshape(-1,3);uv=np.asarray(q['uv']).reshape(-1,2);ix=np.asarray(q['ix'],dtype=np.int32)
  col=np.broadcast_to(np.asarray(q['color'],dtype=float),point.shape).copy()
  if q['vc']:col*=np.asarray(q['vc']).reshape(-1,3)
  tex=base64.b64decode(q['map'].split(',',1)[1]) if q['map'] else b''
  if tex:uv[:,1]=1-uv[:,1]
  key=(q['transparent'],q['opacity'],q['roughness'],q['metallic'],tex)
  groups[key].append((point,normal,col,uv,ix))
 parts=[];materials=[]
 for key,rs in groups.items():
  values=[];indices=[];offset=0
  for v,n,c,uv,ix in rs:values.append(np.column_stack([v,n,c,uv]));indices.append(ix+offset);offset+=len(v)
  v,inv=np.unique(np.concatenate(values),axis=0,return_inverse=True);ix=inv[np.concatenate(indices)]
  alpha,opacity,rough,metal,tex=key
  parts.append((v[:,:3],v[:,3:6],v[:,6:9],v[:,9:11],ix,tex))
  materials.append(dict(faces=len(ix)//3,vertices=len(v),transparent=alpha,opacity=opacity,roughness=rough,metallic=metal,textured=bool(tex),textureSHA256=sha(tex) if tex else None))
 ident='html_csob_'+where
 pack.write(ident+'.fm',parts)
 meta.append(dict(id=ident,anchor=anchor.tolist(),sourceMeshes=len(rows),sourceFaces=sum(len(q['ix'])//3 for q in rows),materials=materials,sha256=sha((w/(ident+'.fm')).read_bytes()),owner='BU.31929359' if where=='frydek' else 'OB.47487156'))
report=dict(schema=1,objects=meta,legacyHTMLSHA256=sha((r/'Frydek-Mistek.html').read_bytes()),source='direct mkCsob() public exterior only; no interior, existing source geometry and canvas logos')
(w/'html_csob_meta.fm').write_text(json.dumps(report,separators=(',',':'),ensure_ascii=False))
(p/'tools/csob_html_qa.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
print([(o['id'],o['sourceMeshes'],o['sourceFaces'],len(o['materials'])) for o in meta])
