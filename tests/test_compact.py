from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import exercise
import make


class Compact(unittest.TestCase):
    def test_dispatch(self):
        for stage, flags in (
            ('art', ['--pressure','frequent','--wipe','left','--transfer','outboard']),
            ('finish',['--author','a','--reviewer','b','--finding','I reviewed every visible control and seam.'])):
            with patch.object(sys, 'argv', ['make.py',stage,'job',*flags]), patch.object(make,stage) as fn:
                make.main()
                job,args=fn.call_args.args
                self.assertEqual(job,Path('job').resolve())
                self.assertEqual(args.job,Path('job'))

    def test_compact_inputs_and_stable_geometry(self):
        import numpy as np
        with TemporaryDirectory() as folder:
            items=exercise.prepare('compact',Path(folder)/'production')['sha256']
            self.assertIn('samples/field.py',items)
            self.assertIn('make.py',items)
            self.assertNotIn('docs/trials/sol_recipe.py',items)
        a=make.spec('frequent','left','outboard')
        b=make.spec('light','right','inboard')
        self.assertEqual(make.recipe(a),make.recipe(a))
        x,y={},{}
        exec(make.recipe(a),x)
        exec(make.recipe(b),y)
        from tooling import rect
        for u in range(-80,81):
            np.testing.assert_array_equal(x['hand'](u,0,rect),y['hand'](u,0,rect))
        self.assertNotEqual(x['drag_marks'](),y['drag_marks']())
        self.assertNotEqual(x['charging_pad'](lambda *a:a),y['charging_pad'](lambda *a:a))
        spot=lambda *a: .4
        self.assertGreater(x['pressure'](spot,0,0),y['pressure'](spot,0,0))
