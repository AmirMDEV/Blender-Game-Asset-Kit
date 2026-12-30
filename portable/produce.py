"""Follow a fixed production card on an already issued paired proof, through review."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import kit
from portable import grade, receipt, wear_check, plan, material_policy


def validate_job(job):
    proposal,card,control=receipt.paired(job)
    if not card['passed'] or not control['passed']:
        raise ValueError('Fix the inspection before converting this master')
    manifest=job.parent/'Inputs.json'
    if manifest.exists():
        inputs=kit.read(manifest)
        issued=inputs['sha256']
        for filename,expected in issued.items():
            path=job.parent/filename
            if not path.resolve().is_relative_to(job.parent) or kit.sha(path)!=expected:
                raise ValueError('Changed artist input '+filename)
        if issued.get('Drawing.json')!=proposal['contract']:
            raise ValueError('Contract differs from issued drawing')
        source=job.parent/'artist/Plan.json'
        if inputs.get('mode')=='route' and 'portable/plan.py' in issued and not source.is_file():
            raise ValueError('Missing issued assembly plan')
        if source.exists():
            compiled=plan.compile_plan(kit.read(source),kit.read(job/'Contract.json'))
            if compiled.encode('utf-8')!=(job/'build.py').read_bytes() or source.is_symlink():
                raise ValueError('Artist plan and proof differ')
    return card


def deliver(job,output,config,profile):
    if config.get('normalMap','on') not in material_policy.MODES:
        raise ValueError('Invalid normalMap in production card')
    card=validate_job(job)
    if card['triangles']>config['maxTriangles']:
        raise ValueError('Near mesh exceeded the assigned budget')
    output.mkdir(parents=True,exist_ok=False)
    kit.save(output/'Policy.json',config)
    target=output/'Delivery'
    worn=wear_check.audit(job/'Proof',job/'Clean/Proof',config['wear'])
    kit.save(output/'Wear.json',worn)
    if not worn['visible']:
        raise ValueError('Insufficient visibility at a named wear region')
    cmd=[sys.executable,'-B',ROOT/'portable/deliver.py',job/'Master.blend',target,
         '--normal-map',config.get('normalMap','on'),
         '--proposal',job/'Proposal.json','--width',config['width'],'--aspect',config['aspect'],
         '--samples',config['samples'],'--front',config['front'],'--size',config['atlas'],
         '--adaptive',*config['switchPx'],'--require-parts',*config['required'],'--decals','auto',
         '--ev',config.get('ev',.1)]
    if config.get('preserve'):
        cmd+=['--protect-parts',*config['preserve']]
    if profile:
        cmd+=['--profile']
    proc=subprocess.run([str(i) for i in cmd],creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    if proc.returncode not in (0,3) or not (target/'Delivery.json').exists():
        raise ValueError('Incomplete delivery, retain the logs')
    return proc.returncode


def prepare(job,output,baseline,other,maker):
    validate_job(job)
    d=output/'Delivery'
    report=kit.read(d/'Delivery.json')
    if report['master']!=kit.sha(job/'Master.blend'):
        raise ValueError('Different master was exported')
    for name in grade.GAME:
        if kit.sha(d/'Review'/(name+'.png'))!=report['gameViews'][name]:
            raise ValueError('Game views differ from delivery')
    return grade.prepare(output/'Pack',job/'Proof',baseline,other,maker,
                         job/'Clean/Proof/Master-Hero.png',d/'Review')


def verify(job,output,config,profile):
    card=validate_job(job)
    d=output/'Delivery'
    if config!=kit.read(output/'Policy.json'):
        raise ValueError('Changed policy')
    if 'ev' in config and kit.read(job/'Proposal.json').get('studio')!={k:config[k] for k in ('front','aspect','ev')}:
        raise ValueError('Different studio settings for master and delivery')
    report=kit.read(d/'Delivery.json')
    exp=kit.read(d/'Game/Export.json')
    protected = list(dict.fromkeys(config.get('preserve',[])+exp.get('normalGeometry',[])))
    if ('normalMap' in config or 'normalMap' in exp) and exp.get('normalMap')!=config.get('normalMap','on'):
        raise ValueError('Delivery normal maps differ from the production card')
    if (report['requiredParts']!=config['required'] or exp['atlas_size']!=config['atlas']
        or [a['pixels'] for a in exp['adaptive']]!=config['switchPx']
        or any(a['protected']!=protected for a in exp['adaptive'])
        or card['triangles']>config['maxTriangles']):
        raise ValueError('Delivery does not match the assigned budget or layout')
    for level in (1,2):
        done={r['mark'] for r in report['decalTransfers'] if r['level']==level}
        if not set(config.get('transfer',[]))<=done:
            raise ValueError('A required print needs manual inspection or more texels')
    worn=wear_check.audit(job/'Proof',job/'Clean/Proof',config['wear'])
    if not worn['visible'] or worn!=kit.read(output/'Wear.json'):
        raise ValueError('Invalid clean comparison')
    result=receipt.verify(job,d,output/'Pack',profile)
    result.update(policySHA256=kit.sha(output/'Policy.json'),wearSHA256=kit.sha(output/'Wear.json'))
    for filename,key in [('Inputs.json','issuedSHA256'),('artist/Plan.json','planSHA256')]:
        source=job.parent/filename
        if source.exists():
            result[key]=kit.sha(source)
    path=output/'Final.json'
    if path.exists():
        if kit.read(path)!=result:
            raise ValueError('Receipt differs from previous accepted work')
    else:
        kit.save(path,result)
    print('Verified',path)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage',choices=('build','review','verify'))
    p.add_argument('job',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('policy',type=Path)
    p.add_argument('--profile',action='store_true')
    p.add_argument('--normal-map',choices=material_policy.MODES)
    p.add_argument('--baseline',type=Path)
    p.add_argument('--other',type=Path)
    p.add_argument('--maker')
    a=p.parse_args()
    job,output=a.job.resolve(),a.output.resolve()
    config=json.loads(a.policy.read_bytes())
    if a.normal_map:
        config['normalMap']=a.normal_map
    if a.stage=='build':
        sys.exit(deliver(job,output,config,a.profile))
    if a.stage=='review':
        if not (a.maker and a.baseline and a.other):
            p.error('Review needs --baseline, --other and --maker')
        if config!=kit.read(output/'Policy.json'):
            p.error('Different production card')
        print('Send this folder to the independent reviewer',prepare(job,output,a.baseline,a.other,a.maker))
    if a.stage=='verify':
        verify(job,output,config,a.profile)
