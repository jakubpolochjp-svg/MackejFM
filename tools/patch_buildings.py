"""Pack source-owned OSM/outer footprints in south14, not verified detailed models.
No new geometry outside the existing public map. Reject duplicate IDs, malformed
rings, partial boundary footprints and any ambiguous area overlap; report holds.
"""
import argparse, hashlib, json
from pathlib import Path
from collections import Counter

SOUTH_RECT=(51600,31020,61840,38700) # default legacy exact source decimetres
ORIGIN=(11100,10700)
def digest(b):return hashlib.sha256(b).hexdigest()
def area2(p):return sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(p,p[1:]+p[:1]))
def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def between(a,b,c):
    return min(a[0],b[0])<=c[0]<=max(a[0],b[0]) and min(a[1],b[1])<=c[1]<=max(a[1],b[1])
def intersects(a,b,c,d):
    x,y,u,v=cross(a,b,c),cross(a,b,d),cross(c,d,a),cross(c,d,b)
    if x==0 and between(a,b,c) or y==0 and between(a,b,d) or u==0 and between(c,d,a) or v==0 and between(c,d,b):return True
    return (x>0)!=(y>0) and (u>0)!=(v>0)
def clean(flat):
    p=list(zip(flat[::2],flat[1::2]))
    if len(p)>1 and p[0]==p[-1]:p.pop()
    p=[v for i,v in enumerate(p) if v!=p[i-1]]
    # Remove strictly collinear intermediate vertices (same boundary).
    changed=True
    while changed and len(p)>3:
        changed=False
        for i,b in enumerate(p):
            a,c=p[i-1],p[(i+1)%len(p)]
            if cross(a,b,c)==0 and between(a,c,b):
                p.pop(i);changed=True;break
    if len(p)<3 or len(set(p))!=len(p) or area2(p)==0:return None
    n=len(p)
    for i in range(n):
        for j in range(i+2,n):
            if i==0 and j==n-1:continue
            if intersects(p[i],p[(i+1)%n],p[j],p[(j+1)%n]):return None
    if area2(p)<0:p.reverse()
    return p
def run(source,world,out):
    raw=Path(source).read_bytes(); data=json.loads(json.loads(raw.decode().split('JSON.parse(')[1].split(');')[0]))
    world=Path(world); out=Path(out)
    hm=json.loads((out.parent/'height/manifest.json').read_text())
    assert hm['sourceSHA256']==digest(raw)
    rect=tuple(round(v*10) for v in hm['rect'])
    assert len(rect)==4 and rect[0]<rect[2] and rect[1]<rect[3]
    existing={i for name in ['blocks','suburbs'] for _,ids in json.loads((world/(name+'.fm')).read_text()) for i in ids}
    existing|={row[0] for name in ['houses','neighborhood'] for row in json.loads((world/(name+'.fm')).read_text())}
    for other in (world/'patches').glob('*/buildings/footprints.json'):
        doc=json.loads(other.read_text())
        if tuple(round(v*10) for v in doc['rect'])!=rect:
            existing.update(row[0] for row in doc['rows'])
    rows=[];holds={};seen=set();centroid_count=0;old_owned=0
    for flat,h,flag,palette,name,ref in data['b']:
        if len(flat)<6:continue
        n=len(flat)//2;cx=sum(flat[::2])/n;cz=sum(flat[1::2])/n
        if not (rect[0]<=cx<=rect[2] and rect[1]<=cz<=rect[3]):continue
        centroid_count+=1
        ident='OB.'+str(ref)
        if ident in seen:raise ValueError('duplicate source ID '+ident)
        seen.add(ident)
        if ident in existing:holds[ident]='existing map owner';old_owned+=1;continue
        if min(flat[::2])<rect[0] or max(flat[::2])>rect[2] or min(flat[1::2])<rect[1] or max(flat[1::2])>rect[3]:
            holds[ident]='crosses terrain boundary';continue
        p=clean(flat)
        if p is None:holds[ident]='invalid polygon';continue
        if not 26<=h<=720:holds[ident]='missing or implausible source height';continue
        rows.append([ident, h, [int(v) for a,b in p for v in (a,b)]])
    # The runtime performs an exact-area triangulation and rejects interior
    # overlaps via Geometry2D before attaching any collision or drawing.
    doc={'schema':1,'sourceSHA256':digest(raw),'rect':[v/10 for v in rect],'units':'decimetres','centroidCandidates':centroid_count,'existingOwners':old_owned,'held':holds,'rows':rows}
    out.mkdir(parents=True,exist_ok=True)
    payload=json.dumps(doc,ensure_ascii=False,separators=(',',':')).encode()
    (out/'footprints.json').write_bytes(payload)
    (out/'manifest.json').write_text(json.dumps({'schema':1,'sourceSHA256':digest(raw),'rect':doc['rect'],'sha256':digest(payload),'count':len(rows),'held':holds},indent=2)+'\n')
    print('candidate',centroid_count,'packed',len(rows),'holds',Counter(holds.values()),'bytes',len(payload),'height dm',min(r[1] for r in rows),max(r[1] for r in rows))
    return doc
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--source',required=True);p.add_argument('--world',required=True);p.add_argument('--out',required=True)
    a=p.parse_args();run(a.source,a.world,a.out)
