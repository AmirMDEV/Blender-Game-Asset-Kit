import tempfile
from pathlib import Path
import json
import hashlib
import unittest
from portable.verify_library import verify


class Library(unittest.TestCase):
    def test_critic_attribution(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            p=root/'series/01/test.png'
            p.parent.mkdir(parents=True)
            p.write_bytes(b'image')
            rec=dict(models=['model'],efforts=['low'],completed=True)
            role=dict(artist='model / low',studio='None',critic='model / low',submitted='Draft001',
                      sessions={'artist':'a','final critic':'c'},usage={'a':rec,'c':rec})
            item=dict(benchmark='series/01',size=5,sha256=hashlib.sha256(b'image').hexdigest())
            (root/'Assets.json').write_text(json.dumps({'series/01/test.png':item}))
            def check():
                (root/'Roles.json').write_text(json.dumps({'series/01':role}))
                return verify(root)
            self.assertEqual(check(),{'.png':1})
            role['critic']='other / low'
            with self.assertRaises(ValueError):check()
            role['critic']=role['artist']
            role['sessions']['final critic']='a'
            with self.assertRaises(ValueError):check()

    def test_receipt(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            p=root/'series/01/model.glb'
            p.parent.mkdir(parents=True)
            p.write_bytes(b'abcd')
            rows={'series/01':dict(artist='Test',studio='Test',critic='Test')}
            (root/'Roles.json').write_text(json.dumps(rows))
            item=dict(benchmark='series/01',size=4,sha256=hashlib.sha256(b'abcd').hexdigest())
            (root/'Assets.json').write_text(json.dumps({'series/01/model.glb':item}))
            self.assertEqual(verify(root),{'.glb':1})
            p.write_bytes(b'efgh')
            with self.assertRaises(ValueError):verify(root)
            p.write_bytes(b'abcd')
            del rows['series/01']['critic']
            (root/'Roles.json').write_text(json.dumps(rows))
            with self.assertRaises(ValueError):verify(root)
            (root/'Assets.json').write_text(json.dumps({'../model.glb':item}))
            with self.assertRaises(ValueError):verify(root)
