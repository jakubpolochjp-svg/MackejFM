"""Rebuild near-ground index buffers. Keep all original positions and tile seams."""
from pathlib import Path
import hashlib
import struct
import zlib
import numpy as np

WORLD = Path(__file__).resolve().parents[1] / 'world'
W = 129


def simplify(y):
    # Two 2m triangles per block. Keep a midpoint unless BOTH incident
    # triangles fit their corner plane within 1.5mm. Both old and new
    # interpolants then lie within that tolerance of the same plane.
    a = np.arange(y.size).reshape(97, W)[:-1:2, :-1:2].ravel()
    tri = np.vstack([np.column_stack((a, a+2, a+258)),
                     np.column_stack((a+260, a+258, a+2))])
    end = np.roll(tri, -1, axis=1)
    mid = (tri+end)//2
    h = y.flatten().astype(float)
    safe = np.max(abs(h[mid]-(h[tri]+h[end])/2), axis=1) <= .0015
    keep = np.bincount(mid[safe].ravel(), minlength=h.size)[mid] != 2
    result = []
    for corners, mids, mask in zip(tri.tolist(), mid.tolist(), keep.tolist()):
        n = sum(mask)
        if n == 0:
            result.append(corners)
            continue
        if n == 1:
            i = mask.index(True)
            p, q, r = corners[i:] + corners[:i]
            result.extend([(p,mids[i],r), (mids[i],q,r)])
            continue
        i = (mask.index(False)-1)%3 if n == 2 else 0
        p,q,r = corners[i:] + corners[:i]
        m,o,s = mids[i:] + mids[:i]
        result.append((p,m,s))
        if n == 2:
            result.extend([(m,q,r), (m,r,s)])
        else:
            result.extend([(m,q,o), (s,o,r), (m,o,s)])
    faces = np.array(result, dtype='<i4')
    # Positive signed area, full coverage, opposite directed edge pairs
    # internally and the exact 448 one-metre edges on the perimeter.
    x,z = faces%W, faces//W
    area = (x[:,1]-x[:,0])*(z[:,2]-z[:,0])-(x[:,2]-x[:,0])*(z[:,1]-z[:,0])
    assert area.min()>0 and area.sum()==128*96*2
    edges = (faces*y.size + np.roll(faces,-1,axis=1)).ravel()
    reverse = (edges%y.size)*y.size + edges//y.size
    assert np.unique(edges).size == edges.size
    outside = np.setdiff1d(edges, reverse, assume_unique=True)
    b = np.arange(y.size).reshape(97,W)
    rim = np.concatenate([b[0,:-1], b[:-1,-1], b[-1,:0:-1], b[:0:-1,0]])
    assert np.array_equal(np.sort(outside),np.sort(rim*y.size+np.roll(rim,-1)))
    return faces.tobytes()


if __name__ == '__main__':
    raw = (WORLD/'height.fm').read_bytes()
    h = np.frombuffer(raw, '<f4').reshape(577,897)
    output = bytearray(hashlib.sha256(raw).digest())
    total = 0
    for i in range(42):
        x,z = (i%7)*128, (i//7)*96
        data = simplify(h[z:z+97,x:x+129])
        total += len(data)//12
        compressed = zlib.compress(data, 3)
        output.extend(struct.pack('<II',len(data),len(compressed)))
        output.extend(compressed)
    print(total, 'triangles,', len(output), 'bytes')
    (WORLD/'terrain_indices.fm').write_bytes(output)
