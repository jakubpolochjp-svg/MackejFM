"""Combine existing outer and inner map footprints for a patch with both
sources. Preserve centimetre coordinates and give the inner map owner
priority on conflicting source representations; no footprint invention.
"""
import argparse,json,math
from pathlib import Path
from patch_buildings import run as outer_run,clean,digest
def run(source,world_source,world,out):
    out=Path(out);world=Path(world)
    doc=outer_run(source,world,out)
    raw=Path(world_source).read_bytes()
    sm=json.loads((out.parent/'surface/manifest.json').read_text())
    assert sm['worldSourceSHA256']==digest(raw)
    inner=json.loads(json.loads(raw.decode().split('JSON.parse(')[1].split(');')[0]))
    rect=tuple(round(v*100) for v in doc['rect'])
    existing={i for name in ['blocks','suburbs'] for _,ids in json.loads((world/(name+'.fm')).read_text()) for i in ids}
    existing|={row[0] for name in ['houses','neighborhood'] for row in json.loads((world/(name+'.fm')).read_text())}
    for path in (world/'patches').glob('*/buildings/footprints.json'):
        other=json.loads(path.read_text())
        if tuple(round(v*100) for v in other['rect'])==rect:continue
        existing.update(row[0] for row in other['rows'])
    seen=set(doc['held'])|{r[0] for r in doc['rows']}
    outer_count=doc['centroidCandidates']
    doc['rows']=[[id,h,[v*10 for v in flat]] for id,h,flat in doc['rows']]
    boundary=[]
    inner_count=0;added=0
    for id,name,rings,base,top,flag in inner['buildings']:
        if not rings or len(rings[0])<3:continue
        flat=[]
        for x,z in rings[0]:
            xi=round(x*100);zi=round(z*100)
            assert abs(x*100-xi)<1e-4 and abs(z*100-zi)<1e-4
            flat.extend([xi,zi])
        n=len(flat)//2;cx=sum(flat[::2])/n;cz=sum(flat[1::2])/n
        touches=not (max(flat[::2])<rect[0] or min(flat[::2])>rect[2] or max(flat[1::2])<rect[1] or min(flat[1::2])>rect[3])
        inside=rect[0]<=cx<=rect[2] and rect[1]<=cz<=rect[3]
        p=clean(flat)
        if touches and p is not None and (not inside or id in existing or min(flat[::2])<rect[0] or max(flat[::2])>rect[2] or min(flat[1::2])<rect[1] or max(flat[1::2])>rect[3]):
            # Prevent a new outer fallback volume overlapping a clipped
            # or already owned inner building at the patch boundary.
            boundary.append([id,[v for a,b in p for v in (a,b)]])
        if not inside:continue
        inner_count+=1
        if id in seen:raise ValueError(id)
        seen.add(id)
        if id in existing:
            doc['held'][id]='existing inner map owner';doc['existingOwners']+=1;continue
        if min(flat[::2])<rect[0] or max(flat[::2])>rect[2] or min(flat[1::2])<rect[1] or max(flat[1::2])>rect[3]:
            doc['held'][id]='inner footprint crosses terrain boundary';continue
        if len(rings)!=1 or p is None:doc['held'][id]='inner polygon requires further geometry';continue
        h=round((top-base)*10,4)
        if not 26<=h<=720:doc['held'][id]='inner source height out of range';continue
        doc['rows'].append([id,h,[v for a,b in p for v in (a,b)]])
        added+=1
    doc.update(schema=2,units='centimetres',heightUnits='decimetres',worldSourceSHA256=digest(raw),innerBoundaryOwners=boundary,outerCandidates=outer_count,innerCandidates=inner_count,centroidCandidates=outer_count+inner_count)
    payload=json.dumps(doc,ensure_ascii=False,separators=(',',':')).encode()
    (out/'footprints.json').write_bytes(payload)
    m={'schema':2,'sourceSHA256':doc['sourceSHA256'],'worldSourceSHA256':doc['worldSourceSHA256'],'rect':doc['rect'],'sha256':digest(payload),'count':len(doc['rows']),'held':doc['held'],'outerCandidates':outer_count,'innerCandidates':inner_count}
    (out/'manifest.json').write_text(json.dumps(m,indent=2)+'\n')
    print('mixed source outer',outer_count,'inner',inner_count,'inner complete',added,'candidate records',len(doc['rows']),'boundary inner blockers',len(boundary))
    return doc
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--source',required=True);p.add_argument('--world-source',required=True);p.add_argument('--world',required=True);p.add_argument('--out',required=True);a=p.parse_args()
    run(a.source,a.world_source,a.world,a.out)
