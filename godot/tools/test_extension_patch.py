"""Portable four-side orientation tests plus byte-identical west data QA."""
import tempfile, pathlib, sys, json, unittest, zlib
import numpy as np
from extension_patch import orient,unorient,side,baked_seam,old_overlap,run,OLD
from patch_height import blend_north
class OrientationTests(unittest.TestCase):
    def test_roundtrip(self):
        a=np.arange(3*5*3).reshape(3,5,3)
        for edge in ['north','south','west','east']:
            self.assertTrue(np.array_equal(a,unorient(orient(a,edge),edge)))
    def test_side_and_seam(self):
        cases=[((-984,2334,40,3102),'east'),((6440,-738,7464,30),'west'),((40,3102,1064,3870),'north'),((40,-1506,1064,-738),'south')]
        old=np.arange(1921*3201,dtype=float).reshape(1921,3201)
        for rect,edge in cases:
            self.assertEqual(side(rect),edge)
            seam=baked_seam(old,rect,edge,2,True)
            arr=np.zeros(((rect[3]-rect[1])//2+1,(rect[2]-rect[0])//2+1))
            result=unorient(blend_north(orient(arr,edge),seam),edge)
            self.assertTrue(np.array_equal(orient(result,edge)[0],seam))
            self.assertTrue(np.array_equal(orient(result,edge)[20],orient(arr,edge)[20]))
    def test_old_overlap_order(self):
        a=np.zeros((3840,6400,3),dtype=np.int16)
        a[:,:8,0]=np.arange(8)
        a[:,-8:,0]=np.arange(8)
        e=old_overlap(a,(-984,2334,40,3102),'east')
        w=old_overlap(a,(6440,-738,7464,30),'west')
        self.assertTrue(np.array_equal(e[:,0,0],np.arange(7,-1,-1)))
        self.assertTrue(np.array_equal(w[:,0,0],np.arange(8)))
def reproduce(source,inner,world,patch='west14'):
    world=pathlib.Path(world)
    expected=world/'patches'/patch
    with tempfile.TemporaryDirectory() as td:
        dest=pathlib.Path(td)
        rect={'west14':(-984,2334,40,3102),'riviera14':(1576,3102,2600,3870),'dobraeast14':(6440,798,7464,1566)}[patch]
        h,s=run(source,inner,world,dest,rect)
        assert h['tileCount']==64 and h['exactOldSeamSamples']==(385 if patch in ('west14','dobraeast14') else 513) and h['exactSharedTileEdges']==112
        assert s['overlapMatchPercent']>99.9 and max(s['overlapChannelMaxDelta'])<=1
        if patch=='west14':
            assert s['roadSeamSegmentsOld']==s['roadSeamSegmentsNew']==s['roadSeamSegmentsPaired']==14
            assert s['walkSeamSegmentsOld']==s['walkSeamSegmentsNew']==s['walkSeamSegmentsPaired']==8
        elif patch=='riviera14':
            assert s['roadSeamSegmentsOld']==s['roadSeamSegmentsNew']==s['roadSeamSegmentsPaired']==7
            assert s['walkSeamSegmentsOld']==s['walkSeamSegmentsNew']==12 and s['walkSeamSegmentsPaired']==10
            assert s['waterSeamSegmentsOld']==s['waterSeamSegmentsNew']==s['waterSeamSegmentsPaired']==3
        else:
            assert s['roadSeamSegmentsOld']==s['roadSeamSegmentsNew']==s['roadSeamSegmentsPaired']==1
            assert s['walkSeamSegmentsOld']==s['walkSeamSegmentsNew']==s['walkSeamSegmentsPaired']==0
            assert s['waterSeamSegmentsOld']==s['waterSeamSegmentsNew']==s['waterSeamSegmentsPaired']==0
            assert s['exactOverlapPixels']==6142 and s['generatedOldOverlapPixels']==6144
        for p in dest.rglob('*'):
            if p.is_file():assert p.read_bytes()==(expected/p.relative_to(dest)).read_bytes(),str(p)
        print(f'PASS 69 byte-identical {patch} terrain/surface files, exact height seams and verified mask crossings')
if __name__=='__main__':
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(OrientationTests)
    assert unittest.TextTestRunner().run(suite).wasSuccessful()
    reproduce(sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4] if len(sys.argv)>4 else 'west14')
