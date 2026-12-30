"""Target-only artist loop. Run only trusted, reviewed Blender Python recipes."""
import argparse
import re
from pathlib import Path
import os
import shutil
import sys
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
import kit
from portable import target, receipt, material_policy


def check(condition, message):
    if not condition:
        raise ValueError(message)


def stamp(job):
    return {name:kit.sha(job / name) for name in ('model.py','Plan.json','Target.txt','Guide.md')}


def issue(job, name, rules=()):
    check(name.strip() and len(name)<140 and '\n' not in name, 'Single target name required')
    job.mkdir(parents=True)
    (job/'Target.txt').write_text(name, encoding='utf8')
    guide = (HERE/'LUNA.md').read_text(encoding='utf8')
    guide += '\n\n## Lessons from prior reviews\n' + '\n'.join('- '+r for r in rules)
    (job/'Guide.md').write_text(guide, encoding='utf8')
    for name in ('PRESS.md','PATINA.md','CONTROLS.md','HOUSING.md','EXPORT.md','DETAIL.md'):
        shutil.copyfile(HERE/name, job/name)
    def ps(s):
        return "'" + str(s).replace("'", "''") + "'"
    launch = ["$ErrorActionPreference='Stop'"]
    for key in ('RELAY_DEPS','BLENDER_EXE','RELAY_BROWSER'):
        if os.getenv(key):
            launch.append('$env:'+key+'='+ps(os.environ[key]))
    launch.append(f'& {ps(sys.executable)} -B {ps(HERE/"luna.py")} @args $PSScriptRoot')
    launch.append('if ($LASTEXITCODE) { throw "Artist step failed" }')
    (job/'Run.ps1').write_text('\n'.join(launch), encoding='utf-8-sig')
    kit.save(job/'Issued.json',{p.name:kit.sha(p) for p in job.iterdir()})


def treatments(d):
    args=[]
    seen=set()
    for key,flag in [('bakeParts','--bake-parts'),('protectParts','--protect-parts')]:
        names=d.get(key,[])
        check(isinstance(names,list),'Use an array of names for '+key)
        for name in names:
            check(isinstance(name,str) and name.strip() and not name.startswith('-')
                  and name not in seen, 'Use distinct exact part names in '+key)
            seen.add(name)
        if names:args.extend([flag,*names])
    return args


def plan(job):
    for name, digest in kit.read(job/'Issued.json').items():
        check(kit.sha(job/name)==digest, 'Changed artist instructions')
    d = kit.read(job/'Plan.json')
    check(d['target']==(job/'Target.txt').read_text(encoding='utf8').strip(),'Target changed')
    domains = set()
    for row in d['references']:
        u = urlsplit(row['url'])
        check(u.scheme in ('https','http') and u.hostname and len(row['observation'])>=25,'References')
        domains.add(u.hostname.lower().removeprefix('www.'))
    check(len(domains)>=2 and all(len(d[k])>=15 for k in ('history','treatment','estimates')),
          'Provide two independent sources, estimates, use history and bake reasoning')
    check(len(set(d['critical']))>=2 and 1<=d['size']<=10000 and
          len(d['detail'])==4 and d['detail'][-1]>0, 'Landmarks, dimensions or framing')
    treatments(d)
    return d


def gates(d,e):
    issues=[]
    if len(e['groups'])!=1:
        issues.append(['Disjoint parts', e['groups'][1:]])
    if abs(max(e['size']) / d['size']-1)>.12:
        issues.append('Measured span disagrees with plan')
    if e['zeroArea']:
        issues.append('Collapsed triangles')
    if set(d['critical']) - set(e['retained']):
        issues.append(['Missing at distance',sorted(set(d['critical'])-set(e['retained']))])
    return issues


def compact(rows):
    """Group repeated measurements for the draft console only."""
    groups={}
    def family(name):
        return re.sub(r'\d+', '#',name)
    for name,host,xyz in rows:
        key=(family(name),family(host),tuple(round(float(x),2) for x in xyz))
        groups.setdefault(key,[]).append(name)
    return [f'{names[0]}'+(f' x{len(names)}' if len(names)>1 else '')+
            f' -> {host} {vector}' for (_,host,vector),names in groups.items()]


def draft(job):
    d=plan(job)
    files=stamp(job)
    dest = job / ('Draft%03d' % (len(list(job.glob('Draft*')))+1))
    dest.mkdir()
    target.blender('atelier.py',dest/'Build.log',job,dest)
    e=kit.read(dest/'Evidence.json')
    issues=gates(d,e)
    if issues and len(e['groups'])>1:
        issues[0]=f'{len(e["groups"])} groups, see Evidence.json'
    print(dest, e['triangles'], 'physical triangles, span mm', [round(x,2) for x in e['size']],
          'issues',issues, flush=True)
    if e.get('gaps'):
        print('Part to nearby surface (xyz mm). Check intended supports first.',compact(e['gaps'])[:15])
    if e.get('missedContacts'):
        print('Off-surface wear, relocate in local mm', list(e['missedContacts'])[:8])
    wear=e.get('wearReview',{})
    print('Wear paths',sum(w['path'] for w in wear.values()),'edge clusters',
          sum(w['edges'] for w in wear.values()),'contact only',
          [k for k,w in wear.items() if w['contacts'] and not w['edges'] and not w['path']][:6])
    print('Distance pattern review',{k:v['status'] for k,v in e.get('patterns',{}).items()})
    if e.get('heroOcclusion'):
        print('Check angled view',e['heroOcclusion'][:6])
    if e.get('driverAccess'):
        print('Check screw access',e['driverAccess'][:8])
    print('Seated',len(e['seats']),'print placements',len(e['inkSeats']),'check labels',e['labelReview'][:8],
          'inspect topology', list(e['topology'])[:8], 'possibly hidden', e['hidden'][:12],flush=True)
    target.blender('studio.py',dest/'Review.log',dest/'Master.blend',dest/'Views',
                   '--width',900,'--aspect',1.15,'--ev',-.35,'--samples',6,'--product',
                   '--far-layout','--detail-mm',*d['detail'])
    check(files==stamp(job),'Source edited while building')
    kit.save(dest/'Stamp.json',dict(source=files,master=kit.sha(dest/'Master.blend'),
             evidence=kit.sha(dest/'Evidence.json')))


