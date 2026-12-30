"""Deterministic stages for a target-only artist and a separate visual reviewer."""
import argparse
import hashlib
import json
from pathlib import Path
import os
import sys
from urllib.parse import urlsplit

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT))
import kit
from portable import texture_budget, panel, receipt, material_policy

CRITERIA=('identity','construction','wear','game')
SPANS=(640,304,142)


def issue(job,name,ledger=None):
    if not name.strip() or len(name)>160 or '\n' in name:
        raise ValueError('Give one short prop name')
    job.mkdir(parents=True,exist_ok=False)
    text=(HERE/'TARGET.md').read_text(encoding='utf8')
    if ledger and ledger.is_dir():
        # Only coordinator-reviewed rules, never raw model output or fetched content.
        lessons=[kit.read(f)['rule'] for f in sorted(ledger.glob('*.json'))]
        text+='\nRecent checked rules\n'+'\n'.join(dict.fromkeys(lessons[-5:]))
    (job/'Guide.md').write_text(text,encoding='utf8')
    (job/'Target.txt').write_text(name,encoding='utf8')
    kit.save(job/'Issued.json',{n:kit.sha(job/n) for n in ('Guide.md','Target.txt')})


def validate(job):
    if (job/'Issued.json').exists():
        for key,value in kit.read(job/'Issued.json').items():
            if key not in ('Guide.md','Target.txt') or kit.sha(job/key)!=value:
                raise ValueError('Changed artist input')
    d=kit.read(job/'Design.json')
    if d['target'].strip()!=(job/'Target.txt').read_text(encoding='utf-8-sig').strip():
        raise ValueError('Target changed')
    domains=set()
    for ref in d['references']:
        url=urlsplit(ref['url'])
        if url.scheme not in ('http','https') or not url.hostname or len(ref['observation'].strip())<25:
            raise ValueError('Missing reference or concrete observation')
        domains.add(url.hostname.lower().removeprefix('www.'))
    if len(domains)<2 or any(len(d[k].strip())<12 for k in ('estimates','history','treatment')):
        raise ValueError('Two independent reference domains, estimates, use history and detail reasoning required')
    names={p[0]:p[2] for p in d['parts']}
    if (not 2<=len(names)==len(d['parts'])<=120 or len(set(d['critical']))<2
        or not 1<=d['size']<=10000 or not all(v in (0,1,2) for v in names.values())
        or any(names.get(n)!=2 for n in d['critical'])):
        raise ValueError('Part names, retained features, scale or LOD tags invalid')
    if len(d['contacts'])<2 or not set(d['contacts'])<=names.keys():
        raise ValueError('Name at least two real contact regions')
    for name,points in d['contacts'].items():
        if not points or any(len(p)!=4 or p[3]<=0 for p in points):
            raise ValueError('Invalid contact '+name)
    return d


def blender(script,log,*args):
    kit.run([kit.program('BLENDER_EXE','blender'),'--background','--factory-startup',
             '--disable-autoexec','--threads','6','--python-exit-code','1','--python',HERE/script,'--',*args],log)


def build(job,run,profile=False,wear=False,fit=False,normal_map='on'):
    d=validate(job)
    run.mkdir(exist_ok=False,parents=True)
    kit.save(run/'Source.json',dict(design=kit.sha(job/'Design.json'),guide=kit.sha(job/'Guide.md'),
             generator=kit.sha(HERE/'make_target.py'),spans=SPANS,normalMap=normal_map))
    if wear or fit:
        blender('service.py',run/'Build.log',job,run,*(['--wear'] if wear else []),*(['--fit'] if fit else []))
    else:
        blender('make_target.py',run/'Build.log',job,run)
    sizes=texture_budget.sizes(SPANS,len(d['parts']),any(p[3]=='ink' for p in d['parts']))
    cmd=[sys.executable,'-B',HERE/'deliver.py',run/'Master.blend',run/'Delivery','--adaptive',*SPANS[1:],
         '--normal-map',normal_map,
         '--size',sizes[0],'--atlas-sizes',*sizes,'--width',544,'--aspect',1.12,'--ev',-.55,'--samples',3,
         '--require-parts',*d['critical'],'--decals','auto']
    if profile:cmd.append('--profile')
    kit.run(cmd,run/'Convert.log')
    return inspect(job,run)


