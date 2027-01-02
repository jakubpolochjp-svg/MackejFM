"""Generate periodic material coefficients for a 6.4 m patch in linear RGB."""
from pathlib import Path
import numpy as np
from PIL import Image

def build():
    rng = np.random.default_rng(98)
    size = 512
    def band(n):
        grid = rng.normal(size=(n,n))
        u = np.arange(size)*n/size
        i = u.astype(int)
        f = u-i
        f = f*f*(3-2*f)
        j = (i+1)%n
        strip = grid[:,i]*(1-f)+grid[:,j]*f
        return strip[i]*(1-f[:,None])+strip[j]*f[:,None]
    coarse, middle, fine = band(5), band(17), band(59)
    granules = band(256)
    grit = band(512)
    # R mineral aggregate, G grass blades, B weathering.
    rock = .15*grit+.095*granules+.047*fine+.038*middle
    turf = .12*grit+.12*np.roll(grit,1,axis=0)+.078*fine+.062*middle
    weather = .113*coarse+.092*middle+.046*fine
    pixels = np.stack([rock,turf,weather],axis=2)
    pixels += .5-pixels.mean(axis=(0,1))
    return np.rint(255*pixels.clip(0,1)).astype('uint8')

if __name__ == '__main__':
    dest = Path(__file__).resolve().parents[1]/'world/street_detail.fm'
    Image.fromarray(build()).save(dest,format='PNG')
