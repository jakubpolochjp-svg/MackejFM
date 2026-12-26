"""Pack a checked subset of lossless incoming GLBs into test-only city blocks.
Dry-run by default; --write writes local assets/registry, never pushes or alters
the original map/collider data. New map IDs must pass current preflight.
"""
import argparse, json, pathlib, tempfile, hashlib
from collections import Counter
from import_square_manifest import root,src,pack,packed_hash,read_source,load_lod
from build_square_lod import build_lod
from check_building_batch import check

def dump(v):
    return json.dumps(v,ensure_ascii=False,separators=(',',':'))
def pretty(v):
    return json.dumps(v,ensure_ascii=False,indent=2)+'\n'
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest',type=pathlib.Path)
    parser.add_argument('--limit',type=int,default=20)
    parser.add_argument('--max-block-mib',type=float,default=3)
    parser.add_argument('--write',action='store_true')
    a=parser.parse_args()
    assert a.limit>0 and 0<a.max_block_mib<=30
    path=a.manifest.resolve()
    assert path.is_relative_to((root/'incoming-models').resolve())
    regpath=root/'tools/square-import-registry.json'
    reg=json.loads(regpath.read_text())
    oldmanifest=json.loads((src/reg['sourceManifest']).read_text())
    staged=json.loads(path.read_text())
    candidates=[]
    for row in staged['models']:
        if row['modelId'] in reg['models'] or row['mapPreflight']['status']!='new':continue
        row=dict(row)
        row['stagedPath']=str((path.parent/row['stagedFile']).relative_to(root))
        candidates.append(row)
        if len(candidates)>=a.limit:break
    if not candidates:
        print('No unregistered matched rows in staged manifest.');return
    with tempfile.TemporaryDirectory(prefix='staged-glb-') as tmp:
        folder=pathlib.Path(tmp)
        for row in candidates:
            (folder/pathlib.Path(row['file']).name).write_bytes(read_source(row,folder))
        manifest=folder/'manifest.json'
        manifest.write_text(pretty({'models':candidates}))
        checks=check(manifest,folder)
        bykey={q['model']:q for q in checks}
        results=[]
        for row in candidates:
            actual=bykey[row['modelId']]
            assert actual['status']=='new',actual
            assert actual['id']==row['mapPreflight']['id'],actual
            packed=pack(row,actual['id'],folder)
            lod=build_lod(packed)
            results.append((row,packed,lod))
    # Keep packs small; deterministic spatial order from staged manifest.
    blocks=[];part=[];size=0;limit=int(a.max_block_mib*1024*1024)
    for row,model,lod in results:
        n=len(dump(model).encode('utf-8'))+1
        if n>limit:raise ValueError(f"{row['modelId']} packed model exceeds block target; choose reviewed larger maximum")
        if part and size+n>limit:blocks.append(part);part=[];size=0
        part.append((row,model,lod));size+=n
    if part:blocks.append(part)
    first=max(v['block'] for v in reg['models'].values())+1
    old_ids={v['id'] for v in reg['models'].values()}
    new_ids=[model['id'] for row,model,lod in results]
    assert len(new_ids)==len(set(new_ids)) and not (set(new_ids)&old_ids)
    old_lod=load_lod()
    assert set(old_lod)==old_ids
    progresspath=root/'MAP_PROGRESS.json'
    progress=json.loads(progresspath.read_text())
    htmlpath=root/'Frydek-Mistek.html'
    html=htmlpath.read_text()
    files={};blocktags=[];lodtags=[]
    near=far=area=0
    for block,part in enumerate(blocks,first):
        packdata=[model for row,model,lod in part]
        loddata={model['id']:lod for row,model,lod in part}
        files[root/f'fm-data/square-block-{block:02}.js']=f'window.FM_DATA.squareBlock{block:02}='+dump(packdata)+';\n'
        files[root/f'fm-data/square-block-lod-{block:02}.js']=f'window.FM_DATA.squareBlockLod{block:02}='+dump(loddata)+';\n'
        blocktags.append(f'<script defer charset="utf-8" src="fm-data/square-block-{block:02}.js?v=prahy2"></script>')
        lodtags.append(f'<script defer charset="utf-8" src="fm-data/square-block-lod-{block:02}.js?v=prahy2"></script>')
        report=[]
        for row,model,lod in part:
            mid=row['modelId']
            reg['models'][mid]=dict(id=model['id'],block=block,sourceSHA256=row['fingerprintSHA256'],packedSHA256=packed_hash(model),areaM2=row['areaM2'],name=row['address'])
            oldmanifest['models'].append(row)
            report.append(dict(id=mid,address=row['address'],areaM2=row['areaM2'],status='integrated_unverified',limitations=row.get('omezeni','Pracovní studie; nedoložené části nejsou ověřené.')))
            near+=model['triangles'];far+=lod['triangles'];area+=model['area']
        progress['areas'].append(dict(id=f'city-{block:02}',status='integrated_pending_runtime_qa',models=report))
    # Preserve all old models and old source manifest; new manifest is an additive registry.
    count=len(reg['models']);oldmanifest['modelCount']=len(oldmanifest['models'])
    reg.update(sourceManifest='manifest-26-12.json',sourceModelCount=len(oldmanifest['models']))
    manifestpath=src/reg['sourceManifest']
    progress.update(stage=f'CITY{count}-TEST',status='test_only',sourceModels=reg['sourceModelCount'],integratedThisCycle=len(results),integratedTotal=count,integratedAreaM2=progress['integratedAreaM2']+area,fpsVerified=False,scriptLoadVerified=False)
    progress['lod']['nearTriangles']+=near;progress['lod']['farTriangles']+=far
    block_anchor='<script defer charset="utf-8" src="fm-data/square-block-lod.js?v=prahy2"></script>'
    lod_anchor='<script defer charset="utf-8" src="fm-data/zamecka-lod.js"></script>'
    assert html.count(block_anchor)==html.count(lod_anchor)==1
    html=html.replace(block_anchor,'\n'.join(blocktags)+'\n'+block_anchor)
    html=html.replace(lod_anchor,'\n'.join(lodtags)+'\n'+lod_anchor)
    files.update({htmlpath:html,regpath:pretty(reg),manifestpath:pretty(oldmanifest),progresspath:pretty(progress)})
    for p in files:
        if p.suffix=='.js':assert not p.exists(),p
    print(json.dumps(dict(new=len(results),total=count,blocks=list(range(first,first+len(blocks))),near=near,far=far,area=area,bytes=sum(len(s.encode('utf-8')) for s in files.values()),write=a.write)))
    if a.write:
        for p,s in files.items():p.write_text(s)
if __name__=='__main__':main()