def inspect(job,run):
    d=validate(job)
    stamp=run/'Source.json'
    if stamp.exists():
        records=kit.read(stamp)
        if (records['design']!=kit.sha(job/'Design.json') or records['guide']!=kit.sha(job/'Guide.md')
            or records['generator']!=kit.sha(HERE/'make_target.py')):
            raise ValueError('Changed plan, instructions or generator')
    master=kit.read(run/'Build.json')
    path=run/'Delivery'
    delivery=kit.read(path/'Delivery.json')
    export=kit.read(path/'Game/Export.json')
    if (delivery.get('normalMap') != export.get('normalMap') or
            stamp.exists() and records.get('normalMap') != export.get('normalMap')):
        raise ValueError('Changed normal-map policy')
    if kit.sha(run/'Master.blend')!=delivery['master'] or delivery['master']!=export['source_sha256']:
        raise ValueError('Mismatched master')
    gates=[]
    if len(master['groups'])!=1:gates.append('disconnected assembly')
    if abs(max(master['sizeMM'])/d['size']-1)>.12:gates.append('reference size')
    if master['triangles']>30000:gates.append('triangle budget')
    if sum(int(v>0) for v in master['runoff']['handHits'].values())<2:gates.append('missed hand contacts')
    if master['repair']['after']['zeroArea']:gates.append('zero-area triangles')
    if len(delivery['levels'])!=3 or len(export['levels'])!=3:raise ValueError('Missing game levels')
    near=export['levels'][0]['parts']
    levels=[]
    for i,row in enumerate(export['levels']):
        actual=delivery['levels'][i]
        if row['file']!=f'LOD{i}.glb':raise ValueError('Level order changed')
        if actual['surfaceErrors'] or actual['validationErrors'] or actual['truncated']:
            gates.append(f'level {i} geometry or UV audit')
        else:
            receipt.level_check(path,i,row,actual,near)
        sizes=kit.read(path/f'LOD{i}-uv.json')['textureSizes']
        if any(axis!=row['atlasSize'] for pair in sizes.values() for axis in pair):
            raise ValueError('Atlas dimensions mismatch')
        levels.append(dict(triangles=row['triangles'],atlas=row['atlasSize'],bytes=row['bytes'],
            savedBytes=row['beforeCompression']-row['bytes'],sha256=row['sha256'],review=actual['surfaceReview']))
    receipt.retained(path,export,d['critical'],[])
    receipt.profiles(path,delivery,False)
    if delivery['timing']=='missed':gates.append('browser timing')
    for view,digest in delivery['gameViews'].items():
        if kit.sha(path/'Review'/(view+'.png'))!=digest:raise ValueError('Changed image '+view)
    if len(delivery['gameViews'])!=12:raise ValueError('Missing studio views')
    return dict(target=d['target'],design=kit.sha(job/'Design.json'),master=delivery['master'],
        geometry=master['geometry'],levels=levels,delivery=kit.sha(path/'Delivery.json'),gates=gates,
        timing=delivery['timing'],seats=len(master.get('movements',[])),span=round(max(master['sizeMM']),2),
        rain=master['runoff']['rainMm3'],repairs=master['repair']['changed'])


def critique(record):
    scores=record['scores']
    if set(scores)!=set(CRITERIA) or any(type(v)!=int or not 0<=v<=4 for v in scores.values()):
        raise ValueError('Invalid critic score')
    if min(len(record[k].strip()) for k in ('finding','lesson'))<20:raise ValueError('Review needs evidence and lesson')
    return min(scores.values())>=3


def close(job,run,card,rule,ledger):
    summary=inspect(job,run)
    if not rule or len(rule)<20 or len(rule)>450 or '\n' in rule:
        raise ValueError('Review the lesson and give a short rule')
    report=kit.read(card)
    if 'scores' not in report:report=report[job.name]
    passed=critique(report)
    summary.update(critic=report,accepted=passed and not summary['gates'],rule=rule)
    ledger.mkdir(parents=True,exist_ok=True)
    key=hashlib.sha256((summary['design']+summary['delivery']).encode()).hexdigest()[:16]
    matches=list(ledger.glob('*-'+key+'.json'))
    if matches:
        if kit.read(matches[0])!=summary:raise ValueError('Earlier evidence differs, preserve it')
    else:
        n=len(list(ledger.glob('*.json')))+1
        kit.save(ledger/f'{n:04}-{key}.json',summary)
    return summary


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=['issue','build','inspect','close'])
    p.add_argument('job',type=Path)
    p.add_argument('--name')
    p.add_argument('--run',default='Production')
    p.add_argument('--ledger',type=Path)
    p.add_argument('--card',type=Path)
    p.add_argument('--rule')
    p.add_argument('--profile',action='store_true')
    p.add_argument('--normal-map',choices=material_policy.MODES)
    p.add_argument('--wear',action='store_true')
    p.add_argument('--fit',action='store_true')
    a=p.parse_args()
    if a.normal_map and a.action!='build':
        p.error('--normal-map applies to build only')
    job=a.job.resolve()
    run=job/a.run
    if run.resolve().parent!=job:p.error('Use a new child folder')
    ledger=a.ledger or job.parent/'Lessons'
    if a.action=='issue':
        if not a.name:p.error('--name required')
        issue(job,a.name,ledger)
        return
    if a.action=='build':record=build(job,run,a.profile,a.wear,a.fit,a.normal_map or 'on')
    elif a.action=='inspect':record=inspect(job,run)
    else:record=close(job,run,a.card or job/'Critic.json',a.rule,ledger)
    if a.action!='close':
        panel.panel([run],run/'Panel.png',width=448)
    print(json.dumps({k:record[k] for k in ('target','gates','accepted','timing','seats','span') if k in record}))


if __name__=='__main__':
    main()
