from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile
from portable import bundle


class BundleTests(unittest.TestCase):
    def test_repeat(self):
        with TemporaryDirectory() as d:
            root=Path(d)
            source=root/'set'
            source.mkdir()
            (source/'mesh').write_bytes(b'first')
            for suffix in '12':
                (source/'mesh').touch()
                self.assertEqual(1,bundle.bundle(source,root/suffix))
            self.assertEqual((root/'1').read_bytes(),(root/'2').read_bytes())
            with self.assertRaises(FileExistsError):
                bundle.bundle(source,root/'1')
            with ZipFile(root/'1','a') as z:
                z.writestr('other','version')
            with self.assertRaises(ValueError):
                bundle.check(root/'1')
            with self.assertRaises(ValueError):
                bundle.bundle(source,source/'data.zip')
            with self.assertRaises(ValueError):
                bundle.entry('../bad')
