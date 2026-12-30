"""Preserve explicit source alpha settings without changing geometry or textures.

Run after pack.py/neighborhood.py against the same verified source registry.
The format does not contain roughness, metallic, normal maps or emission:
never infer them from file names or alphaMode. The sidecar only controls
surfaces whose group points at an explicit extraMaterials record.
"""
import base64, gzip, hashlib, json, struct, zlib
from collections import Counter
from pack import root, src, out, js, load

def packed_counts(key):
    p=out/(('model_' if key.startswith('AUX.') else '')+key+'.fm')
    raw=p.read_bytes()
    size, count=struct.unpack_from('<II',raw)
    data=zlib.decompress(raw[8:])
    assert len(data)==size, key
    cursor=0
    counts=[]
    for _ in range(count):
        fields=[]
        for _ in range(6):
            n,=struct.unpack_from('<I',data,cursor)
            cursor+=4
            fields.append(n)
            cursor+=n
        counts.append(fields[4]//4)
    assert cursor==len(data),key
    return counts

def collect():
    core={row[0]:row for row in load(out/'houses.fm')}
    stream={row[0]:row for row in load(out/'neighborhood.fm')}
    assert not core.keys() & stream.keys()
    # Follow the same special-model selection as pack.buildings().
    special={'BP-'+str(q['ids'][0]):q for q in js(src/'zamecka.js')['models']}
    seen=set()
    stats=Counter()
    result={}
    def add(key,m,row):
        assert key not in seen,key
        seen.add(key)
        groups=[(a,b,slot) for a,b,slot in m.get('groups',[(0,3*row[5],0)]) if b]
        count=packed_counts(key)
        assert count==[int(b) for _,b,_ in groups],(key,count,[b for _,b,_ in groups])
        assert sum(count)==row[5]*3,key
        images=m.get('images',[])
        extra=m.get('extraMaterials',[])
        result_for_model={}
        for i,(_,_,slot) in enumerate(groups):
            stats['surfaces']+=1
            if slot<=len(images):
                continue
            props=extra[slot-len(images)-1]
            mode=props['alphaMode']
            assert mode in ('BLEND','MASK','OPAQUE'),(key,props)
            opacity=float(props.get('opacity',1))
            cutoff=float(props.get('cutoff',.5))
            assert 0<=opacity<=1 and 0<=cutoff<=1,key
            assert -1<=props['image']<len(images),key
            result_for_model[str(i)]={'mode':mode,'opacity':opacity,'cutoff':cutoff,'textured':props['image']>=0}
            stats[mode]+=1
        if result_for_model:
            result[key]=result_for_model
    for p in sorted(src.glob('square-block-??.js')):
        for m in js(p):
            if m['id'] in core:
                add(m['id'],special.get(m['modelId'],m),core[m['id']])
    cat=js(src/'city-stream-catalog.js')
    for cell in cat['cells']:
        blob=(src/cell['file']).read_bytes()
        assert hashlib.sha256(blob).hexdigest()==cell['sha256'],cell['file']
        d=json.loads(gzip.decompress(base64.b64decode(blob.split(b'"')[3])))
        for m in d['models']:
            key=m['id']
            if key in stream:
                assert key in cell['ids'] and m['modelId']==stream[key][6],key
                add(key,m,stream[key])
    assert seen==set(core)|set(stream),(len(seen),len(core),len(stream))
    data={'schema':1,'models':result,'counts':{'validatedModels':len(seen),'explicitModels':len(result),**stats}}
    (out/'material_alpha.fm').write_text(json.dumps(data,sort_keys=True,separators=(',',':'))+'\n')
    print(data['counts'])
if __name__=='__main__':collect()
