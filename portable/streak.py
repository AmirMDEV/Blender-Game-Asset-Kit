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


def roles(observed,n):
    pair=[observed[role+n] for role in ('series','judge')]
    for r in pair:
        check(r['models']==[MODEL] and r['completed'] and r['views']>0,'Incomplete or wrong model')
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


def start(root,targets):
    check(len(targets)>=NEEDED and len(set(x.casefold().strip() for x in targets))==len(targets),
          'Queue five or more distinct targets')
    check(not (root/'Goal.json').exists(),'Goal already exists')
    root.mkdir(parents=True,exist_ok=True)
    kit.save(root/'Goal.json',dict(model=MODEL,consecutive=NEEDED,targets=targets,benchmark=anchor(),
                                 rubric=kit.sha(RUBRIC)))


def load(root):
    goal=kit.read(root/'Goal.json')
    check(goal['model']==MODEL and goal['benchmark']==anchor() and goal['rubric']==kit.sha(RUBRIC)
          and goal['consecutive']==NEEDED,'Changed standard')
    entries=sorted(root.glob('*/Result.json'))
    rows=[]
    for i,path in enumerate(entries,1):
        row=kit.read(path)
        check(path.parent.name==f'{i:02}' and row['target']==goal['targets'][i-1],'Wrong target order')
        check(row['previous']==kit.sha(entries[i-2] if i>1 else root/'Goal.json'),'Changed chain')
        rows.append(row)
    return goal,rows,consecutive(rows)


def issue(root,pipeline=False):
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
    luna.issue(job,goal['targets'][i-1],[r['rule'] for r in rows[-6:]])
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
        (folder/'Readme.md').write_text(RUBRIC.read_text(encoding='utf8')+'\nTarget is '+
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
    goal,rows,count=load(root)
    check(count<NEEDED,'Goal completed')
    n=f'{len(rows)+1:02}'
    job=root/n
    proof=review(job,False)
    name=goal['targets'][len(rows)]
    check(name==(job/'Target.txt').read_text(encoding='utf8'),'Wrong target')
    check(20<=len(rule)<=460 and '\n' not in rule,'Review one transferable rule')
    artist,critic=roles(kit.read(root/'Models.json'),n)
    card=kit.read(job/'Review/Verdict.json')
    extra=studio(kit.read(root/'Models.json'),n)
    result=dict(number=int(n),target=name,artist=artist,judge=critic,critic=card,
                studio=extra,drafts=len(list(job.glob('Draft*'))),
                rule=rule,accepted=verdict(card),gates=[],previous=kit.sha(
                root/f'{len(rows):02}/Result.json' if rows else root/'Goal.json'),**proof)
    count=consecutive(rows+[result])
    with (job/'Result.json').open('x',encoding='utf8') as f:
        json.dump(result,f,indent=2)
    print(n,name,'pass' if result['accepted'] else 'reject',count,'of',NEEDED)


def studio(observed,n):
    extra={key:observed[key] for key in ('prescreen'+n,'studio'+n,'quality'+n) if key in observed}
    for r in extra.values():
        check(r['models']==[MODEL] and r['views']>0 and r['completed'],'Incomplete or wrong studio role')
    return extra


def verify(root):
    _,rows,count=load(root)
    for i,r in enumerate(rows,1):
        job=root/f'{i:02}'
        check(all(r[k]==v for k,v in review(job,False).items()),'Changed evidence')
        check(r['critic']==kit.read(job/'Review/Verdict.json'),'Changed decision')
        check([r['artist'],r['judge']]==roles(kit.read(root/'Models.json'),job.name),'Changed provenance')
        extra=studio(kit.read(root/'Models.json'),job.name)
        if 'studio' in r:
            check(r['studio']==extra and r['drafts']==len(list(job.glob('Draft*'))),'Changed process')
    print(len(rows),'attempts,',count,'consecutive')
    check(count>=NEEDED,'Goal in progress')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('start','issue','review','close','verify','status'))
    parser.add_argument('folder',type=Path)
    parser.add_argument('args',nargs='*')
    parser.add_argument('--pipeline',action='store_true')
    args=parser.parse_args()
    where=args.folder.resolve()
    if args.action=='start':start(where,args.args)
    if args.action=='issue':issue(where,args.pipeline)
    if args.action=='review':review(where,True)
    if args.action=='close':close(where,*args.args)
    if args.action=='verify':verify(where)
    if args.action=='status':
        goal,rows,count=load(where)
        print(len(rows),'attempts,',count,'consecutive')