def submit(job):
    d=plan(job)
    dest=sorted(job.glob('Draft*'))[-1]
    e=kit.read(dest/'Evidence.json')
    check(not gates(d,e),gates(d,e))
    lock=kit.read(dest/'Stamp.json')
    check(lock==dict(source=stamp(job),master=kit.sha(dest/'Master.blend'),
                     evidence=kit.sha(dest/'Evidence.json')), 'Draft stale')
    kit.save(job/'Submitted.json',dict(**lock, draft=dest.name))
    print('Submitted',dest.name,e['geometry'])


def sealed(job):
    lock=kit.read(job/'Submitted.json')
    dest=job/lock['draft']
    check(lock['source']==stamp(job) and kit.sha(dest/'Master.blend')==lock['master'] and
          kit.sha(dest/'Evidence.json')==lock['evidence'], 'Changed submission')
    d=plan(job)
    e=kit.read(dest/'Evidence.json')
    check(not gates(d,e),gates(d,e))
    return dest,d,e


def export(job,normal_map='on'):
    dest,d,_=sealed(job)
    kit.run([sys.executable,'-B',HERE/'deliver.py',dest/'Master.blend',job/'Delivery',
             '--normal-map',normal_map,
             '--adaptive',320,150,'--size',2048,'--atlas-sizes',2048,1024,512,
             '--width',1280,'--aspect',1.15,'--ev',-.35,'--samples',10,'--product',
             '--require-parts',*d['critical'],*treatments(d),'--decals','auto'],job/'Convert.log')
    inspect(job)


def inspect(job):
    dest,d,e=sealed(job)
    out=job/'Delivery'
    records=kit.read(out/'Delivery.json')
    game=kit.read(out/'Game/Export.json')
    check(records.get('normalMap')==game.get('normalMap'),'Different normal-map policy')
    check(kit.sha(dest/'Master.blend')==records['master']==game['source_sha256'],'Incorrect master')
    check(len(records['levels'])==len(game['levels'])==3 and not records['checksFailed'],'Incomplete delivery')
    receipt.retained(out,game,d['critical'],sorted(d.get('bakeParts',[])))
    for stage in game['adaptive']:
        check(set(d.get('protectParts',[])) <= set(stage['protected']), 'Missing protected part')
    receipt.profiles(out,records,False)
    parts=game['levels'][0]['parts']
    levels=[]
    for i,row in enumerate(game['levels']):
        check(set(d['critical'])<=set(row['parts']), 'Lost landmark')
        levels.append(receipt.level_check(out,i,row,records['levels'][i],parts))
        audit=kit.read(out/f'LOD{i}-uv.json')
        check(all(u==row['atlasSize'] for pair in audit['textureSizes'].values() for u in pair),
              'Unexpected atlas sizes')
        levels[-1].update(density=audit['density']['areaWeighted'],atlas=row['atlasSize'],
                          review=audit['review'],hardWithoutUVSplit=audit['topology']['hardWithoutUVSplit'],
                          overlaps=audit['uv']['overlap']['positiveAreaPairs'])
    views={f'{name}-{view}' for view in ('Hero','Reverse','Front') for name in ('Master','LOD0','LOD1','LOD2')}
    check({k:kit.sha(out/'Review'/(k+'.png')) for k in views}==records['gameViews'],'Stale renders')
    result=dict(geometry=e['geometry'],levels=levels, submission=kit.sha(job/'Submitted.json'),
                report=kit.sha(out/'Delivery.json'), detail=kit.sha(dest/'Views/Master-Detail.png'))
    print([v['triangles'] for v in levels])
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('issue','draft','submit','export','inspect'))
    p.add_argument('job',type=Path)
    p.add_argument('name',nargs='?')
    p.add_argument('--normal-map',choices=material_policy.MODES)
    a=p.parse_args()
    if a.normal_map and a.action!='export':
        p.error('--normal-map applies to export only')
    folder=a.job.resolve()
    if a.action=='issue':
        issue(folder,a.name)
    elif a.action=='export':
        export(folder,a.normal_map or 'on')
    else:
        if a.action in ('draft','submit'):
            check(not (folder/'Submitted.json').exists(),'Already submitted')
        globals()[a.action](folder)
