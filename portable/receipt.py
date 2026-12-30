"""Verify a paired artist proof, its three game exports and their independent review."""
import argparse
import json
import math
from pathlib import Path
import re
import struct
import sys
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import kit
from portable import decisions, grade


def paired(job):
    proposal = kit.read(job / 'Proposal.json')
    clean = job / 'Clean'
    pair = proposal['paired']
    for key, name in [('recipe', 'build.py'), ('contract', 'Contract.json'), ('choices', 'Choices.json')]:
        kit.check(kit.sha(job / name) == proposal[key] == kit.sha(clean / name), 'Changed ' + name)
    kit.check(kit.sha(job / 'Acceptance.json') == proposal['inspection'], 'Changed inspection')
    if 'cleanInspection' in pair:
        kit.check(kit.sha(clean / 'Acceptance.json') == pair['cleanInspection'], 'Changed clean inspection')
    rules = json.loads((job / 'Contract.json').read_bytes())
    card, control = [kit.read(root / 'Acceptance.json') for root in (job, clean)]
    kit.check(re.fullmatch('[0-9a-f]{64}', pair['geometry']), 'Invalid geometry hash')
    for root, report, master in [(job, card, proposal['master']), (clean, control, pair['cleanMaster'])]:
        kit.check(report['passed'] is True and report['failures'] == []
                  and report['rulesSHA256'] == proposal['contract']
                  and report['sha256'] == master == kit.sha(root / 'Master.blend')
                  and report['geometrySHA256'] == pair['geometry'], 'Mismatched inspection or geometry')
        for key in ('reference', 'silhouettes'):
            if key in rules:
                kit.check(report[key]['passed'] is True, 'Failed ' + key)
        for name, process in rules.get('finishes', {}).items():
            kit.check(report['finishes'][name]['process'] == process, 'Wrong manufacturing process')
    kit.check(card['triangles'] == control['triangles'] and card['groups'] == control['groups']
              and card['finishes'].keys() == control['finishes'].keys(), 'Clean replay changed parts')
    kit.check(all(not row['clusters'] and row['used'] is False for row in control['finishes'].values()),
              'Clean replay has wear')
    marked = sum(bool(row['clusters']) for row in card['finishes'].values())
    kit.check(marked == pair['markedParts'] and marked >= rules.get('minMarkedParts', 0), 'Wrong wear count')
    choices = kit.read(job / 'Choices.json')
    if rules.get('estimates'):
        decisions.check_estimates(rules, choices)
    facts = card['detail']
    events = {r['event'] for rows in facts['contacts'].values() for r in rows}
    decision = decisions.decide(choices, facts, rules['decide'])
    kit.check(decision == proposal['decision'] and len(events) >= rules.get('minEvents', 0), 'Changed decisions')
    views = {name: kit.sha(job / 'Proof' / f'Master-{name}.png') for name in grade.PROOF}
    kit.check(views == proposal['views'] and pair['cleanHero'] == kit.sha(clean / 'Proof/Master-Hero.png'),
              'Changed proof views')
    return proposal, card, control


def review(job, delivery, pack, views):
    scores = grade.check(pack, require_game=True)
    images = kit.read(pack / 'manifest.json')['images']
    paths = {key: job / 'Proof' / f'Master-{key}.png' for key in grade.PROOF}
    paths['Clean'] = job / 'Clean/Proof/Master-Hero.png'
    paths.update({key: delivery / 'Review' / f'{key}.png' for key in grade.GAME})
    kit.check(set(views) == set(grade.GAME), 'Wrong game views')
    seen = set()
    for key in (*paths, 'Baseline', 'Unrelated'):
        record = images[key]
        source = Path(record['source'])
        expected = paths.get(key, source)
        kit.check(source.resolve() == expected.resolve(), 'Wrong review source ' + key)
        data = expected.read_bytes()
        stripped = grade.digest(grade.png(data))
        kit.check(grade.digest(data) == record['raw'] and stripped == record['image'],
                  'Review copy differs from render ' + key)
        if key in grade.GAME:
            kit.check(views[key] == record['raw'], 'Stale game render ' + key)
        if key not in grade.GAME:
            kit.check(stripped not in seen, 'Repeated proof image')
            seen.add(stripped)
    return scores


