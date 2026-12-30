"""Standalone, resumable production driver. Only execute artists' Python recipes you trust."""
import argparse, hashlib, json, os, platform, shutil, subprocess, sys, time
from importlib import metadata
from pathlib import Path

HOME=Path(__file__).resolve().parent
TOOLS=HOME/'tools'
sys.path.insert(0,str(TOOLS))
os.environ['PYTHONDONTWRITEBYTECODE']='1'
os.environ['PYTHONUTF8']='1'
VIEWS=('Hero','Controls','Handle','Front','Side','Rear','Grazing')
TESTS={'hero':(0,1),'near':(0,40),'mid':(1,40),'far':(2,40),'mobile':(1,40)}
ORDER=('design','clay','surface','master','review','low','basis','bake2','bake1','bake0',
       'game','source','checks','audit','viewer','inspect0','inspect1','inspect2','regression')
def check(ok,reason):
    if not ok:raise ValueError(reason)
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(path):return json.loads(path.read_text(encoding='utf-8'))
def save(path,data):
    with path.open('x',encoding='utf-8') as f:json.dump(data,f,indent=2,allow_nan=False)
def run(args,log):
    print('  '+log.stem,flush=True)
    log.parent.mkdir(exist_ok=True)
    with log.open('w',encoding='utf-8') as f:
        proc=subprocess.run([str(arg) for arg in args],stdout=f,stderr=subprocess.STDOUT,
             stdin=subprocess.DEVNULL,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    if proc.returncode:
        raise RuntimeError(log.name+'\n'+log.read_text(encoding='utf-8',errors='replace')[-1800:])
def program(key,cmd):
    choice=os.getenv(key) or shutil.which(cmd)
    if not choice and key=='RELAY_BROWSER':
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:choice=p.chromium.executable_path
    check(choice and Path(choice).is_file(),f'Set {key} to the full {cmd} executable path')
    return Path(choice).resolve()
def deps():
    root=Path(os.getenv('RELAY_DEPS',HOME)).resolve()
    expected=read(HOME/'package.json')['dependencies']
    for package,version in expected.items():
        path=root/'node_modules'/package/'package.json'
        check(path.is_file() and read(path)['version']==version,'Use npm ci --ignore-scripts in this checkout')
    return root
def doctor():
    check(sys.version_info>=(3,11),'Python 3.11+ required. Reference environment 3.14.')
    check(sys.flags.optimize==0,'Run with normal Python checks enabled')
    import cv2, numpy, scipy, shapely, rectpack, numba, playwright
    from embreex import rtcore_scene
    from legends import typeface
    from PIL import ImageFont
    for name in ['bahnschrift.ttf','arialbd.ttf','consolab.ttf']:ImageFont.truetype(str(typeface(name)),24)
    blender=program('BLENDER_EXE','blender')
    version=subprocess.check_output([blender,'--version'],text=True,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0)).splitlines()[0]
    check('Blender 5.' in version,'Use Blender 5.3.1 for this profile')
    deps()
    node=subprocess.check_output([program('RELAY_NODE','node'),'--version'],text=True,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0)).strip()
    browser=program('RELAY_BROWSER','chromium')
    print(version,platform.python_version(),node,browser.name)
    for line in (HOME/'requirements.txt').read_text().splitlines():
        if '==' in line:
            p,v=line.split('==')
            if metadata.version(p)!=v:print('Different from validated environment:',p,metadata.version(p))
    print('Ready. Static input pictures are review references only.')
def fingerprint():
    files=[f for f in TOOLS.iterdir() if f.suffix in ('.js','.py','.html') and f.name!='compare.py']
    files.extend([HOME/'kit.py',HOME/'samples/budgets.json',HOME/'samples/integration.json'])
    return hashlib.sha256(''.join(f.name+' '+sha(f) for f in sorted(files)).encode()).hexdigest()
def receipt(root,stage):
    return root/'Evidence'/(stage+'.json')
def verify_files(root,stage):
    r=read(receipt(root,stage))
    for name,expected in r['files'].items():
        path=(root/name).resolve(strict=True)
        check(path.is_relative_to(root) and sha(path)==expected,'Changed evidence: '+name)
    return r
def step(root,name,task,outputs):
    target=receipt(root,name)
    if target.exists():
        verify_files(root,name)
        print('Verified',name,flush=True)
        return
    if name in ORDER:
        index=ORDER.index(name)
        if index:check(receipt(root,ORDER[index-1]).is_file(),'Missing previous step '+ORDER[index-1])
    paths=[root/k for k in outputs]
    for path in paths:
        check(path.resolve().is_relative_to(root) and not path.is_symlink(),'Invalid output '+str(path))
    # Only prior incomplete attempts from this job may be moved aside.
    flag=target.with_suffix('.pending')
    if flag.exists():
        recovery=root/'Recovery'/(name+'-'+str(time.time_ns()))
        for path in paths:
            if path.exists():
                recovery.mkdir(parents=True,exist_ok=True)
                path.rename(recovery/path.name)
    check(not any(p.exists() for p in paths),'Existing output without a receipt. Choose a fresh folder.')
    flag.touch(exist_ok=True)
    start=time.monotonic()
    task()
    files={}
    for p in paths:
        check(p.exists(),'Missing output '+str(p))
        for f in (sorted(p.rglob('*')) if p.is_dir() else [p]):
            if f.is_file():
                check(f.stat().st_size>0,'Empty output '+f.name)
                files[f.relative_to(root).as_posix()]=sha(f)
    check(files,'No evidence for '+name)
    save(target,dict(stage=name,seconds=round(time.monotonic()-start,2),files=files))
    flag.unlink()
