"""Build and compare optional relief candidates in a fresh folder. Never overwrite a delivery."""
import argparse,hashlib,json,os,sys,subprocess
from pathlib import Path
from budgets import VALIDATE, run
import relief
import pbr_compare


def save(path,obj):
    path.write_text(json.dumps(obj,indent=2,allow_nan=False),encoding='utf8')


def verify(src,folder,model,browser,deps,report):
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
    if report['transfer']['missingGripSamples']:reasons.append('Missing samples')
    if not reasons:
        code=pbr_compare.main(['--model',model,'--original',str(src),'--optimized',str(path),
             '--flat',str(folder/'Flat.glb'),'--out',str(folder/'proof'),
             '--browser',str(browser),'--deps',str(deps)])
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
                 '--browser',str(browser),'--deps',str(deps)])
            if code:reasons.append('Automatic camera mismatch')
    return dict(reasons=reasons,review=qa['review'],validatorWarnings=validator['issues']['numWarnings'])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--model',choices=pbr_compare.MODELS,default='auto')
    parser.add_argument('--browser',type=Path,default=os.environ.get('RELAY_BROWSER'))
    parser.add_argument('--deps',type=Path,default=os.environ.get('RELAY_DEPS','.'))
    parser.add_argument('--normal-map',choices=['on','off','auto'],default='on')
    parser.add_argument('--allow-larger-maps',action='store_true')
    args=parser.parse_args()
    src=args.source.resolve()
    out=args.output
    if out.exists() or not src.is_file():parser.error('Choose an existing GLB and a new output folder')
    out.mkdir(parents=True)
    info=dict(source=hashlib.sha256(src.read_bytes()).hexdigest(),decision='Keep original',trials=[])
    def finish():
        save(out/'Decision.json',info)
        print(info['decision'])
    if args.normal_map=='off':
        info['reason']='No relief bake. Supply a geometric source exported with --normal-map off.'
        finish()
        return
    if not args.browser:parser.error('Provide --browser or set RELAY_BROWSER')
    # Try the unchanged map budget first. Only opt in to extra texture memory explicitly.
    profiles=[(1.,'native'),(.30,'native'),(.25,'native')]
    if args.allow_larger_maps:profiles.append((1.,'compact'))
    for i,(fraction,profile) in enumerate(profiles):
        if fraction==.25 and info['trials'][-1].get('repacked'):
            # Reducing only the grip band cannot recover detail lost elsewhere in a rebuilt atlas.
            continue
        folder=out/f"trial-{len(info['trials'])+1}"
        candidate=dict(folder=folder.name,fraction=fraction,profile=profile)
        info['trials'].append(candidate)
        try:
            report=relief.bake(src,folder,control=True,fraction=fraction,profile=profile)
            candidate['repacked']=report['repacked']
            save(folder/'Relief.json',report)
            candidate.update(verify(src,folder,args.model,args.browser,args.deps,report))
        except ValueError as error:
            candidate['reasons']=[str(error)]
            if 'No qualifying' in str(error) or 'requires a tangented' in str(error):break
            continue
        if not candidate['reasons']:
            info.update(decision='Candidate ready for art review',candidate=folder.name+'/LOD0.glb',
                        sha256=report['reduced']['sha256'])
            break
    finish()


if __name__=='__main__':main()
