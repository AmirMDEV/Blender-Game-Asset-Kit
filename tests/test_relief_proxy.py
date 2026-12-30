"""Decision, coverage and exported Cycles projection checks for a non-grip part."""
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from portable import decisions, material_policy, verify_transfer


class ReliefProjection(unittest.TestCase):
    def test_estimates_ignore_feature_names(self):
        for kind in ('stamp','groove','unclassified'):
            spec = dict(kind=kind,triangles=324,proxyTriangles=12,depthMM=.1,lastLevel=2)
            drawing = dict(decide=['A'],protected=[],spanMM=40,middlePx=180,estimates={'A':spec})
            plan = {'A':dict(action='normal',why='Recess projects below half a pixel')}
            row = decisions.estimates(drawing)['A']
            self.assertEqual(row['middleReliefPx'],.45)
            self.assertEqual(decisions.check_estimates(drawing,plan)['bakeParts'],['A'])
            for field,value in [('lastLevel',1),('depthMM',.15),('proxyTriangles',324)]:
                original = spec[field]
                spec[field] = value
                with self.assertRaises(ValueError):
                    decisions.check_estimates(drawing,plan)
                spec[field] = original
            drawing['protected'] = ['A']
            with self.assertRaises(ValueError):
                decisions.check_estimates(drawing,plan)

    def test_coverage(self):
        tri = np.array([[[0.,0.],[1.,0.],[0.,1.]]])
        ids = material_policy.projection_pixels(tri,32)
        self.assertEqual(len(ids),31*32//2)
        self.assertTrue(np.all(ids//32 + ids%32 < 31))
        self.assertTrue(np.array_equal(ids,material_policy.projection_pixels(tri[:,::-1],32)))
        with self.assertRaises(ValueError):
            material_policy.projection_pixels(tri*2,32)

    @unittest.skipUnless(os.getenv('BLENDER_EXE'),'Set BLENDER_EXE for Blender integration')
    def test_embossed_plate(self):
        from tests.check_portable import run_blender
        with TemporaryDirectory(prefix='paired-relief-') as temp:
            root = Path(temp)
            run_blender('tests/relief_fixture.py',root)
            source = root/'Plate.blend'
            original = source.read_bytes()
            common = ('--size',256,'--bake-parts','Plaque')
            for mode in ('on','off','auto'):
                folder = root/mode
                extra = ('--ratios',.7,.4) if mode == 'auto' else ('--adaptive',180,90)
                run_blender('portable/export_game.py',source,folder,*common,'--normal-map',mode,*extra)
                export = json.loads((folder/'Export.json').read_bytes())
                material_policy.check_mode(export,mode,['Plaque'])
                if mode == 'off':
                    material_policy.check_geometry(folder,export['levels'],['Plaque'])
                    self.assertNotIn('normalTransfers',export)
                for index,row in enumerate(export['levels']):
                    path = folder/row['file']
                    baked = material_policy.readback(path,row)
                    self.assertEqual('Normal' in baked,mode == 'on' or (mode == 'auto' and index > 0))
                    if mode == 'off':
                        continue
                    results = verify_transfer.inspect_glb(path,row,export['normalTransfers'],index==0)
                    if index:
                        self.assertEqual(results['Plaque']['triangles'],14)
                        self.assertGreater(results['Plaque']['reliefTexels'],100)
                        projection = export['normalTransfers'][0]['projectionChecks']
                        self.assertGreater(projection['MetalRough']['maximum'][2],.9)
                        self.assertLess(projection['MetalRough']['minimum'][2],.1)
                        self.assertGreater(projection['MetalRough']['maximum'][1],.5)
                        self.assertLess(projection['MetalRough']['minimum'][1],.3)
                        self.assertGreater(projection['Base']['maximum'][0],.8)
            for case,master,args in (
                    ('bad',root/'Misaligned.blend',()),
                    ('protected',source,('--adaptive',180,90,'--protect-parts','Plaque')),
                    ('large',source,('--adaptive',400,90))):
                run_blender('portable/export_game.py',master,root/case,*common,*args,expected=1)
                self.assertFalse((root/case/'Export.json').exists())
            self.assertEqual(original,source.read_bytes())


if __name__ == '__main__':
    unittest.main()