def py(root,log,script,*args):
    run([sys.executable,'-B',TOOLS/script,*args],root/'Logs'/(log+'.log'))
def blender(root,mode,source,output,*args):
    exe=program('BLENDER_EXE','blender')
    run([exe,'--background','--factory-startup','--disable-autoexec','--python-exit-code','7',
         '--python-expr','import bpy;bpy.ops.wm.read_factory_settings(use_empty=True)',
         '--python',TOOLS/'blender.py','--',mode,source,root/output,*args],
         root/'Logs'/(output.replace('/','-')+'.log'))
def bind(root,recipe=None):
    if recipe is not None:
        recipe=Path(recipe).resolve(strict=True)
        check(recipe.suffix=='.py','Expected a trusted Python recipe')
    if not (root/'Project.json').exists():
        check(recipe is not None,'Run master first')
        check(not root.exists() or not any(root.iterdir()),'Choose an empty project folder')
        root.mkdir(exist_ok=True,parents=True)
        (root/'Evidence').mkdir()
        shutil.copyfile(recipe,root/'Recipe.py')
        save(root/'Project.json',dict(recipe=sha(recipe),source=fingerprint(),format=1))
    entry=read(root/'Project.json')
    check(entry['recipe']==sha(root/'Recipe.py') and (not recipe or entry['recipe']==sha(recipe)),'Recipe changed. Start a new revision.')
    check(entry['source']==fingerprint(),'Source changed. Keep this build and use a fresh output directory.')
    os.environ['RELAY_AUTHOR']=str(root/'Recipe.py')
    for f in sorted((root/'Evidence').glob('*.json')):verify_files(root,f.stem)
def master(root,stop):
    step(root,'design',lambda:py(root,'shape','design.py','sections',root),
        ['Design/Master.npz','Design/Optics.json','Design/Geometry.json','Design/Fit.json','Design/Print.png'])
    step(root,'clay',lambda:blender(root,'clay',root,'Clay',12,1150,'Hero','Side'),['Clay'])
    if stop:return
    from finish import PLANES
    step(root,'surface',lambda:py(root,'maps','design.py','surface',root),
        ['Design/Surfaces.json']+['Design/'+s+'.png' for s in PLANES])
    def make():
        blender(root,'master',root,'Master',40,1700,*VIEWS)
        from probes import verify
        save(root/'Master/Probes.json',verify(root))
    step(root,'master',make,['Master'])
    print('Review the clay, seven Cycles views and Master/Probes.json. Obtain independent feedback before game.')
def review(root,a):
    check(len(a.finding.strip())>=32,'Record the actual review and its caveats.')
    check(a.reviewer.strip() and a.reviewer.casefold()!=a.author.casefold(),'Use a separate reviewer.')
    def record():
        save(root/'ReviewDecision.json',dict(author=a.author,reviewer=a.reviewer,
            finding=a.finding,master=sha(receipt(root,'master')),decision='ready-for-runtime'))
    step(root,'review',record,['ReviewDecision.json'])
def game(root):
    check(receipt(root,'review').exists(),'Independent master review missing. See docs/GUIDED.md.')
    check(read(root/'ReviewDecision.json')['master']==sha(receipt(root,'master')),'Stale review')
    from quality import audit,regress
    from validate import validate
    step(root,'low',lambda:py(root,'low','design.py','low',root),['Retopology'])
    step(root,'basis',lambda:blender(root,'basis',root,'Basis'),['Basis'])
    for i in (2,1,0):
        def bake(i=i):
            py(root,'bake'+str(i),'bake.py',root,i)
            r=read(root/f'Bakes/L{i}.json')
            check(r['primaryFraction']>.99 and r['perturbed']>0,'Inspect the cage or height signal')
        step(root,'bake'+str(i),bake,[f'Bakes/L{i}.json']+[f'Bakes/L{i}_{m}.png' for m in ('Base','Normal','Emission','Depth','ORM')])
    step(root,'game',lambda:blender(root,'runtime',root,'Game'),
        ['Game/Relay04_Game.blend']+[f'Game/Relay04_LOD{i}.glb' for i in range(3)])
    def proof():
        blender(root,'proof',root,'QA-Source')
        report=read(root/'QA-Source/Packed.json')
        check(report['Master']['geometry']==read(root/'Clay/Geometry.json')['geometry'],'Master geometry drift')
        check(report['Game']['meshes']==3,'Expected three LODs')
    step(root,'source',proof,['QA-Source'])
    step(root,'checks',lambda:validate(root,deps()),['Game/Checks.json'])
    def surface():
        audit(root)
        py(root,'inspector','prop_inspector.py',root)
    step(root,'audit',surface,['QA'])
    def viewer():
        shutil.copyfile(HOME/'samples/integration.json',root/'Integration.json')
        py(root,'viewer','viewer.py',root,deps())
    step(root,'viewer',viewer,['Inspect.html','Integration.json'])
    for i in range(3):
        dest=f'Review/LOD{i}'
        step(root,f'inspect{i}',lambda:blender(root,'inspect',root/'Game',dest,24,1700,f'Relay04_LOD{i}.glb','Hero','Grazing','Side'),[dest])
    step(root,'regression',lambda:regress(root),['Review/Metrics.json'])
