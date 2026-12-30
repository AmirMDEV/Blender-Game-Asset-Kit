import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from portable import plan


class PlanTests(unittest.TestCase):
    def setUp(self):
        self.spec=dict(length=187,seed=12,trim='Ni',shadow='Ni',
            materials={'Ni':[[.2,.3,.4],1,.3,'brushed']},
            parts=[dict(name='Lid',op='cover',mat='Ni',depth=6,rim='Ni'),
                   dict(name='Body',op='sleeve',mat='Ni',gauge=1.1)],
            weather={'Body':dict(sites=[[[1,2,3],[4,5,6]]])})

    def test_order_and_lock(self):
        source=plan.compile_plan(self.spec,{})
        self.spec['parts'].reverse()
        self.assertEqual(source,plan.compile_plan(self.spec,{}))
        self.assertIn('flexible=True',source)
        self.assertIn('flexible=False',plan.compile_plan(self.spec,{'lockedCentres':True}))
        compile(source,'generated','exec')

    def test_unknown_operation_and_forged_lock(self):
        for item in ({'op':'__class__'}, {'flexible':False}, {'mat':'TyPo'}):
            bad=json.loads(json.dumps(self.spec))
            bad['parts'][0].update(item)
            with self.assertRaises(ValueError):
                plan.compile_plan(bad,{})

    def test_bad_local_radii(self):
        self.spec['weather']['Body']['sites'][0][1][0]=0
        with self.assertRaises(ValueError):
            plan.compile_plan(self.spec,{})

    def test_source_frozen(self):
        with TemporaryDirectory() as t:
            p=Path(t)/'Plan.json'
            d=Path(t)/'Drawing.json'
            p.write_text(json.dumps(self.spec))
            d.write_text('{}')
            target=plan.compile_file(p,d)
            self.assertEqual(target.read_text(),plan.compile_plan(self.spec,{}))
            with self.assertRaises(FileExistsError):
                plan.compile_file(p,d)
