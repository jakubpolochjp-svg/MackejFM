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
    used={v['id'] for v in [*registry.values(),*known.values()]}
    assert len(used)==len(registry)+len(known)
    manifests={}
    groups=defaultdict(list)
    for p in plan:
        if p['modelId'] in registry or p['modelId'] in known:
            r=registry.get(p['modelId']) or known[p['modelId']]
            assert r['sourceSHA256']==p['fingerprintSHA256'] and r['id']==p['id'],p['modelId']
            continue
        assert p['id'] not in used,p['id']
        used.add(p['id'])
        f=root/p['manifest']
        if f not in manifests:manifests[f]={m['modelId']:m for m in json.loads(f.read_text())['models']}
        m=dict(manifests[f][p['modelId']]);m['stagedPath']=str((f.parent/m['stagedFile']).relative_to(root))
        assert m['fingerprintSHA256']==p['fingerprintSHA256']
        packed=pack(m,p['id'],src,target_ring=p['ring'],min_overlap=.60 if p['reviewedLowIoU'] else .75)
        lod=build_lod(packed)
        groups[(math.floor(p['x']/128),math.floor(p['z']/128))].append((p,m,packed,lod))
    total=Counter();catalog=[];details={};dest=root/'fm-data/city-stream'
    if write:dest.mkdir(exist_ok=True)
    for (ix,iz),group in sorted(groups.items()):
        group.sort(key=lambda t:(t[0]['x'],t[0]['z'],t[0]['modelId']))
        chunks=[];part=[];length=0
        for p,m,obj,lod in group:
            size=len(dumps(obj))+len(dumps(lod))
            if part and (len(part)>=8 or length+size>6*1024*1024):
                chunks.append(part);part=[];length=0
            part.append((p,m,obj,lod));length+=size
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
            catalog.append(dict(name=name,file=path,x=sum(p['x'] for p,m,obj,lod in chunk)/len(chunk),z=sum(p['z'] for p,m,obj,lod in chunk)/len(chunk),
                ids=ids,bytes=len(js.encode()),sha256=hashlib.sha256(js.encode()).hexdigest()))
            total.update(models=len(chunk),cells=1,bytes=len(js.encode()),raw=len(raw),near=sum(obj['triangles'] for p,m,obj,lod in chunk),far=sum(lod['triangles'] for p,m,obj,lod in chunk),textures=sum(len(obj['images']) for p,m,obj,lod in chunk))
            if write:
                file=dest/(name+'.js')
                assert not file.exists() or not append,name
                file.write_text(js)
    rows=[dict(id=p['id'],kind=p['kind'],solid=p['solid'],ring=p['ring'] if p['kind']=='standalone' else None,height=max(0.35,details[p['modelId']]['bounds'][1][1]) if p['kind']=='standalone' else None) for p in plan if p['modelId'] in details]
    assert len(details)==len(rows)==len({p['modelId'] for p in plan}-set(registry)-set(known))
    assert len(details)+len(known)==len({p['modelId'] for p in plan}-set(registry))
    assert len({p['modelId'] for p in plan})==len(plan)
    assert len({p['id'] for p in plan})==len(plan)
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

