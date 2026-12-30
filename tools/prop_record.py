"""Record an ordered, portable trail of evidence for a single static prop revision."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path, PureWindowsPath
from urllib.parse import urlparse

STAGES = ('references', 'master', 'review', 'topology', 'bake',
          'export', 'comparison', 'profile', 'release')
NAME = 'PropRecord.json'
FORMAT = 'static-prop/1'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def text(value):
    return isinstance(value, str) and bool(value.strip()) and value == value.strip()


def strings(values):
    return isinstance(values, list) and all(text(v) for v in values)


def identity(name):
    return ' '.join(name.casefold().split())


def fingerprint(obj):
    data = json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False)
    return hashlib.sha256(data.encode()).hexdigest()


def resolve(root, name):
    require(text(name), 'Expected a relative file path')
    rel = PureWindowsPath(name)
    require(not rel.anchor and '..' not in rel.parts and ':' not in name, 'Unsafe path '+name)
    path = root.joinpath(*rel.parts).resolve(strict=True)
    require(path.is_relative_to(root) and path.is_file() and path.stat().st_size > 0,
            'Expected a non-empty file inside the revision folder: '+name)
    require(path.name.casefold() not in (NAME.casefold(), (NAME+'.writing').casefold()),
            'Record cannot be its own evidence')
    return path


def digest(path):
    with path.open('rb') as source:
        return hashlib.file_digest(source, 'sha256').hexdigest()


def parse_brief(path):
    brief = json.loads(path.read_text(encoding='utf-8-sig'))
    require(isinstance(brief, dict), 'Expected a brief object')
    for key in ('asset', 'revision', 'author', 'intent'):
        require(text(brief.get(key)), 'Brief missing '+key)
    for key in ('targets', 'referenceUrls', 'assumptions'):
        require(strings(brief.get(key)), 'Brief requires a list for '+key)
    targets = brief['targets']
    require(targets and len(set(map(identity, targets))) == len(targets), 'Specify distinct targets')
    for value in brief['referenceUrls']:
        url = urlparse(value)
        require(url.scheme in ('http','https') and url.hostname and url.username is None,
                'Expected a reference URL without credentials')
    return brief


def validate_stage(stage, item, brief, partial):
    passed = item.get('status') == 'passed'
    require(item.get('status') in ('passed','incomplete') and text(item.get('note')),
            stage+' needs a status and a concrete note')
    if partial:
        require(stage == 'release' and not passed, 'Only an incomplete release may follow an incomplete profile')
    fields = {'stage','status','note','utc','basedOn','evidence'}
    if stage == 'review' and (passed or 'reviewer' in item or 'independent' in item):
        fields.update(('reviewer','independent'))
        name = item.get('reviewer')
        require(text(name) and identity(name) != identity(brief['author']) and item.get('independent') is True,
                'A signed review requires a separate reviewer and --independent')
    if stage == 'profile':
        fields.add('tested')
        tested = item.get('tested')
        require(strings(tested) and len(set(tested)) == len(tested)
                and set(tested) <= set(brief['targets']), 'Use distinct --tested names from the brief')
        require(not passed or set(tested) == set(brief['targets']),
                'Untested targets remain. Use --incomplete and record the limits.')
    require(set(item) == fields, 'Unexpected or missing fields for '+stage)


def verify(root, record):
    require(isinstance(record, dict) and set(record) == {'format','brief','stages','head'}
            and record['format'] == FORMAT, 'Invalid record format')
    info = record['brief']
    require(isinstance(info,dict) and set(info) == {'file','sha256'}, 'Invalid brief binding')
    path = resolve(root, info['file'])
    require(digest(path) == info['sha256'], 'Brief changed. Reassess every stage.')
    brief = parse_brief(path)
    previous = fingerprint(info)
    visited = {path}
    rows = record['stages']
    require(isinstance(rows, list) and len(rows) <= len(STAGES), 'Invalid stage count')
    incomplete = None
    tested = []
    for stage, item in zip(STAGES, rows):
        require(isinstance(item,dict) and item.get('stage') == stage, 'Expected stage '+stage)
        require(item.get('basedOn') == previous, 'Earlier evidence or decisions changed before '+stage)
        require(incomplete in (None,'profile'), 'Resolve '+str(incomplete)+' before continuing')
        validate_stage(stage, item, brief, incomplete)
        require(text(item['utc']) and datetime.fromisoformat(item['utc']).tzinfo == timezone.utc,
                'Missing UTC record time')
        files = item['evidence']
        require(isinstance(files,dict) and files, 'Evidence required for '+stage)
        current = set()
        for name, expected in files.items():
            try:
                file = resolve(root, name)
                require(file.relative_to(root).as_posix() == name, 'Use the actual relative file path')
                require(digest(file) == expected, 'Content changed')
            except (OSError, ValueError) as exc:
                raise ValueError(f'{stage} and subsequent decisions invalid. Check {name}: {exc}') from None
            current.add(file)
        require(current - visited, stage+' needs at least one new evidence file')
        visited.update(current)
        if item['status'] == 'incomplete' and not incomplete:
            incomplete = stage
        if stage == 'profile':
            tested = item['tested']
        previous = fingerprint(item)
    require(previous == record['head'], 'Last decision changed')
    complete = len(rows) == len(STAGES) and not incomplete
    following = STAGES[len(rows)] if len(rows)<len(STAGES) and incomplete in (None,'profile') else None
    return dict(asset=brief['asset'], revision=brief['revision'], status='passed' if complete else 'incomplete',
                stages=len(rows), next=following, firstIncomplete=incomplete, tested=tested,
                untested=[t for t in brief['targets'] if t not in tested], head=previous)


def append(root, record, stage, evidence, note, incomplete=False,
           reviewer=None, independent=False, tested=None):
    state = verify(root, record)
    require(state['next'] == stage, 'Expected '+str(state['next'])+'. Read the last stage outcome.')
    item = dict(stage=stage, status='incomplete' if incomplete else 'passed',
                basedOn=record['head'], note=note, utc=datetime.now(timezone.utc).isoformat(),
                evidence={})
    if reviewer is not None or independent:
        item.update(reviewer=reviewer, independent=independent)
    if stage == 'profile' or tested:
        item['tested'] = tested or []
    for name in evidence:
        path = resolve(root, name)
        key = path.relative_to(root).as_posix()
        require(key not in item['evidence'], 'Duplicate evidence '+key)
        item['evidence'][key] = digest(path)
    return {**record, 'stages':record['stages']+[item], 'head':fingerprint(item)}


def fork(root, dest, through):
    """Keep only verified inputs through the last unchanged stage."""
    import shutil
    dest=dest.resolve()
    require(not dest.exists() and not dest.is_relative_to(root), 'Choose a fresh sibling folder')
    record=json.loads((root/NAME).read_text(encoding='utf-8'))
    end=STAGES.index(through)+1
    require(len(record['stages'])>=end,'Missing stage '+through)
    record['stages']=record['stages'][:end]
    require(all(x['status']=='passed' for x in record['stages']),'Cannot carry a failed stage')
    record['head']=fingerprint(record['stages'][-1])
    verify(root,record)
    paths={record['brief']['file']}
    for step in record['stages']:paths.update(step['evidence'])
    dest.mkdir()
    for name in sorted(paths):
        old=resolve(root,name)
        new=dest/old.relative_to(root)
        new.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(old,new)
    result=verify(dest,record)
    save(dest,record,None)
    return result


def save(root, record, before):
    target = root/NAME
    temp = root/(NAME+'.writing')
    handle = temp.open('x', encoding='utf-8')
    try:
        with handle:
            json.dump(record, handle, ensure_ascii=False, indent=2, allow_nan=False)
            handle.write('\n')
            handle.flush()
            os.fsync(handle.fileno())
        if before is None:
            require(not target.exists(), 'Revision already has a record')
        else:
            require(target.read_bytes() == before, 'Record changed concurrently')
        os.replace(temp, target)
    finally:
        temp.unlink(missing_ok=True)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    command = cli.add_subparsers(dest='action', required=True)
    init = command.add_parser('init')
    add = command.add_parser('add')
    audit = command.add_parser('verify')
    branch = command.add_parser('fork')
    branch.add_argument('dest',type=Path)
    branch.add_argument('--through',required=True,choices=STAGES[:-1])
    for sub in (init, add, audit, branch):
        sub.add_argument('root', type=Path)
    init.add_argument('--brief', type=Path, default=Path('brief.json'))
    add.add_argument('stage', choices=STAGES)
    add.add_argument('--evidence', nargs='+', required=True)
    add.add_argument('--note', required=True)
    add.add_argument('--incomplete', action='store_true')
    add.add_argument('--reviewer')
    add.add_argument('--independent', action='store_true')
    add.add_argument('--tested', action='append')
    audit.add_argument('--require-complete', action='store_true')
    args = cli.parse_args()
    try:
        root = args.root.resolve(strict=True)
        target = root/NAME
        if args.action=='fork':
            print(json.dumps(fork(root,args.dest,args.through)))
            return 0
        require(not target.is_symlink(), 'Record symlinks are not accepted')
        before = None
        if args.action == 'init':
            require(not target.exists(), 'Choose a fresh revision directory')
            path = (root/args.brief).resolve(strict=True)
            name = path.relative_to(root).as_posix()
            brief = dict(file=name, sha256=digest(resolve(root, name)))
            record = dict(format=FORMAT, brief=brief, stages=[], head=fingerprint(brief))
        else:
            before = target.read_bytes()
            record = json.loads(before)
        if args.action == 'add':
            record = append(root,record,args.stage,args.evidence,args.note,args.incomplete,
                            args.reviewer,args.independent,args.tested)
        result = verify(root,record)
        if args.action != 'verify':
            save(root,record,before)
        print(json.dumps(result,ensure_ascii=False))
        if args.action == 'verify' and args.require_complete and result['status'] != 'passed':
            return 3
        return 0
    except (ValueError, OSError, RuntimeError) as exc:
        print(json.dumps(dict(status='invalid', error=str(exc))))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