def profile(root):
    check(receipt(root,'regression').exists(),'Review final GLBs first')
    for label,(i,count) in TESTS.items():
        dest='Browser/'+label
        def run_test():
            py(root,label,'runtime_probe.py',root/f'Game/Relay04_LOD{i}.glb','--browser',program('RELAY_BROWSER','chromium'),
              '--deps',deps(),'--profile','mobile-viewport' if label=='mobile' else 'desktop',
              '--seconds',30,'--count',count,'--out',root/dest)
        step(root,'profile-'+label,run_test,[dest])
def compress(root):
    check(receipt(root,'regression').exists(),'Review final GLBs first')
    for i in range(3):
        dest=f'Compressed/LOD{i}'
        def encode():
            py(root,'compress'+str(i),'texture_variants.py',root/f'Game/Relay04_LOD{i}.glb',root/dest,
               '--ktx',program('RELAY_KTX','ktx'),'--browser',program('RELAY_BROWSER','chromium'),'--deps',deps())
        step(root,'compressed'+str(i),encode,[dest])
def verify(root,release):
    for name in ORDER:verify_files(root,name)
    from fit import inspect
    physical=inspect(root/'Design/Master.npz')
    check(physical['passed'] and physical==read(root/'Design/Fit.json'),'Mechanical checks failed')
    for i in range(3):
        check((root/f'Review/LOD{i}/Side.png').is_file(),'Missing side view')
    data=read(root/'Review/Metrics.json')
    check(data['passed'] and len(data['results'])==12,'Failed re-import')
    for r in data['results']:
        i,v=r['lod'],r['view']
        check(r['passed'] and r['glb']==sha(root/f'Game/Relay04_LOD{i}.glb') and
             r['image']==sha(root/f'Review/LOD{i}/{v}.png') and r['master']==sha(root/f'Master/{v}.png'),'Stale view')
    results={}
    for label,(i,count) in TESTS.items():
        if not release and not receipt(root,'profile-'+label).exists():continue
        verify_files(root,'profile-'+label)
        d=read(root/f'Browser/{label}/capture.json')
        check(d['sha256']==sha(root/f'Game/Relay04_LOD{i}.glb') and d['minActiveProps']>=count
              and d['count']==count and sum(d['frame_ms'])>=29999,'Missing browser evidence')
        results[label]=d['summary']
    for i in range(3):
        if not release and not receipt(root,'compressed'+str(i)).exists():continue
        verify_files(root,'compressed'+str(i))
        c=read(root/f'Compressed/LOD{i}/metrics.json')
        check(c['inputSHA256']==sha(root/f'Game/Relay04_LOD{i}.glb') and
              c['outputSHA256']==sha(root/'Compressed'/f'LOD{i}'/c['output']) and c['browser']['verified'],'Stale compression')
    print(json.dumps(dict(views=12,scope='Desktop browser only',profiles=results),indent=2))
    if release:check(all(d['mean_fps']>=60 for d in results.values()),'Some cases missed the 60 FPS mean. Keep the evidence.')
def main():
    p=argparse.ArgumentParser(description=__doc__)
    commands=p.add_subparsers(dest='job',required=True)
    commands.add_parser('doctor')
    for job in ('clay','master','approve','game','lights','compress','profile','verify'):
        cmd=commands.add_parser(job)
        cmd.add_argument('output',type=Path)
        if job in ('clay','master'):cmd.add_argument('--recipe',type=Path,required=True)
        if job=='approve':
            for key in ('author','reviewer','finding'):cmd.add_argument('--'+key,required=True)
        if job=='verify':cmd.add_argument('--release',action='store_true')
    a=p.parse_args()
    if a.job=='doctor':return doctor()
    root=a.output.resolve()
    bind(root,getattr(a,'recipe',None))
    if a.job in ('clay','master'):return master(root,a.job=='clay')
    if a.job=='approve':return review(root,a)
    if a.job=='lights':return step(root,'lights',lambda:blender(root,'relight',root,'Lighting',20,1150,'Overcast','StripLeft','StripCentre','StripRight','Lens'),['Lighting'])
    if a.job=='game':return game(root)
    if a.job=='profile':return profile(root)
    if a.job=='compress':return compress(root)
    verify(root,a.release)
if __name__=='__main__':main()
