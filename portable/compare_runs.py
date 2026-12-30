"""Compare only the common ordered prefix of two exported trial records."""
import argparse
import json
from pathlib import Path


def compare(a,b):
    if any(a[k]!=b[k] for k in ('benchmark','rubric')):
        raise ValueError('Different anchors or rubric')
    count=min(len(a['decisions']),len(b['decisions']))
    if not count:
        raise ValueError('No paired data')
    totals=[]
    for x in [a,b]:
        data=x['decisions'][:count]
        if [i['number'] for i in data]!=list(range(1,count+1)):
            raise ValueError('Gap in trial sequence')
        metrics=x['usage'][:count]
        if [i['number'] for i in metrics]!=list(range(1,count+1)):
            raise ValueError('Missing usage rows')
        row={'passes':sum(d['accepted'] for d in data)}
        for field in ['uncached','output','drafts','roles']:
            values=[m.get(field) for m in metrics]
            row[field]=sum(values) if all(type(v)==int and v>=0 for v in values) else None
        totals.append(row)
    paired=[]
    for old,new in zip(a['decisions'],b['decisions']):
        if old['target']!=new['target']:
            raise ValueError('Different target or order')
        paired.append([old['target'],old['accepted'],new['accepted']])
    return paired,totals


def report(a,b):
    paired,totals=compare(a,b)
    def name(x):
        judge=x['decisions'][0]['judge']
        model=judge['models']
        if len(model)!=1 or any(d['judge']['models']!=model or d['artist']['models']!=model for d in x['decisions']):
            raise ValueError('Mixed model run')
        return model[0]
    label=[name(x) for x in (a,b)]
    lines=['# Matched production trials','',
        f'{len(paired)} common targets in the declared order. The anchor images and rubric match. Each series used its own independent critics. The tools and accumulated lessons changed between runs. This comparison cannot isolate the effect of model choice.','',
        '| Target | '+' | '.join(label)+' |','|---|---|---|']
    result=lambda value:'Pass' if value else 'Below'
    for subject,old,new in paired:
        lines.append('| '+subject.replace('|','/')+' | '+result(old)+' | '+result(new)+' |')
    lines+=['','| Matched totals | '+' | '.join(label)+' |','|---|---:|---:|']
    for heading,k in [('Passes','passes'),('Drafts','drafts'),('Sessions','roles'),
                      ('Uncached input tokens','uncached'),('Output tokens','output')]:
        lines.append('| '+heading+' | '+' | '.join('Unknown' if row[k] is None else format(row[k],',') for row in totals)+' |')
    lines+=['','The counts cover the recorded artist, finishing, preflight and final critic sessions. They exclude the coordinator, cached input and tool runtime. They do not measure billing or speed. All later unmatched trials remain in the individual records.','']
    return '\n'.join(lines)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('first',type=Path)
    parser.add_argument('second',type=Path)
    args=parser.parse_args()
    print(report(*(json.loads(p.read_bytes()) for p in (args.first,args.second))),end='')
