import tempfile
from pathlib import Path
import json
import hashlib
import unittest
from portable.verify_library import verify, verify_submission


class Library(unittest.TestCase):
    def test_sealed_evidence(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            def store(name,obj):
                p=root/'01'/name
                p.parent.mkdir(exist_ok=True,parents=True)
                data=json.dumps(obj).encode()
                p.write_bytes(data)
                return hashlib.sha256(data).hexdigest()
            grade=dict(scores={'form':3})
            store('Review/Verdict.json',grade)
            src=store('Plan.json',{})
            evidence=store('Draft004/Evidence.json',{})
            lock=store('Submitted.json',dict(draft='Draft004',master='old',evidence=evidence,
                                             source={'Plan.json':src}))
            levels=[dict(sha256=str(i)) for i in range(3)]
            store('Result.json',dict(artist='a',judge='b',critic=grade,submission=lock,levels=levels))
            info=dict(submitted='Draft004',sessions={'artist':'1','final critic':'2'},
                      usage={'1':'a','2':'b'},scores=grade['scores'])
            files={f'01/Delivery/Game/LOD{i}.glb':v for i,v in enumerate(levels)}
            files['01/Draft004/Master.blend']=dict(original='old')
            verify_submission(root,'01',info,files)
            store('Review/Verdict.json',dict(scores={'form':4}))
            with self.assertRaisesRegex(ValueError,'critic'):verify_submission(root,'01',info,files)
            store('Review/Verdict.json',grade)
            store('Plan.json',{'changed':True})
            with self.assertRaisesRegex(ValueError,'source'):verify_submission(root,'01',info,files)

    def test_critic_attribution(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            p=root/'series/01/test.png'
            p.parent.mkdir(parents=True)
            p.write_bytes(b'image')
            rec=dict(models=['model'],efforts=['low'],completed=True)
            role=dict(artist='model / low',studio='None',critic='model / low',submitted=None,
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
