"""Append one independently approved manifest without changing previous assignments.
Only unambiguous >0.85 IoU matches with an unused map ID are accepted automatically.
Standalone or lower-overlap models require separate explicit review.
"""
import argparse,json
from shapely import Polygon,STRtree
from shapely.ops import unary_union
from import_square_manifest import root,world,xy
def owned(v):return [v["id"],*v.get("fallbackIds",[])]
def append(path,write=False,approve_composite=False):
    pf=root/'tools/staged-map-plan.json'
    prior=json.loads(pf.read_text()); rows=list(prior['models'])
    eager=json.loads((root/'tools/square-import-registry.json').read_text())['models']
    lazy=json.loads((root/'tools/city-stream-registry.json').read_text())['models']
    known={**eager,**lazy}
    assigned={i for v in known.values() for i in owned(v)}|{i for p in rows for i in owned(p)}
    assert len({i for v in known.values() for i in owned(v)})==sum(len(owned(v)) for v in known.values())
    keys=set(known)|{p['modelId'] for p in rows}
    hashes={v['sourceSHA256'] for v in known.values()}|{p['fingerprintSHA256'] for p in rows}
    assert len(known)==len(eager)+len(lazy)
    outer=json.loads(json.loads((root/'fm-data/outer.js').read_text().split('JSON.parse(',1)[1].rsplit(')',1)[0]))
    items=[('inner',b[0],b[2][0]) for b in world['buildings']]+[
        ('outer','OB.'+str(b[5]),list(zip([i/10 for i in b[0][::2]],[i/10 for i in b[0][1::2]]))) for b in outer['b']]
    polys=[Polygon(i[2]).buffer(0) for i in items]; tree=STRtree(polys)
    path=path.resolve(); assert path.is_relative_to(root/'incoming-models')
    index={item[1]:i for i,item in enumerate(items)}
    added=[]
    doc=json.loads(path.read_text())
    pair={'BP-20192002':'OB.91730779','BP-20192011':'OB.91730425'}
    if any(m['modelId'] in pair for m in doc['models']):
        from hashlib import sha256
        assert {m['modelId'] for m in doc['models']}==set(pair) and len(doc['models'])==2
        report=(path.parent/'pair-geometry-qa.json').read_bytes()
        assert sha256(report).hexdigest()=='7a2236313a6c459f374b958dae1ef26e061cccff4655f5ce3a195ae0d6b8d05b'
        assert json.loads(report)['modelSHA256']=={m['modelId']:m['fingerprintSHA256'] for m in doc['models']}
    for m in doc['models']:
        mid=m['modelId']; fp=m['fingerprintSHA256']
        assert mid not in keys and fp not in hashes,(mid,'duplicate source')
        p=Polygon([xy(*v) for v in m['footprintWGS84'][0]]);assert p.is_valid and p.area>0,mid
        approved=m['mapPreflight']
        if approved.get('status')=='composite_verified_hold_game_adapter':
            # No automatic import of a composite hold. Caller must explicitly
            # select a separately reviewed manifest at the batch integration.
            assert approve_composite,(mid,'explicit composite approval required')
            ids=approved.get('ids',[])
            assert len(ids)>=2 and len(ids)==len(set(ids)) and all(i in index and i not in assigned for i in ids),(mid,'invalid/assigned map IDs',ids)
            inds=[index[i] for i in ids];assert all(items[i][0]=='outer' for i in inds),(mid,'only reviewed outer composites supported')
            qs=[polys[i] for i in inds];q=unary_union(qs);a=p.intersection(q).area
            iou=a/p.union(q).area;cov=a/p.area;rev=a/q.area
            assert iou>.95 and cov>.96 and rev>.96 and all(p.intersection(poly).area/poly.area>.95 for poly in qs),(mid,'composite geometry mismatch',iou,cov,rev)
            assert abs(iou-approved['unionIoU'])<.00005 and abs(cov-approved['sourceCoverage'])<.00005 and abs(rev-approved['mapCoverage'])<.00005,(mid,'approved geometry changed')
            assert all(p.intersection(polys[i]).area/p.area<.025 for i in tree.query(p) if i not in inds),(mid,'other overlapping map mass')
            assert all(float(row['foreignFraction'])<.025 for row in approved.get('foreignOverlaps',[])),(mid,'foreign legal overlap')
            x,z=xy(*m['pivotWGS84']);target=ids[0];rings=[items[i][2] for i in inds]
            row=dict(modelId=mid,id=target,fallbackIds=ids[1:],kind='outer',x=x,z=z,areaM2=m['areaM2'],iou=round(iou,5),sourceCoverage=round(cov,5),mapCoverage=round(rev,5),reviewedLowIoU=False,reviewedComposite=True,solid=False,ring=rings[0],rings=rings,manifest=str(path.relative_to(root)),fingerprintSHA256=fp)
            added.append(row);keys.add(mid);hashes.add(fp);assigned.update(ids)
            continue
        candidates=[]
        for i in tree.query(p):
            q=polys[i]; a=p.intersection(q).area
            if a>0:candidates.append((a/(p.area+q.area-a),a/p.area,a/q.area,i))
        candidates.sort(reverse=True)
        assert candidates,(mid,'no overlap')
        assert len(candidates)==1 or candidates[1][0]<.75,(mid,'ambiguous map')
        iou,cov,rev,i=candidates[0];kind,target,ring=items[i]
        assert target not in assigned,(mid,'used map ID',target)
        # Individually reviewed Okružní 2724: map entirely inside legal footprint;
        # photographed vestibule/rear projection accounts for larger legal footprint.
        reviewed=(mid=='BP-20206071' and target=='OB.91730789' and .74<iou<.76 and cov>.74 and rev>.98 and len(candidates)==1 and approved['status']=='review')
        checked_pair=pair.get(mid)==target and approved['status']=='reviewed_pair_705_706'
        assert (iou>.85 and (approved['status']=='new' or checked_pair) or reviewed) and approved['id']==target,(mid,approved,target,candidates[:3])
        x,z=xy(*m['pivotWGS84'])
        row=dict(modelId=mid,id=target,kind=kind,x=x,z=z,areaM2=m['areaM2'],iou=round(iou,5),sourceCoverage=round(cov,5),mapCoverage=round(rev,5),reviewedLowIoU=reviewed,solid=False,ring=ring,manifest=str(path.relative_to(root)),fingerprintSHA256=fp)
        added.append(row);keys.add(mid);hashes.add(fp);assigned.add(target)
    assert added
    if write:pf.write_text(json.dumps({**prior,'models':rows+added},ensure_ascii=False,separators=(',',':'))+'\n')
    print([(p['modelId'],p['id'],p['iou']) for p in added])
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('manifest');a.add_argument('--write',action='store_true');a.add_argument('--approve-composite',action='store_true');b=a.parse_args();append(root/b.manifest,b.write,b.approve_composite)