def level_check(out, i, level, summary, parts):
    stem = f'LOD{i}'
    path = out / 'Game' / (stem + '.glb')
    groups = kit.read(path.with_suffix('.groups.json'))
    audit = out / (stem + '-uv.json')
    validator = out / (stem + '-validator.json')
    kit.check(summary['validatorSHA256'] == kit.sha(validator) and summary['uvSHA256'] == kit.sha(audit),
              stem + ' changed audit')
    uv, validation = kit.read(audit), kit.read(validator)
    issues, info = validation['issues'], validation['info']
    digest = kit.sha(path)
    kit.check(path.name == level['file'] == summary['file'] == uv['file']
              and digest == level['sha256'] == summary['sha256'] == groups['sha256'] == uv['sha256']
              and path.stat().st_size == level['bytes'] == summary['bytes'] > 0, stem + ' stale export')
    kit.check(level['triangles'] == summary['triangles'] == uv['triangles']['count']
              == info['totalTriangleCount'] == len(groups['groups']) > 0
              and level['vertices'] == summary['vertices'] == uv['vertices'] == info['totalVertexCount'] > 0,
              stem + ' inconsistent counts')
    kit.check(issues['numErrors'] == summary['validationErrors'] == 0
              and issues['numWarnings'] == summary['validationWarnings'] >= 0
              and issues['truncated'] is summary['truncated'] is False, stem + ' invalid validation')
    kit.check(uv['errors'] == summary['surfaceErrors'] == []
              and uv['review'] == summary['surfaceReview']
              and uv['verdict'] == ('REVIEW' if uv['review'] else 'PASS')
              and uv['density']['areaWeighted'] == summary['density']
              and uv['uv']['overlap']['positiveAreaPairs'] == summary['overlaps'] == 0
              and uv['topology']['hardWithoutUVSplit'] == summary['hardWithoutUVSplit'] == 0,
              stem + ' failed surface audit')
    ids = set(groups['groups'])
    kit.check(all(type(k) is int and 0 <= k < len(parts) for k in ids)
              and [parts[k] for k in sorted(ids)] == level['parts'], stem + ' wrong face groups')
    if 'channels' in level or 'materialCheck' in summary:
        from portable import material_policy
        kit.check(material_policy.readback(path,level) == summary['materialCheck'], stem + ' changed material')
    return dict(sha256=digest, triangles=level['triangles'], vertices=level['vertices'], bytes=level['bytes'],
                validatorSHA256=summary['validatorSHA256'], uvSHA256=summary['uvSHA256'],
                groupsSHA256=kit.sha(path.with_suffix('.groups.json')),
                validationWarnings=issues['numWarnings'], surfaceWarnings=len(uv['review']))


def retained(out, export, required, bake):
    levels = export['levels']
    if 'normalMap' in export:
        from portable import material_policy
        material_policy.check_mode(export,export['normalMap'],bake)
        if export['normalMap'] == 'off' and bake:
            material_policy.check_geometry(out/'Game',levels,bake)
            bake = []
    parts = levels[0]['parts']
    kit.check(parts == sorted(set(parts)) and required and all(isinstance(p, str) and p for p in required),
              'Missing required parts or invalid part order')
    stamps = [set(), set(), set()]
    for row in export.get('decalTransfers', []):
        i, mark, host = row['level'], row['mark'], row['host']
        kit.check(type(i) is int and i in (1, 2) and mark not in stamps[i]
                  and parts.index(mark) == row['markIndex'] and parts.index(host) == row['hostIndex']
                  and host in levels[i]['parts'] and mark not in levels[i]['parts']
                  and row['changedTexels'] >= 8 and row['removedTriangles'] > 0
                  and -.001 <= row['maxGapMm'] <= .5, 'Invalid decal transfer')
        stamps[i].add(mark)
    adaptive = export.get('adaptive', [])
    if adaptive:
        kit.check([r['level'] for r in adaptive] == [1, 2], 'Invalid adaptive levels')
    transfers = export.get('normalTransfers', [])
    if bake:
        from portable.verify_transfer import inspect_glb
        checks = kit.read(out / 'NormalCheck.json')
    for i, level in enumerate(levels):
        kit.check(set(required) <= set(level['parts']) | stamps[i], 'Missing required parts on ' + level['file'])
        records = adaptive[i-1]['normalTransfers'] if i and adaptive else transfers
        kit.check(sorted(r['part'] for r in records) == bake and all(r['changedTexels'] > 0 for r in records),
                  'Missing or invalid normal transfers')
        if bake:
            path = out / 'Game' / level['file']
            kit.check(checks[path.name] == inspect_glb(path, level, records, not i), 'Changed normal transfer')


