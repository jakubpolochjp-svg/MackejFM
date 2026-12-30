"""Small analytic fixtures for coverage audit metric areas/line clipping."""
import unittest
import numpy as np
from coverage_audit import area, clip_polygon, contains, segment_length, snap, RECT

class CoverageTest(unittest.TestCase):
    def test_rectangle(self):
        p=np.array([[-2.,-2.],[2.,-2.],[2.,2.],[-2.,2.]])
        self.assertAlmostEqual(area(p),16.)
        self.assertAlmostEqual(area(clip_polygon(p,(-1.,-1.,1.,1.))),4.)
        self.assertEqual(contains(p,np.array([[0.,0.],[3.,0.],[-3.,0.]])).tolist(),[True,False,False])
    def test_line(self):
        r=(-1.,-1.,1.,1.)
        self.assertAlmostEqual(segment_length(np.array([-2.,0.]),np.array([2.,0.]),r),2.)
        self.assertAlmostEqual(segment_length(np.array([-2.,-2.]),np.array([2.,2.]),r),2*np.sqrt(2))
        self.assertEqual(segment_length(np.array([2.,0.]),np.array([2.,1.]),r),0.)
    def test_tile_alignment(self):
        self.assertEqual(snap(RECT,pad=0),list(RECT))
        self.assertEqual(snap((-6076.9,-3713.7,7475.8,7176.4)),[-6232.,-3810.,7592.,7326.])

if __name__=='__main__':unittest.main()
