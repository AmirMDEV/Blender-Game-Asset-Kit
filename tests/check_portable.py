"""Run from the repository root with the kit Python environment and Blender configured."""
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import kit


def run_blender(runner, *inputs, expected=0):
    cmd=[kit.program('BLENDER_EXE','blender'),'--background','--factory-startup',
         '--disable-autoexec','--threads','4','--python-exit-code','1','--python',
         ROOT / runner,'--',*inputs]
    proc = subprocess.run([str(arg) for arg in cmd],capture_output=True,
                          creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    if proc.returncode != expected:
        raise RuntimeError((proc.stdout+proc.stderr).decode(errors='replace')[-1250:])


def test():
    rules = ROOT / 'tests/fixture_contract.json'
    with TemporaryDirectory(prefix='prop-check-') as folder:
        root=Path(folder).resolve()
        master=root/'fixture.blend'
        run_blender('tests/portable_fixture.py',master)
        original=kit.sha(master)
        run_blender('portable/accept.py',master,rules,root/'pass.json')
        data=kit.read(root/'pass.json')
        assert data['passed'] and data['sha256']==original and len(data['views'])==3
        assert data['selfCrossings']=={'Rail':0, 'Grip':0}
        oblique=kit.read(rules)
        oblique['views'][0]['from']=[0,-1,.01]
        kit.save(root/'tilt.json',oblique)
        run_blender('portable/accept.py',master,root/'tilt.json',root/'seated.json')
        assert kit.read(root/'seated.json')['passed']
        bad=kit.read(rules)
        bad['pairs'][0]['gap_mm']=[0,1]
        bad['views'][0]['from']='+Y'
        kit.save(root/'bad.json',bad)
        run_blender('portable/accept.py',master,root/'bad.json',root/'reject.json',expected=3)
        data=kit.read(root/'reject.json')
        assert not data['passed'] and len(data['failures'])>1
        kit.run([sys.executable,'-B',ROOT/'portable/deliver.py',master,root/'delivery',
                 '--width',890,'--size',2048,'--samples',2,'--adaptive',420,190,
                 '--require-parts','Grip','--protect-parts','Rail',
                 '--bake-parts','Grip'],root/'delivery.log')
        verified=kit.read(root/'delivery/NormalCheck.json')
        assert verified['LOD2.glb']['Grip']['validFraction']>.95
        summary=kit.read(root/'delivery/Delivery.json')
        levels=summary['levels']
        assert summary['requiredParts']==['Grip']
        assert [x['pixels'] for x in summary['adaptive']]==[420,190]
        for state in summary['adaptive']:
            assert state['protected']==['Rail']
            assert state['parts'] and all(r['part']!='Rail' and r['maxChordPx']<=.400001
                                          for r in state['parts'])
        assert original==kit.sha(master)==summary['master']
        assert len(levels)==3 and not summary['checksFailed']
        assert all(a['triangles']>=b['triangles'] for a,b in zip(levels,levels[1:]))
        assert all(r['overlaps']==0 and r['hardWithoutUVSplit']==0 for r in levels)
        assert len(list((root/'delivery/Review').glob('*.png')))==12
        print(json.dumps(dict(visibilityAndGapControls=True,originalIntact=True,
                              triangles=[i['triangles'] for i in levels],views=12)))


if __name__=='__main__':
    test()
