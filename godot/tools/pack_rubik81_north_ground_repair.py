"""Remove only 3 independently identified isolated obsolete deck ribbons
and 3 companion girder components at the north at-grade approach. Actual
underlying support verified at all 560 samples. Reproject only existing
CAD markings and local NPC route heights to actual physical support (491
ray pairs), no X/Z, route count/index, marking width or handoff changes.
All original packed source assets kept."""
from pathlib import Path
import numpy as np,struct,zlib,json,hashlib,sys
P=Path(__file__).resolve().parents[1];W=P/"world"
candidate=json.loads((P/"tools/rubik81_north_deck_candidate.json").read_text())
support=json.loads(Path(sys.argv[1]).read_text())
projection=json.loads(Path(sys.argv[2]).read_text())
data=json.loads((P/"tools/rubik81_projection_candidates.json").read_text())
assert support["checked"]==560 and not support["failures"] and support["maxDeltaM"]<.19
assert projection["checked"]==491 and not projection["failures"] and projection["maxUnderlyingDropM"]<.19
qmap={r["query"]:r for r in projection["rows"]}
def sha(b):return hashlib.sha256(b).hexdigest()
def load(name):
    b=(W/(name+".fm")).read_bytes();raw=zlib.decompress(b[8:]);q=0;f=[]
    assert struct.unpack_from("<I",b,4)[0]==1
    for j in range(6):
        n=struct.unpack_from("<I",raw,q)[0];q+=4;f.append(raw[q:q+n]);q+=n
    assert q==len(raw)
    return b,f
def store(name,f):
    raw=b"".join(struct.pack("<I",len(v))+v for v in f)
    b=struct.pack("<II",len(raw),1)+zlib.compress(raw,4);(W/(name+".fm")).write_bytes(b);return sha(b)
assets={}
for key,old,new in [("deck","rubik_adjusted_decks","rubik81_adjusted_decks"),("outer","rubik54_deck_outer","rubik81_deck_outer"),("girders","rubik_adjusted_girders","rubik81_adjusted_girders")]:
    b,f=load(old);meta=candidate[key];assert sha(b)==meta["sourceSHA256"]
    ix=np.frombuffer(f[4],"<i4").reshape(-1,3)
    keep=np.ones(len(ix),bool);keep[meta["selectedIndices"]]=False
    assert int((~keep).sum())==meta["selectedTriangles"]
    f[4]=ix[keep].astype("<i4").tobytes()
    # all vertices, normals, colors, UVs and texture bytes kept verbatim;
    # outside selected components all triangle indices kept in original order.
    assets[key]={"source":old+".fm","sourceSHA256":sha(b),"output":new+".fm","outputSHA256":store(new,f),"removedTriangles":int((~keep).sum()),"unchangedTriangles":int(keep.sum()),"unchangedOtherFields":True}
b,f=load("rubik50_cad_paint");assert sha(b)==data["files"]["rubik50_cad_paint"]["sha256"]
v=np.frombuffer(f[0],"<f4").reshape(-1,3).copy();oldv=v.copy();n=np.frombuffer(f[1],"<f4").reshape(-1,3).copy();oldn=n.copy();ix=np.frombuffer(f[4],"<i4").reshape(-1,3)
paint=[r for r in data["rows"] if r["kind"]=="paint"];changed=np.zeros(len(v),bool);deltas=[]
for r in paint:
    i=r["index"];assert np.array_equal(v[i],np.array(r["xyz"],"<f4"))
    z=qmap[r["query"]];assert np.linalg.norm(np.array(z["xz"])-v[i,[0,2]])<.00015
    target=z["underY"]+.028
    deltas.append(float(v[i,1])-target);v[i,1]=target;changed[i]=True
assert np.array_equal(v[:,[0,2]],oldv[:,[0,2]]) and np.array_equal(v[~changed],oldv[~changed])
affected=changed[ix].any(axis=1);assert affected.sum()==359
for t in ix[affected]:
    ov=oldv[t];nv=v[t]
    oc=np.cross(ov[1]-ov[0],ov[2]-ov[0]);nc=np.cross(nv[1]-nv[0],nv[2]-nv[0])
    length=np.linalg.norm(nc)
    if length>1e-10:
        sign=1 if np.dot(oc,oldn[t].mean(axis=0))>=0 else -1
        n[t]=nc*sign/length
