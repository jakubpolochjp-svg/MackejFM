"""Reconstruct GFX4 directly from immutable full block06 + GFX3 delta + GFX4 increment."""
import hashlib,json,zipfile,sys,pathlib
base,prev,patch,out=map(pathlib.Path,sys.argv[1:]);assert not out.exists()
def sha(b):return hashlib.sha256(b).hexdigest()
with zipfile.ZipFile(base) as b,zipfile.ZipFile(prev) as p,zipfile.ZipFile(patch) as d:
 old=json.loads(p.read('PATCH_MANIFEST.json'));new=json.loads(d.read('PATCH_MANIFEST.json'))
 assert sha(base.read_bytes())==old['baseSHA256']==new['baseSHA256']
 assert sha(prev.read_bytes())==new['previousDeltaSHA256']
 for z,m in ((p,old),(d,new)):
  for k,v in m['files'].items():assert sha(z.read('overlay/'+k))==v
 merged={**old['files'],**new['files']}
 with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
  for i in b.infolist():
   if i.filename not in merged:z.writestr(i,b.read(i.filename))
  for k in merged:z.writestr(k,(d if k in new['files'] else p).read('overlay/'+k))
with zipfile.ZipFile(out) as z:
 assert z.testzip() is None
 for k,v in merged.items():assert sha(z.read(k))==v
print('PASS: GFX4 complete reconstruction, all overlay hashes verified')
