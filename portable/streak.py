"""Ordered target-only experiment. A failed final submission resets the streak."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import kit
from portable import grade,luna
from portable.luna import check

MODEL='gpt-6-luna'
SOL='gpt-6.2-sol'
NEEDED=5
ROOT=Path(__file__).resolve().parents[1]
RUBRIC=ROOT/'portable/PARITY.md'
CRITERIA={'form','assembly','finish','detail','game'}


def verdict(card):
    check(card['quality'] in ('below','par','above') and isinstance(card['blockers'],list),'Verdict')
    s=card['scores']
    check(set(s)==CRITERIA and all(type(v) is int and 0<=v<=4 for v in s.values()),'Scores')
    for k in ('comparison','reverse','surface','export','lesson'):
        check(isinstance(card[k],str) and len(card[k].strip())>=25,'Missing visual evidence '+k)
    return card['quality']!='below' and not card['blockers'] and min(s.values())>=3


def eligible(r,model):
    return (r['models']==[model] and r['completed'] and r['views']>0
            and (model==MODEL or model==SOL and r.get('efforts')==['low']))


def roles(observed,n,model=MODEL):
    pair=[observed[role+n] for role in ('series','judge')]
    for r in pair:
        check(eligible(r,model),'Incomplete, wrong model or effort')
    check(pair[0]['web']>0,'Missing independent research')
    return pair


def consecutive(records):
    streak=0
    seen=set()
    for i,row in enumerate(records,1):
        check(row['number']==i,'Gap in trial order')
        for k in ('target','geometry','submission'):
            value=row[k].strip().casefold()
            check(value and (k,value) not in seen,'Repeated '+k)
            seen.add((k,value))
        accepted=verdict(row['critic']) and not row['gates']
        check(row['accepted'] is accepted,'Verdict mismatch')
        streak=(streak+1 if accepted else 0)
    return streak


def anchor():
    return {name:kit.sha(ROOT/'reference'/(name+'.png')) for name in ('Hero','Rear')}


def start(root,targets,model=MODEL,baseline=None):
    check(model in (MODEL,SOL),'Unsupported production model')
    check(len(targets)>=NEEDED and len(set(x.casefold().strip() for x in targets))==len(targets),
          'Queue five or more distinct targets')
    check(not (root/'Goal.json').exists(),'Goal already exists')
    root.mkdir(parents=True,exist_ok=True)
    goal=dict(model=model,consecutive=NEEDED,targets=targets,benchmark=anchor(),rubric=kit.sha(RUBRIC))
    if model==SOL:
        goal['effort']='low'
    if baseline:
        old,rows,_=load(baseline)
        check(old['model']==MODEL and model==SOL and rows and targets==old['targets'],'Baseline mismatch')
        goal.update(baseline=kit.sha(baseline/f'{len(rows):02}/Result.json'),lessons=[r['rule'] for r in rows[-6:]])
    kit.save(root/'Goal.json',goal)


def add_targets(current,new):
    check(new and all(isinstance(t,str) and t.strip() for t in new),'Empty queue extension')
    joined=current+new
    check(len({t.strip().casefold() for t in joined})==len(joined),'Repeated target')
    return joined


def extend(root,new):
    check(not (root/'Frozen.json').exists(),'Series frozen')
    goal,_,count=load(root)
    check(count<NEEDED,'Streak complete')
    add_targets(goal['targets'],new)
    first=len(goal['targets'])+1
    previous=sorted(root.glob('Queue-*.json'))
    with (root/f'Queue-{first:05}.json').open('x',encoding='utf8') as f:
        json.dump(dict(first=first,targets=new,
                       previous=kit.sha(previous[-1] if previous else root/'Goal.json')),f,indent=2)


def load(root):
    goal=kit.read(root/'Goal.json')
    previous=root/'Goal.json'
    for extension in sorted(root.glob('Queue-*.json')):
        row=kit.read(extension)
        first=len(goal['targets'])+1
        check(extension.name==f'Queue-{first:05}.json' and row['first']==first
              and row['previous']==kit.sha(previous),'Changed queue order')
        goal['targets']=add_targets(goal['targets'],row['targets'])
        previous=extension
    check((goal['model']==MODEL or goal['model']==SOL and goal.get('effort')=='low')
          and goal['benchmark']==anchor() and goal['rubric']==kit.sha(RUBRIC)
          and goal['consecutive']==NEEDED,'Changed standard')
    entries=sorted(root.glob('*/Result.json'))
    rows=[]
    for i,path in enumerate(entries,1):
        row=kit.read(path)
        check(path.parent.name==f'{i:02}' and row['target']==goal['targets'][i-1],'Wrong target order')
        check(row['previous']==kit.sha(entries[i-2] if i>1 else root/'Goal.json'),'Changed chain')
        rows.append(row)
    return goal,rows,consecutive(rows)


def freeze(root):
    goal,rows,count=load(root)
    pending=[p.parent.name for p in sorted(root.glob('*/Issued.json')) if not (p.parent/'Result.json').exists()]
    check(not any((root/n/'Submitted.json').exists() for n in pending),'Review submitted work first')
    kit.save(root/'Frozen.json',dict(model=goal['model'],closed=len(rows),streak=count,
             unsubmitted=pending,head=kit.sha(root/f'{len(rows):02}/Result.json' if rows else root/'Goal.json')))


def issue(root,pipeline=False):
    check(not (root/'Frozen.json').exists(),'Series frozen')
    goal,rows,count=load(root)
    check(count<NEEDED,'Streak complete')
    i=len(rows)+1
    if pipeline:
        while (root/f'{i:02}/Issued.json').is_file():
            check((root/f'{i:02}/Target.txt').read_text(encoding='utf8')==goal['targets'][i-1],
                  'Open job has the wrong target')
            i+=1
        check(i-len(rows)<=NEEDED-count,'Open jobs could already finish the goal')
    job=root/f'{i:02}'
    check(i<=len(goal['targets']),'Queue exhausted')
    luna.issue(job,goal['targets'][i-1],(goal.get('lessons',[])+[r['rule'] for r in rows])[-6:])
    print(job)


def images(job):
    dest,_,_=luna.sealed(job)
    out=job/'Delivery/Review'
    result={'Relay-'+v:ROOT/'reference'/(v+'.png') for v in ('Hero','Rear')}
    result['Master-Detail']=dest/'Views/Master-Detail.png'
    for key in ('Master-Hero','Master-Front','Master-Reverse','LOD0-Hero','LOD1-Hero','LOD2-Hero'):
        result[key]=out/(key+'.png')
    return result


def review(job,create):
    folder=job/'Review'
    proof=luna.inspect(job)
    if create:
        folder.mkdir()
        text=RUBRIC.read_text(encoding='utf8')
        series=job.parent/'Goal.json'
        if not series.is_file():
            text=text.replace('final Luna critic','independent final critic')
        elif kit.read(series)['model']==SOL:
            text=text.replace('final Luna critic','final GPT-6.2 Sol Light critic')
        (folder/'Readme.md').write_text(text+'\nTarget is '+
            (job/'Target.txt').read_text(encoding='utf8')+'\n',encoding='utf8')
    for name,path in images(job).items():
        dest=folder/(name+'.png')
        data=grade.png(path.read_bytes())
        if create:
            dest.write_bytes(data)
        check(dest.read_bytes()==data,'Review differs from render '+name)
    if create:
        kit.save(job/'Checks.json',proof)
    check(proof==kit.read(job/'Checks.json'),'Changed delivery')
    return proof


def close(root,rule):
    check(not (root/'Frozen.json').exists(),'Series frozen')
    goal,rows,count=load(root)
    check(count<NEEDED,'Goal completed')
    n=f'{len(rows)+1:02}'
    job=root/n
    proof=review(job,False)
    name=goal['targets'][len(rows)]
    check(name==(job/'Target.txt').read_text(encoding='utf8'),'Wrong target')
    check(20<=len(rule)<=460 and '\n' not in rule,'Review one transferable rule')
    artist,critic=roles(kit.read(root/'Models.json'),n,goal['model'])
    card=kit.read(job/'Review/Verdict.json')
    extra=studio(kit.read(root/'Models.json'),n,goal['model'])
    if goal['model']==SOL:
        check('studio'+n in extra,'Missing separate Sol Light finishing pass')
    result=dict(number=int(n),target=name,artist=artist,judge=critic,critic=card,
                studio=extra,drafts=len(list(job.glob('Draft*'))),
                rule=rule,accepted=verdict(card),gates=[],previous=kit.sha(
                root/f'{len(rows):02}/Result.json' if rows else root/'Goal.json'),**proof)
    count=consecutive(rows+[result])
    with (job/'Result.json').open('x',encoding='utf8') as f:
        json.dump(result,f,indent=2)
    print(n,name,'pass' if result['accepted'] else 'reject',count,'of',NEEDED)


def studio(observed,n,model=MODEL):
    extra={key:observed[key] for key in ('prescreen'+n,'studio'+n,'quality'+n) if key in observed}
    for r in extra.values():
        check(eligible(r,model),'Incomplete or wrong studio role')
    return extra


def verify(root,*,audit=False):
    goal,rows,count=load(root)
    for i,r in enumerate(rows,1):
        job=root/f'{i:02}'
        check(all(r[k]==v for k,v in review(job,False).items()),'Changed evidence')
        check(r['critic']==kit.read(job/'Review/Verdict.json'),'Changed decision')
        check([r['artist'],r['judge']]==roles(kit.read(root/'Models.json'),job.name,goal['model']),'Changed provenance')
        extra=studio(kit.read(root/'Models.json'),job.name,goal['model'])
        if goal['model']==SOL:
            check('studio'+job.name in extra and 'studio' in r,'Missing Sol Light studio')
        if 'studio' in r:
            check(r['studio']==extra and r['drafts']==len(list(job.glob('Draft*'))),'Changed process')
    print(len(rows),'attempts,',count,'consecutive')
    if (root/'Frozen.json').exists():
        f=kit.read(root/'Frozen.json')
        check(f['closed']==len(rows) and f['streak']==count and f['model']==goal['model'] and
              f['head']==kit.sha(root/f'{len(rows):02}/Result.json' if rows else root/'Goal.json'),
              'Changed frozen series')
        print('Frozen series verified. No goal completion claimed.')
    elif audit:
        print('Closed trials verified. This audit does not certify the five-pass goal.')
    else:
        check(count>=NEEDED,'Goal in progress')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('start','issue','review','close','verify','audit','status','freeze','extend'))
    parser.add_argument('--model',choices=(MODEL,SOL),default=MODEL)
    parser.add_argument('--baseline',type=Path)
    parser.add_argument('folder',type=Path)
    parser.add_argument('args',nargs='*')
    parser.add_argument('--pipeline',action='store_true')
    args=parser.parse_args()
    where=args.folder.resolve()
    if args.action=='start':start(where,args.args,args.model,args.baseline)
    if args.action=='freeze':freeze(where)
    if args.action=='extend':extend(where,args.args)
    if args.action=='issue':issue(where,args.pipeline)
    if args.action=='review':review(where,True)
    if args.action=='close':close(where,*args.args)
    if args.action=='verify':verify(where)
    if args.action=='audit':verify(where,audit=True)
    if args.action=='status':
        goal,rows,count=load(where)
        print(len(rows),'attempts,',count,'consecutive')