assert np.array_equal(n[~changed],oldn[~changed])
f[0]=v.astype("<f4").tobytes();f[1]=n.astype("<f4").tobytes()
assets["paint"]={"source":"rubik50_cad_paint.fm","sourceSHA256":sha(b),"output":"rubik81_cad_paint.fm","outputSHA256":store("rubik81_cad_paint",f),"changedVertices":int(changed.sum()),"affectedTriangles":int(affected.sum()),"unchangedTriangles":int((~affected).sum()),"maxDownwardM":max(deltas),"maxUpwardM":-min(deltas),"exactXZ":True,"indicesColorsUVUnchanged":True}
def routes(name):
    b=(W/(name+".fm")).read_bytes();i=0;out=[]
    while i<len(b):
        count=struct.unpack_from("<I",b,i)[0];i+=4
        out.append(np.frombuffer(b,dtype="<f4",count=count*3,offset=i).reshape(-1,3).copy());i+=count*12
    return b,out
b,rs=routes("rubik59_traffic");assert sha(b)==data["files"]["rubik59_traffic"]["sha256"]
old=[a.copy() for a in rs];legacy=routes("traffic")[1]
routes_changed={};deltas=[]
for r in data["rows"]:
    if r["kind"]!="rubik59_traffic":continue
    a=rs[r["route"]];i=r["index"];assert np.array_equal(a[i],np.array(r["xyz"],"<f4"))
    z=qmap[r["query"]];assert np.linalg.norm(np.array(z["xz"])-a[i,[0,2]])<.00015
    target=z["underY"]+.024;deltas.append(float(a[i,1])-target);a[i,1]=target
    routes_changed.setdefault(r["route"],[]).append(i)
for a,o in zip(rs,old):
    assert a.shape==o.shape and np.array_equal(a[:,[0,2]],o[:,[0,2]])
# Existing handoff boundaries, stop index metadata, endpoints unchanged.
meta=json.loads((P/"tools/rubik59_handoff_candidates.json").read_text())
for i,r in enumerate(meta["routes"]):
    h=r["handoff"];j=h["openAt"];k=h["legacyAt"]
    assert np.array_equal(rs[i][j-1:j+3],legacy[h["legacyRoute"]][(k+np.arange(-1,3))%len(legacy[h["legacyRoute"]])])
    assert np.array_equal(rs[i][[0,-1]],old[i][[0,-1]])
packed=b"".join(struct.pack("<I",len(a))+a.astype("<f4").tobytes() for a in rs)
(W/"rubik81_traffic.fm").write_bytes(packed)
assets["traffic"]={"source":"rubik59_traffic.fm","sourceSHA256":sha(b),"output":"rubik81_traffic.fm","outputSHA256":sha(packed),"routes":len(rs),"points":sum(len(a) for a in rs),"changedPoints":sum(len(l) for l in routes_changed.values()),"changedRouteIndices":sorted(routes_changed),"maxDownwardM":max(deltas),"maxUpwardM":-min(deltas),"exactXZ":True,"pointCountsUnchanged":True,"handoffsExact":14,"originalStopIndicesUnchanged":True}
doc={"source":"Three isolated erroneous north generic deck and girder components outside M7 slab; 560 actual independent underlying support pairs, 491 actual projection pairs, no missing support; original source packed files unchanged.","support":{"checked":560,"maxDropM":support["maxDeltaM"],"minDropM":support["minDeltaM"],"oldDeckHits":support["oldDeckHits"]},"projection":{"checked":491,"maxDropM":projection["maxUnderlyingDropM"]},"assets":assets}
(P/"tools/rubik81_north_ground_repair_qa.json").write_text(json.dumps(doc,indent=2)+"\n")
print(json.dumps(doc,indent=2))
