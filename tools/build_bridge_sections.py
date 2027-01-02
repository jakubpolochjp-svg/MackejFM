"""Pack exact spatially grouped draw surfaces. No welding or collision edits."""
import hashlib
import json
from pathlib import Path
import struct
import zlib

import numpy as np

WORLD = Path(__file__).resolve().parents[1] / "world"
SOURCES = {"rubik81_adjusted_girders":320, "rubik81_deck_outer":320, "fryda_bridge":120}


def groups(center, ids, limit):
    lo, hi = center[ids].min(0), center[ids].max(0)
    axis = (hi-lo).argmax()
    if hi[axis]-lo[axis] <= limit:
        yield ids
        return
    mask = center[ids,axis] < (lo[axis]+hi[axis])/2
    yield from groups(center, ids[mask], limit)
    yield from groups(center, ids[~mask], limit)


def pack(name, limit):
    raw = (WORLD/(name+".fm")).read_bytes()
    size, count = struct.unpack_from("<II", raw)
    src = zlib.decompress(raw[8:])
    assert count == 1 and len(src) == size
    fields = []
    offset = 0
    for _ in range(6):
        n, = struct.unpack_from("<I", src, offset)
        offset += 4
        fields.append(src[offset:offset+n])
        offset += n
    assert offset == size and not fields[-1]
    attributes = [np.frombuffer(data,"u1").reshape(-1,w)
                  for data,w in zip(fields,[12,12,4,8])]
    pos = np.frombuffer(fields[0],"<f4").reshape(-1,3)
    faces = np.frombuffer(fields[4],"<i4").reshape(-1,3)
    center = pos[faces].mean(1)[:,[0,2]]
    parts = list(groups(center,np.arange(len(faces)),limit))
    assert np.array_equal(np.sort(np.concatenate(parts)),np.arange(len(faces)))
    out = bytearray()
    for ids in parts:
        source = faces[ids]
        used, local = np.unique(source, return_inverse=True)
        local = local.reshape(source.shape).astype("<i4")
        assert np.array_equal(used[local],source)
        # Reindex entire vertices, retaining all normal, UV and color seams.
        for data in [a[used].tobytes() for a in attributes]+[local.tobytes(),b'']:
            out.extend(struct.pack("<I",len(data)))
            out.extend(data)
    packed = struct.pack("<II",len(out),len(parts))+zlib.compress(out,6)
    (WORLD/(name+"_sections.fm")).write_bytes(packed)
    print(name,len(faces),len(parts),len(packed))
    return dict(source=hashlib.sha256(raw).hexdigest(),output=hashlib.sha256(packed).hexdigest(),
                faces=len(faces),sections=len(parts))


if __name__ == "__main__":
    data = {name:pack(name, limit) for name,limit in SOURCES.items()}
    (WORLD/"bridge_sections.fm").write_text(json.dumps(data,indent=2)+"\n")
