"""Offline desktop diagnosis. Diagnostic captures never replace the release gate."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import platform
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import kit
from web_smoke import summary


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def record(browser, source, count, seconds, scratch, deps, signature):
    with tempfile.TemporaryDirectory(dir=scratch) as tmp:
        output = Path(tmp)/'capture'
        if count:
            args = [ROOT/'tools/runtime_probe.py', source, '--count', count,
                    '--browser',browser,'--deps',deps,'--out',output]
            artifact = output/'capture.json'
        else:
            args = [ROOT/'check_pacing.py','--out', output]
            artifact = output
        subprocess.run([str(x) for x in [sys.executable,'-B',*args,'--seconds',seconds]],
                       stdout=subprocess.DEVNULL, check=True, timeout=180+seconds*4,
                       env=dict(os.environ,RELAY_BROWSER=str(browser)),
                       creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        data=json.loads(artifact.read_bytes())
        if (data['measuredSeconds']<seconds-.001 or data['browser']!=browser.name
                or data['summary']['samples']<=0):
            raise RuntimeError('Invalid duration, sample count or browser identity')
        if count:
            if (data['sha256']!=signature or data['minActiveProps']!=count
                    or data['count']!=count or data['resolution']!=[1280,720]
                    or data['summary']!=summary(data['frame_ms'])):
                raise RuntimeError('Inconsistent workload or interval statistics')
        return {k:v for k,v in data.items() if k not in
                ('frame_ms','gpu_ms','cpu_submit_ms','importFromMemoryMs')}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('glb',type=Path)
    parser.add_argument('--alternate',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True,help='New directory')
    parser.add_argument('--seconds',type=int,default=8)
    args=parser.parse_args()
    if not 2<=args.seconds<=300:
        parser.error('Expected 2 to 300 seconds per window')
    engines=[kit.program('RELAY_BROWSER','chromium'),args.alternate.resolve(strict=True)]
    hashes=[digest(f) for f in engines]
    if hashes[0]==hashes[1]:
        parser.error('Provide a distinct secondary Chromium executable')
    source=args.glb.resolve(strict=True)
    deps=kit.deps()
    signature=digest(source)
    out=args.out.resolve()
    out.mkdir(parents=True,exist_ok=False)
    runs=[]
    for repeat,order in enumerate(((0,1),(1,0)),1):
        for idx in order:
            for count in ((0,1,40) if repeat==1 else (40,1,0)):
                run=record(engines[idx],source,count,args.seconds,out,deps,signature)
                run.update(passNumber=repeat,count=count,browserSHA256=hashes[idx])
                runs.append(run)
                print(repeat,run['browser'],count,run['summary']['mean_fps'],
                      run.get('gpu_ms_stats',{}).get('p95_ms'),flush=True)
    if hashes!=[digest(f) for f in engines] or digest(source)!=signature:
        raise RuntimeError('Browser or asset changed during run')
    for h in hashes:
        if len({r['version'] for r in runs if r['browserSHA256']==h})!=1:
            raise RuntimeError('Browser version changed')
    packet=dict(platform=platform.platform(),scope='Desktop headless callbacks only',
                viewport=[1280,720],dpr=1,assetSHA256=signature,seconds=args.seconds,
                scripts={f:digest(ROOT/f) for f in ('check_pacing.py','tools/runtime_probe.py',
                    'tools/runtime_probe.js','tools/web_smoke.py','portable/pacing.py')},
                runs=runs)
    (out/'controls.json').write_text(json.dumps(packet,indent=2,allow_nan=False)+'\n',
                                    encoding='utf8',newline='\n')


if __name__=='__main__':
    main()
