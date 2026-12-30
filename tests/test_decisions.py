import copy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import exercise
import kit
from portable.decisions import decide, estimates, check_estimates


class DecisionTests(unittest.TestCase):
    def setUp(self):
        self.inputs=dict(spanMM=200,middlePx=400,protected=[],
                         parts={'Part':dict(pattern='diamond',lastLevel=2,triangles=800,reliefMM=.25)})
        self.plan={'Part':dict(action='normal',why='Small unprotected knurl')}

    def test_boundary(self):
        result=decide(self.plan,self.inputs,['Part'])
        self.assertEqual(result['bakeParts'],['Part'])
        self.assertEqual(result['parts']['Part']['middleReliefPx'],.5)

    def test_protection_and_cost(self):
        for prop,value in [('reliefMM',.251),('triangles',799),('lastLevel',0),('pattern',None)]:
            facts=copy.deepcopy(self.inputs)
            facts['parts']['Part'][prop]=value
            with self.assertRaises(ValueError):
                decide(self.plan,facts,['Part'])
        self.inputs['protected']=['Part']
        with self.assertRaises(ValueError):
            decide(self.plan,self.inputs,['Part'])
        self.plan['Part']['action']='mesh'
        self.assertEqual(decide(self.plan,self.inputs,['Part'])['bakeParts'],[])

    def test_incomplete_or_empty_reason(self):
        for wrong in ({},{'Part':dict(action='normal',why='')},dict(self.plan,Other={})):
            with self.assertRaises(ValueError):
                decide(wrong,self.inputs,['Part'])

    def test_new_handoff(self):
        with TemporaryDirectory() as root:
            target=Path(root)/'artist'
            pkg=exercise.prepare('vesper',target)
            self.assertEqual(pkg['instructions'],['Brief.md','Drawing.json'])
            for name,digest in pkg['sha256'].items():
                self.assertEqual(kit.sha(target/name),digest)
                self.assertFalse(name.startswith(('samples/','reference/','docs/study/')))
            self.assertFalse((target/'Choices.json').exists())
            facts=estimates(json.loads((target/'Drawing.json').read_bytes()))
            self.assertAlmostEqual(facts['Tension']['middleReliefPx'],.40213)
            self.assertEqual(facts['Tension']['triangles'],2716)
            self.assertNotIn('action',facts['Tension'])
            plan={name:dict(action='mesh',why='Large load bearing edge') for name in facts}
            with self.assertRaises(ValueError):
                check_estimates(kit.read(target/'Drawing.json'),plan)
            plan['Tension']=dict(action='normal',why='Small repetitive diamond relief')
            result=check_estimates(kit.read(target/'Drawing.json'),plan)
            self.assertEqual(result['bakeParts'],['Tension'])
