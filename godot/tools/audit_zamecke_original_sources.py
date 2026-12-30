"""Audit user's older source archive against actual Godot assets; restore exact texture PBR.
The original archive is read locally; no private archive contents are copied into Git.
"""
import argparse,pathlib,json,sys,hashlib,struct,zlib,zipfile,collections
ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--archive',type=pathlib.Path,required=True);ap.add_argument('--legacy-dir',type=pathlib.Path,required=True);ap.add_argument('--project',type=pathlib.Path,required=True);a=ap.parse_args();p=a.project;w=p/'world';r=a.legacy_dir
sha=lambda b:hashlib.sha256(b).hexdigest()
zone=json.loads((p/'tools/zamecke_zone_qa.json').read_text());zoneids={x['id'] for x in zone['records'] if x['active']}
original={}
for f in (r/'fm-data').glob('square-block-[0-9][0-9].js'):
 for x in json.loads(f.read_text().split('=',1)[1].rstrip(';\n ')):original[x['modelId']]=(x['id'],int(x['triangles']))
for row in json.loads((w/'neighborhood.fm').read_text()):original[row[6]]=(row[0],int(row[5]))
imap=json.loads((w/'map_index.fm').read_text());legacy=json.loads((w/'legacy_map_index.fm').read_text())['images'];maps=(w/'maps.fm').open('rb')
previous={}
for fn in ['material_pbr.fm','daisy_import_pbr.fm','legacy_import_pbr.fm']:previous.update(json.loads((w/fn).read_text())['models'])
report=[];preserved={}
with zipfile.ZipFile(a.archive) as z:
 source=json.loads(z.read('umisteni.json'))
 for src in source['models']:
  mid=src['modelId']
  if mid not in original or original[mid][0] not in zoneids:continue
  id,expected=original[mid];blob=z.read(src['file']);assert sha(blob)==src['fingerprintSHA256'] and blob[:4]==b'glTF'
  length=struct.unpack_from('<I',blob,12)[0];j=json.loads(blob[20:20+length]);buf=blob[28+length:]
  source_faces=0;source_textured=0;images={}
  for mesh in j['meshes']:
   for prim in mesh['primitives']:
    n=j['accessors'][prim['indices']]['count']//3 if 'indices'in prim else j['accessors'][prim['attributes']['POSITION']]['count']//3
    source_faces+=n
    mat=j['materials'][prim['material']];pbr=mat.get('pbrMetallicRoughness',{})
    if 'baseColorTexture' not in pbr:continue
    source_textured+=n
    im=j['images'][j['textures'][pbr['baseColorTexture']['index']]['source']];bv=j['bufferViews'][im['bufferView']];off=bv.get('byteOffset',0);data=buf[off:off+bv['byteLength']]
    entry=images.setdefault(sha(data),set());entry.add((float(pbr.get('roughnessFactor',1)),float(pbr.get('metallicFactor',1)),mat.get('alphaMode','OPAQUE')))
  assert source_faces==expected
  packed=(w/(id+'.fm')).read_bytes();size,parts=struct.unpack_from('<II',packed);bb=zlib.decompress(packed[8:]);cursor=0
  packed_faces=0;packed_textured=0;surfaces=[]
  for i in range(parts):
   f=[]
   for _ in range(6):
    n=struct.unpack_from('<I',bb,cursor)[0];cursor+=4;f.append(bb[cursor:cursor+n]);cursor+=n
   tri=len(f[4])//12;packed_faces+=tri
   if not f[5]:continue
   packed_textured+=tri
   key=None
   if f[5][0]==64 and len(f[5])==25:
    key=f[5][1:].decode()
    if key in legacy:data=(w/'legacy_maps'/(key+'.fm')).read_bytes()
    else:off,n=imap[key];maps.seek(off);data=maps.read(n)
   else:data=f[5]
   digest=sha(data);assert digest in images and len(images[digest])==1,(id,i)
   roughness,metallic,alpha=next(iter(images[digest]));assert alpha=='OPAQUE',(id,i,alpha)
   assert id not in previous or str(i) not in previous[id],(id,i)
   prop={'roughness':roughness,'metallic':metallic,'imageKey':key}
   if key is None:prop['inlineSHA256']=digest
   preserved.setdefault(id,{})[str(i)]=prop
   surfaces.append({'index':i,'sourceImageSHA256':digest,'faces':tri,'roughness':roughness,'metallic':metallic})
  assert packed_faces==source_faces and packed_textured==source_textured,(id,packed_faces,source_faces)
  report.append({'id':id,'modelId':mid,'sourceTriangles':source_faces,'packedTriangles':packed_faces,'texturedTriangles':source_textured,'surfaces':surfaces})
assert len(report)==113 and sum(len(x['surfaces']) for x in report)==61
assert sum(x['texturedTriangles'] for x in report)==69974
(w/'zamecke_archived_texture_pbr.fm').write_text(json.dumps({'schema':1,'models':preserved},separators=(',',':')))
qa={'schema':1,'sourceModelCount':len(report),'exactTriangleCountMatches':len(report),'exactTextureByteMatches':61,'texturedTriangles':69974,'sourceArchiveSHA256':sha(a.archive.read_bytes()),'sourceArchiveModelCount':len(source['models']),'scope':'Original user-owned December 19–22 model archive, matched by already-public original HTML model ID and map owner in castle zone. Per-image roughness restored only where raw bytes and one unique material match; no archive files distributed.','objects':report}
(p/'tools/zamecke_source_archive_qa.json').write_text(json.dumps(qa,indent=2))
print('113 exact model ID/triangle matches; 61 exact source texture surfaces, 69,974 textured triangles; PBR restored on',len(preserved),'models.')
