"""Build a trusted single-file artist recipe, apply the drawing card, then render once."""
import argparse
from pathlib import Path
import json
import os
import shutil
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import kit
from decisions import decide, check_estimates


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('recipe',type=Path,help='Trusted Python recipe saving Master.blend beside itself')
    parser.add_argument('contract',type=Path)
    parser.add_argument('job',type=Path,help='New directory')
    parser.add_argument('--paired',action='store_true',help='Replay this recipe with PROP_CLEAN=1')
    parser.add_argument('--front',choices=['YNEG','XNEG'],default='YNEG')
    parser.add_argument('--ev',type=float,default=.1)
    parser.add_argument('--aspect',type=float,default=1.72)
    parser.add_argument('--width',type=int,default=1720)
    parser.add_argument('--samples',type=int,default=12)
    parser.add_argument('--detail-mm',type=float,nargs=4,required=True,metavar=('X','Y','Z','WIDTH'))
    args=parser.parse_args()
    recipe=args.recipe.resolve(strict=True)
    contract=args.contract.resolve(strict=True)
    job=args.job.resolve()
    if recipe.suffix!='.py' or contract.suffix!='.json' or args.detail_mm[3]<=0:
        parser.error('Expected a Python recipe, JSON card and positive detail width')
    rules=json.loads(contract.read_text(encoding='utf-8-sig'))
    choices=recipe.with_name('Choices.json')
    if rules.get('decide'):
        original=kit.sha(choices)
        if rules.get('estimates'):
            check_estimates(rules,kit.read(choices))
    blender=[kit.program('BLENDER_EXE','blender'),'--background','--factory-startup',
             '--disable-autoexec','--threads','6','--python-exit-code','1','--python']
    job.mkdir(parents=True,exist_ok=False)
    shutil.copyfile(recipe,job/'build.py')
    shutil.copyfile(contract,job/'Contract.json')
    if rules.get('decide'):
        shutil.copyfile(choices,job/'Choices.json')
    if rules.get('seatPlanes'):
        os.environ['PROP_LOFT_DRAWING']=str(job/'Contract.json')
    else:
        os.environ.pop('PROP_LOFT_DRAWING',None)
    os.environ.pop('PROP_CLEAN',None)
    kit.run([*blender,job/'build.py','--',ROOT],job/'Build.log')
    os.environ.pop('PROP_LOFT_DRAWING',None)
    master=job/'Master.blend'
    kit.run([*blender,ROOT/'portable/accept.py','--',master,job/'Contract.json',
             job/'Acceptance.json'],job/'Check.log')
    card=kit.read(job/'Acceptance.json')
    if not card['passed'] or card['rulesSHA256']!=kit.sha(contract) or kit.sha(master)!=card['sha256']:
        raise ValueError('Invalid acceptance report')
    extra={}
    if rules.get('decide'):
        if kit.sha(job/'Choices.json')!=original:
            raise ValueError('Artist choice changed during proof')
        detail=card['detail']
        result=decide(kit.read(job/'Choices.json'),detail,rules['decide'])
        if len({e['event'] for records in detail['contacts'].values() for e in records})<rules.get('minEvents',0):
            raise ValueError('Missing contact history')
        extra=dict(choices=original,decision=result,inspection=kit.sha(job/'Acceptance.json'))
    settings=['--width',args.width,'--samples',args.samples,'--aspect',args.aspect,'--front',args.front,'--ev',args.ev]
    if args.paired:
        clean=job/'Clean'
        clean.mkdir()
        for filename in ('build.py','Contract.json','Choices.json'):
            if (job/filename).exists():
                shutil.copyfile(job/filename,clean/filename)
        os.environ['PROP_CLEAN']='1'
        if rules.get('seatPlanes'):
            os.environ['PROP_LOFT_DRAWING']=str(clean/'Contract.json')
        kit.run([*blender,clean/'build.py','--',ROOT],clean/'Build.log')
        os.environ.pop('PROP_CLEAN')
        os.environ.pop('PROP_LOFT_DRAWING',None)
        kit.run([*blender,ROOT/'portable/accept.py','--',clean/'Master.blend',clean/'Contract.json',
                 clean/'Acceptance.json'],clean/'Check.log')
        control=kit.read(clean/'Acceptance.json')
        if (not control['passed'] or control['geometrySHA256']!=card['geometrySHA256']
            or control['rulesSHA256']!=card['rulesSHA256']
            or kit.sha(clean/'build.py')!=kit.sha(recipe)
            or any(item['clusters'] or item['used'] for item in control['finishes'].values())):
            raise ValueError('Mismatched clean control')
        hits=sum(bool(v['clusters']) for v in card['finishes'].values())
        if hits<rules.get('minMarkedParts',0):
            raise ValueError('Insufficient wear on actual contact edges')
        kit.run([*blender,ROOT/'portable/studio.py','--',clean/'Master.blend',clean/'Proof',*settings,
                 '--views','Hero'],clean/'Render.log')
        extra['paired']=dict(geometry=card['geometrySHA256'],cleanMaster=control['sha256'],
                             cleanInspection=kit.sha(clean/'Acceptance.json'),
                             cleanHero=kit.sha(clean/'Proof/Master-Hero.png'),markedParts=hits)
    kit.run([*blender,ROOT/'portable/studio.py','--',master,job/'Proof','--proof',*settings,
             '--views','Hero','Front','Reverse','--detail-mm',*args.detail_mm],job/'Render.log')
    views=['Hero','Front','Reverse','Detail','Clay']
    hashes={name:kit.sha(job/'Proof'/f'Master-{name}.png') for name in views}
    if kit.sha(master)!=card['sha256'] or kit.sha(job/'build.py')!=kit.sha(recipe):
        raise ValueError('Source or master changed')
    kit.save(job/'Proposal.json',dict(recipe=kit.sha(recipe),master=card['sha256'],views=hashes,
             contract=card['rulesSHA256'],review='required',detailMM=args.detail_mm,
             studio=dict(ev=args.ev,aspect=args.aspect,front=args.front),**extra))
    print(json.dumps(dict(physicalChecks='passed',groups=len(card['groups']),triangles=card['triangles'],
                          review=str(job/'Proof'),views=len(hashes))))


if __name__=='__main__':
    try:
        main()
    except (OSError,ValueError,RuntimeError) as exc:
        sys.exit(str(exc))
