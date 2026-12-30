import io
from pathlib import Path
import tempfile
import unittest
import json
from unittest.mock import patch
from PIL import Image
from portable import target, texture_budget


class TargetTests(unittest.TestCase):
    def test_pixel_rule(self):
        self.assertEqual(texture_budget.sizes([640,304,142]),[1024,512,256])
        self.assertEqual(texture_budget.sizes([640,304,142],text=True),[1024,512,512])
        with self.assertRaises(ValueError):
            texture_budget.sizes([144,300,60])

    def test_png_unchanged(self):
        src=Image.new('RGBA',(128,128),(22,84,149,95))
        f=io.BytesIO()
        src.save(f,'PNG',compress_level=0)
        original=f.getvalue()
        compressed=texture_budget.compress_png(original)
        self.assertLess(len(compressed),len(original))
        self.assertEqual(src.tobytes(),Image.open(io.BytesIO(compressed)).tobytes())
        broken=bytearray(original)
        broken[-27]^=1
        with self.assertRaises(ValueError):
            texture_budget.compress_png(bytes(broken))

    def test_blind(self):
        with tempfile.TemporaryDirectory() as path:
            j=Path(path)/'sample'
            target.issue(j,'Hand bell')
            self.assertEqual({p.name for p in j.iterdir()},{'Guide.md','Target.txt','Issued.json'})
            with self.assertRaises(FileExistsError):
                target.issue(j,'Another')
            (j/'Target.txt').write_text('Different')
            with self.assertRaisesRegex(ValueError,'Changed artist input'):
                target.validate(j)

    def test_sources_and_detail(self):
        with tempfile.TemporaryDirectory() as path:
            j=Path(path)/'test'
            target.issue(j,'Hand bell')
            row=dict(target='Hand bell',references=[dict(url='https://maker.example/bell',observation='Overall width and stepped edge'),dict(url='https://museum.example/tool',observation='Lever, spring and steel fastener')],
                history='Five years by an exposed door',treatment='The arm is a silhouette feature',estimates='Wall thickness estimated',size=90,
                parts=[['Arm','A',2],['Body','B',2]],contacts={'Arm':[[1,1,1,1]],'Body':[[4,2,2,1]]},critical=['Arm','Body'])
            file=j/'Design.json'
            file.write_text(json.dumps(row))
            self.assertEqual(target.validate(j),row)
            row['references'][1]['url']='https://www.maker.example/test'
            file.write_text(json.dumps(row))
            with self.assertRaisesRegex(ValueError,'independent'):
                target.validate(j)

    def test_veto_and_lesson(self):
        with tempfile.TemporaryDirectory() as path:
            root=Path(path)
            card=root/'review.json'
            result=dict(scores={k:3 for k in target.CRITERIA},finding='The tip is still too broad at the edge.',lesson='Check the side profile.')
            result['scores']['wear']=2
            card.write_text(json.dumps(result))
            ledger=root/'Lessons'
            lesson='Inspect the heel and tread after wear.'
            def fresh(*_):return dict(design='a',delivery='b',gates=[])
            with patch.object(target,'inspect',side_effect=fresh):
                for _ in range(2):
                    record=target.close(root,root,card,lesson,ledger)
                    self.assertFalse(record['accepted'])
            self.assertEqual(len(list(ledger.glob('*.json'))),1)
            target.issue(root/'next','Spanner',ledger)
            guide=(root/'next'/'Guide.md').read_text(encoding='utf8')
            self.assertIn(lesson,guide)
            self.assertNotIn(result['finding'],guide)
