"""Recover window assemblies from the exact panel sequence of build_landmarks107."""
import hashlib
import io
import json
from pathlib import Path
import struct
import zlib
import numpy as np

DATUM = dict(nadrazi=-30.78, richtr=-30.38, kb=-30.98, mcd=-32.98, kovarna=-20.25)
WORLD = Path(__file__).resolve().parents[1] / 'world'


def packed(hex_code):
    linear = (np.array(list(bytes.fromhex(hex_code)))/255.)**2.2
    return np.rint(255*(1.055*linear**(1/2.4)-.055)).astype('u1')


def collect(site):
    source = (WORLD/f'site_{site}.fm').read_bytes()
    stream = io.BytesIO(zlib.decompress(source[8:]))

    def field():
        return stream.read(struct.unpack('<I', stream.read(4))[0])

    for part in range(struct.unpack_from("<I",source,4)[0]):
        positions, _, colors, _, indices, tex = [field() for _ in range(6)]
        if not tex:break
    assert not tex
    p = np.frombuffer(positions,'<f4').reshape(-1,3)
    c = np.frombuffer(colors,'u1').reshape(-1,4)[:,:3]
    faces = np.frombuffer(indices,'<i4').reshape(-1,3)
    transoms = np.flatnonzero((c[faces]==packed('68848d')).all(axis=(1,2)))
    assert len(transoms)>0 and len(transoms)%2==0
    tags = {}
    for j in transoms[::2]:
        base = np.unique(faces[j-2:j])
        top = np.unique(faces[j:j+2])
        assert len(base)==len(top)==4
        door = (c[base]==packed('233840')).all()
        assert door or (c[base]==packed('395866')).all()
        # The second pane begins 2.5% above centre, six mm farther out.
        center = p[base].mean(axis=0)
        height = np.ptp(p[base,1])
        delta = p[top].mean(axis=0)-center
        assert abs(delta[1]-.24*height)<.001 and abs(np.linalg.norm(delta[[0,2]])-.006)<.001
        ids = set(map(int,np.r_[base,top]))
        # Three trim boxes follow every transom. Twelve alternating glass
        # and masonry segments then form the optional arched upper light.
        start = j+2+36
        arc = faces[start:start+36:3]
        if len(arc)==12 and (c[arc]==packed('395866')).all():
            assert np.max(abs(p[arc,0]-center[0]))<2.
            ids.update(map(int,arc.ravel()))
        seed = hashlib.sha256(site.encode()+center.tobytes()).digest()[0]
        if door or site=='mcd':seed=175+seed%80
        for i in sorted(ids):
            assert i not in tags
            tags[i]=[max(2,seed),round(float(np.clip((p[i,1]-center[1])/height+.5,0,1))*255)]
    print(site,len(transoms)//2,len(tags))
    return dict(base=DATUM[site],part=part,sha256=hashlib.sha256(source).hexdigest(),vertices=len(p),
                tags=[v for i,t in tags.items() for v in [i,*t]])


if __name__=='__main__':
    data={'site_'+key:collect(key) for key in ['nadrazi','richtr','kb','mcd','kovarna']}
    (WORLD/'landmark_glass.fm').write_text(json.dumps(data,separators=(',',':')))
