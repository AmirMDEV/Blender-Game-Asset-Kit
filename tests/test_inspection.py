"""Check all gallery meshes and atlases without running Blender or a server."""
import base64
import json
import struct
import unittest
import zlib
from pathlib import Path
from PIL import Image
from tools import frontpage

ROOT=Path(__file__).resolve().parents[1]
FOLDER=ROOT/'docs/inspect'


class Inspection(unittest.TestCase):
    def test_github_views(self):
        self.assertEqual(frontpage.page(),(ROOT/'README.md').read_text(encoding='utf8'))
        rows=frontpage.read('docs/gallery/data.js')
        stls={p.parent.name for p in FOLDER.glob('*/orbit.stl')}
        self.assertEqual(stls,{r['id'] for r in rows if r['primary']})
        for path in FOLDER.glob('*/orbit.stl'):
            with path.open('rb') as stream:
                stream.seek(80)
                count=struct.unpack('<I',stream.read(4))[0]
            self.assertGreater(count,0)
            self.assertEqual(path.stat().st_size,84+50*count)
            self.assertLess(path.stat().st_size,10000000)
        spins=list(FOLDER.glob('*/spin.webp'))
        self.assertEqual(len(spins),3)
        for path in spins:
            with Image.open(path) as image:
                self.assertGreater(image.n_frames,30)
                self.assertEqual(image.info['loop'],0)

    def test_inspections(self):
        records=frontpage.read('docs/inspect/index.js')
        self.assertEqual(set(records),{r['id'] for r in frontpage.read('docs/gallery/data.js')})
        for name,levels in records.items():
            self.assertEqual(len(levels),3)
            self.assertEqual(len({'file' in r for r in levels}),1)
            for level,row in enumerate(levels):
                with self.subTest(model=name,lod=level):
                    folder=FOLDER/name
                    with Image.open(folder/f'{level}-uv.webp') as im:
                        self.assertEqual(im.width,im.height)
                        self.assertGreaterEqual(im.width,512)
                        self.assertGreater(im.convert('L').getextrema()[1],80)
                    script=(folder/f'{level}.js').read_text('utf8')
                    self.assertTrue(script.startswith('window.showGeometry('))
                    mesh=json.loads(script.split('(',1)[1][:-2])
                    self.assertEqual((mesh['id'],mesh['level'],mesh['faces']),(name,level,row['triangles']))
                    self.assertGreater(row['triangles'],row['collapsed'])
                    counts={'v':mesh['vertices']*3,'f':mesh['faces']*3}
                    if 'file' in row:
                        self.assertRegex(row['sha256'],'^[0-9a-f]{64}$')
                        self.assertTrue(row['file'].endswith('.glb'))
                        self.assertEqual(base64.b64decode(mesh['pixels'])[8:12],b'WEBP')
                        counts.update(norm=mesh['vertices']*3,uv=mesh['vertices']*2)
                        self.assertGreater(row['density'][1],0)
                        if row['audit']:
                            self.assertEqual(bool(row['audit']['errors']),row['audit']['verdict']=='FAIL')
                    else:
                        self.assertNotIn('density',row)
                        self.assertNotIn('audit',row)
                        counts['colour']=mesh['faces']*3
                    for key,n in counts.items():
                        self.assertEqual(len(zlib.decompress(base64.b64decode(mesh[key]))),4*n)
