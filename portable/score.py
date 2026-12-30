"""Compare preserved first submissions against the same artist handoff. No aesthetic score."""
import hashlib
import json
from pathlib import Path
import argparse
from decisions import decide


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def grade(folder):
    job=folder/'Issued'
    row=dict(trial=folder.name,passed=False,stage='inputs')
    try:
        supplied=read(folder/'Inputs.json')
        row['inputs']=sha(folder/'Inputs.json')
        for name,digest in supplied['sha256'].items():
            if sha(folder/name)!=digest:
                raise ValueError('Changed input '+name)
        row['stage']='recipe'
        for name in ('build.py','Choices.json'):
            if sha(folder/'artist'/name)!=sha(job/name):
                raise ValueError('Source changed after submission')
        row['choices']=read(job/'Choices.json')
        row['stage']='build'
        row['master']=sha(job/'Master.blend')
        row['stage']='inspection'
        card=read(job/'Acceptance.json')
        rules=read(folder/'Drawing.json')
        row['failures']=card['failures']
        row.update(triangles=card['triangles'], groups=len(card['groups']),
                   views={v['part']:v['visible'] for v in card['views']},pairs=len(card['pairs']))
        if (row['master']!=card['sha256'] or sha(folder/'Drawing.json')!=card['rulesSHA256']
                or sha(job/'Contract.json')!=card['rulesSHA256']):
            raise ValueError('Measurement mismatch')
        row['stage']='decisions'
        detail=card['detail']
        checked=decide(row['choices'],detail,rules['decide'])
        row['bakeParts']=checked['bakeParts']
        row['contacts']=detail['contacts']
        row['events']=sorted({v['event'] for vs in row['contacts'].values() for v in vs})
        if len(row['events'])<rules.get('minEvents',0):
            raise ValueError('Insufficient distinct events')
        if not card['passed']:
            row['stage']='inspection'
            return row
        row['stage']='proof'
        proof=read(job/'Proposal.json')
        for field,name in [('recipe','build.py'),('contract','Contract.json'),('choices','Choices.json'),
                           ('master','Master.blend'),('inspection','Acceptance.json')]:
            if sha(job/name)!=proof[field]:
                raise ValueError('Proof mismatch: '+field)
        if proof['decision']!=checked:
            raise ValueError('Changed decision')
        for view in ('Hero','Reverse','Front','Detail','Clay'):
            if sha(job/'Proof'/f'Master-{view}.png')!=proof['views'][view]:
                raise ValueError('Changed view '+view)
        row.update(passed=True,stage='visual review',proof=sha(job/'Proposal.json'))
    except (KeyError,ValueError,OSError,TypeError) as exc:
        row['reason']=('Missing '+Path(exc.filename).name if isinstance(exc,OSError) and exc.filename
                       else str(exc))
    return row


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folders',nargs='+',type=Path)
    parser.add_argument('--out',required=True,type=Path)
    args=parser.parse_args()
    if len(set(p.resolve() for p in args.folders))!=len(args.folders):
        parser.error('Count each submission once')
    trials=[grade(p) for p in args.folders]
    same=len({r.get('inputs') for r in trials})==1 and 'inputs' in trials[0]
    summary=dict(identicalInputs=same,passed=sum(r['passed'] for r in trials),attempts=len(trials))
    with args.out.open('x',encoding='utf8') as f:
        json.dump(dict(**summary,trials=trials),f,indent=2,allow_nan=False)
    print(json.dumps(summary))
    if not same or summary['passed']!=len(trials):
        raise SystemExit(3)
