"""Run with BLENDER_EXE set to exercise a damaged Cycles bake and real GLBs."""
import json
import os
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from portable import material_policy as policy


class MaterialPolicy(unittest.TestCase):
    def test_modes(self):
        self.assertTrue(policy.normal_enabled('on',False,[]))
        self.assertFalse(policy.normal_enabled('auto',False,[]))
        self.assertTrue(policy.normal_enabled('auto',True,[]))
        self.assertTrue(policy.normal_enabled('auto',False,['Grip']))
        self.assertFalse(policy.normal_enabled('off',True,[]))
        with self.assertRaises(ValueError):
            policy.normal_enabled('off',True,['Grip'])
        with self.assertRaises(ValueError):
            policy.normal_enabled('never',True,[])

    def test_target_only_opt_out(self):
        from portable import luna
        job = Path('job')
        with patch.object(luna,'sealed',return_value=(job/'Draft',{'critical':['Grip']},{})), \
                patch.object(luna.kit,'run') as run, patch.object(luna,'inspect'):
            luna.export(job,'off')
            args = run.call_args.args[0]
            self.assertEqual(args[args.index('--normal-map')+1],'off')

    def test_sampling_and_damage(self):
        uv = np.array([[[0.,0.],[1.,0.],[0.,1.]]])
        xy = policy.samples(uv,32)
        self.assertTrue(np.all(xy//32 + xy%32 < 31))
        self.assertEqual(policy.check_samples('MetalRough',np.array([[1.,0.,0.]]))['samples'],1)
        policy.check_samples('Normal',np.array([[128/255,128/255,1.]]))
        for channel, value in [('MetalRough',[0.,.4,.7]), ('Normal',[.5,.5,.5]),
                               ('Normal',[.5,.5,0.]), ('Normal',[np.nan,0.,0.])]:
            with self.subTest(channel=channel,value=value), self.assertRaises(RuntimeError):
                policy.check_samples(channel,np.array([value]))

    def test_retry_is_bounded(self):
        attempts, warnings = [], []
        def broken(retry):
            attempts.append(retry)
            policy.check_samples('MetalRough',np.zeros((8,3)))
        with self.assertRaisesRegex(RuntimeError,'coverage'):
            policy.checked_bake('MetalRough',broken,warnings)
        self.assertEqual(attempts,[False,True])
        self.assertIn('coverage',warnings[0])

    @unittest.skipUnless(os.getenv('BLENDER_EXE'),'Set BLENDER_EXE for Blender integration')
    def test_rebake_and_geometry_fallback(self):
        from tests.check_portable import run_blender
        from portable.verify_transfer import inspect_glb
        with TemporaryDirectory(prefix='material-policy-') as temp:
            root = Path(temp)
            master = root/'Source.blend'
            run_blender('tests/portable_fixture.py',master)
            original = master.read_bytes()
            for mode in ('on','off'):
                folder = root/mode
                flags = [] if mode=='on' else ['--normal-map','off','--adaptive',320,150]
                script = 'tests/test_material_policy.py' if mode=='on' else 'portable/export_game.py'
                run_blender(script,master,folder,'--size',512,'--bake-parts','Grip',*flags)
                export = json.loads((folder/'Export.json').read_bytes())
                policy.check_mode(export,mode,['Grip'])
                if mode=='on':
                    self.assertEqual(export['levels'][1]['bakeChecks']['Normal']['attempts'],2)
                    self.assertTrue(any('Invalid tangent normals' in w for w in export['warnings']))
                else:
                    policy.check_geometry(folder,export['levels'],['Grip'])
                    self.assertNotIn('normalTransfers',export)
                for i, row in enumerate(export['levels']):
                    path = folder/row['file']
                    data = policy.readback(path,row)
                    self.assertEqual('Normal' in data,mode=='on')
                    self.assertGreater(data['MetalRough']['maximum'][1],.3)
                    self.assertGreater(data['MetalRough']['maximum'][2],.9)
                    if mode=='on':
                        inspect_glb(path,row,export['normalTransfers'],i==0)
                raw = path.read_bytes()
                n = struct.unpack_from('<I',raw,12)[0]
                doc = json.loads(raw[20:20+n])
                doc['materials'][0]['pbrMetallicRoughness']['metallicFactor'] = 0
                with self.assertRaisesRegex(ValueError,'factors'):
                    policy.textures(raw,doc,row['channels'],512)
            self.assertEqual(master.read_bytes(),original)


def damaged_export():
    """Blender subprocess only. Corrupt the first projected target in memory."""
    sys.path.insert(0,str(ROOT/'portable'))
    import bake_grips, export_game
    transfer = bake_grips.transfer
    def corrupt(ob, records, image, *args):
        transfer(ob,records,image,*args)
        image.pixels.foreach_set(np.zeros(len(image.pixels),dtype=np.float32))
        image.update()
        bake_grips.transfer = transfer
    bake_grips.transfer = corrupt
    export_game.main()


if __name__=='__main__':
    if '--' in sys.argv:
        damaged_export()
    else:
        unittest.main()
