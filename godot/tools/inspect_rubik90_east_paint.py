"""Identify only the exact existing edge marking polygon187, no other paint."""
import json,numpy as np,zlib,struct,hashlib
from shapely import Polygon,box,union_all
from pathlib import Path
P=Path(__file__).resolve().parents[1]
D=json.load(open(P/'tools/rubik50_cad_evidence.json'));e=json.load(open(P/'tools/rubik49_user_evidence.json'));m=np.array(e['orthoGrid']['gameToEPSG5514']);frame=json.load(open(P/'tools/rubik63_west_transition_profiles.json'));O=np.array(frame['originXZ']);A=np.array(frame['axis']);N=np.array(frame['normal'])
def loc(w):q=np.array(w)-O;return np.stack([q@A,q@N],-1)
def ll(p):return loc((np.array(p)-m[2])@np.linalg.inv(m[:2]))
r=D['polygons'][187];p=Polygon(ll(r['ring']),[ll(h) for h in r['holes']]).buffer(0);focus=p.intersection(box(19,-12,42,-8))
b=(P/'world/rubik81_cad_paint.fm').read_bytes();raw=zlib.decompress(b[8:]);off=0;f=[]
for k in range(6):
 l=struct.unpack_from('<I',raw,off)[0];off+=4;f.append(raw[off:off+l]);off+=l
v=np.frombuffer(f[0],'<f4').reshape(-1,3);ix=np.frombuffer(f[4],'<i4').reshape(-1,3);t=v[ix];xy=loc(t[:,:,[0,2]])
pieces=[];selected=[]
for i,x in enumerate(xy):
 if t[i,:,1].mean()<-17.4 or t[i,:,1].mean()>-16.5:continue
 poly=Polygon(x);q=poly.intersection(focus)
 if q.area>1e-8:pieces.append(q);selected.append(i)
u=union_all(pieces);ids=np.unique(ix[selected])
report={'source':'Exact existing CAD polygon187 only, local eastern approach. Original polygon coverage retained; candidate coordinates for actual physical ray check.','sourceSHA256':hashlib.sha256(b).hexdigest(),'polygon':187,'areaM2':focus.area,'existingAreaM2':u.area,'triangleIndices':selected,'vertices':[{'index':int(i),'xyz':v[i].tolist()} for i in ids]}
(P/'tools/rubik90_east_paint_candidates.json').write_text(json.dumps(report,separators=(',',':'))+'\n')
print('candidate',len(ids),'vertices',len(selected),'triangles')
