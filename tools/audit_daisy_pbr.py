"""Audit exact public Daisy GLB materials against packed Godot surfaces.
Only image-byte identities after the exact neighborhood.py texture transform
are candidates for restoring source PBR. Unknown/ambiguous materials remain
unmodified. No texture replacement and no claims about GPU appearance.
"""
import argparse, base64, gzip, hashlib, io, json, struct, zlib
from collections import Counter, defaultdict
from pathlib import Path
from PIL import Image

def sha(b):return hashlib.sha256(b).hexdigest()

def glb_image(j,bin_data,i):
    v=j['images'][i]
    if 'bufferView' in v:
        q=j['bufferViews'][v['bufferView']]
        assert q.get('buffer',0)==0
        start=q.get('byteOffset',0)
        return bin_data[start:start+q['byteLength']]
    uri=v.get('uri','')
    assert uri.startswith('data:') and ';base64,' in uri
    return base64.b64decode(uri.split(',',1)[1])

def optimized_key(raw):
    im=Image.open(io.BytesIO(raw))
    im.load()
    assert im.width>0 and im.height>0
    im.thumbnail((384,384),Image.Resampling.LANCZOS)
    alpha='A' in im.getbands() and im.getchannel('A').getextrema()[0]<255
    stream=io.BytesIO()
    if alpha:im.convert('RGBA').save(stream,'PNG',compress_level=4)
    else:im.convert('RGB').save(stream,'JPEG',quality=89)
    return sha(stream.getvalue())[:24]

def surface_keys(path):
    packed=path.read_bytes()
    size,count=struct.unpack_from('<II',packed)
    raw=zlib.decompress(packed[8:])
    assert len(raw)==size
    cursor=0
    keys=[]
    for _ in range(count):
        fields=[]
        for _ in range(6):
            n,=struct.unpack_from('<I',raw,cursor);cursor+=4
            fields.append(raw[cursor:cursor+n]);cursor+=n
        texture=fields[-1]
        keys.append(texture[1:].decode('ascii') if len(texture)==25 and texture[0]==64 else None)
    assert cursor==len(raw)
    return keys

def run(root,world,exact,out):
    index=json.load(open(root/'INDEX.json'))
    by={x['modelId']:x for x in index}
    exact=json.load(open(exact))['exact']
    maps=json.load(open(world/'map_index.fm'))
    maps_bytes=(world/'maps.fm').read_bytes()
    source_stats=Counter()
    runtime_stats=Counter()
    roughness=Counter()
    metallic=Counter()
    candidates={}
    validated_keys=set()
    for entry in exact:
        ident=entry['modelId'];mapid=entry['mapId']
        m=by[ident]
        assert m['mapId']==mapid and m['sha256']==entry['sourceSHA256'],ident
        gz=(root/m['path']).read_bytes()
        assert sha(gz)==m['gzipSHA256'],ident
        raw=gzip.decompress(gz)
        assert sha(raw)==m['sha256'],ident
        magic,version,length=struct.unpack_from('<4sII',raw)
        assert magic==b'glTF' and version==2 and length==len(raw),ident
        n,t=struct.unpack_from('<II',raw,12);assert t==0x4e4f534a
        j=json.loads(raw[20:20+n])
        pos=20+n
        bin_data=b''
        if pos<len(raw):
            n2,t2=struct.unpack_from('<II',raw,pos)
            assert t2==0x004e4942
            bin_data=raw[pos+8:pos+8+n2]
        image_keys={}
        for i in range(len(j.get('images',[]))):
            image_keys[i]=optimized_key(glb_image(j,bin_data,i))
            source_stats['images']+=1
        props_by_key=defaultdict(set)
        untextured=set()
        for mat in j.get('materials',[]):
            source_stats['materials']+=1
            p=mat.get('pbrMetallicRoughness',{})
            r=float(p.get('roughnessFactor',1.))
            met=float(p.get('metallicFactor',1.))
            roughness[round(r,4)]+=1
            metallic[round(met,4)]+=1
            source_stats['alpha_'+mat.get('alphaMode','OPAQUE')]+=1
            for key in ['normalTexture','occlusionTexture','emissiveTexture']:
                if key in mat:source_stats[key]+=1
            if 'metallicRoughnessTexture' in p:source_stats['metallicRoughnessTexture']+=1
            if 'baseColorTexture' not in p:
                # The converter merges no-image material groups. Scalar
                # properties are safe only if all of them agree in this model.
                if mat.get('alphaMode','OPAQUE')!='OPAQUE' or any(k in mat for k in ('normalTexture','occlusionTexture','emissiveTexture')) or 'metallicRoughnessTexture' in p:
                    untextured.add(None)
                else:untextured.add((r,met))
                continue
            source_stats['baseColorTexture']+=1
            texture=j['textures'][p['baseColorTexture']['index']]
            key=image_keys[texture['source']]
            # Only scalar factors, not mapped PBR or alternate uv. Source texture
            # identity alone cannot restore any other material feature.
            if 'metallicRoughnessTexture' in p or 'normalTexture' in mat or p['baseColorTexture'].get('texCoord',0)!=0:
                props_by_key[key].add(None)
            else:props_by_key[key].add((r,met))
        path=world/(('model_' if mapid.startswith('AUX.') else '')+mapid+'.fm')
        result={}
        for i,key in enumerate(surface_keys(path)):
            runtime_stats['surfaces']+=1
            if key is None:
                runtime_stats['noSharedTexture']+=1
                if len(untextured)==1 and None not in untextured:
                    r,met=next(iter(untextured))
                    runtime_stats['homogeneousColourCandidates']+=1
                    if abs(r-.84)>1e-4 or abs(met)>1e-4:
                        result[str(i)]={'roughness':r,'metallic':met,'imageKey':None}
                        runtime_stats['colourWouldChangeScalar']+=1
                else:runtime_stats['colourAmbiguousOrUnknown']+=1
                continue
            runtime_stats['sharedTexture']+=1
            if key not in validated_keys:
                offset,n=maps[key];data=maps_bytes[int(offset):int(offset)+int(n)]
                assert sha(data)[:24]==key,key
                img=Image.open(io.BytesIO(data));img.load()
                assert img.width<=384 and img.height<=384
                validated_keys.add(key)
            props=props_by_key.get(key,set())
            if not props:runtime_stats['noExactImageMatch']+=1
            elif len(props)!=1 or None in props:runtime_stats['ambiguousOrMapped']+=1
            else:
                r,met=next(iter(props))
                runtime_stats['exactScalarCandidates']+=1
                if abs(r-.84)>1e-4 or abs(met)>1e-4:
                    runtime_stats['wouldChangeScalar']+=1
                    result[str(i)]={'roughness':r,'metallic':met,'imageKey':key}
        if result:candidates[mapid]=result
    summary={'exactSourceModels':len(exact),'source':dict(source_stats),'roughnessHistogram':dict(sorted(roughness.items())),'metallicHistogram':dict(sorted(metallic.items())),'runtime':dict(runtime_stats),'validatedRuntimeTextureKeys':len(validated_keys),'candidateModels':len(candidates)}
    out.mkdir(parents=True,exist_ok=True)
    (out/'daisy_pbr_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    (out/'daisy_pbr_candidates.json').write_text(json.dumps({'schema':1,'summary':summary,'models':candidates},separators=(',',':'))+'\n')
    print(json.dumps(summary,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('source_root',type=Path);p.add_argument('world',type=Path);p.add_argument('exact',type=Path);p.add_argument('out',type=Path)
    a=p.parse_args()
    run(a.source_root,a.world,a.exact,a.out)
