"""Inset only the original independently generated Octestate interior
liner roof cap, both actual LODs, using measured existing outer shell
clearance. Original exterior/paint/glass triangles, color/UV/index and
collision dimensions unchanged. No recreated vehicle shell."""
from pathlib import Path
import numpy as np,struct,zlib,json,hashlib
P=Path(__file__).resolve().parents[1];W=P/"world"
study=json.loads((P/"tools/rubik82_octestate_liner_study.json").read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
def load(path):
    b=path.read_bytes();r=zlib.decompress(b[8:]);q=0;f=[]
    for j in range(6):
        n=struct.unpack_from("<I",r,q)[0];q+=4;f.append(r[q:q+n]);q+=n
    assert q==len(r) and struct.unpack_from("<I",b,4)[0]==1
    return b,f
def pack(f):
    r=b"".join(struct.pack("<I",len(v))+v for v in f)
    return struct.pack("<II",len(r),1)+zlib.compress(r,4)
def ray(v,ix,rgb,uv,x,y):
    # Same actual diagnostic camera that produced the observed dark patch.
    eye=np.array([3.2,5.6,4.0]);target=np.array([0.,.8,0.]);d=target-eye;d/=np.linalg.norm(d)
    right=np.cross(d,[0,1,0]);right/=np.linalg.norm(right);up=np.cross(right,d)
    orig=eye+right*((x+.5-400)*5.8/720)+up*((360-y-.5)*5.8/720)
    t=v[ix];a=t[:,0];e1=t[:,1]-a;e2=t[:,2]-a;p=np.cross(d,e2);det=(e1*p).sum(axis=1);valid=abs(det)>1e-10
    inv=np.divide(1.,det,out=np.zeros_like(det),where=valid);tv=orig-a;u=(tv*p).sum(axis=1)*inv;q=np.cross(tv,e1);w=(q*d).sum(axis=1)*inv;dist=(e2*q).sum(axis=1)*inv
    valid&=(u>=-1e-6)&(w>=-1e-6)&(u+w<=1.000001)&(dist>0)
    ids=np.flatnonzero(valid)
    assert len(ids)
    i=int(ids[dist[ids].argmin()])
    color=rgb[ix[i],:3].mean(axis=0).tolist();mat="liner" if color==[17.,21.,24.] else "paint" if uv[ix[i],0].mean()>.8 else "original_other"
    return {"triangle":i,"mat":mat,"rgb":color,"hit":(orig+d*dist[i]).tolist()}
out={}
for name,sol in study["solutions"].items():
    b,f=load(W/(name+".fm"));assert sha(b)==study["models"][name]["sourceSHA256"]
    v=np.frombuffer(f[0],"<f4").reshape(-1,3).copy();oldv=v.copy()
    n=np.frombuffer(f[1],"<f4").reshape(-1,3).copy();oldn=n.copy()
    rgb=np.frombuffer(f[2],np.uint8).reshape(-1,4);uv=np.frombuffer(f[3],"<f4").reshape(-1,2);ix=np.frombuffer(f[4],"<i4").reshape(-1,3)
    liner=(rgb[:,:3]==[17,21,24]).all(axis=1)&(uv==0).all(axis=1);faces=liner[ix].all(axis=1)
    assert liner.sum()==32 and faces.sum()==60
    selected=np.zeros(len(v),bool);rows=[]
    for z,drop in zip(study["stationZ"],sol["insetM"]):
        ids=np.flatnonzero(liner&(np.abs(v[:,2]-z)<1e-5)&(v[:,1]>1.0))
        assert len(ids)==2
        for i in ids:
            old=float(v[i,1]);v[i,1]-=drop;selected[i]=True
            rows.append({"vertex":int(i),"xyzBefore":oldv[i].tolist(),"xyzAfter":v[i].tolist(),"insetM":float(old-v[i,1])})
    assert selected.sum()==6 and np.array_equal(v[~selected],oldv[~selected]) and np.array_equal(v[:,[0,2]],oldv[:,[0,2]])
    # Rebuild normals only on liner vertices from existing triangle
    # orientation. No exterior normals or topology touched.
    accum=np.zeros_like(v,dtype=float)
    for t in ix[faces]:
        ot=oldv[t];nt=v[t]
        oc=np.cross(ot[1]-ot[0],ot[2]-ot[0]);nc=np.cross(nt[1]-nt[0],nt[2]-nt[0])
        direction=1. if np.dot(oc,oldn[t].mean(axis=0))>=0 else -1.
        for i in t:accum[i]+=nc*direction
    n[liner]=accum[liner]/np.maximum(1e-9,np.linalg.norm(accum[liner],axis=1,keepdims=True))
    assert np.array_equal(n[~liner],oldn[~liner])
    rays=[]
    if name.endswith("_near"):
        for x,y in [(325,423),(327,422),(328,425),(323,425),(326,435),(283,400)]:
            old=ray(oldv,ix,rgb,uv,x,y);new=ray(v,ix,rgb,uv,x,y)
            if (x,y)==(283,400):assert old["triangle"]==new["triangle"] and old["mat"]=="original_other"
            else:assert old["mat"]=="liner" and new["mat"]=="paint",(x,y,old,new)
            rays.append({"pixel":[x,y],"before":old,"after":new})
    f[0]=v.astype("<f4").tobytes();f[1]=n.astype("<f4").tobytes()
    packed=pack(f);outname="rubik82_"+name+".fm";(W/outname).write_bytes(packed)
    out[name]={"source":name+".fm","sourceSHA256":sha(b),"output":outname,"outputSHA256":sha(packed),"changedInteriorPositions":int(selected.sum()),"linerVerticesNormalsOnly":int(liner.sum()),"unchangedExteriorVertices":len(v)-32,"unchangedAllTriangles":len(ix),"changedStationPositions":rows,"actualCameraPixelRayGeometry":rays}
doc={"source":"Only six original interior liner upper vertices per Octestate LOD inset beneath pre-existing exterior shell. Source geometry, all exterior positions/normals, all triangle indices/colors/UV unchanged. Actual camera rays show five formerly exposed liner pixels now hit the original paint triangles; original separate dark antenna left intact.","models":out}
(P/"tools/rubik82_octestate_liner_repair.json").write_text(json.dumps(doc,indent=2)+"\n")
print({k:{a:b for a,b in v.items() if a not in ["changedStationPositions","actualCameraPixelRayGeometry"]} for k,v in out.items()})
print("Actual camera ray classifications",[(r["pixel"],r["before"]["mat"],r["after"]["mat"]) for r in out["fleet_octestate_near"]["actualCameraPixelRayGeometry"]])
