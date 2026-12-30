"""Compile a small, typed list of sheet operations to a self-contained recipe."""
import argparse
import json
from pathlib import Path

# Operation order is part of the contract. Print clearance comes before fittings.
FIELDS = {
    'sleeve': 'gauge', 'cover': 'depth rim', 'print_face': 'text u z size',
    'print_side': 'text x z size', 'feet': 'span width', 'hinge': 'y length z',
    'clip': 'width drop', 'pull': 'z span projection',
    'lever': 'x z rise reach height direction arm'
}


def number(v):
    return type(v) in (int,float) and -100000 < v < 100000


def compile_plan(data, rules):
    if set(data) != {'length','seed','trim','shadow','materials','parts','weather'}:
        raise ValueError('Expected length, seed, trim, shadow, materials, parts and weather')
    if not number(data['length']) or type(data['seed'])!=int:
        raise ValueError('Length or seed missing')
    mats=data['materials']
    for name,m in mats.items():
        if (not isinstance(name,str) or len(m)!=4 or len(m[0])!=3 or
            not all(number(v) and 0<=v<=1 for v in [*m[0],m[1],m[2]]) or
            m[3] not in ('fine','plain','brushed','turned','rubber')):
            raise ValueError('Invalid finish '+name)
    for k in ('trim','shadow'):
        if data[k] not in mats:
            raise ValueError('Unknown material for '+k)
    parts={}
    for part in data['parts']:
        name,op=part['name'],part['op']
        if not isinstance(name,str) or not name.strip() or name in parts or op not in FIELDS:
            raise ValueError('Unknown operation or duplicate name')
        fields=set(FIELDS[op].split())
        if set(part)!={'name','op','mat'}|fields or part['mat'] not in mats:
            raise ValueError(op+' needs name, op, mat and '+FIELDS[op])
        for key in fields:
            v=part[key]
            if key=='rim':
                valid=v in mats
            elif key=='text':
                valid=isinstance(v,str) and bool(v.strip())
            else:
                valid=number(v)
            if not valid:
                raise ValueError('Invalid '+key+' on '+name)
        parts[name]=op
    if any(list(parts.values()).count(op)>1 for op in ('sleeve','cover')):
        raise ValueError('One cover and one sleeve per housing')
    if 'sleeve' not in parts.values() or ('cover' not in parts.values() and
            set(parts.values()) & {'clip','pull','hinge','print_face'}):
        raise ValueError('Missing sleeve or cover for this assembly')
    if not set(rules.get('finishes', {})).issubset(parts):
        raise ValueError('The drawing requires more coated parts')
    for name,row in data['weather'].items():
        if parts.get(name) not in ('sleeve','cover','lever') or 'sites' not in row or set(row)-{'sites','dust','strokes'}:
            raise ValueError('Invalid weather for '+name)
        for key,events in row.items():
            for event in events:
                stroke=key=='strokes'
                if (len(event)!=2+stroke or any(len(p)!=3 or not all(map(number,p)) for p in event[:2])
                    or (not number(event[2]) or event[2]<=0 if stroke else min(event[1])<=0)):
                    raise ValueError('Invalid event in '+name)
    ordered=sorted(data['parts'],key=lambda p:list(FIELDS).index(p['op']))
    payload=dict(data,parts=ordered)
    encoded=json.dumps(payload,ensure_ascii=True,sort_keys=True,separators=(',',':'),allow_nan=False)
    # The issuing drawing alone can freeze centres. Artists never disable fitting.
    flexible=not rules.get('lockedCentres',False)
    return (HEADER+'data=json.loads('+repr(encoded)+')\nflexible='+str(flexible)+'\n'+BODY)


HEADER="""from pathlib import Path
import sys, json
sys.path.insert(0,str(Path(sys.argv[-1])/'portable'))
import craft, sheet, form
job=Path(__file__).resolve().parent
craft.reset()
"""
BODY="""m={k:craft.finish(k,*v) for k,v in data['materials'].items()}
h=sheet.Housing(form.section(job/'Contract.json'),data['length'],m[data['trim']],m[data['shadow']],
                seed=data['seed'],flexible=flexible)
built={}
for p in data['parts']:
    name,op=p['name'],p.pop('op')
    for key in ('mat','rim'):
        if key in p:
            p[key]=m[p[key]]
    built[name]=getattr(h,op)(**p)
for name,row in data['weather'].items():
    h.weather(built[name],**row)
craft.save(job/'Master.blend')
"""


def compile_file(plan, drawing):
    target=plan.with_name('build.py')
    code=compile_plan(json.loads(plan.read_bytes()),json.loads(drawing.read_bytes()))
    compile(code,'build.py','exec')
    with target.open('x',encoding='utf-8',newline='\n') as stream:
        stream.write(code)
    return target


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plan',type=Path)
    parser.add_argument('drawing',type=Path)
    a=parser.parse_args()
    print(compile_file(a.plan,a.drawing))
