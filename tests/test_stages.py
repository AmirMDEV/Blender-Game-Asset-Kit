"""Exercise review, recovery and tamper detection without running Blender."""
import tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest import TestCase
import kit


class Stages(TestCase):
    def test_resume(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            (root / 'Evidence').mkdir()
            target = root / 'piece'
            def interrupted():
                target.write_bytes(b'incomplete')
                raise RuntimeError('Stopped')
            with self.assertRaises(RuntimeError):
                kit.step(root,'test',interrupted,['piece'])
            kit.step(root,'test',lambda:target.write_bytes(b'done'),['piece'])
            self.assertEqual(next((root / 'Recovery').glob('*/piece')).read_bytes(),b'incomplete')
            kit.step(root,'test',lambda:self.fail('Work repeated'),['piece'])
            target.write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError,'Changed evidence'):
                kit.verify_files(root,'test')

    def test_artist_cannot_review_own_master(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            a = SimpleNamespace(author='artist',reviewer='ARTIST',finding='A review with more than thirty two characters')
            with self.assertRaisesRegex(ValueError,'separate reviewer'):
                kit.review(root,a)
            with self.assertRaisesRegex(ValueError,'Independent master review missing'):
                kit.game(root)
