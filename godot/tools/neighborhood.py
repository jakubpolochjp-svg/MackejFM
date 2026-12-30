"""Convert verified city-stream batches into spatially loaded meshes with shared textures."""
from pack import *
import gzip,hashlib
from PIL import Image
catalog=js(src/'city-stream-catalog.js')
texture_ids={}
blobs={}
def atlas():
 offsets={}
 with (out/'maps.fm').open('wb') as stream:
  for name,blob in sorted(blobs.items()):
   offsets[name]=[stream.tell(),len(blob)]
   stream.write(blob)
 (out/'map_index.fm').write_text(json.dumps(offsets,separators=(',',':')))
def texref(data):
 raw=base64.b64decode(data.split(',')[1])
 key=hashlib.sha256(raw).hexdigest()
 if key not in texture_ids:
  im=Image.open(io.BytesIO(raw))
  im.thumbnail((384,384),Image.Resampling.LANCZOS)
  alpha='A' in im.getbands() and im.getchannel('A').getextrema()[0]<255
  stream=io.BytesIO()
  if alpha:im.convert('RGBA').save(stream,'PNG',compress_level=4)
  else:im.convert('RGB').save(stream,'JPEG',quality=89)
  blob=stream.getvalue()
  name=hashlib.sha256(blob).hexdigest()[:24]
  assert blobs.setdefault(name,blob)==blob
  texture_ids[key]=b'@'+name.encode()
 return texture_ids[key]

def meshes():
 from locations import foundation,datum
 rows=[];lods={}
 for j,cell in enumerate(catalog['cells']):
  blob=(src/cell['file']).read_bytes()
  assert hashlib.sha256(blob).hexdigest()==cell['sha256']
  d=json.loads(gzip.decompress(base64.b64decode(blob.split(b'"')[3])))
  for m in d['models']:
   key=m['id'];assert key not in lods and key in cell['ids']
   assert re.fullmatch('[A-Za-z0-9.-]+',key)
   p=arr(m['p']).reshape(-1,3).copy()
   foundation(key,m['x'],m['z'],datum(key,m['x'],m['z'],m['bpv']),p)
   n=arr(m['n']).reshape(-1,3)
   c=arr(m['c']).reshape(-1,3)
   uv=arr(m['uv']).reshape(-1,2) if 'uv' in m else np.zeros((len(p),2))
   ix=arr(m['i'],'<u4' if m.get('indexType')=='u32' else '<u2')
   lod=d['lod'][key]
   far=arr(lod['i'],'<u2' if len(base64.b64decode(lod['i']))==6*lod['triangles'] else '<u4')
   assert len(ix)==m['triangles']*3 and len(far)==lod['triangles']*3
   parts=[];runs=[];k=0
   for a,b,slot in m.get('groups',[(0,len(ix),0)]):
    if not b:continue
    ids,indices=np.unique(ix[a:a+b],return_inverse=True)
    if slot>len(m.get('images',[])):slot=m['extraMaterials'][slot-len(m['images'])-1]['image']+1
    tex=texref(m['images'][slot-1]) if slot else b''
    parts.append((p[ids],n[ids],c[ids],uv[ids],indices,tex))
    group=[]
    if len(ix)!=len(far):
     for t in range(a,a+b,3):
      if k<len(far) and ix[t]==far[k] and ix[t+1]==far[k+1] and ix[t+2]==far[k+2]:
       if group and group[-2]+group[-1]==t-a:group[-1]+=3
       else:group.extend([t-a,3])
       k+=3
    runs.append(group if group!=[0,b] else [])
   if len(ix)!=len(far):assert k==len(far),key
   write(('model_' if key.startswith('AUX.') else '')+key+'.fm',parts)
   lods[key]=runs
   rows.append([key,m['name'],m['x']-1110,m['bpv'],m['z']-1070,len(ix)//3,m['modelId']])
  if j%20==0:print(j,len(rows),len(texture_ids),flush=True)
 assert len(rows)==len(catalog['targets'])==734
 atlas()
 (out/'new_lod.fm').write_text(json.dumps(lods,separators=(',',':')))
 (root/'outputs/datum08.json').write_text(json.dumps(rows,ensure_ascii=False))
 print('Finished',len(rows),sum(r[5] for r in rows),len(texture_ids))
if __name__=='__main__':meshes()
