import tempfile,unittest
from pathlib import Path
import numpy as np
from patch_height import sample_grid,blend_north,make_tiles,verify_tiles

class PatchTest(unittest.TestCase):
    def test_linear_source(self):
        z,x=np.indices((6,6),dtype=float)
        h=2*x+3*z
        p=sample_grid(h,[0,0,50,50],10,(0,0,40,40))
        self.assertAlmostEqual(float(p[4,6]),2*.2*6+3*.2*4,places=5)
    def test_exact_seam_and_fade(self):
        raw=np.full((30,65),12,dtype='<f4')
        seam=np.linspace(9,15,65,dtype='<f4')
        result=blend_north(raw,seam)
        self.assertTrue(np.array_equal(result[0],seam))
        self.assertTrue(np.array_equal(result[20],raw[20]))
    def test_tile_edges(self):
        w,d=128//2,96//2
        z,x=np.indices((2*d+1,2*w+1),dtype='<f4')
        grid=x*.1+z*.5
        rect=(0,0,256,192)
        with tempfile.TemporaryDirectory() as root:
            directory=Path(root)
            tiles=make_tiles(grid,directory,rect)
            self.assertEqual(len(tiles),4)
            self.assertEqual(verify_tiles(directory,tiles,grid,rect),4)

if __name__=='__main__':unittest.main()
