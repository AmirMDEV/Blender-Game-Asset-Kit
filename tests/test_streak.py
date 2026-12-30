import unittest
import tempfile
from pathlib import Path

from portable import streak, luna
import kit


def example(i, accepted=True):
    return dict(number=i, target=f'Target {i}', geometry=f'G{i}', submission=f'L{i}',
                accepted=accepted, gates=[],
                critic=dict(quality='par' if accepted else 'below',blockers=[],
                            scores={k:3 for k in streak.CRITERIA},
                            **{k:'Test observation for rubric validation' for k in
                               ('comparison','reverse','surface','export','lesson')}))


class Consecutive(unittest.TestCase):
    def test_append_queue_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            streak.start(root,[f'Case {i}' for i in range(5)])
            head=kit.sha(root/'Goal.json')
            streak.extend(root,['New item'])
            with self.assertRaisesRegex(ValueError,'Repeated target'):
                streak.extend(root,[' new ITEM '])
            streak.extend(root,['Last item'])
            self.assertEqual(streak.load(root)[0]['targets'][-2:],['New item','Last item'])
            self.assertEqual(kit.sha(root/'Goal.json'),head)
            p=root/'Queue-00006.json'
            p.write_text(p.read_text()+' ')
            with self.assertRaisesRegex(ValueError,'queue order'):streak.load(root)

    def test_audit_cannot_award_streak(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            streak.start(root,[f'Case {i}' for i in range(5)])
            streak.verify(root,audit=True)
            with self.assertRaisesRegex(ValueError,'Goal in progress'):
                streak.verify(root)

    def test_never_average_or_cherry_pick(self):
        rows=[example(i,i!=3) for i in range(1,9)]
        self.assertEqual(streak.consecutive(rows[:7]),4)
        self.assertEqual(streak.consecutive(rows),5)
        with self.assertRaises(ValueError):
            streak.consecutive(rows[:2]+rows[3:])
        for key in ('target','geometry','submission'):
            with self.assertRaises(ValueError):
                streak.consecutive(rows[:1]+[dict(rows[1],**{key:rows[0][key]})])

    def test_blocker_and_low_score_veto(self):
        card=example(1)['critic']
        self.assertTrue(streak.verdict(card))
        self.assertFalse(streak.verdict(dict(card, blockers=['floating fastener'])))
        self.assertFalse(streak.verdict(dict(card, quality='below')))
        card['scores']['assembly']=2
        self.assertFalse(streak.verdict(card))
        with self.assertRaises(ValueError):
            streak.consecutive([dict(example(1),critic=card)])
        with self.assertRaises(ValueError):
            streak.consecutive([dict(example(1),gates=['invalid LOD'])])

    def test_model_and_web(self):
        r=dict(models=['gpt-6-luna'],web=3,views=1,completed=True)
        for fault in (dict(models=[]),dict(models=['other']),dict(web=0),dict(views=0),
                      dict(completed=False)):
            with self.assertRaises(ValueError):
                streak.roles({'series01':dict(r,**fault),'judge01':r},'01')
        self.assertEqual(streak.roles({'series01':r,'judge01':r},'01'),[r,r])

    def test_cannot_overwrite_or_issue_past_an_open_job(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            targets=[f'Prop {i}' for i in range(5)]
            streak.start(root,targets)
            streak.issue(root)
            with self.assertRaises(FileExistsError):
                streak.issue(root)
            with self.assertRaises(ValueError):
                streak.start(root,targets)
            r=dict(example(1),target=targets[0],rule='Check the contact seam under the back plate',
                   previous=kit.sha(root/'Goal.json'))
            kit.save(root/'01/Result.json',r)
            streak.issue(root)
            self.assertIn(r['rule'],(root/'02/Guide.md').read_text(encoding='utf8'))
            self.assertEqual(streak.load(root)[2],1)
            (root/'Goal.json').write_text('{}',encoding='utf8')
            with self.assertRaises((ValueError,KeyError)):
                streak.load(root)

    def test_order_and_finisher(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            streak.start(root,[f'Item {i}' for i in range(7)])
            for i in range(5):
                streak.issue(root,True)
                self.assertEqual((root/f'{i+1:02}/Target.txt').read_text(),f'Item {i}')
            with self.assertRaises(ValueError):
                streak.issue(root,True)
        r=dict(models=['gpt-6-luna'],views=1,completed=True)
        self.assertEqual(streak.studio({'prescreen04':r},'04'),{'prescreen04':r})
        for f in [dict(models=['different']),dict(views=0),dict(completed=False)]:
            with self.assertRaises(ValueError):
                streak.studio({'studio01':dict(r,**f)},'01')

    def test_preflight(self):
        rows=[(f'Key {i}','Backing',[.00001,i*.00002,1.55]) for i in range(1,9)]
        self.assertEqual(len(luna.compact(rows)),1)
        self.assertIn('x8',luna.compact(rows)[0])
        self.assertEqual(len(luna.compact(rows+[('Key 9','Backing',[0,0,-1.55])])),2)
        plan=dict(size=200,critical=['body','handle'])
        mesh=dict(size=[200,60,40],groups=[['body','handle']],zeroArea=0,retained=['body','handle'])
        self.assertFalse(luna.gates(plan,mesh))
        for bad in (dict(size=[10,20,30]),dict(groups=[['body'],['handle']]),dict(zeroArea=2),
                    dict(retained=['body'])):
            self.assertTrue(luna.gates(plan,dict(mesh,**bad)))

    def test_sol_light_route_and_frozen_baseline(self):
        from portable import lineup
        correct=dict(models=[streak.SOL],efforts=['low'],completed=True,web=1,views=1,uncached=240,output=32)
        observed={k+'01':correct for k in ('series','judge','studio')}
        for invalid in (dict(models=[streak.MODEL]),dict(efforts=['medium']),dict(efforts=[])):
            with self.assertRaises(ValueError):
                streak.roles(dict(observed,series01=dict(correct,**invalid)),'01',streak.SOL)
            with self.assertRaises(ValueError):
                streak.studio(dict(observed,studio01=dict(correct,**invalid)),'01',streak.SOL)
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            targets=[f'Prop {i}' for i in range(6)]
            old=root/'base'
            streak.start(old,targets)
            streak.issue(old)
            lesson='Inspect the rear supports under grazing light'
            r=dict(example(1),target=targets[0],rule=lesson,previous=kit.sha(old/'Goal.json'))
            kit.save(old/'01/Result.json',r)
            streak.freeze(old)
            with self.assertRaises(ValueError):streak.issue(old)
            with self.assertRaises(ValueError):streak.close(old,lesson)
            new=root/'trial'
            streak.start(new,targets,streak.SOL,old)
            g,rows,score=streak.load(new)
            self.assertEqual((rows,score,g['effort']),([],0,'low'))
            streak.issue(new)
            self.assertIn(lesson,(new/'01/Guide.md').read_text())
            usage=lineup.measured(new,dict(r,artist=correct,judge=correct),observed,streak.SOL)
            self.assertEqual((usage['uncached'],usage['output']),(720,96))
            self.assertTrue((new/'01/Target.txt').read_text()==targets[0])
