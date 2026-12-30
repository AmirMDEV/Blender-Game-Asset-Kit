import json
import os
from pathlib import Path
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from portable import decisions, grade, receipt
from tests.test_grade import image

kit = receipt.kit


def mesh(count, level):
    """A little binary glTF with a triangle for each retained part."""
    data = b''.join(struct.pack('<3f', x, y, z) for z in range(count)
                    for x, y in ((0, 0), (1, 0), (0, 1)))
    doc = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[0])],
               nodes=[dict(mesh=0, name=f'LOD{level}')], buffers=[dict(byteLength=len(data))],
               bufferViews=[dict(buffer=0, byteLength=len(data))],
               accessors=[dict(bufferView=0, componentType=5126, count=3*count, type='VEC3',
                               min=[0, 0, 0], max=[1, 1, count-1])],
               meshes=[dict(primitives=[dict(attributes=dict(POSITION=0))])])
    block = json.dumps(doc).encode()
    block += b' ' * (-len(block) % 4)
    return (struct.pack('<4sIII4s', b'glTF', 2, 28+len(block)+len(data), len(block), b'JSON')
            + block + struct.pack('<I4s', len(data), b'BIN\0') + data)


class ReceiptTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.job, self.out, self.pack = (root / name for name in ('Issued', 'Delivery', 'Blind'))
        self.args = self.job, self.out, self.pack
        self.dest = root / 'Receipt.json'
        clean = self.job / 'Clean'
        choices = dict(Case=dict(action='mesh', why='Keep the distinctive case shape.'))
        facts = dict(parts=dict(Case=dict(triangles=1, lastLevel=2)), middlePx=420,
                     spanMM=500, contacts={}, protected=[])
        rules = dict(decide=['Case'], minMarkedParts=1, finishes=dict(Case='coated'))
        for n, folder in enumerate((self.job, clean)):
            (folder / 'Proof').mkdir(parents=True)
            (folder / 'build.py').write_text('# demo')
            (folder / 'Master.blend').write_bytes(b'BLENDER' + bytes([n]))
            kit.save(folder / 'Contract.json', rules)
            kit.save(folder / 'Choices.json', choices)
            finish = dict(process='coated', used=not n, clusters=[] if n else [dict(edge=0)])
            kit.save(folder / 'Acceptance.json', dict(passed=True, failures=[], warnings=[], detail=facts,
                     groups=[['Case', 'Label']], finishes=dict(Case=finish), triangles=2,
                     geometrySHA256='a'*64, sha256=kit.sha(folder / 'Master.blend'),
                     rulesSHA256=kit.sha(folder / 'Contract.json')))
        views = {}
        for i, key in enumerate(grade.PROOF):
            path = self.job / 'Proof' / f'Master-{key}.png'
            path.write_bytes(image(i))
            views[key] = kit.sha(path)
        hero = clean / 'Proof/Master-Hero.png'
        hero.write_bytes(image(10))
        master = kit.sha(self.job / 'Master.blend')
        kit.save(self.job / 'Proposal.json', dict(master=master, recipe=kit.sha(self.job / 'build.py'),
                 contract=kit.sha(self.job / 'Contract.json'), choices=kit.sha(self.job / 'Choices.json'),
                 inspection=kit.sha(self.job / 'Acceptance.json'), views=views,
                 decision=decisions.decide(choices, facts, rules['decide']),
                 paired=dict(cleanMaster=kit.sha(clean / 'Master.blend'), cleanHero=kit.sha(hero),
                             markedParts=1, geometry='a'*64)))
        (self.out / 'Review').mkdir(parents=True)
        game = self.out / 'Game'
        game.mkdir()
        rows, summaries, decals = [], [], []
        for i in range(3):
            stem = f'LOD{i}'
            path = game / (stem + '.glb')
            parts = ['Case'] if i else ['Case', 'Label']
            count = len(parts)
            path.write_bytes(mesh(count, i))
            digest = kit.sha(path)
            basic = dict(file=path.name, sha256=digest, bytes=path.stat().st_size, triangles=count, vertices=3*count)
            rows.append(dict(**basic, parts=parts))
            kit.save(game / (stem + '.groups.json'), dict(sha256=digest, groups=list(range(count))))
            audit, validator = (self.out / (stem + suffix) for suffix in ('-uv.json', '-validator.json'))
            kit.save(audit, dict(file=path.name, sha256=digest, triangles=dict(count=count), vertices=3*count,
                     verdict='REVIEW', review=['openEdges'], errors=[], density=dict(areaWeighted=4),
                     uv=dict(overlap=dict(positiveAreaPairs=0)), topology=dict(hardWithoutUVSplit=0)))
            kit.save(validator, dict(issues=dict(numErrors=0, numWarnings=0, truncated=False),
                     info=dict(totalTriangleCount=count, totalVertexCount=3*count)))
            summaries.append(dict(**basic, surfaceErrors=[], validationErrors=0, validationWarnings=0,
                             truncated=False, surfaceReview=['openEdges'], density=4, overlaps=0,
                             hardWithoutUVSplit=0, validatorSHA256=kit.sha(validator), uvSHA256=kit.sha(audit)))
            if i:
                decals.append(dict(mark='Label', host='Case', level=i, markIndex=1, hostIndex=0,
                                   changedTexels=24, removedTriangles=1, maxGapMm=.02))
        kit.save(game / 'Export.json', dict(levels=rows, warnings=[], source_sha256=master, decalTransfers=decals))
        game_views = {}
        for i, key in enumerate(grade.GAME):
            path = self.out / 'Review' / f'{key}.png'
            path.write_bytes(image(20+i))
            game_views[key] = kit.sha(path)
        self.delivery = self.out / 'Delivery.json'
        kit.save(self.delivery, dict(levels=summaries, warnings=[], master=master, checksFailed=[],
                 proposal=kit.sha(self.job / 'Proposal.json'), requiredParts=['Label', 'Case'], desktop={},
                 timing='unmeasured', gameViews=game_views, decalTransfers=decals))
        baseline, unrelated = root / 'old.png', root / 'other.png'
        baseline.write_bytes(image(12))
        unrelated.write_bytes(image(13))
        review = grade.prepare(self.pack, self.job / 'Proof', baseline, unrelated, 'maker', hero, self.out / 'Review')
        self.card = review / 'card.json'
        card = kit.read(self.card)
        card['reviewer'] = 'other'
        for key, labels in grade.rubric(True, True).items():
            card['criteria'][key].update(score=3, observation=f'Test observation about {key} in ' + ' '.join(labels))
        grade.write(self.card, card)

    def test_cli_and_repeatable(self):
        result = subprocess.run([sys.executable, '-B', receipt.__file__, *self.args, self.dest],
                                capture_output=True, text=True, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        self.assertEqual(result.returncode, 0, result.stderr)
        record = kit.read(self.dest)
        self.assertTrue(record['passed'] and record['hasWarnings'])
        self.assertEqual(record['warnings']['surface'], 3)
        self.assertEqual(record, receipt.verify(*self.args))
        self.assertNotIn(self.job.parent.name, self.dest.read_text())

    def test_stale_evidence(self):
        for path in (self.job / 'build.py', self.job / 'Acceptance.json', self.job / 'Proof/Master-Hero.png',
                     self.job / 'Clean/Master.blend', self.out / 'Game/LOD2.glb', self.out / 'LOD1-uv.json',
                     self.out / 'LOD0-validator.json', self.out / 'Review/Master-Front.png'):
            with self.subTest(file=path):
                data = path.read_bytes()
                path.write_bytes(data + b' ')
                with self.assertRaises(ValueError):
                    receipt.verify(*self.args)
                path.write_bytes(data)

    def test_optional_clean_pin(self):
        path = self.job / 'Proposal.json'
        clean = self.job / 'Clean/Acceptance.json'
        proposal = kit.read(path)
        proposal['paired']['cleanInspection'] = kit.sha(clean)
        grade.write(path, proposal)
        grade.write(self.delivery, dict(kit.read(self.delivery), proposal=kit.sha(path)))
        self.assertTrue(receipt.verify(*self.args)['passed'])
        clean.write_bytes(clean.read_bytes() + b' ')
        with self.assertRaisesRegex(ValueError, 'Changed clean inspection'):
            receipt.verify(*self.args)

    def test_clean_control_and_parts(self):
        clean = self.job / 'Clean/Acceptance.json'
        for path, changes in [(clean, dict(geometrySHA256='b'*64)), (clean, dict(passed=False)),
                              (clean, dict(finishes=kit.read(self.job / 'Acceptance.json')['finishes'])),
                              (self.delivery, dict(requiredParts=['Missing'])), (self.card, dict(reviewer='maker'))]:
            with self.subTest(file=path, changes=changes), self.assertRaises(ValueError):
                before = path.read_bytes()
                grade.write(path, {**kit.read(path), **changes})
                try:
                    receipt.verify(*self.args)
                finally:
                    path.write_bytes(before)

    def test_bad_transfer_even_when_reports_agree(self):
        for path in (self.delivery, self.out / 'Game/Export.json'):
            report = kit.read(path)
            report['decalTransfers'][1]['changedTexels'] = 0
            grade.write(path, report)
        with self.assertRaisesRegex(ValueError, 'Invalid decal transfer'):
            receipt.verify(*self.args)

    def test_rehashed_review(self):
        manifest = self.pack / 'manifest.json'
        for key in ('Clean', 'Detail', 'LOD1-Reverse'):
            with self.subTest(key=key):
                path = self.pack / 'Review' / f'{key}.png'
                old = [f.read_bytes() for f in (manifest, self.card, path)]
                path.write_bytes(grade.png(image(70)))
                records = kit.read(manifest)
                records['images'][key]['image'] = kit.sha(path)
                grade.write(manifest, records)
                grade.write(self.card, {**kit.read(self.card), 'pack':kit.sha(manifest)})
                grade.check(self.pack, require_game=True)
                with self.assertRaisesRegex(ValueError, 'differs from render'):
                    receipt.verify(*self.args)
                for f, data in zip((manifest, self.card, path), old):
                    f.write_bytes(data)

    def test_profiles(self):
        from web_smoke import summary
        with self.assertRaisesRegex(ValueError, 'profile'):
            receipt.verify(*self.args, require_profile=True)
        report = kit.read(self.delivery)
        for name, (i, count) in kit.TESTS.items():
            folder = self.out / 'Browser' / name
            folder.mkdir(parents=True)
            level = report['levels'][i]
            frames = [15.] * 2000
            report['desktop'][name] = summary(frames)
            kit.save(folder / 'capture.json', dict(file=level['file'], bytes=level['bytes'], sha256=level['sha256'],
                     profile='mobile-viewport' if name == 'mobile' else 'desktop', count=count, minActiveProps=count,
                     requestedSeconds=30, measuredSeconds=30, summary=summary(frames), frame_ms=frames))
        grade.write(self.delivery, dict(report, timing='met'))
        self.assertEqual(receipt.verify(*self.args, require_profile=True)['timing'], 'met')
        path = self.out / 'Browser/near/capture.json'
        grade.write(path, dict(kit.read(path), minActiveProps=1))
        with self.assertRaisesRegex(ValueError, 'Invalid capture near'):
            receipt.verify(*self.args)


if __name__ == '__main__':
    unittest.main()
