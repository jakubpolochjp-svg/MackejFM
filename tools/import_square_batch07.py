import sys,pathlib,json,re,shutil,hashlib
import numpy as np
sys.path.insert(0,str(pathlib.Path('work/tools').resolve()))
import import_square_manifest as p
root=p.root; src=p.src; source=pathlib.Path('models/modely')
manifest=json.load(open('models/umisteni.json'))
reg=json.loads((root/'tools/square-import-registry.json').read_text())
known=set(v['id'] for v in reg['models'].values())
out=[];fail=[]
for m in manifest['models']:
 if m['modelId'] in reg['models'] or not m['address'].startswith('Zámecké nám.'):continue
 num=re.match(r'Zámecké nám\. (\d+)',m['address']).group(1)
 # select exact house number from world, independently check overlap against cadastral footprint.
 candidates=[b for b in p.world['buildings'] if b[1]=='č.p. '+num and b[0] not in known]
 pv=np.array(p.xy(*m['pivotWGS84']));candidates=[b for b in candidates if np.linalg.norm(np.array(b[2][0]).mean(axis=0)-pv)<45]
 if len(candidates)!=1:
  print('SKIP',num,'candidates',[(b[0],b[1]) for b in candidates],flush=True);fail.append((num,'ambiguous or missing ID'));continue
 target=candidates[0][0]
 try:
  model=p.pack(m,target,source)
  if model['overlap']<.90:raise ValueError('overlap < .90: '+str(model['overlap']))
 except Exception as e:
  print('SKIP',num,target,type(e).__name__,str(e),flush=True);fail.append((num,f'{type(e).__name__}: {e}'));continue
 out.append(model);known.add(target);print('PASS',num,target,model['overlap'],model['vertices'],model['triangles'],len(model['groups']),flush=True)
 reg['models'][m['modelId']]={'id':target,'block':7,'sourceSHA256':m['fingerprintSHA256'],'packedSHA256':p.packed_hash(model),'areaM2':model['area'],'name':model['name']}
 shutil.copy2(source/pathlib.Path(m['file']).name,src)
assert len(out)>0
old_manifest=json.loads((src/reg['sourceManifest']).read_text());old={m['modelId']:m for m in old_manifest['models']}
for m in manifest['models']:
 if m['modelId'] in reg['models']:
  assert m['fingerprintSHA256']==reg['models'][m['modelId']]['sourceSHA256']
  old[m['modelId']]=m
old_manifest['models']=list(old.values())
(src/reg['sourceManifest']).write_text(json.dumps(old_manifest,ensure_ascii=False,indent=2)+'\n')
(root/'fm-data/square-block-07.js').write_text('window.FM_DATA.squareBlock07='+json.dumps(out,ensure_ascii=False,separators=(',',':'))+';\n')
(root/'tools/square-import-registry.json').write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
(root/'BLOCK07-IMPORT.json').write_text(json.dumps({'imported':[dict(id=m['id'],modelId=m['modelId'],name=m['name'],area=m['area'],overlap=m['overlap'],triangles=m['triangles'],vertices=m['vertices']) for m in out],'skipped':fail},ensure_ascii=False,indent=2)+'\n')
