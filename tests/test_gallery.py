"""Offline checks for the gallery, README and retained benchmark model credits."""
import json
import re
import unittest
from pathlib import Path
from urllib.parse import unquote
from PIL import Image


ROOT=Path(__file__).resolve().parents[1]
GALLERY=ROOT/'docs/gallery'


def records():
    js=(GALLERY/'data.js').read_text(encoding='utf8').strip()
    return json.loads(js.removeprefix('window.galleryData=').removesuffix(';'))


class Gallery(unittest.TestCase):
    def test_registered_views(self):
        rows=records()
        self.assertEqual(len(rows),len({r['id'] for r in rows}))
        self.assertEqual(len(rows),len({r['key'] for r in rows}))
        self.assertEqual({p.name for p in GALLERY.iterdir() if p.is_dir()},{r['id'] for r in rows})
        for row in rows:
            with self.subTest(key=row['key']):
                self.assertRegex(row['id'],r'^[a-z0-9-]+$')
                self.assertTrue(row['key'].endswith('.blend'))
                self.assertNotIn('..',row['key'].split('/'))
                self.assertTrue(row['roles']['Artist'] and row['roles']['Critic'])
                sizes=set()
                report=json.loads((GALLERY/row['id']/'header.json').read_bytes())
                self.assertLess(report['triangles'],report['near'])
                self.assertGreaterEqual(report['silhouette'],.96)
                for key in ['final','grey','wire','normal','reduced','cover']:
                    with Image.open(GALLERY/row['id']/(key+'.webp')) as image:
                        sizes.add(image.size)
                        self.assertGreater(min(image.size),300)
                        if key in ('wire','normal','reduced','cover'):
                            self.assertGreater(max(b-a for a,b in image.getextrema()),20)
                self.assertEqual(len(sizes),1)

    def test_landing_page_and_credits(self):
        md=(ROOT/'README.md').read_text(encoding='utf8')
        families=re.findall(r'^## (Astra|Sol|Luna)$',md,re.M)
        self.assertEqual(families,['Astra','Sol','Luna'])
        self.assertIn('Read START.md',md)
        self.assertEqual(records()[0]['id'], 'relay-original')
        examples=md.split('## Examples')[1].split('## Astra')[0]
        self.assertNotIn('/cover.',examples)
        for key in ('relay-original','sol-02','morrow'):
            self.assertIn('docs/inspect/'+key+'/spin.webp',examples)
            with Image.open(ROOT/'docs/inspect'/key/'spin.webp') as spin:
                self.assertGreater(spin.n_frames,1)
        rows=records()
        self.assertEqual(re.findall(r'src="docs/gallery/([^/]+)/cover.webp"',md),
                         [row['id'] for row in rows if row['primary']])
        for path in re.findall(r'\]\(([^)]+)\)',md):
            if not path.startswith(('https://','#')):
                item=ROOT/unquote(path.split('#')[0])
                self.assertTrue(item.is_file() or (item/'README.md').is_file(),path)
        masters=re.findall(r'\[Blender model\]\(https://github.com/[^)]+?/blob/benchmarks/([^)]+)\)',md)
        self.assertEqual([unquote(p) for p in masters],[r['key'] for r in rows if r['primary']])
        for folder,prefix in [('luna-frozen','luna'),('sol-light','sol')]:
            trials=json.loads((ROOT/'docs'/folder/'Trials.json').read_bytes())
            for result in trials['decisions']:
                key=f"{prefix}-{result['number']:02}"
                entry=next(r for r in rows if r['id']==key)
                self.assertEqual(entry['status'],'Pass' if result['accepted'] else 'Below Relay')
                for label,k in [('Artist','artist'),('Critic','judge')]:
                    model,effort=entry['roles'][label].split(' · ')
                    self.assertEqual(result[k]['models'],[model])
                    if 'efforts' in result[k]:
                        self.assertEqual(result[k]['efforts'],[effort])
