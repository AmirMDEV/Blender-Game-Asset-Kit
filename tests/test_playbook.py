from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import kit
import playbook


class PlaybookTest(unittest.TestCase):
    def test_registry(self):
        self.assertEqual(len(playbook.check_skills()['skills']),4)

    def test_protect_first_attempt(self):
        with TemporaryDirectory() as d:
            root=Path(d)/'new'
            playbook.new_job(root,'Lathe chuck')
            with self.assertRaises(FileExistsError):
                playbook.new_job(root,'Replacement')
            self.assertIn('Lathe chuck',(root/'Brief.md').read_text())

    def test_status_detects_tamper_and_missing_stage(self):
        with TemporaryDirectory() as d:
            root=Path(d)/'job'
            recipe=Path(d)/'recipe.py'
            recipe.write_text('pass')
            kit.bind(root,recipe)
            self.assertEqual(playbook.status(root)['nextStage'],'design')
            kit.save(kit.receipt(root,'clay'),dict(stage='clay',files={'Recipe.py':kit.sha(recipe)}))
            with self.assertRaisesRegex(ValueError, 'Missing prior stage'):
                playbook.status(root)
            kit.save(kit.receipt(root,'design'),dict(stage='design',files={'Recipe.py':kit.sha(recipe)}))
            self.assertEqual(playbook.status(root)['nextStage'],'surface')
            (root/'Recipe.py').write_text('changed')
            with self.assertRaisesRegex(ValueError, 'Recipe changed'):
                playbook.status(root)
