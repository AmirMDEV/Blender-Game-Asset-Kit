"""Build a review sheet and audit summary from consecutive sealed trials."""
from pathlib import Path
import argparse
import sys
import json
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import kit
from portable import streak

VIEWS=('Master-Hero','Master-Reverse','Master-Detail','LOD0-Hero','LOD2-Hero')
LABELS=('Source','Back','Detail','Game / near','Game / far')


def measured(root,row,observed,model=streak.MODEL):
    n=f"{row['number']:02}"
    artist,critic=streak.roles(observed,n,model)
    extra=streak.studio(observed,n,model)
    streak.check(artist==row['artist'] and critic==row['judge'],'Changed host record')
    streak.check(row.get('studio',extra)==extra,'Changed studio')
    roles=[artist,critic,*extra.values()]
    record=dict(number=int(n),drafts=len(list((root/n).glob('Draft*'))),roles=len(roles))
    record['sessions']={'series'+n:artist,**extra,'judge'+n:critic}
    for key in ('web','views','uncached','output'):
        record[key]=sum(r[key] for r in roles) if all(key in r for r in roles) else None
    return record


def sheet(root,rows,dest,width=350):
    height=round(width/1.15)
    canvas=Image.new('RGB',(5*width,48+(height+42)*len(rows)),'#111820')
    font=ImageFont.load_default(size=18)
    draw=ImageDraw.Draw(canvas)
    for i,name in enumerate(LABELS):
        draw.text((i*width+12,13),name,font=font,fill='#c5ced5')
    for idx,row in enumerate(rows):
        n=f"{row['number']:02}"
        y=48+idx*(height+42)
        color='#9ce9cc' if row['accepted'] else '#ffb29e'
        label='Pass' if row['accepted'] else 'Below'
        draw.text((12,y+7),n+'   '+row['target']+'    /    '+label,font=font,fill=color)
        for i,key in enumerate(VIEWS):
            with Image.open(root/n/'Review'/(key+'.png')) as src:
                src.thumbnail((width-3,height),Image.Resampling.LANCZOS)
                canvas.paste(src,(i*width+(width-src.width)//2,y+38+(height-src.height)//2))
    canvas.save(dest)


def report(root,dest):
    goal,rows,count=streak.load(root)
    streak.check(rows,'No closed trials')
    dest.mkdir(exist_ok=True,parents=True)
    observed=kit.read(root/'Models.json')
    usage=[measured(root,r,observed,goal['model']) for r in rows]
    proof=dict(benchmark=goal['benchmark'],rubric=goal['rubric'],consecutive=count,usage=usage,
               decisions=rows,head=kit.sha(root/f'{len(rows):02}/Result.json'))
    ledger=dest/'Trials.json'
    if ledger.exists():
        old=kit.read(ledger)
        streak.check(old['decisions']==rows[:len(old['decisions'])],'Report has another history')
    else:
        streak.check(not (dest/'README.md').exists(),'Select a new report directory')
    temp=ledger.with_suffix('.tmp')
    kit.save(temp,proof)
    temp.replace(ledger)
    sheet(root,rows[-5:],dest/'Latest.png')
    for offset in range(0,len(rows),5):
        block=rows[offset:offset+5]
        sheet(root,block,dest/f'Group{offset//5+1}.png')
    model='GPT-6 Luna' if goal['model']==streak.MODEL else 'GPT-6.2 Sol Light'
    lines=[f'# {model} production record','',
           f'**{count} consecutive passes** after {len(rows)} submissions. Each new target starts with the prop name alone. An independent {model} critic compares each submission with the approved Relay 04.2 power station. Any score below 3/4 or any blocking defect resets the count.','',
           '![Latest five submissions in order](Latest.png)','',
           '## Every submission','',
           'Scores run from 0 to 4 for form, assembly, finish, detail and game reproduction, in that order. Drafts include failed builds. One run can include more than one draft.','',
           '| # | Target | Verdict | Scores | Triangles near / middle / far | Drafts | Uncached input | Output |',
           '|---|---|---|---|---|---|---|---|']
    for r,m in zip(rows,usage):
        score=' '.join(str(r['critic']['scores'][k]) for k in ('form','assembly','finish','detail','game'))
        triangles=' / '.join(f"{t['triangles']:,}" for t in r['levels'])
        def fmt(key):
            return f"{m[key]:,}" if m[key] is not None else 'Unknown'
        lines.append('| '+' | '.join([str(r['number']),r['target'].replace('|','/'),
                     'Pass' if r['accepted'] else 'Below',score,triangles,fmt('drafts'),
                     fmt('uncached'),fmt('output')])+' |')
    levels=[v for r in rows for v in r['levels']]
    warnings=sorted({key for l in levels for key in l['review']})
    lines.extend(['','## Who made the decisions','',
        'In [Trials.json](Trials.json), each usage record identifies the model and observed effort when available. `series` researched and built the prop. `studio` or `prescreen` refined it. An optional `quality` pass inspected the unsubmitted model. Only `judge` assessed the sealed views. Each session has the trial number as a suffix.','',
        'Token counts include artist, studio, preflight and critic roles where reported by the host. They exclude the coordinator, cached input and runtime costs. The cases differ, so these counts cannot establish savings.','',
        f"Audited {len(levels)} game files. Found {sum(l['overlaps'] for l in levels)} positive-area UV overlap pairs and {sum(l['hardWithoutUVSplit'] for l in levels)} unsplit hard edges. Surface checks still flag {', '.join(warnings) or 'no advisories'}. Inspect the per-level distribution in [Trials.json](Trials.json). No frame-rate claim follows from a mesh budget.",
        '','## What changed',''])
    for r in rows:
        lines.append(f"{r['number']}. **{r['target']}**. "+r['rule'])
    lines.extend(['','## All contact sheets',''])
    for offset in range(0,len(rows),5):
        lines.append(f'[Trials {offset+1} to {min(len(rows),offset+5)}](Group{offset//5+1}.png)')
    lines.extend(['','## Review scope','',
        'A pass records one independent model judgement. Compare the actual images yourself for art direction. The final critic has no access to source code, draft decisions, other scores or earlier attempts. The linked JSON preserves every score, concern, measured cost, geometry digest and game file digest.',''])
    (dest/'README.md').write_text('\n'.join(lines),encoding='utf8')
    print(len(rows),'sealed trials, consecutive',count,'head',proof['head'])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path)
    p.add_argument('dest',type=Path)
    a=p.parse_args()
    report(a.root.resolve(),a.dest.resolve())
