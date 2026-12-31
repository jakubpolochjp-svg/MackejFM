"""Find existing paint and population samples influenced by three isolated
north at-grade generic deck ribbons. All X/Z and route indices preserved.
Outputs candidates for actual ray queries, not new runtime assets."""
from pathlib import Path
import numpy as np,struct,zlib,json,hashlib
P=Path(__file__).resolve().parents[1]
candidate=json.loads((P/"tools/rubik81_north_deck_candidate.json").read_text())
support=json.loads(Path(__import__("sys").argv[1]).read_text())
assert support["checked"]==560 and not support["failures"] and support["maxDeltaM"]<.19
tri=np.array(candidate["probeTriangles"])[:,:,[0,2]]
lo=tri.min(axis=(0,1));hi=tri.max(axis=(0,1))
def near(points,margin):
    selected=np.zeros(len(points),bool)
    ids=np.flatnonzero(((points>=lo-margin)&(points<=hi+margin)).all(axis=1))
    p=points[ids];result=np.zeros(len(p),bool)
    for t in tri:
        sub=np.flatnonzero(((p>=t.min(axis=0)-margin)&(p<=t.max(axis=0)+margin)).all(axis=1))
        if not len(sub):continue
        pp=p[sub];m=np.column_stack([t[1]-t[0],t[2]-t[0]])
        if abs(np.linalg.det(m))>1e-10:
            u=(pp-t[0])@np.linalg.inv(m).T
            result[sub]|=((u>=-1e-7).all(axis=1)&(u.sum(axis=1)<=1.0000001))
        for a,b in zip(t,np.roll(t,-1,axis=0)):
            v=b-a;den=np.dot(v,v)
            if den<1e-10:continue
            u=np.clip((pp-a)@v/den,0.,1.)
            result[sub]|=(np.linalg.norm(pp-(a+u[:,None]*v),axis=1)<=margin)
    selected[ids]=result
    return selected
def mesh(name):
    b=(P/"world"/(name+".fm")).read_bytes();r=zlib.decompress(b[8:]);q=0;f=[]
    for j in range(6):
        n=struct.unpack_from("<I",r,q)[0];q+=4;f.append(r[q:q+n]);q+=n
    return b,f,np.frombuffer(f[0],"<f4").reshape(-1,3),np.frombuffer(f[4],"<i4").reshape(-1,3)
def routes(name):
    b=(P/"world"/(name+".fm")).read_bytes();i=0;out=[]
    while i<len(b):
        n=struct.unpack_from("<I",b,i)[0];i+=4
        out.append(np.frombuffer(b,dtype="<f4",count=3*n,offset=i).reshape(-1,3))
        i+=n*12
    return b,out
paint,f,v,ix=mesh("rubik50_cad_paint")
t=v[ix];mask=near(v[:,[0,2]],.25)
touched=mask[ix].any(axis=1)
# Also check center and edge midpoint in case a single triangle spans an
# existing boundary, even if its three vertices are just outside.
for pts in [t.mean(axis=1),.5*(t[:,0]+t[:,1]),.5*(t[:,1]+t[:,2]),.5*(t[:,0]+t[:,2])]:
    touched|=near(pts[:,[0,2]],.25)
vertices=np.unique(ix[touched].reshape(-1))
assert len(vertices)>0
rows=[]
for i in vertices:
    rows.append({"kind":"paint","index":int(i),"xyz":v[i].tolist()})
files={"rubik50_cad_paint":{"sha256":hashlib.sha256(paint).hexdigest(),"vertices":len(v),"triangles":len(ix),"selectedVertices":len(vertices),"selectedTriangles":int(touched.sum())}}
for name in ["traffic","rubik59_traffic","footpaths","rubik57_walk_lanes"]:
    b,rs=routes(name);count=0
    for route,a in enumerate(rs):
        ids=np.flatnonzero(near(a[:,[0,2]],.25)&(a[:,1]>-18.)&(a[:,1]<-12.))
        for i in ids:
            rows.append({"kind":name,"route":route,"index":int(i),"xyz":a[i].tolist()})
        count+=len(ids)
    files[name]={"sha256":hashlib.sha256(b).hexdigest(),"routes":len(rs),"points":sum(len(r) for r in rs),"selectedPoints":count}
# Each X/Z point gets a single physical query; precise raw coordinates
# are kept, not rounded or moved. When original y differs at the same XZ,
# all entries use the measured common underlying upper road surface.
keys={};pts=[]
for row in rows:
    a=row["xyz"];key=(a[0],a[2]);i=keys.get(key)
    if i is None:
        i=len(pts);keys[key]=i;pts.append({"xz":[a[0],a[2]],"expectedY":a[1]})
    row["query"]=i
doc={"source":"Only existing paint triangles and NPC/pedestrian route points within 0.25 m of exact removed isolated north deck components. Preserve X/Z and all indices, and measure underlying y before making any change.","files":files,"queries":pts,"rows":rows}
(P/"tools/rubik81_projection_candidates.json").write_text(json.dumps(doc,separators=(",",":"))+"\n")
print(files,"unique physical queries",len(pts),"rows",len(rows))
