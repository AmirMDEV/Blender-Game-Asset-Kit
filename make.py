"""A short, repeatable Relay job. Trusted local code only. No model or API calls."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

import kit

ROOT = Path(__file__).resolve().parent


def spec(pressure, wipe, transfer):
    return dict(pressure=pressure, wipe=wipe, transfer=transfer,
                preset=kit.sha(ROOT/'samples/field.py'),
                driver=kit.sha(Path(__file__)), evaluator=kit.sha(ROOT/'tools/compare.py'),
                targets={v:kit.sha(ROOT/f'reference/{v}.png')
                         for v in ('Hero','Controls','Handle','Grazing','Side')})


def recipe(settings):
    """Compile one portable recipe from approved sections and measured contact controls."""
    source = (ROOT/'samples/field.py').read_text(encoding='utf-8')
    gain = {'light':.91, 'regular':1., 'frequent':1.085}[settings['pressure']]
    offset = {'left':-1.5,'centre':0.,'right':1.5}[settings['wipe']]
    shift = {'inboard':-2.,'centre':0.,'outboard':2.}[settings['transfer']]
    return source + f"""
# Deterministic variation in use. Geometry stays at the approved dimensions.
_stamp, _footprint, _marks = pressure, charging_pad, drag_marks
def pressure(spot,body,fleck):
    return np.clip(_stamp(spot,body,fleck)*{gain},0,1)
def charging_pad(box):
    def shift(u,v,*rest):
        return box(u+({offset}),v,*rest)
    return _footprint(shift)
def drag_marks():
    return [(x+({shift}),y,u+({shift}),v,w) for x,y,u,v,w in _marks()]
"""


def run(*args, log):
    cmd=[sys.executable, '-B', *map(str,args)]
    with log.open('a',encoding='utf-8') as stream:
        p=subprocess.run(cmd,cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT,
                         stdin=subprocess.DEVNULL,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    if p.returncode:
        raise RuntimeError(log.name+'\n'+log.read_text(encoding='utf-8',errors='replace')[-800:])


def art(job, args):
    record=spec(args.pressure,args.wipe,args.transfer)
    if not job.exists():
        job.mkdir(parents=True)
        kit.save(job/'Settings.json',record)
    kit.check(kit.read(job/'Settings.json')==record,'Changed specification. Use a new folder.')
    script=job/'Artist.py'
    code=recipe(record).encode()
    if not script.exists():script.write_bytes(code)
    kit.check(script.read_bytes()==code,'Changed recipe')
    build=job/'Build'
    log=job/'Art.log'
    run('kit.py','doctor',log=log)
    run('kit.py','master',build,'--recipe',script,log=log)
    report=job/'Compare'
    if not report.exists():
        run('tools/compare.py','reference',build/'Master',report,log=log)
    verify_art(job)
    scores=kit.read(report/'report.json')
    fit=kit.read(build/'Design/Fit.json')['measured']
    print(json.dumps(dict(review='required',mean=scores['mean_score'],minView=scores['min_view_score'],
        minRegion=scores['min_region_score'],bladeGapMM=fit['runningGapMM'],
        guardGapMM=fit['guardToPlateMM'],reviewFiles='Build/Master and Compare/index.html')))


def verify_art(job):
    r=kit.read(job/'Settings.json')
    kit.check(r==spec(r['pressure'],r['wipe'],r['transfer']),'Inputs changed')
    build=job/'Build'
    kit.bind(build,job/'Artist.py')
    kit.check((job/'Artist.py').read_bytes()==recipe(r).encode(),'Unexpected recipe')
    kit.check(kit.read(build/'Design/Fit.json')['passed'] and kit.read(build/'Master/Probes.json')['passed'],
              'Fit or materials failed')
    import compare
    data=kit.read(job/'Compare/report.json')
    fresh,_=compare.evaluate(ROOT/'reference',build/'Master')
    kit.check(data==json.loads(json.dumps(fresh)) and fresh['passed'],'Image check failed or is stale')


def finish(job,args):
    verify_art(job)
    build=job/'Build'
    log=job/'Delivery.log'
    run('kit.py','approve',build,'--author',args.author,'--reviewer',args.reviewer,
        '--finding',args.finding,log=log)
    for action in ('lights','game','compress','profile'):
        run('kit.py',action,build,log=log)
        if action=='game':
            run('inspect_delivery.py',build,log=log)
    run('kit.py','verify',build,'--release',log=log)
    timing={k:kit.read(build/'Browser'/k/'capture.json')['summary']['mean_fps'] for k in kit.TESTS}
    print(json.dumps(dict(release=True,views=12,desktopMeanFPS=timing,folder='Build/Game')))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(required=True)
    prove=sub.add_parser('art')
    prove.add_argument('job',type=Path)
    prove.add_argument('--pressure',choices=['light','regular','frequent'],required=True)
    prove.add_argument('--wipe',choices=['left','centre','right'],required=True)
    prove.add_argument('--transfer',choices=['inboard','centre','outboard'],required=True)
    prove.set_defaults(fn=art)
    deliver=sub.add_parser('finish')
    deliver.add_argument('job',type=Path)
    for name in ('author','reviewer','finding'):deliver.add_argument('--'+name,required=True)
    deliver.set_defaults(fn=finish)
    a=parser.parse_args()
    a.fn(a.job.resolve(),a)


if __name__=='__main__':
    try:main()
    except (ValueError,RuntimeError,OSError) as exc:sys.exit(str(exc))
