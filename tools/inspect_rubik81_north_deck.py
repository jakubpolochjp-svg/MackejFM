"""Find three disconnected original generic road ribbons and companion
girder components physically observed as a raised internal edge in the
north at-grade approach. This is a conservative candidate audit; no
mesh or physics is changed by this script."""
from pathlib import Path
import numpy as np,struct,zlib,json,hashlib,collections
P=Path(__file__).resolve().parents[1]
def load(name):
    b=(P/"world"/(name+".fm")).read_bytes();raw=zlib.decompress(b[8:]);q=0;f=[]
    assert struct.unpack_from("<I",b,4)[0]==1
    for j in range(6):
        n=struct.unpack_from("<I",raw,q)[0];q+=4;f.append(raw[q:q+n]);q+=n
    assert q==len(raw)
    v=np.frombuffer(f[0],"<f4").reshape(-1,3)
    ix=np.frombuffer(f[4],"<i4").reshape(-1,3)
    return b,f,v,ix
def components(v,ix):
    vertices=np.rint(v*10000).astype(int);p=list(range(len(ix)));owners={}
    def find(a):
        while a!=p[a]:p[a]=p[p[a]];a=p[a]
        return a
    def union(a,b):
        a,b=find(a),find(b)
        if a!=b:p[b]=a
    for i,inds in enumerate(ix):
        for j in inds:
            key=tuple(vertices[j]);old=owners.get(key)
            if old is not None:union(i,old)
            else:owners[key]=i
    comps=collections.defaultdict(list)
    for i in range(len(ix)):comps[find(i)].append(i)
    return comps,find
ref=json.loads((P/"tools/rubik49_user_evidence.json").read_text());m=np.array(ref["orthoGrid"]["gameToEPSG5514"]);c=json.loads((P/"tools/rubik50_cad_evidence.json").read_text());inv=np.linalg.inv(m[:2]);a,b=[(np.array(c["polygons"][i]["ring"])-m[2])@inv for i in [13,45]]
def inter(poly,z):
    p,q=poly[:-1],poly[1:];ok=(np.minimum(p[:,1],q[:,1])<=z)&(np.maximum(p[:,1],q[:,1])>z)
    p,q=p[ok],q[ok]
    return np.sort(p[:,0]+(q[:,0]-p[:,0])*(z-p[:,1])/(q[:,1]-p[:,1]))
def bounds_clearance(v):
    ds=[]
    for x,y,z in v:
        l,r=inter(a,z),inter(b,z);assert len(l)>=2 and len(r)>=2,(x,y,z)
        ds.append(min(x-l.min(),r.max()-x))
    return float(np.min(ds))
def choose(name):
    data,f,v,ix=load(name);t=v[ix]
    selected=np.flatnonzero((t[:,:,0].min(axis=1)<532)&(t[:,:,0].max(axis=1)>500)&(t[:,:,2].min(axis=1)<260)&(t[:,:,2].max(axis=1)>232)&(t[:,:,1].mean(axis=1)>-18))
    comps,find=components(v,ix);roots=set(find(i) for i in selected);assert len(roots)==3
    assert sorted(selected.tolist())==sorted(i for r in roots for i in comps[r]),"No partial component removal"
    cs=[]
    for r in sorted(roots):
        tri=t[comps[r]]
        cs.append({"triangles":len(tri),"bounds":[tri.min(axis=(0,1)).tolist(),tri.max(axis=(0,1)).tolist()]})
    sel=t[selected]
    return {"sourceSHA256":hashlib.sha256(data).hexdigest(),"totalOriginal":len(ix),"selectedIndices":selected.tolist(),"selectedTriangles":len(sel),"components":cs,"minCADOuterMarkingClearanceM":bounds_clearance(sel.reshape(-1,3)),"selectedPlanAreaM2":float(np.abs(np.cross(sel[:,1]-sel[:,0],sel[:,2]-sel[:,0])[:,1]).sum()/2)},sel
deck,tri=choose("rubik_adjusted_decks");outer,otr=choose("rubik54_deck_outer");girders,gtri=choose("rubik_adjusted_girders")
def key(t):return tuple(sorted(tuple(v) for v in np.rint(t*100000).astype(np.int64)))
assert sorted(map(key,tri))==sorted(map(key,otr))
assert deck["selectedTriangles"]==outer["selectedTriangles"]==140 and girders["selectedTriangles"]==316
# Entire northern generic ribbon is outside the actual C401.02 M7 slab.
slab=np.array(c["slab"]["ringGameXZ"])
assert tri[:,:,2].max()<slab[:,1].min()-15.
# Probe all 140 triangles at four interior locations, no extrapolated faces.
doc={"source":"Existing actual north generic raised internal ribbon and visible companion girder, three isolated components each; exact current CAD outer edges and true slab separation. Candidate only until actual underlying support test succeeds.","publicC401SHA256":c["sources"]["C401.02SHA256"],"deck":deck,"outer":outer,"girders":girders,"deckAndOuterSameTriangles":True,"nearestSlabZGapM":float(slab[:,1].min()-tri[:,:,2].max()),"probeTriangles":tri.tolist()}
(P/"tools/rubik81_north_deck_candidate.json").write_text(json.dumps(doc,indent=2)+"\n")
print({k:v for k,v in doc.items() if k not in ["probeTriangles","deck","outer","girders"]})
for k in ["deck","outer","girders"]:
    print(k,{a:b for a,b in doc[k].items() if a!="selectedIndices"})
