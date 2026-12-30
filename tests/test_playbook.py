from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import kit
import exercise
import playbook


class PlaybookTest(unittest.TestCase):
    def test_exercise_rights(self):
        with TemporaryDirectory() as d:
            for mode in exercise.MODES:
                with self.subTest(mode=mode):
                    dest = Path(d) / mode
                    record = exercise.prepare(mode, dest)
                    for name in ("NOTICE.md", "LICENSE"):
                        source = exercise.HOME / name
                        if name == "LICENSE" and not source.exists():
                            continue
                        self.assertEqual((dest / name).read_bytes(), source.read_bytes())
                        self.assertEqual(record["sha256"][name], kit.sha(source))

    def test_morrow_drawing_only(self):
        with TemporaryDirectory() as d:
            dest=Path(d)/'morrow'
            issued=exercise.prepare('morrow',dest)
            general=exercise.prepare('unfamiliar',Path(d)/'general')
            self.assertEqual(issued['instructions'],['Brief.md','Drawing.json'])
            self.assertEqual(issued['mode'],'morrow')
            inputs=issued['sha256'].copy()
            for filename in issued['instructions']:
                self.assertEqual(inputs.pop(filename),kit.sha(dest/filename))
            self.assertEqual(inputs,general['sha256'])
            self.assertEqual(kit.read(dest/'Drawing.json'),kit.read(exercise.HOME/'docs/luna/IssueB.json'))

    def test_unfamiliar_handoff(self):
        with TemporaryDirectory() as d:
            dest=Path(d)/'artist'
            record=exercise.prepare('unfamiliar',dest)
            self.assertIn('portable/fit_probe.py',record['sha256'])
            self.assertIn('portable/deliver.py',record['sha256'])
            for file in ('screen_delivery.py','qualify_relief.py','surface_relief.py','curved.py','pbr_compare.js'):
                self.assertIn('tools/'+file,record['sha256'])
            self.assertTrue((dest/'tests/fixture_contract.json').is_file())
            self.assertNotIn('docs/LUNA.md',(dest/'README.md').read_text(encoding='utf8'))
            self.assertIn('python playbook.py check',(dest/'README.md').read_text(encoding='utf8'))
            self.assertFalse(any('luna' in p.lower() or p.startswith(('reference/','samples/'))
                                 or p.endswith(('.blend','.glb','.png')) for p in record['sha256']))
            self.assertEqual(playbook.check_skills(dest)['skills'],playbook.SKILLS)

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
