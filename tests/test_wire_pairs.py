"""Prove that the front page compares real game meshes and paired wireframes."""
import unittest
from PIL import Image,ImageChops

from tools.frontpage import ROOT,page,read


class WirePairs(unittest.TestCase):
    def test_coverage_and_alignment(self):
        front=page()
        records=read('docs/inspect/index.js')
        optimized=read('docs/inspect/optimized.js')
        for row in read('docs/gallery/data.js'):
            if not row['primary']:
                continue
            key=row['id']
            base=records[key][0]
            reference_size=None
            for level,data in [(0,base),(3,optimized.get(key))]:
                with self.subTest(model=key,level=level):
                    files=[f'docs/inspect/{key}/{level}-wire-{state}.webp' for state in ('off','on')]
                    expected=bool(data and data.get('file') and data.get('hasNormal'))
                    for file in files:
                        self.assertEqual(f']({file})' in front,expected)
                    if not expected:
                        continue
                    if key in optimized:
                        self.assertIn(f"{data['triangles']:,} triangles",front)
                    with Image.open(ROOT/files[0]) as off,Image.open(ROOT/files[1]) as on:
                        reference_size=reference_size or off.size
                        self.assertEqual(off.size,reference_size)
                        self.assertEqual(off.size,on.size)
                        self.assertAlmostEqual(off.width/off.height,1.13,places=2)
                        self.assertIsNotNone(ImageChops.difference(off,on).getbbox())
                        for im in (off,on):
                            backdrop=Image.new(im.mode,im.size,im.getpixel((0,0)))
                            l,t,r,b=ImageChops.difference(im,backdrop).getbbox()
                            self.assertGreater(min(l,t,im.width-r,im.height-b),0)
