import re
"""Pack only approved, absent staged city models into lazy, spatially clustered scripts.

Script injection (instead of fetch) supports the existing file:// entry point.
The payload is a gzip-compressed JSON record with the exact legacy packed arrays.
All source and packed digests are retained for deterministic later verification.
"""
import base64,gzip,json,hashlib,math,pathlib,argparse
from collections import defaultdict,Counter
from import_square_manifest import root,src,pack,packed_hash
from build_square_lod import build_lod

def dumps(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'))
def owned(v):return [v['id'],*v.get('fallbackIds',[])]
def make(write,append=False):
    plan=json.loads((root/'tools/staged-map-plan.json').read_text())['models']
    registry=json.loads((root/'tools/square-import-registry.json').read_text())['models']
    if write and not append and (root/'tools/city-stream-registry.json').exists():
        raise ValueError('Existing city stream registry is sealed; use --append to preserve all old payloads')
    old_catalog={'cells':[],'targets':[]}
    old_registry={'schema':1,'models':{},'totals':{}}
    if append:
        old_catalog=json.loads((root/'fm-data/city-stream-catalog.js').read_text().split('=',1)[1].rstrip(';\n'))
        old_registry=json.loads((root/'tools/city-stream-registry.json').read_text())
    known=old_registry['models']
    assert not set(registry)&set(known)
    used={i for v in [*registry.values(),*known.values()] for i in owned(v)}
    assert len(used)==sum(len(owned(v)) for v in [*registry.values(),*known.values()])
    manifests={}
    groups=defaultdict(list)
    for p in plan:
        if p['modelId'] in registry or p['modelId'] in known:
            r=registry.get(p['modelId']) or known[p['modelId']]
            assert r['sourceSHA256']==p['fingerprintSHA256'] and owned(r)==owned(p),p['modelId']
            continue
        assert not (set(owned(p))&used),p['id']
        used.update(owned(p))
        f=root/p['manifest']
        if f not in manifests:manifests[f]={m['modelId']:m for m in json.loads(f.read_text())['models']}
        m=dict(manifests[f][p['modelId']]);m['stagedPath']=str((f.parent/m['stagedFile']).relative_to(root))
        assert m['fingerprintSHA256']==p['fingerprintSHA256']
        if p.get('reviewedComposite'):
            # Exact vector union in append_city_plan must exceed .95. The independent .2m
            # raster estimator is allowed only a documented <.006 discretization difference.
            assert p['iou']>.95
            packed=pack(m,p['id'],src,target_rings=p['rings'],min_overlap=max(.94,p['iou']-.006))
            assert abs(packed['overlap']-p['iou'])<=.006,(p['id'],'raster/vector discrepancy',packed['overlap'],p['iou'])
        else:
            packed=pack(m,p['id'],src,target_ring=p['ring'],min_overlap=.60 if p['reviewedLowIoU'] else .75)
        lod=build_lod(packed)
        groups[(math.floor(p['x']/128),math.floor(p['z']/128))].append((p,m,packed,lod))
    total=Counter();catalog=[];details={};dest=root/'fm-data/city-stream'
    if write:dest.mkdir(exist_ok=True)
    for (ix,iz),group in sorted(groups.items()):
        group.sort(key=lambda t:(t[0]['x'],t[0]['z'],t[0]['modelId']))
        chunks=[];part=[];length=0
        # Load both sides of each shared wall in one transaction.
        bundles={}
        for item in group:
            p,m,_,_=item
            bundles.setdefault(m.get('jointReviewGroup') or p['modelId'],[]).append(item)
        for bundle in bundles.values():
            ids={p['modelId'] for p,m,obj,lod in bundle}
            for p,m,obj,lod in bundle:
                if m.get('jointReviewGroup'):
                    assert set(m['pairedWith'])==ids-{p['modelId']},('incomplete adjacent group',p['modelId'])
            size=sum(len(dumps(obj))+len(dumps(lod)) for p,m,obj,lod in bundle)
            if part and (len(part)+len(bundle)>8 or length+size>6*1024*1024):
                chunks.append(part);part=[];length=0
            part.extend(bundle);length+=size
        if part:chunks.append(part)
        for n,chunk in enumerate(chunks):
            prefix=f'cell-{ix+100:03}-{iz+100:03}-'
            taken={c['name'] for c in old_catalog['cells']+catalog}
            k=0
            while prefix+f'{k:02}' in taken:k+=1
            name=prefix+f'{k:02}'
            assert k<100
            ids=[p['id'] for p,m,obj,lod in chunk]
            payload={'models':[obj for p,m,obj,lod in chunk],'lod':{p['id']:lod for p,m,obj,lod in chunk}}
            raw=dumps(payload).encode('utf-8')
            gz=gzip.compress(raw,compresslevel=6,mtime=0)
            js='window.FMCityStream.payload('+dumps(name)+','+dumps(base64.b64encode(gz).decode())+');\n'
            path='city-stream/'+name+'.js'
            for p,m,obj,lod in chunk:
                details[p['modelId']]=dict(id=p['id'],cell=name,kind=p['kind'],sourceSHA256=m['fingerprintSHA256'],packedSHA256=packed_hash(obj),
                    lodSHA256=hashlib.sha256(dumps(lod).encode()).hexdigest(),nearTriangles=obj['triangles'],farTriangles=lod['triangles'],
                    vertices=obj['vertices'],images=len(obj['images']),address=m['address'],areaM2=m['areaM2'],bounds=obj['bounds'])
                if p.get('fallbackIds'):details[p['modelId']]['fallbackIds']=p['fallbackIds']
            catalog.append(dict(name=name,file=path,x=sum(p['x'] for p,m,obj,lod in chunk)/len(chunk),z=sum(p['z'] for p,m,obj,lod in chunk)/len(chunk),
                ids=ids,bytes=len(js.encode()),sha256=hashlib.sha256(js.encode()).hexdigest()))
            total.update(models=len(chunk),cells=1,bytes=len(js.encode()),raw=len(raw),near=sum(obj['triangles'] for p,m,obj,lod in chunk),far=sum(lod['triangles'] for p,m,obj,lod in chunk),textures=sum(len(obj['images']) for p,m,obj,lod in chunk))
            if write:
                file=dest/(name+'.js')
                assert not file.exists() or not append,name
                file.write_text(js)
    rows=[dict(id=p['id'],kind=p['kind'],solid=p['solid'],ring=p['ring'] if p['kind']=='standalone' else None,height=max(0.35,details[p['modelId']]['bounds'][1][1]) if p['kind']=='standalone' else None,**({'fallbackIds':p['fallbackIds']} if p.get('fallbackIds') else {})) for p in plan if p['modelId'] in details]
    # Only new registry rows opt into exact map-ID ownership for separately built
    # legacy survey/retail overlays. Earlier cells and their fallback behavior stay intact.
    survey_sources=(root/'fm-data/tgm_survey.js',root/'fm-data/survey_streets.js')
    survey_ids=set(re.findall(r'"id"\s*:\s*"(OB\.\d+|BU\.\d+)"',''.join(f.read_text() for f in survey_sources)))
    html=(root/'Frydek-Mistek.html').read_text()
    boz=html.split('const BOZ=[',1)[1].split('function bozInit()',1)[0]
    boz_ids={'OB.'+n for n in re.findall(r'\bosm:(\d+)',boz)}
    legacy_ids=survey_ids|boz_ids|{'OB.91708537'}
    for t in rows:
        captures=[id for id in owned(t) if id in legacy_ids]
        if captures:t['legacyOverlayIds']=captures

    assert len(details)==len(rows)==len({p['modelId'] for p in plan}-set(registry)-set(known))
    assert len(details)+len(known)==len({p['modelId'] for p in plan}-set(registry))
    assert len({p['modelId'] for p in plan})==len(plan)
    assert len({i for p in plan for i in owned(p)})==sum(len(owned(p)) for p in plan)
    assert not (set(known)&set(details))
    assert details,'no new model to pack'
    if append:
        assert len(known)>=352 and len(old_catalog['cells'])>=91
        assert len(old_catalog['targets'])==len(known)
        assert old_registry['totals']['models']==len(known)
    else:assert len(details)>=352
    merged_total=Counter(old_registry['totals']);merged_total.update(total)
    if write:
        (root/'fm-data/city-stream-catalog.js').write_text('window.FM_DATA.cityStream='+dumps({'cells':old_catalog['cells']+catalog,'targets':old_catalog['targets']+rows})+';\n')
        (root/'tools/city-stream-registry.json').write_text(dumps({'schema':1,'models':{**known,**details},'totals':merged_total})+'\n')
    print(dict(total))
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--write',action='store_true');a.add_argument('--append',action='store_true',help='do not rebuild, replace or renumber existing cells');args=a.parse_args();make(args.write,args.append)

