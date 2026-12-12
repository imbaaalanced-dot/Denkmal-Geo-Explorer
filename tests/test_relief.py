import unittest
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import numpy as np
from build_relief import residual, multi_hillshade, skyview

class ReliefTests(unittest.TestCase):
    def test_flat(self):
        z=np.full((101,101),150,dtype=np.float32)
        self.assertAlmostEqual(float(residual(z,5)[50,50]),0,places=3)
        self.assertAlmostEqual(float(skyview(z)[50,50]),1,places=6)
        self.assertAlmostEqual(float(multi_hillshade(z)[50,50]),np.sin(np.radians(35)),places=5)
    def test_pit_and_mound(self):
        z=np.full((101,101),150,dtype=np.float32)
        z[49:52,49:52]-=2
        self.assertLess(float(residual(z,5)[50,50]),-1.5)
        self.assertLess(float(skyview(z)[50,50]),1)
        z[49:52,49:52]+=4
        self.assertGreater(float(residual(z,5)[50,50]),1.5)
    def test_no_edge_extrapolation(self):
        z=np.full((101,101),150,dtype=np.float32)
        self.assertTrue(np.isnan(skyview(z)[0,0]))
        self.assertTrue(np.isnan(residual(z,15)[0,0]))
if __name__=="__main__":
    unittest.main()
