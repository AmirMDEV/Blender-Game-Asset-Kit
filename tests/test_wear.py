import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from PIL import Image
from portable.wear_check import audit


class WearTests(unittest.TestCase):
    def test_matched_and_identical(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            spec = dict(frameWidth=10, regions={'edge':[0,0,.5,.5]})
            for i in range(2):
                path = root/str(i)
                path.mkdir()
                studio = dict(frames=dict(Hero=1), models=dict(Master=1))
                (path/'Studio.json').write_text(json.dumps(studio))
                Image.new('RGB',(10,10),(i*24,0,0)).save(path/'Master-Hero.png')
            self.assertFalse(audit(root/'0', root/'0', spec)['visible'])
            self.assertEqual(25, audit(root/'1', root/'0', spec)['regions']['edge']['changed'])
            studio['frames']['Hero'] = 2
            (path/'Studio.json').write_text(json.dumps(studio))
            with self.assertRaisesRegex(ValueError,'camera'):
                audit(root/'1', root/'0', spec)