def profiles(out, report, required):
    records = report['desktop']
    if not records:
        kit.check(not required and report['timing'] == 'unmeasured' and not (out / 'Browser').exists(),
                  'Missing or incomplete profile')
        return {}
    from web_smoke import summary
    kit.check(records.keys() == kit.TESTS.keys(), 'Incomplete profile set')
    captures = {}
    for name, (i, count) in kit.TESTS.items():
        path = out / 'Browser' / name / 'capture.json'
        cap, level = kit.read(path), report['levels'][i]
        kit.check(cap['sha256'] == level['sha256'] and cap['bytes'] == level['bytes']
                  and cap['file'] == level['file'] and cap['count'] == cap['minActiveProps'] == count
                  and cap['profile'] == ('mobile-viewport' if name == 'mobile' else 'desktop')
                  and cap['requestedSeconds'] == 30 and cap['measuredSeconds'] >= 29.999
                  and math.isclose(cap['measuredSeconds'], sum(cap['frame_ms']) / 1000)
                  and cap['summary'] == records[name] == summary(cap['frame_ms']), 'Invalid capture ' + name)
        captures[name] = dict(sha256=kit.sha(path), fps=cap['summary']['mean_fps'])
    met = all(r['fps'] >= 60 for r in captures.values())
    kit.check(report['timing'] == ('met' if met else 'missed') and (met or not required), 'Invalid or missed profile')
    return captures


def verify(job, out, pack, require_profile=False):
    proposal, card, control = paired(job)
    report = kit.read(out / 'Delivery.json')
    export = kit.read(out / 'Game/Export.json')
    kit.check(report['master'] == proposal['master'] == export['source_sha256']
              and report['proposal'] == kit.sha(job / 'Proposal.json'), 'Stale delivery')
    kit.check(len(report['levels']) == len(export['levels']) == 3 and report['checksFailed'] == [],
              'Missing levels or failed checks')
    for key in ('warnings', 'adaptive', 'normalTransfers', 'normalMap', 'normalGeometry', 'decalTransfers', 'decalSkipped'):
        kit.check(report.get(key) == export.get(key), 'Mismatched ' + key)
    parts = export['levels'][0]['parts']
    levels = [level_check(out, i, row, report['levels'][i], parts) for i, row in enumerate(export['levels'])]
    retained(out, export, report['requiredParts'], proposal['decision']['bakeParts'])
    captures = profiles(out, report, require_profile)
    scores = review(job, out, pack, report['gameViews'])
    warnings = dict(inspection=len(card['warnings']), clean=len(control['warnings']), export=len(export['warnings']),
                    skippedDecals=len(export.get('decalSkipped', [])), timingMissed=report['timing'] == 'missed',
                    validation=sum(r['validationWarnings'] for r in levels), surface=sum(r['surfaceWarnings'] for r in levels))
    return dict(passed=True, mechanical=True, visual=True, profileRequired=require_profile, timing=report['timing'],
                captures=captures, scores=scores, hasWarnings=any(warnings.values()), warnings=warnings,
                levels=levels, requiredParts=len(report['requiredParts']), decalTransfers=len(export.get('decalTransfers', [])),
                proposal=report['proposal'], master=proposal['master'], inspection=proposal['inspection'],
                cleanInspection=kit.sha(job / 'Clean/Acceptance.json'),
                paired={k: proposal['paired'][k] for k in ('geometry', 'cleanMaster', 'cleanHero', 'markedParts')},
                delivery=kit.sha(out / 'Delivery.json'), export=kit.sha(out / 'Game/Export.json'),
                manifest=kit.sha(pack / 'manifest.json'), card=kit.sha(pack / 'Review/card.json'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('job', 'delivery', 'reviewpack', 'output'):
        parser.add_argument(arg, type=Path)
    parser.add_argument('--require-profile', action='store_true')
    args = parser.parse_args()
    try:
        result = verify(args.job, args.delivery, args.reviewpack, args.require_profile)
        kit.save(args.output, result)
        print('Accepted receipt', json.dumps(result['warnings']))
    except (OSError, ValueError, KeyError, IndexError, TypeError, AttributeError, ImportError, struct.error, zlib.error) as exc:
        print('Receipt rejected -', exc, file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
