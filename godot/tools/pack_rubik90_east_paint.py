"""Reproject only the exact existing edge stripe 187 onto independent
actual measured upper support. No change to plan, width or other paint."""
from pathlib import Path
import numpy as np,json,zlib,struct,hashlib,sys
P=Path(__file__).resolve().parents[1];W=P/'world'
C=json.loads((P/'tools/rubik90_east_paint_candidates.json').read_text());rawp=Path(sys.argv[1]);R=json.loads(rawp.read_text())
orig=W/'rubik81_cad_paint.fm';b=orig.read_bytes();assert hashlib.sha256(b).hexdigest()==C['sourceSHA256'];raw=zlib.decompress(b[8:]);off=0;f=[]
for k in range(6):
 l=struct.unpack_from('<I',raw,off)[0];off+=4;f.append(raw[off:off+l]);off+=l
assert off==len(raw)
v=np.frombuffer(f[0],'<f4').reshape(-1,3).copy();oldv=v.copy();n=np.frombuffer(f[1],'<f4').reshape(-1,3).copy();oldn=n.copy();ix=np.frombuffer(f[4],'<i4').reshape(-1,3)
changed=np.zeros(len(v),bool);offsets=[];deltas=[];stable=0;pin=0
for r in R:
 i=int(r['index']);assert np.array_equal(v[i],np.array(r['xyz'],'<f4'))
 if r['floorY'] is None:
  ns=r['neighbors10mm'];assert len(ns)==8 and all(q[3]>.95 and q[4]=='RubikLegacyPlate' for q in ns)
  floor=np.mean([q[2] for q in ns]);assert max(z[2] for z in ns)-min(z[2] for z in ns)<.001;pin+=1
 else:
  assert r['normalY']>.85;floor=r['floorY']
 offset=float(v[i,1])-floor;offsets.append(offset)
 if offset>=.031:stable+=1;continue
 target=floor+.032;deltas.append(target-float(v[i,1]));v[i,1]=target;changed[i]=True
assert max(deltas)<.06
affected=changed[ix].any(axis=1)
assert set(np.where(affected)[0]).issubset(C['triangleIndices'])
for t in ix[affected]:
 ov=oldv[t];nv=v[t];oc=np.cross(ov[1]-ov[0],ov[2]-ov[0]);nc=np.cross(nv[1]-nv[0],nv[2]-nv[0]);length=np.linalg.norm(nc)
 if length>1e-10:
  sign=1 if np.dot(oc,oldn[t].mean(axis=0))>=0 else -1
  n[t]=nc*sign/length
assert np.array_equal(v[:,[0,2]],oldv[:,[0,2]]) and np.array_equal(v[~changed],oldv[~changed])
f[0]=v.astype('<f4').tobytes();f[1]=n.astype('<f4').tobytes();raw=b''.join(struct.pack('<I',len(x))+x for x in f)
out=W/'rubik90_east_cad_paint.fm';out.write_bytes(struct.pack('<II',len(raw),1)+zlib.compress(raw,4))
report={'source':'Exact CAD polygon187 only; actual physical rays at every original vertex, only upward adjustment to 32mm above support when previously lower. Four duplicate vertices at two original numerical ray edges independently verified by eight 1cm neighbors each. Preserve all original x/z, indices, colors, UVs and texture; other paint unchanged.','sourceSHA256':hashlib.sha256(b).hexdigest(),'outputSHA256':hashlib.sha256(out.read_bytes()).hexdigest(),'probeSHA256':hashlib.sha256(rawp.read_bytes()).hexdigest(),'polygon':187,'qualifiedVertices':len(R),'numericalEdgeVertices':pin,'oldMinOffsetM':min(offsets),'oldMaxOffsetM':max(offsets),'oldBelowFloor':int(sum(x<0 for x in offsets)),'changedVertices':int(changed.sum()),'affectedTriangles':int(affected.sum()),'unchangedTriangles':int((~affected).sum()),'maxLiftM':max(deltas),'originalXZUnchanged':True}
(P/'tools/rubik90_east_paint_qa.json').write_text(json.dumps(report,indent=2)+'\n');print(report)
