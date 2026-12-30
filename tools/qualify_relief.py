"""Build and compare optional relief candidates in a fresh folder. Never overwrite a delivery."""
import argparse,hashlib,json,os,sys,subprocess
from pathlib import Path
from budgets import VALIDATE, run
import relief
import pbr_compare
from screen_delivery import policy


def save(path,obj):
    path.write_text(json.dumps(obj,indent=2,allow_nan=False),encoding='utf8')


def verify(src,folder,model,browser,deps,report,patches=None):
    path=folder/'LOD0.glb'
    original=report['source']
    new=report['reduced']
    for file,record in ((src,original),(path,new)):
        if hashlib.sha256(file.read_bytes()).hexdigest()!=record['sha256']:
            raise ValueError('File changed during evaluation')
    validator=run(['node','-e',VALIDATE,str(path.resolve())],cwd=deps)
    save(folder/'validator.json',validator)
    reasons=[]
    if validator['issues']['numErrors'] or validator['issues']['truncated']:
        reasons.append('GLB validation')
    audit=folder/'LOD0-uv.json'
    task=subprocess.run([sys.executable,'-B',str(Path(__file__).with_name('surface_audit.py')),str(path),
                         '--face-groups',str(folder/'LOD0.groups.json'),'--out',str(audit)],
                        capture_output=True,timeout=240,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    if not audit.is_file() or task.returncode:
        raise RuntimeError('Failed to run UV checks '+task.stderr.decode(errors='replace')[-240:])
    qa=json.loads(audit.read_bytes())
    if qa['sha256']!=new['sha256']:raise ValueError('Wrong UV audit')
    reasons.extend(qa['errors'])
    for field in ('bytes','triangles'):
        if new[field]>=original[field]:reasons.append('No reduction in '+field)
    transfer=report['transfer']
    if transfer.get('missingSamples',transfer.get('missingGripSamples'))!=0:reasons.append('Missing samples')
    retry=[]
    if not reasons:
        code=pbr_compare.main(['--model',model,'--original',str(src),'--optimized',str(path),
             '--flat',str(folder/'Flat.glb'),'--out',str(folder/'proof'),
             '--browser',str(browser),'--deps',str(deps)], patches=patches)
        if code:reasons.append('View mismatch')
        comparison=json.loads((folder/'proof/comparison.json').read_bytes())
        if (comparison['sha256']['optimized']!=new['sha256'] or
            comparison['sha256']['original']!=original['sha256']):
            raise ValueError('Wrong comparison input')
        if not any(v['original_vs_flat']['ssim']<v['original_vs_optimized']['ssim']
                   for v in comparison['views'] if v['camera']['kind']=='macro'):
            reasons.append('No measurable macro benefit from the bake')
        # A fixed benchmark shot must also hold up under independent automatic framing.
        if not reasons and model!='auto':
            code=pbr_compare.main(['--model','auto','--original',str(src),'--optimized',str(path),
                 '--flat',str(folder/'Flat.glb'),'--out',str(folder/'automatic'),
                 '--browser',str(browser),'--deps',str(deps)], patches=patches)
            if code:reasons.append('Automatic camera mismatch')
            comparison=json.loads((folder/'automatic/comparison.json').read_bytes())
        if patches and comparison['model']=='auto':
            for i in range(len(patches)):
                photos=[v for v in comparison['views'] if v['camera'].get('patch')==i]
                if not any(v['original_vs_flat']['ssim'] < v['original_vs_optimized']['ssim']
                           for v in photos):
                    reasons.append(f'No visible normal benefit on patch {i+1}')
                elif all(v['passed'] for v in photos):
                    retry.append(i)
    return dict(reasons=reasons,review=qa['review'],validatorWarnings=validator['issues']['numWarnings'],
                passingCloseups=retry)


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--model',choices=pbr_compare.MODELS,default='auto')
    parser.add_argument('--browser',type=Path,default=os.environ.get('RELAY_BROWSER'))
    parser.add_argument('--deps',type=Path,default=os.environ.get('RELAY_DEPS','.'))
    parser.add_argument('--normal-map',choices=['on','off','auto'],default='on')
    parser.add_argument('--screen-px',type=int,default=1024,
                        help='Largest projected span of this LOD, in pixels')
    parser.add_argument('--protect-groups',type=int,nargs='+',default=[],
                        help='Face group IDs that must keep their geometry')
    parser.add_argument('--curved-only',action='store_true',help='Test only automatic curved receivers')
    parser.add_argument('--surface-batches',type=int,default=2,
                        help='Maximum batches of four ranked patches. Keep remaining geometry untouched.')
    parser.add_argument('--only-groups',type=int,nargs='+',help='Restrict trials to these face groups')
    parser.add_argument('--allow-larger-maps',action='store_true')
    args=parser.parse_args(argv)
    if args.screen_px<1:parser.error('Use a positive screen span')
    if args.surface_batches<1:parser.error('Use a positive surface batch limit')
    src=args.source.resolve()
    out=args.output
    if out.exists() or not src.is_file():parser.error('Choose an existing GLB and a new output folder')
    out.mkdir(parents=True)
    info=dict(source=hashlib.sha256(src.read_bytes()).hexdigest(),decision='Keep original',trials=[])
    def finish():
        save(out/'Decision.json',info)
        print(info['decision'])
    stamp=src.parent/'Export.json'
    if stamp.is_file():
        export=json.loads(stamp.read_bytes())
        if export.get('normalMap')=='off':
            args.normal_map='off'
        elif args.normal_map!='off':
            if src.name not in [r['file'] for r in export['levels']]:
                parser.error('Input is not listed in the adjacent Export.json')
            args.protect_groups=sorted(set(args.protect_groups+policy(src.parent,export,src.name)))
    if args.normal_map=='off':
        info['reason']='No relief bake. Supply a geometric source exported with --normal-map off.'
        finish()
        return
    if not args.browser:parser.error('Provide --browser or set RELAY_BROWSER')
    try:
        surfaces,rings,info['scan']=relief.opportunities(src,args.screen_px,args.protect_groups)
        if args.curved_only:
            info['curvedOnly']=True
            surfaces=[p for p in surfaces if p['kind']=='curved']
            rings=[]
        if args.only_groups:
            info['onlyGroups']=args.only_groups
            surfaces=[p for p in surfaces if p['part'] in args.only_groups]
            rings=[p for p in rings if p['group'] in args.only_groups]
        info['surfaceBatchLimit']=args.surface_batches
        info['eligibleAfterFilters']=len(surfaces)
        surfaces=surfaces[:4*args.surface_batches]
    except ValueError as error:
        info['reason']=str(error)
        finish()
        return
    if not surfaces and not rings:
        info['reason']='No qualifying detail. Retain geometry or supply a matching Blender proxy.'
        finish()
        return

    def trial(batch,sweeps,fraction=1.,profile='native'):
        folder=out/f"trial-{len(info['trials'])+1}"
        candidate=dict(folder=folder.name,fraction=fraction,profile=profile,
                       surfaces=[int(p['indices'][0]) for p in batch],
                       sweeps=[p['part'] for p in sweeps])
        info['trials'].append(candidate)
        try:
            if info['source']!=hashlib.sha256(src.read_bytes()).hexdigest():
                raise RuntimeError('Source changed after scan')
            report=relief.bake(src,folder,control=True,fraction=fraction,profile=profile,
                               surfaces=batch,sweeps=candidate['sweeps'])
            candidate['repacked']=report['repacked']
            save(folder/'Relief.json',report)
            candidate.update(verify(src,folder,args.model,args.browser,args.deps,report,sweeps+batch))
        except ValueError as error:
            candidate['reasons']=[str(error)]
            return False
        if not candidate['reasons']:
            info.update(decision='Candidate ready for art review',candidate=folder.name+'/LOD0.glb',
                        sha256=report['reduced']['sha256'])
            return True
        return False

    # Each surface adds two full-resolution comparison cameras. Limit each proof
    # batch, keep untested geometry intact, then retry a smaller isolated subset.
    def batch_trial(batch,rings):
        if trial(batch,rings):return True
        # Discard the patches whose close-ups failed. Render the combined
        # survivor set afresh, since changing a patch may move the UV islands.
        passed=info['trials'][-1].get('passingCloseups',[])
        survivors=[p for i,p in enumerate(batch,len(rings)) if i in passed]
        good_rings=[p for i,p in enumerate(rings) if i in passed]
        if survivors and len(passed)<len(rings)+len(batch):
            return trial(survivors,good_rings)
        return False
    if surfaces and rings and batch_trial(surfaces[:4],rings):return finish()
    if rings:
        profiles=[(1.,'native'),(.30,'native'),(.25,'native')]
        if args.allow_larger_maps:profiles.append((1.,'compact'))
        for fraction,profile in profiles:
            if fraction==.25 and info['trials'][-1].get('repacked'):continue
            if trial([],rings,fraction,profile):return finish()
    for start in range(0,len(surfaces),4):
        batch=surfaces[start:start+4]
        if batch_trial(batch,[]):return finish()
        if len(batch)>1 and len(info['trials'][-1]['surfaces'])>1 and trial(batch[:1],[]):return finish()
    finish()


if __name__=='__main__':main()
