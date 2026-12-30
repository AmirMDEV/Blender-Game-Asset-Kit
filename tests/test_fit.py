"""Build the actual Relay master and prove that blocked openings fail a second inspection."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from fit import inspect


class PhysicalFit(unittest.TestCase):
    def test_buried_hardware_and_obstructed_bores_fail(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = ROOT / 'samples/field.py'
            env = dict(os.environ, RELAY_AUTHOR=str(source), PYTHONDONTWRITEBYTECODE='1')
            result = subprocess.run([sys.executable, '-B', ROOT / 'tools/design.py', 'sections', root],
                                    env=env, capture_output=True, text=True,
                                    creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
            self.assertEqual(result.returncode, 0, result.stderr)
            good = json.loads((root / 'Design/Fit.json').read_text())
            self.assertTrue(good['passed'])
            # Offset the cut housing and bury the right side screw heads.
            with np.load(root / 'Design/Master.npz', allow_pickle=False) as z:
                modified = {key:z[key] for key in z.files}
            i = 0
            for group, name, _, _, _, count, _ in json.loads(str(modified['desc'])):
                if name == 'Gas assisted moulding':
                    modified['pos'][i:i+count,2] -= 12
                if group == 'WallR' and name == 'T20 drive':
                    modified['pos'][i:i+count,0] -= 9
                i += count
            np.savez(root / 'bad.npz', **modified)
            bad = inspect(root / 'bad.npz')
            self.assertFalse(bad['passed'])
            self.assertEqual(bad['measured']['visiblePlateHeads1'],0)
            self.assertLess(bad['measured']['clearBore27.5'],.99)
