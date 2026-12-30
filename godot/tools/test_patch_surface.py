import unittest,numpy as np
from patch_surface import render,runs

class SurfaceTest(unittest.TestCase):
    def test_paint(self):
        # synthetic rectangle, horizontal road, horizontal sidewalk and vertical stream
        data={'a':[('p',[0,0,320,0,320,240,0,240])],
          'w':[],'l':[[2,[240,0,240,240]]],
          'r':[['road','residential',False,'asphalt',[[0,8],[32,8]],5,0],
               ['walk','footway',False,'paving',[[0,17],[16,17]],2,0]]}
        base,field=render(data,(0,0,32,24))
        self.assertEqual(base.shape,(24,32,3))
        self.assertGreaterEqual(field[8,5,1],128)
        self.assertGreaterEqual(field[17,5,2],128)
        self.assertGreaterEqual(field[3,24,0],230)
        self.assertEqual(field[8,24,0],0) # road takes priority over water in mask, like legacy
    def test_runs(self):
        self.assertEqual(runs(np.array([False,True,True,False,True,False])),2)
if __name__=='__main__':unittest.main()
