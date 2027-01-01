"""Remove generic office windows from two sole-owner shop shells."""
import numpy as np
import struct,zlib,pack,json
for block,id,table in [('block_18_20','BU.29700655','blocks'),('suburb_27_20','OB.91392426','suburbs')]:
    assert dict(json.loads((pack.out/(table+'.fm')).read_text()))[block]==[id]
    path=pack.out/(block+'.fm')
    buf=path.read_bytes()
    size,count=struct.unpack_from('<II',buf)
    raw=bytearray(zlib.decompress(buf[8:]))
    assert len(raw)==size and count==1
    fields=[]
    off=0
    for _ in range(6):
        length=struct.unpack_from('<I',raw,off)[0]
        fields.append(memoryview(raw)[off+4:off+4+length])
        off+=4+length
    colors=np.frombuffer(fields[2],'u1').reshape(-1,4)
    uv=np.frombuffer(fields[3],'<f4').reshape(-1,2)
    mask=uv[:,0]>=0
    colors[mask,:3]=[206,206,196]
    uv[mask,0]=-1
    path.write_bytes(buf[:8]+zlib.compress(raw,6))
