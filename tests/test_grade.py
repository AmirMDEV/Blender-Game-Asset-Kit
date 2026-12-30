import json
from pathlib import Path
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
import zlib

from portable import grade


def image(n):
    def chunk(kind, data):
        return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', 1, 1, 8, 2, 0, 0, 0))
            + chunk(b'tEXt', b'Author\0artist-id') + chunk(b'IDAT', zlib.compress(bytes([0, n, n, n])))
            + chunk(b'IEND', b''))


class GradeTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.pack = self.root / 'blind'
        self.review = self.pack / 'Review'
        self.card = self.review / 'card.json'
        self.options = dict(proof=self.root, baseline=self.root / 'old.png',
                            unrelated=self.root / 'other.png', maker='Artist-ID')
        for i, key in enumerate(['old', 'other', 'clean', *grade.GAME, 'Master-Detail', 'Master-Clay']):
            (self.root / f'{key}.png').write_bytes(image(i))

    def fill(self):
        card = json.loads(self.card.read_bytes())
        card['reviewer'] = 'reviewer-02'
        for key, row in card['criteria'].items():
            row.update(score=3, observation=dict(
                identity='Hero has a tapered grip, unlike Baseline or the squared Unrelated housing.',
                function='Front shows a gap allowing lever travel.',
                assembly='Reverse and Clay show the pivot seated in the yoke.',
                legibility='Detail shows the split lines between ticks.',
                wear='Hero shows contact polish at the tip absent from Clean.',
                game='LOD0 and LOD1 retain ticks, LOD2 merges them at distance.')[key])
        grade.write(self.card, card)
        return card

    def test_cli_game_and_anonymity(self):
        def run(*args):
            result = subprocess.run([sys.executable, '-B', grade.__file__, *args],
                                    capture_output=True, text=True,
                                    creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
            self.assertEqual(result.returncode, 0, result.stderr)
            return result.stdout
        run('prepare', self.pack, '--proof', self.root, '--baseline', self.options['baseline'],
            '--unrelated', self.options['unrelated'], '--maker', 'Artist-ID',
            '--clean', self.root / 'clean.png', '--game', self.root)
        for path in self.review.iterdir():
            self.assertNotIn(b'artist-id', path.read_bytes().lower())
        self.fill()
        self.assertIn('"game": 3', run('check', self.pack, '--require-game'))
        (self.review / 'LOD1-Reverse.png').unlink()
        with self.assertRaises(FileNotFoundError):
            grade.check(self.pack)

    def test_master_only(self):
        grade.prepare(self.pack, **self.options)
        with self.assertRaises(ValueError):
            grade.check(self.pack)
        self.fill()
        self.assertEqual(len(grade.check(self.pack)), 5)
        with self.assertRaisesRegex(ValueError, 'game review required'):
            grade.check(self.pack, True)

    def test_rejected_scores(self):
        grade.prepare(self.pack, **self.options)
        for changes in [dict(score=2), dict(score=5), dict(score=3.0), dict(blocker='clipping'),
                        dict(observation='Hero fine'), dict(observation='No view named in this observation.')]:
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                card = self.fill()
                card['criteria']['wear'].update(changes)
                grade.write(self.card, card)
                grade.check(self.pack)
        card = self.fill()
        card['reviewer'] = ' ARTIST-id '
        grade.write(self.card, card)
        with self.assertRaisesRegex(ValueError, 'maker cannot'):
            grade.check(self.pack)
        card = self.fill()
        del card['criteria']['assembly']
        grade.write(self.card, card)
        with self.assertRaisesRegex(ValueError, 'incorrect criteria'):
            grade.check(self.pack)

    def test_stale(self):
        grade.prepare(self.pack, **self.options)
        self.fill()
        for path in [self.options['baseline'], self.review / 'Detail.png',
                     self.pack / 'manifest.json', self.review / 'GRADE.md']:
            with self.subTest(path=path):
                original = path.read_bytes()
                path.write_bytes(original + b' ')
                with self.assertRaises(ValueError):
                    grade.check(self.pack)
                path.write_bytes(original)

    def test_reject_missing_fake_or_reused_images(self):
        path = self.options['baseline']
        path.unlink()
        with self.assertRaises(FileNotFoundError):
            grade.prepare(self.pack, **self.options)
        for bad in [b'fake.png', image(30)[:-3], self.options['unrelated'].read_bytes()]:
            path.write_bytes(bad)
            with self.assertRaises(ValueError):
                grade.prepare(self.pack, **self.options)
        self.assertFalse(self.pack.exists())
