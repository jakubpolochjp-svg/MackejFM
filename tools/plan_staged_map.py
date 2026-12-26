"""Reproduce the staged batch's spatial reconciliation without changing game data."""
import argparse,json,pathlib
from collections import Counter
from shapely import Polygon,STRtree
from import_square_manifest import root,world,xy
# Explicitly inspected lower-IoU matches. Two-way footprint coverage and no competing match.
REVIEWED={
'BP-48800104':347819779,'AUX-25093142-PRIM-CANOPY':211674792,
'BP-46453253':211532092,'BP-46453245':292337485,'BP-97024503':157539886,
'BP-46450891':211674788,'AUX-20197420-TERRACE':1524706546,
'BP-120384981':1239953227,'BP-148303366':1233641886,
}
STANDALONE={
'AUX-103047115-CARPORT':False,'AUX-20197420-LOW-WING':True,
'AUX-24682870-CARPORT':False,'AUX-118968297-EAST-CANOPY':False,
'AUX-25640518-CARPORT':False,'AUX-TOLSTEHO-KIOSEK-493688941-18351317':True,
}
def plan():
    outer=json.loads(json.loads((root/'fm-data/outer.js').read_text().split('JSON.parse(',1)[1].rsplit(')',1)[0]))
    items=[('inner',b[0],b[2][0]) for b in world['buildings']]+[
        ('outer','OB.'+str(b[5]),list(zip([i/10 for i in b[0][::2]],[i/10 for i in b[0][1::2]]))) for b in outer['b']]
    polys=[Polygon(i[2]).buffer(0) for i in items]
    tree=STRtree(polys)
    registry=json.loads((root/'tools/square-import-registry.json').read_text())['models']
    result=[]
    for f in sorted((root/'incoming-models/2026-12-24').rglob('manifest.json')):
      for m in json.loads(f.read_text())['models']:
        mid=m['modelId']; p=Polygon([xy(*v) for v in m['footprintWGS84'][0]]).buffer(0)
        assert p.is_valid and p.area>0,mid
        candidates=[]
        for i in tree.query(p):
            q=polys[i]; a=p.intersection(q).area
            if a>0:candidates.append((a/(p.area+q.area-a),a/p.area,a/q.area,i))
        candidates.sort(reverse=True)
        existing=m['mapPreflight'].get('id')
        if existing:
            match=next(v for v in candidates if items[v[3]][:2]==('inner',existing))
            assert match[0]>.85,mid
        elif mid in STANDALONE:
            assert not candidates,(mid,candidates)
            match=None
        else:
            assert candidates,mid
            match=candidates[0]
            assert items[match[3]][0]=='outer',mid
            if match[0]<.85:
                assert REVIEWED[mid]==int(items[match[3]][1].split('.')[1])
                assert match[0]>.60 and match[1]>.78 and match[2]>.67 and (len(candidates)==1 or candidates[1][0]<.15),mid
            else:
                assert len(candidates)==1 or candidates[1][0]<.75,mid
        if match:
            iou,coverage,reverse,i=match; kind,target,ring=items[i]
        else:
            kind,target,ring='standalone','AUX.'+mid,[xy(*v) for v in m['footprintWGS84'][0]]
            iou=coverage=reverse=1
        if mid in registry:assert registry[mid]['id']==target and registry[mid]['sourceSHA256']==m['fingerprintSHA256'],mid
        x,z=xy(*m['pivotWGS84'])
        result.append(dict(modelId=mid,id=target,kind=kind,x=x,z=z,areaM2=m['areaM2'],
            iou=round(iou,5),sourceCoverage=round(coverage,5),mapCoverage=round(reverse,5),
            reviewedLowIoU=mid in REVIEWED,solid=STANDALONE.get(mid,False),ring=ring,
            manifest=str(f.relative_to(root)),fingerprintSHA256=m['fingerprintSHA256']))
    assert len(result)==372 and len(set(v['modelId'] for v in result))==372 and len(set(v['id'] for v in result))==372
    assert Counter(v['kind'] for v in result)=={'inner':245,'outer':121,'standalone':6}
    return result
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--write',action='store_true');args=a.parse_args()
    rows=plan();print(Counter(v['kind'] for v in rows))
    if args.write:
        path=root/'tools/staged-map-plan.json'
        if path.exists():
            existing=json.loads(path.read_text())['models']
            assert len(existing)<=372,'Legacy migration plan is sealed; use append_city_plan.py for new manifests'
        path.write_text(json.dumps({'schema':1,'models':rows},ensure_ascii=False,separators=(',',':'))+'\n')

