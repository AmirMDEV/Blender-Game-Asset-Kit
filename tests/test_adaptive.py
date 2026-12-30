"""Run with the kit Python and NumPy. No Blender or production files needed."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'portable'))
from adaptive import columns, convex_sections


class ChordTest(unittest.TestCase):
    def test_nested_levels_and_crease(self):
        a = np.arange(96)*np.pi/48
        rings = np.stack([np.column_stack((rx*np.cos(a),ry*np.sin(a),np.full_like(a,z)))
                          for rx,ry,z in ((27,22,0),(60,20,1),(31,35,2))])
        last = list(range(len(a)))
        for pixels in (420,190):
            tolerance = .4*260/pixels
            keep, error = columns(rings, {3,17}, tolerance)
            self.assertTrue({3,17} <= set(keep) < set(last))
            self.assertLessEqual(error,tolerance)
            # Independent point-by-point verification against each retained chord.
            worst = 0
            for section in rings:
                for i,j in zip(keep,keep[1:]+[len(a)]):
                    v = section[j%len(a)]-section[i]
                    for p in section[i+1:j]:
                        offset = p-section[i]
                        factor = min(1,max(0,np.dot(offset,v)/np.dot(v,v)))
                        worst = max(worst,np.linalg.norm(offset-factor*v))
            self.assertAlmostEqual(error,worst)
            last = keep

    def test_pinned_profile_and_repeatability(self):
        rings = np.random.default_rng(42).normal(size=(5,32,3))
        ids = list(range(32))
        self.assertEqual(columns(rings,ids,1e3),(ids,0.))
        self.assertEqual(columns(rings,[],0.),(ids,0.))
        self.assertEqual(columns(rings,[],1.2),columns(rings,[],1.2))

    def test_slots_and_twisted_caps_are_ineligible(self):
        a = np.arange(16)*np.pi/8
        rings = np.stack([np.column_stack((np.cos(a),np.sin(a),np.full_like(a,z)))
                          for z in (0,1)])
        self.assertTrue(convex_sections(rings))
        rings[1,0,0] = .2
        self.assertFalse(convex_sections(rings))
        rings[1,0] = (1,0,1.2)
        self.assertFalse(convex_sections(rings))


if __name__ == '__main__':
    unittest.main()
