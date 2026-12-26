"""Append one independently approved manifest without changing previous assignments.
Only unambiguous >0.85 IoU matches with an unused map ID are accepted automatically.
Standalone or lower-overlap models require separate explicit review.
"""
import argparse,json
from shapely import Polygon,STRtree
from import_square_manifest import root,world,xy
def append(path,write=False):
    pf=root/'tools/staged-map-plan.json'
    prior=json.loads(pf.read_text()); rows=list(prior['models'])
    eager=json.loads((root/'tools/square-import-registry.json').read_text())['models']
    lazy=json.loads((root/'tools/city-stream-registry.json').read_text())['models']
    known={**eager,**lazy}
    assigned={v['id'] for v in known.values()}|{p['id'] for p in rows}
    keys=set(known)|{p['modelId'] for p in rows}
    hashes={v['sourceSHA256'] for v in known.values()}|{p['fingerprintSHA256'] for p in rows}
    assert len(known)==len(eager)+len(lazy)
    outer=json.loads(json.loads((root/'fm-data/outer.js').read_text().split('JSON.parse(',1)[1].rsplit(')',1)[0]))
    items=[('inner',b[0],b[2][0]) for b in world['buildings']]+[
        ('outer','OB.'+str(b[5]),list(zip([i/10 for i in b[0][::2]],[i/10 for i in b[0][1::2]]))) for b in outer['b']]
    polys=[Polygon(i[2]).buffer(0) for i in items]; tree=STRtree(polys)
    path=path.resolve(); assert path.is_relative_to(root/'incoming-models')
    added=[]
    for m in json.loads(path.read_text())['models']:
        mid=m['modelId']; fp=m['fingerprintSHA256']
        assert mid not in keys and fp not in hashes,(mid,'duplicate source')
        p=Polygon([xy(*v) for v in m['footprintWGS84'][0]]);assert p.is_valid and p.area>0,mid
        candidates=[]
        for i in tree.query(p):
            q=polys[i]; a=p.intersection(q).area
            if a>0:candidates.append((a/(p.area+q.area-a),a/p.area,a/q.area,i))
        candidates.sort(reverse=True)
        assert candidates,(mid,'no overlap')
        assert len(candidates)==1 or candidates[1][0]<.75,(mid,'ambiguous map')
        iou,cov,rev,i=candidates[0];kind,target,ring=items[i]
        assert target not in assigned,(mid,'used map ID',target)
        approved=m['mapPreflight']
        # Individually reviewed Okružní 2724: map entirely inside legal footprint;
        # photographed vestibule/rear projection accounts for larger legal footprint.
        reviewed=(mid=='BP-20206071' and target=='OB.91730789' and .74<iou<.76 and cov>.74 and rev>.98 and len(candidates)==1 and approved['status']=='review')
        assert (iou>.85 and approved['status']=='new' or reviewed) and approved['id']==target,(mid,approved,target,candidates[:3])
        x,z=xy(*m['pivotWGS84'])
        row=dict(modelId=mid,id=target,kind=kind,x=x,z=z,areaM2=m['areaM2'],iou=round(iou,5),sourceCoverage=round(cov,5),mapCoverage=round(rev,5),reviewedLowIoU=reviewed,solid=False,ring=ring,manifest=str(path.relative_to(root)),fingerprintSHA256=fp)
        added.append(row);keys.add(mid);hashes.add(fp);assigned.add(target)
    assert added
    if write:pf.write_text(json.dumps({**prior,'models':rows+added},ensure_ascii=False,separators=(',',':'))+'\n')
    print([(p['modelId'],p['id'],p['iou']) for p in added])
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('manifest');a.add_argument('--write',action='store_true');b=a.parse_args();append(root/b.manifest,b.write)
