import copy
import unittest
from portable.compare_runs import compare,report


class Match(unittest.TestCase):
    def test_prefix_and_missing_metrics(self):
        role=dict(models=['test'])
        a=dict(benchmark='same',rubric='same',
               decisions=[dict(number=1,target='A',accepted=True,artist=role,judge=role)],
               usage=[dict(number=1,uncached=42,output=10,drafts=2,roles=3)])
        b=copy.deepcopy(a)
        b['usage'][0]['output']=None
        b['decisions'].append(dict(number=2,target='B',accepted=True,artist=role,judge=role))
        pairs,rows=compare(a,b)
        self.assertEqual(pairs,[['A',True,True]])
        self.assertIsNone(rows[1]['output'])
        self.assertIn('42 | 42',report(a,b))
        b['decisions'][0]['target']='X'
        with self.assertRaises(ValueError):compare(a,b)
        b['decisions'][0]['target']='A'
        b['rubric']='changed'
        with self.assertRaises(ValueError):compare(a,b)
