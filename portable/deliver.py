"""Reimport and measure all three game versions of an approved, opaque prop."""
import argparse
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import kit
from budgets import run, VALIDATE


def inspect_level(out, deps, level):
    path = out / 'Game' / level['file']
    if kit.sha(path) != level['sha256']:
        raise ValueError('Export no longer matches ' + path.name)
    report = run(['node','-e',VALIDATE,path],cwd=deps)
    kit.save(out / (path.stem+'-validator.json'),report)
    issues = report['issues']
    summary = {key: level[key] for key in ('file','sha256','triangles','vertices','bytes')}
    summary.update(validationErrors=issues['numErrors'],validationWarnings=issues['numWarnings'],
                   truncated=issues['truncated'])
    qa = out / (path.stem+'-uv.json')
    kit.run([sys.executable,'-B',ROOT/'tools/surface_audit.py',path,'--out',qa,
             '--face-groups',path.with_suffix('.groups.json')],
            out / (path.stem+'-uv.log'))
    check = kit.read(qa)
    summary.update(surfaceErrors=check['errors'],surfaceReview=check['review'],
                   density=check['density']['areaWeighted'],
                   overlaps=check['uv']['overlap']['positiveAreaPairs'],
                   hardWithoutUVSplit=check['topology']['hardWithoutUVSplit'])
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('master',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--size',type=int,default=2048)
    parser.add_argument('--ratios',type=float,nargs=2,default=[1,1])
    parser.add_argument('--profile',action='store_true')
    parser.add_argument('--samples',type=int,default=12)
    parser.add_argument('--width',type=int,default=1440)
    args = parser.parse_args()
    master = args.master.resolve(strict=True)
    out = args.out.resolve()
    deps = Path(os.getenv('RELAY_DEPS') or ROOT).resolve(strict=True)
    if not (deps / 'node_modules/gltf-validator').is_dir():
        sys.exit('Run npm ci in the kit first')
    blender = [kit.program('BLENDER_EXE','blender'),'--background','--factory-startup',
               '--disable-autoexec','--python-exit-code','1','--python']
    out.mkdir(parents=True,exist_ok=False)
    game = out / 'Game'
    kit.run([*blender,ROOT/'portable/export_game.py','--',master,game,'--size',args.size,
             '--ratios',*args.ratios],out/'Export.log')
    export = kit.read(game/'Export.json')
    if export['source_sha256'] != kit.sha(master):
        raise ValueError('Source changed')
    kit.run([*blender,ROOT/'portable/studio.py','--',master,out/'Review','--game',game,
             '--samples',args.samples,'--width',args.width],out/'Review.log')
    report = dict(master=kit.sha(master),warnings=export['warnings'],levels=[],desktop={})
    for level in export['levels']:
        report['levels'].append(inspect_level(out,deps,level))
    if args.profile:
        for label,(i,count) in kit.TESTS.items():
            target = out/'Browser'/label
            kit.run([sys.executable,'-B',ROOT/'tools/runtime_probe.py',game/f'LOD{i}.glb',
                     '--browser',kit.program('RELAY_BROWSER','chromium'),'--deps',deps,
                     '--profile','mobile-viewport' if label=='mobile' else 'desktop',
                     '--seconds',30,'--count',count,'--out',target],out/(label+'.log'))
            data = kit.read(target/'capture.json')
            if (data['sha256']!=report['levels'][i]['sha256'] or data['minActiveProps']<count
                    or data['measuredSeconds']<29.999):
                raise ValueError('Incomplete capture '+label)
            report['desktop'][label]=data['summary']
    report['checksFailed'] = [i['file'] for i in report['levels']
                              if i['surfaceErrors'] or i['validationErrors'] or i['truncated']]
    report['timing'] = ('unmeasured' if not args.profile else
                        'met' if all(x['mean_fps']>=60 for x in report['desktop'].values()) else 'missed')
    kit.save(out/'Delivery.json',report)
    print(json.dumps(dict(triangles=[r['triangles'] for r in report['levels']],
                          checksFailed=report['checksFailed'],desktop60=report['timing'],
                          review=str(out/'Review'))))
    if report['checksFailed'] or report['timing']=='missed':
        sys.exit(3)


if __name__=='__main__':
    main()
