"""Index large vertical faces in the most distant existing house LOD.
Only offsets are stored. Runtime always fetches actual current vertices.
"""
import json
import struct
import zlib
from pathlib import Path
import numpy as np

WORLD = Path(__file__).resolve().parents[1] / "world"
def select_faces(key, runs):
    raw = (WORLD / (key + ".fm")).read_bytes()
    size, count = struct.unpack_from("<II", raw)
    buf = zlib.decompress(raw[8:])
    assert size == len(buf) and count == len(runs)
    offset = 0
    chosen = []
    for part in range(count):
        fields = []
        for _ in range(6):
            n, = struct.unpack_from("<I", buf, offset)
            offset += 4
            fields.append(memoryview(buf)[offset:offset+n])
            offset += n
        pos = np.frombuffer(fields[0], "<f4").reshape(-1, 3)
        idx = np.frombuffer(fields[4], "<i4")
        if runs[part]:
            idx = np.concatenate([idx[a:a+n] for a, n in zip(runs[part][::2], runs[part][1::2])])
        tri = pos[idx.reshape(-1, 3)]
        normal = np.cross(tri[:,1]-tri[:,0], tri[:,2]-tri[:,0])
        twice_area = np.linalg.norm(normal, axis=1)
        for i in np.flatnonzero((twice_area >= 12) & (abs(normal[:,1]) < .08 * twice_area)):
            chosen.append((float(twice_area[i]), part, int(i)*3))
    assert offset == len(buf)
    out = {}
    for _, part, index in sorted(chosen, reverse=True)[:48]:
        out.setdefault(part, []).append(index)
    return out

if __name__ == "__main__":
    models = {}
    for name in ["new_lod", "detail"]:
        models.update(json.loads((WORLD / (name+".fm")).read_text()))
    output = {}
    for key, runs in sorted(models.items()):
        if key.startswith("AUX.") or key in ("BU.29274919","BU.29274925"):
            continue
        selected = select_faces(key, runs)
        if selected:
            output[key] = selected
    print(len(output), "houses")
    (WORLD/"wall_faces.fm").write_text(json.dumps(output,separators=(",",":")))
