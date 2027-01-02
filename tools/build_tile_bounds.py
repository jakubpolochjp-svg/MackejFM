"""Conservative bounds for every sample read by region.gdshader."""
import hashlib
from pathlib import Path
import zlib
import numpy as np

world = Path(__file__).resolve().parents[1]/'world'
for name, step, nx, nz in [('region',1,16,21),('outer',2,50,40)]:
    data = zlib.decompress((world/(name+'.fm')).read_bytes())
    w, d = 128//step, 96//step
    heights = np.frombuffer(data,'<f4').reshape(nz*d+1,nx*w+1)
    assert np.isfinite(heights).all()
    bounds = []
    for z in range(nz):
        for x in range(nx):
            # One texel apron for bilinear filtering near tile boundaries.
            chunk = heights[max(0,z*d-1):(z+1)*d+2,max(0,x*w-1):(x+1)*w+2]
            bounds.append((np.floor(chunk.min())-1,np.ceil(chunk.max())+1))
    arr = np.array(bounds,dtype='<f4')
    print(name,arr.min(),arr.max(), np.mean(arr[:,1]-arr[:,0]))
    (world/(name+'_bounds.fm')).write_bytes(hashlib.sha256(data).digest()+arr.tobytes())
