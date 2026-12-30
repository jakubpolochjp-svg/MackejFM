"""Audit baked Godot extent against existing repo outer.js, no new data.
Coordinates are the source's planar metric coordinates, not WGS84. Boundary
rings lack labels in outer.js; avoid treating them as independently verified
municipal boundaries. Polygon area is planar, footprints use centroids, and
line lengths are clipped segment-by-segment. No geometry is regenerated.
"""
import argparse, json, math, hashlib
from pathlib import Path
import numpy as np

RECT=(40.,-738.,6440.,3102.)
ORIGIN=(40.,30.)
TILE=(128.,96.)

def area(p):
    p=np.asarray(p,dtype=float)
    if len(p)<3:return 0.
    return abs(np.sum(p[:,0]*np.roll(p[:,1],-1)-p[:,1]*np.roll(p[:,0],-1)))*.5

def clip_polygon(poly,rect):
    p=[np.array(v,dtype=float) for v in poly]
    for axis,value,sign in [(0,rect[0],1),(1,rect[1],1),(0,rect[2],-1),(1,rect[3],-1)]:
        q=[]
        if not p:break
        a=p[-1]
        da=sign*(a[axis]-value)
        for b in p:
            db=sign*(b[axis]-value)
            if (da>=0)!=(db>=0):
                q.append(a+(b-a)*da/(da-db))
            if db>=0:q.append(b)
            a,da=b,db
        p=q
    return p

def contains(poly,points):
    inside=np.zeros(len(points),dtype=bool)
    x,y=points.T
    for a,b in zip(poly,np.roll(poly,-1,axis=0)):
        if abs(b[1]-a[1])<1e-12:continue
        cross=(a[1]>y)!=(b[1]>y)
        xpos=a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1])
        inside^=cross&(x<xpos)
    return inside

def segment_length(a,b,rect):
    """Length inside an axis-aligned rectangle using parametric clipping."""
    d=b-a;lo=0.;hi=1.
    for i in range(2):
        if abs(d[i])<1e-12:
            if a[i]<rect[i] or a[i]>rect[i+2]:return 0.
            continue
        t0=(rect[i]-a[i])/d[i];t1=(rect[i+2]-a[i])/d[i]
        lo=max(lo,min(t0,t1));hi=min(hi,max(t0,t1))
        if hi<=lo:return 0.
    return float(np.linalg.norm(d))*(hi-lo)

def line_metrics(lines,rect):
    total=inside=0.
    for line in lines:
        for a,b in zip(line,line[1:]):
            total+=float(np.linalg.norm(b-a))
            inside+=segment_length(a,b,rect)
    return {'sourceKm':round(total/1000,3),'currentKm':round(inside/1000,3),'outsideKm':round((total-inside)/1000,3)}

def in_rect(points,rect):
    return np.all((points>=np.array(rect[:2]))&(points<=np.array(rect[2:])),axis=1)

def snap(bounds,pad=96.):
    return [ORIGIN[i%2]+(math.floor((v-pad-ORIGIN[i])/TILE[i]) if i<2 else math.ceil((v+pad-ORIGIN[i-2])/TILE[i-2]))*TILE[i%2] for i,v in enumerate(bounds)]

def run(source):
    raw=Path(source).read_bytes()
    text=raw.decode()
    data=json.loads(json.loads(text.split('JSON.parse(')[1].split(');')[0]))
    centers=np.array([np.array(row[0]).reshape(-1,2).mean(axis=0)/10. for row in data['b'] if len(row[0])>=6])
    current=in_rect(centers,RECT)
    rings=[]
    all_pts=[]
    for i,row in enumerate(data['bd']):
        poly=np.array(row).reshape(-1,2)/10.
        assert np.allclose(poly[0],poly[-1])
        a=area(poly)
        inside_a=area(clip_polygon(poly,RECT))
        m=contains(poly,centers)
        bounds=[*poly.min(axis=0),*poly.max(axis=0)]
        rings.append({'ring':i,'bounds':bounds,'sourceAreaKm2':round(a/1e6,4),'currentAreaKm2':round(inside_a/1e6,4),'currentAreaPct':round(100*inside_a/a,2),'footprintCentroids':int(m.sum()),'currentCentroids':int((m&current).sum())})
        all_pts.append(poly)
    points=np.concatenate(all_pts)
    want=snap([*points.min(axis=0),*points.max(axis=0)])
    return {'sourceSHA256':hashlib.sha256(raw).hexdigest(),'sourceBox':data['box'],'sourceTerrainGrid':[data['gc'],data['gr']],'currentRect':RECT,'currentAreaKm2':24.576,'outerFootprintCentroids':{'total':len(centers),'current':int(current.sum()),'outside':int((~current).sum())},'unlabelledBoundaryRings':rings,'outerRoadLines':line_metrics([np.array(r[4],dtype=float) for r in data['r']],RECT),'outerRailLines':line_metrics([np.array(r[1],dtype=float).reshape(-1,2)/10 for r in data['rl']],RECT),'outerWaterLines':line_metrics([np.array(r[1],dtype=float).reshape(-1,2)/10 for r in data['l']],RECT),'targetBoundingRectWith96mPadOnTileGrid':want,'targetRectAreaKm2':round((want[2]-want[0])*(want[3]-want[1])/1e6,3),'targetRectInsideSourceBox':bool(want[0]>=data['box'][0] and want[1]>=data['box'][1] and want[2]<=data['box'][2] and want[3]<=data['box'][3])}
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('source',nargs='?',default=Path(__file__).resolve().parents[2]/'fm-data'/'outer.js')
    a=parser.parse_args()
    print(json.dumps(run(a.source),ensure_ascii=False,indent=2))
