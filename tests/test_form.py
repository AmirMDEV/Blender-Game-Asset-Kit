"""CPU controls for measured sections, three-view comparison and blind handoff."""
import copy
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
from unittest import TestCase
import numpy as np
from portable import form, identity
import exercise


def box(size):
    points=np.asarray([[x,y,z] for x in (0,size[0]) for y in (0,size[1]) for z in (0,size[2])],float)
    cells=[]
    for i in (1,2,4):
        a,b=[j for j in (1,2,4) if j!=i]
        for k in (0,i):
            cells.extend([[k,k+a,k+a+b],[k,k+b,k+a+b]])
    return {'Part':SimpleNamespace(low=points.min(0),high=points.max(0),points=points,
                                  used=points,tris=np.array(cells))}


class Profile(TestCase):
    def setUp(self):
        self.ref={'part':'Part','axis':'X','originMM':[0,0],'sizeMM':[3,5],'toleranceMM':.1,
                  'sources':[{'url':'file:front','fact':'width'},{'url':'file:side','fact':'height'}],
                  'outline':[{'point':p} for p in ((0,0),(1,0),(1,1),(0,1))]}

    def test_rejects_shifted_or_reversed_section(self):
        shape=box((7,3,5))
        self.assertTrue(form.measure(shape,self.ref)['passed'])
        self.ref['originMM'][1]+=.23
        self.assertFalse(form.measure(shape,self.ref)['passed'])
        self.ref['outline'].reverse()
        with self.assertRaises(ValueError):
            form.compile_plan(self.ref)

    def test_inset(self):
        path=form.compile_plan(self.ref)['section']
        self.assertEqual(form.offset(path,1)[0],(1,1))
        with self.assertRaises(ValueError):
            form.offset(path,2)
        self.ref['sources'][0]=copy.deepcopy(self.ref['sources'][1])
        with self.assertRaises(ValueError):
            form.compile_plan(self.ref)

    def test_silhouette_axes_and_scale(self):
        other=box((3,5,7))
        bank=dict(exclude={'prior':identity.sketch(other)},maxIoU=.91)
        self.assertFalse(identity.inspect(box((14,6,10)),bank)['passed'])
        self.assertTrue(identity.inspect(box((2,2,18)),bank)['passed'])
        self.assertNotEqual(identity.geometry(other),identity.geometry(box((3,5,7.001))))

    def test_issued_kit(self):
        with tempfile.TemporaryDirectory() as tmp:
            job=Path(tmp)/'artist'
            record=exercise.prepare('route',job)
            self.assertEqual(['Brief.md','Drawing.json'],record['instructions'])
            self.assertTrue((job/'portable/sheet.py').is_file())
            self.assertFalse((job/'samples').exists())
            self.assertFalse(list(job.rglob('*.blend')))
            self.assertFalse(list(job.rglob('*.png')))
            self.assertFalse(list(job.rglob('build.py')))
            self.assertEqual(53,len(form.section(job/'Drawing.json')))
            rules=json.loads((job/'Drawing.json').read_bytes())
            for mask in rules['silhouettes']['exclude'].values():
                self.assertEqual(identity.similarity(mask,mask),1.)
