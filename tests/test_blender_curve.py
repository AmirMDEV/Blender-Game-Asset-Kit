"""Headless regression for real toroidal geometry and a projected normal atlas."""
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from portable import material_policy,verify_transfer


class CurvedReceiver(unittest.TestCase):
    @unittest.skipUnless(os.environ.get('BLENDER_EXE'),'Set BLENDER_EXE for Blender integration')
    def test_automatic_receiver(self):
        from tests.check_portable import run_blender
        with TemporaryDirectory(prefix='curve-test-') as folder:
            root=Path(folder)
            run_blender('tests/blender_curve_fixture.py',root)
            high=root/'Flute.blend'
            source=high.read_bytes()
            run_blender('tests/blender_curve_controls.py',root)
            dest=root/'Prepared'
            run_blender('portable/curve_proxy.py', high,dest,'--middle-px',180)
            data=json.loads((dest/'Receivers.json').read_bytes())
            self.assertEqual(data['bakeParts'],['Flute'])
            part,=data['parts']
            trial=part['trials'][-1]
            self.assertLess(part['proxyTriangles'],part['sourceTriangles'])
            self.assertLessEqual(trial['silhouettePx'],.25)
            self.assertLessEqual(trial['deviationPx'],.5)
            game=root/'Game'
            run_blender('portable/export_game.py',dest/'Master.blend',game,'--size',512,
                        '--bake-parts','Flute','--adaptive',180,90)
            record=json.loads((game/'Export.json').read_bytes())
            material_policy.check_mode(record,'on',['Flute'])
            for i,row in enumerate(record['levels']):
                details=verify_transfer.inspect_glb(game/row['file'],row,record['normalTransfers'],i==0)
                self.assertEqual(details['Flute']['triangles'],
                                 part['proxyTriangles'] if i else part['sourceTriangles'])
                if i:
                    self.assertGreater(details['Flute']['reliefTexels'],16)
            self.assertEqual(high.read_bytes(),source)


if __name__=='__main__':
    unittest.main()
