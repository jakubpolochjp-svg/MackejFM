"""One-time append from verified block 07; fresh batch, exact IDs and source hashes."""
import sys,pathlib,json,re,shutil,hashlib
import numpy as np
import import_square_manifest as p
root=p.root; src=p.src; source=pathlib.Path(sys.argv[1])/'modely'
manifest=json.load(open(sys.argv[2])); matches=json.load(open(sys.argv[3]))
reg=json.loads((root/'tools/square-import-registry.json').read_text())
assert len(reg['models'])==24 and not (root/'fm-data/square-block-08.js').exists()
known=set(v['id'] for v in reg['models'].values()); groups={8:[],9:[],10:[],11:[]};fail=[]
for m in manifest['models']:
 if m['modelId'] in reg['models']:continue
 mid=m['modelId'];address=m['address'];target=matches[mid]['id'];assert target not in known
 block=8 if address.startswith('Zámecké nám.') else 9 if address.startswith(('Zámecká','Hluboká','Na Půstkách')) else 10 if address.startswith('Radniční') else 11
 try:
  model=p.pack(m,target,source);assert model['overlap']>.85
 except Exception as e:
  print('SKIP',address,type(e).__name__,str(e),flush=True);fail.append((address,f'{type(e).__name__}: {e}'));continue
 groups[block].append(model);known.add(target);print('PASS',address,target,model['overlap'],model['vertices'],model['triangles'],model.get('indexType'),len(model.get('extraMaterials',[])),flush=True)
 reg['models'][mid]={'id':target,'block':block,'sourceSHA256':m['fingerprintSHA256'],'packedSHA256':p.packed_hash(model),'areaM2':model['area'],'name':model['name']}
 shutil.copy2(source/pathlib.Path(m['file']).name,src)
out=[m for v in groups.values() for m in v];assert len(out)>0
old_manifest=json.loads((src/reg['sourceManifest']).read_text());old={m['modelId']:m for m in old_manifest['models']}
for m in manifest['models']:
 if m['modelId'] in reg['models']:
  assert m['fingerprintSHA256']==reg['models'][m['modelId']]['sourceSHA256']
  old[m['modelId']]=m
old_manifest['models']=list(old.values())
(src/reg['sourceManifest']).write_text(json.dumps(old_manifest,ensure_ascii=False,indent=2)+'\n')
for block,models in groups.items():
 if models:(root/f'fm-data/square-block-{block:02}.js').write_text(f'window.FM_DATA.squareBlock{block:02}='+json.dumps(models,ensure_ascii=False,separators=(',',':'))+';\n')
(root/'tools/square-import-registry.json').write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
(root/'BLOCK08-IMPORT.json').write_text(json.dumps({'imported':[dict(id=m['id'],modelId=m['modelId'],name=m['name'],area=m['area'],overlap=m['overlap'],triangles=m['triangles'],vertices=m['vertices']) for m in out],'skipped':fail},ensure_ascii=False,indent=2)+'\n')
print('TOTAL',len(out),'skipped',fail,flush=True)
