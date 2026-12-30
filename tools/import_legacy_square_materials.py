"""Transfer the original HTML square AO and exact glass vertex tags into Godot.
Require exact original packed index/color/normal matches; do not infer glass
from blue facade colour. Unmatched assets remain neutral and are reported.
"""
import argparse,base64,json,pathlib,struct,zlib,hashlib,numpy as np
ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--html-data',type=pathlib.Path,required=True);ap.add_argument('--godot-project',type=pathlib.Path,required=True);a=ap.parse_args();src=a.html_data;project=a.godot_project;world=project/'world'
def js(p):return json.loads(p.read_text().split('=',1)[1].rstrip(';\n '))
def arr(s,d):return np.frombuffer(base64.b64decode(s),d)
def srgb(c):return np.where(c<.0031308,12.92*c,1.055*np.maximum(c,0.)**(1/2.4)-.055)
ao=js(src/'square-gfx-ao.js');glass=js(src/'square-gfx-glass.js');assert set(ao)==set(glass);models={}
for f in sorted(src.glob('square-block-[0-9][0-9].js')):
 for m in js(f):
  if m['id'] in ao:models[m['id']]=m
special={"BP-"+str(m['ids'][0]):m for m in js(src/'zamecka.js')['models']};report={'schema':1,'originalAOModels':len(ao),'matched':[],'held':[]};entries={}
for id,entry in ao.items():
 try:
  m=models[id];m=special.get(m['modelId'],m);n=entry['vertices'];g=glass[id];assert n==g['vertices']
  p=arr(m['p'],'<f4').reshape(-1,3);norm=arr(m['n'],'<f4').reshape(-1,3);c=arr(m['c'],'<f4').reshape(-1,3);assert len(p)==len(c)==len(norm)==n
  ids=arr(g['indices'],'<u4' if g['indexType']=='u32' else '<u2');h=arr(g['height'],'u1');room=arr(g['room'],'u1').reshape(-1,2);factor=arr(entry['factor'],'u1');assert len(ids)==len(h)==len(room) and len(factor)==n and factor.min()>=122
  updated=c.copy()*factor[:,None]/255.;t=.12+.72*(h.astype(float)/255.)**2;updated[ids]=np.minimum(1,updated[ids]*(1-t[:,None])*.82+np.array([.27,.39,.51])*t[:,None]);new=np.rint(srgb(np.clip(updated,0,1))*255).astype('u1');old=np.rint(srgb(np.clip(c,0,1))*255).astype('u1');seed=np.zeros(n,'u1');height=np.zeros(n,'u1');seed[ids]=np.maximum(room[:,1],1);height[ids]=h
  ix=arr(m['i'],'<u4' if 'ids' in m or m.get('indexType')=='u32' else '<u2');groups=[row for row in m.get('groups',[(0,len(ix),0)]) if row[1]];blob=(world/(id+'.fm')).read_bytes();size,parts=struct.unpack_from('<II',blob);raw=zlib.decompress(blob[8:]);assert len(raw)==size and len(groups)==parts;cursor=0;out=[];source_panes=0
  for k,(start,count,slot) in enumerate(groups):
   f=[]
   for _ in range(6):
    z=struct.unpack_from('<I',raw,cursor)[0];cursor+=4;f.append(raw[cursor:cursor+z]);cursor+=z
   unique,ind=np.unique(ix[start:start+count],return_inverse=True);packed_p=np.frombuffer(f[0],'<f4').reshape(-1,3);packed_c=np.frombuffer(f[2],'u1').reshape(-1,4);packed_n=np.frombuffer(f[1],'<f4').reshape(-1,3);packed_i=np.frombuffer(f[4],'<i4').reshape(-1,3)
   assert len(unique)==len(packed_p)==len(packed_c)==len(packed_n)
   assert np.array_equal(ind.reshape(-1,3)[:,::-1],packed_i),'topology'
   assert np.max(np.abs(p[unique][:,[0,2]]-packed_p[:,[0,2]]))<.00002,'position'
   assert np.max(np.abs(norm[unique]-packed_n))<.00002,'normal'
   assert np.max(np.abs(old[unique].astype(int)-packed_c[:,:3].astype(int)))<=1,'color'
   data=np.column_stack([new[unique],seed[unique],height[unique]]).astype('u1').tobytes();out.append({'vertices':len(unique),'packedSize':len(data),'payload':base64.b64encode(zlib.compress(data,6)).decode()});source_panes+=int((seed[unique]>0).sum())
  entries[id]=out;report['matched'].append({'mapId':id,'sourceVertices':n,'runtimeVertices':sum(x['vertices'] for x in out),'sourceGlassVertices':len(ids),'taggedRuntimeVertices':source_panes,'originalAOAndGlassSHA256':hashlib.sha256(json.dumps([entry,g],sort_keys=True,separators=(',',':')).encode()).hexdigest()})
 except (AssertionError,KeyError,ValueError) as e:report['held'].append({'mapId':id,'reason':str(e) or 'vertex/count mismatch'})
report['matchedCount']=len(report['matched']);report['taggedRuntimeVertices']=sum(x['taggedRuntimeVertices'] for x in report['matched']);report['runtimeVertices']=sum(x['runtimeVertices'] for x in report['matched']);assert report['matchedCount']>=25
# Each model is small and independently validated; separate files avoid a large
# shared atlas payload. No geometry, source texture or collision changed.
index={}
for id,parts in entries.items():
 path='legacy_facade_'+id+'.fm';b=json.dumps(parts,separators=(',',':')).encode();(world/path).write_bytes(b);index[id]={'path':path,'sha256':hashlib.sha256(b).hexdigest()}
(world/'legacy_facades.fm').write_text(json.dumps({'schema':1,'models':index},separators=(',',':')));(project/'tools/legacy_facade_audit.json').write_text(json.dumps(report,indent=2)+'\n');print({k:v for k,v in report.items() if k not in ('matched',)});print('payload bytes',sum((world/v['path']).stat().st_size for v in index.values()))
