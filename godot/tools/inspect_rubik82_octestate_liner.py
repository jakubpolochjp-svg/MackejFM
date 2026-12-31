"""Measure original game Octestate interior roof liner against exact
existing outer paint/glass in both original LOD meshes. No exterior
geometry creation. Rigidly constrain the local inset to the three original
liner roof stations bracketing the actual visible rear roof defect."""
from pathlib import Path
import numpy as np,struct,zlib,json,hashlib
from scipy.optimize import linprog
P=Path(__file__).resolve().parents[1]
def load(name):
    b=(P/"world"/(name+".fm")).read_bytes();r=zlib.decompress(b[8:]);q=0;f=[]
    for j in range(6):
        n=struct.unpack_from("<I",r,q)[0];q+=4;f.append(r[q:q+n]);q+=n
    v=np.frombuffer(f[0],"<f4").reshape(-1,3)
    rgb=np.frombuffer(f[2],np.uint8).reshape(-1,4)
    uv=np.frombuffer(f[3],"<f4").reshape(-1,2)
    ix=np.frombuffer(f[4],"<i4").reshape(-1,3)
    lin=(rgb[:,:3]==[17,21,24]).all(axis=1)&(uv==0).all(axis=1)
    return b,v,rgb,uv,ix,lin
xs=np.arange(-.578,.5781,.01);zs=np.arange(.9,1.9001,.01)
shape=(len(zs),len(xs));stations=np.array([.16,1.5,2.12])
stats={};solutions={}
for name in ["fleet_octestate","fleet_octestate_near"]:
    A=[];R=[]
    b,v,rgb,uv,ix,lin=load(name);t=v[ix];mask=lin[ix].all(axis=1)
    ext=np.full(shape,-np.inf);ins=np.full(shape,-np.inf);exttype=np.zeros(shape,int)
    assert lin.sum()==32 and mask.sum()==60
    for i,tri in enumerate(t):
        if tri[:,1].max()<1.2:continue
        p2=tri[:,[0,2]];m=np.column_stack([p2[1]-p2[0],p2[2]-p2[0]])
        if abs(np.linalg.det(m))<1e-10:continue
        a=np.flatnonzero((xs>=p2[:,0].min())&(xs<=p2[:,0].max()));bb=np.flatnonzero((zs>=p2[:,1].min())&(zs<=p2[:,1].max()))
        if not len(a) or not len(bb):continue
        X,Z=np.meshgrid(xs[a],zs[bb]);u=(np.stack([X,Z],-1)-p2[0])@np.linalg.inv(m).T
        hit=(u>=-1e-6).all(axis=-1)&(u.sum(axis=-1)<=1.000001);yy=tri[0,1]+u@(tri[1:,1]-tri[0,1])
        dst=ins if mask[i] else ext;old=dst[np.ix_(bb,a)];take=hit&(yy>old);old[take]=yy[take];dst[np.ix_(bb,a)]=old
        if not mask[i]:
            # Body paint or blue glass, not black trim/tyre/liner.
            typ=1 if uv[ix[i],0].mean()>.8 else 2 if rgb[ix[i],2].mean()>rgb[ix[i],0].mean()+5 else 3
            o=exttype[np.ix_(bb,a)];o[take]=typ;exttype[np.ix_(bb,a)]=o
    valid=np.isfinite(ins)&np.isfinite(ext)&(ext>1.25)&((exttype==1)|(exttype==2))
    delta=np.zeros(shape);delta[valid]=ins[valid]-ext[valid]
    # Do not infer missing shell from distant undersides or absent mesh.
    valid&=(delta<.12)
    hit=valid&(delta>-.008)
    stats[name]={"sourceSHA256":hashlib.sha256(b).hexdigest(),"validPairs":int(valid.sum()),"actualIntrusionPairs":int((valid&(delta>0)).sum()),"maxMeasuredIntrusionM":float(delta[valid].max()),"constraints":int(hit.sum()),"linerVertices":int(lin.sum()),"linerFaces":int(mask.sum())}
    for j,i in zip(*np.where(hit)):
        z=zs[j];k=np.searchsorted(stations,z)-1;w=(z-stations[k])/(stations[k+1]-stations[k]);coeff=np.zeros(3);coeff[k]=1-w;coeff[k+1]=w
        A.append(coeff);R.append(float(delta[j,i]+.008))
    A=np.array(A);R=np.array(R)
    r=linprog(c=np.ones(3),A_ub=-A,b_ub=-R,bounds=[(0,.12)]*3,method="highs")
    assert r.success,r.message
    # Nearest millimetre upward and small margin for floating-point raster.
    drops=np.ceil(r.x*1000)/1000+.002
    assert np.max(drops)<.13 and np.min(A@drops-R)>=0.
    solutions[name]={"insetM":drops.tolist(),"maximumRequiredM":float(max(R)),"minimumConstraintMarginM":float(np.min(A@drops-R))}
doc={"source":"Exact original game fleet paint/glass triangle raster vs its independently generated interior liner; 1cm local rear cabin roof projected samples across both near/far original meshes. Do not copy or reconstruct any exterior geometry. All outside and non-liner faces remain exact.","regionXZ":[-.578,.9,.578,1.9],"sampleSpacingM":.01,"minimumExteriorClearanceM":.008,"stationZ":stations.tolist(),"solutions":solutions,"models":stats}
(P/"tools/rubik82_octestate_liner_study.json").write_text(json.dumps(doc,indent=2)+"\n")
print(json.dumps(doc,indent=2))
