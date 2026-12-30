"""Start a prop record or read the current Relay stage with stock Python."""
import argparse
import json
from pathlib import Path
import re
import sys

import kit

ROOT = Path(__file__).resolve().parent
SKILLS = ('prop-build', 'prop-surface-review', 'prop-delivery', 'relay-order')
BRIEF = """# {name}

## Target
- Purpose, closest camera, screen size and runtime
- References, usage rights and confirmed measurements
- Units, axes, pivot and any estimates
- Acceptance tests, budget, author, model and outside help

## Construction
Record each silhouette, joint, opening and repetitive relief before modelling.
Follow portable/DETAIL.md. List decide, protected and middlePx in the drawing.
Write Choices.json with an action and reason per name. Record the estimated and measured relief in pixels.

| Feature | Function | Dimension or gap | How to measure | Result |
| --- | --- | --- | --- | --- |

## Surface plan
| Part | Process and finish | Repeated action | Protected control | Map response |
| --- | --- | --- | --- | --- |

## Evidence
- First proposal, source, clay silhouette, reverse and detail
- Approval or rejection with reviewer, worst defect and remaining risk
- Export variants, hashes, triangle count, UVs, normal basis and reimport
- Target hardware, viewport, duration, instance count and frame times
- Separate art, export and performance decisions
"""


def new_job(folder, name):
    if not name.strip() or len(name.splitlines()) != 1:
        raise ValueError('Use a nonempty single-line name')
    folder.mkdir(parents=True, exist_ok=False)
    brief = folder / 'Brief.md'
    brief.write_text(BRIEF.format(name=name.strip()), encoding='utf8')
    return dict(brief=str(brief), skill='prop-build')


def check_skills(root=ROOT):
    registry = root / '.agents/skills'
    if set(SKILLS) != {p.parent.name for p in registry.glob('*/SKILL.md')}:
        raise ValueError('Skill registry mismatch')
    descriptions = set()
    for name in SKILLS:
        path = registry / name / 'SKILL.md'
        body = path.read_text(encoding='utf8')
        head = body.split('---', 2)
        if len(head) != 3 or head[0] or not head[2].strip():
            raise ValueError('Invalid skill structure in ' + name)
        fields = dict(line.split(': ', 1) for line in head[1].strip().splitlines())
        desc = fields.get('description', '')
        if (fields.get('name') != name or not desc.startswith('Use when ')
                or desc in descriptions or len(desc) > 400):
            raise ValueError('Ambiguous skill trigger in ' + name)
        descriptions.add(desc)
        ui = (path.parent / 'agents/openai.yaml').read_text(encoding='utf8')
        if 'Use $' + name + ' ' not in ui:
            raise ValueError('Invalid invocation in ' + name)
    for path in [root / 'PLAYBOOK.md', *registry.glob('*/SKILL.md')]:
        for url in re.findall(r'\]\(([^)]+)\)', path.read_text(encoding='utf8')):
            if '://' not in url and not (path.parent / url.split('#')[0]).is_file():
                raise ValueError('Broken reference in ' + path.name + ' ' + url)
    return dict(skills=SKILLS, guide='PLAYBOOK.md')


def status(build):
    build = build.resolve(strict=True)
    if not (build / 'Project.json').is_file():
        raise ValueError('Expected an existing Relay Build directory')
    kit.bind(build)
    done = set()
    for file in (build / 'Evidence').glob('*.json'):
        r = kit.read(file)
        if r['stage'] != file.stem or not r['files']:
            raise ValueError('Malformed receipt ' + file.name)
        done.add(file.stem)
    missing = [s for s in kit.ORDER if s not in done]
    if missing and any(s in done for s in kit.ORDER[kit.ORDER.index(missing[0]):]):
        raise ValueError('Missing prior stage ' + missing[0])
    if 'review' in done:
        review = kit.read(build / 'ReviewDecision.json')
        if review['master'] != kit.sha(kit.receipt(build, 'master')):
            raise ValueError('Stale review')
    if missing:
        step = missing[0]
        action = ('independent review' if step == 'review' else
                  'master' if 'master' in missing else 'game')
    else:
        todo = [('lights', 'lights')] + [('compressed' + str(i), 'compress') for i in range(3)]
        todo += [('profile-' + k, 'profile') for k in kit.TESTS]
        step, action = next(((k,v) for k,v in todo if k not in done),
                            ('release verification', 'verify --release'))
    rates = {k: kit.read(build / 'Browser' / k / 'capture.json')['summary']['mean_fps']
             for k in kit.TESTS if 'profile-' + k in done}
    return dict(checkedReceipts=len(done), nextStage=step, action=action,
                desktopMeanFPS=rates, under60=[k for k,v in rates.items() if v < 60],
                release='blocked by timing' if any(v < 60 for v in rates.values()) else 'unverified')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='task', required=True)
    commands.add_parser('check')
    new = commands.add_parser('new')
    new.add_argument('folder', type=Path)
    new.add_argument('--name', required=True)
    commands.add_parser('status').add_argument('build', type=Path)
    args = parser.parse_args()
    if args.task == 'new':
        data = new_job(args.folder, args.name)
    elif args.task == 'status':
        data = status(args.build.resolve())
    else:
        data = check_skills()
    print(json.dumps(data))


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, KeyError) as exc:
        sys.exit(str(exc))
