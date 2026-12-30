import csv
import math
import tempfile
import unittest
from pathlib import Path
from fps_report import COLS, load, report

class ReportTest(unittest.TestCase):
    def check_file(self,samples,header=COLS):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'test.csv';elapsed=0
            with p.open('w',newline='') as f:
                w=csv.writer(f);w.writerow(header)
                for ms,mode,eco in samples:
                    elapsed+=ms/1000;w.writerow((f'{elapsed:.4f}',f'{ms:.4f}',mode,eco,1280,720,8,7))
            return report(load(p))
    def test_stats(self):
        r=self.check_file([(16.0,'car',0)]*98+[(40.0,'car',0),(50.0,'car',0)])
        self.assertAlmostEqual(r['average_fps'],100000/(98*16+40+50));self.assertEqual(r['minimum_fps'],20)
        self.assertEqual(r['one_percent_low_fps'],20);self.assertEqual(r['p95_ms'],16)
        self.assertEqual(r['below_30_frames'],2);self.assertEqual(r['longest_below_30_sequence']['frames'],2)
        self.assertFalse(r['observed_30_fps_floor']);self.assertFalse(r['roughly_full_30s'])
    def test_modes(self):
        r=self.check_file([(20,'walk',0),(25,'car',1),(20,'car',1)])
        self.assertTrue(r['mixed_configuration']);self.assertEqual(len(r['groups']),2)
        self.assertTrue(r['observed_30_fps_floor'])
    def test_invalid(self):
        for samples in ([],[(math.nan,'car',0)],[(0,'car',0)],[(10,'x',0)],[(20,'bus',3)]):
            with self.assertRaises(ValueError):self.check_file(samples)
        with self.assertRaises(ValueError):self.check_file([(20,'car',0)],('bad',))
    def test_full(self):
        r=self.check_file([(16.6667,'car',0)]*1800)
        self.assertTrue(r['roughly_full_30s']);self.assertTrue(r['observed_30_fps_floor'])
        self.assertAlmostEqual(r['average_fps'],60,places=3)
if __name__=='__main__':unittest.main()
