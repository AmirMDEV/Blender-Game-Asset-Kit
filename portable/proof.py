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
    kit.run([*blender,ROOT/'portable/studio.py','--',master,job/'Proof','--proof','--width',1720,
             '--views','Hero','Front','Reverse','--detail-mm',*args.detail_mm],job/'Render.log')
    views=['Hero','Front','Reverse','Detail','Clay']
    hashes={name:kit.sha(job/'Proof'/f'Master-{name}.png') for name in views}
    if kit.sha(master)!=card['sha256'] or kit.sha(job/'build.py')!=kit.sha(recipe):
        raise ValueError('Source or master changed')
    kit.save(job/'Proposal.json',dict(recipe=kit.sha(recipe),master=card['sha256'],views=hashes,
             contract=card['rulesSHA256'],review='required',detailMM=args.detail_mm,**extra))
    print(json.dumps(dict(physicalChecks='passed',groups=len(card['groups']),triangles=card['triangles'],
                          review=str(job/'Proof'),views=len(hashes))))


if __name__=='__main__':
    try:
        main()
    except (OSError,ValueError,RuntimeError) as exc:
        sys.exit(str(exc))
