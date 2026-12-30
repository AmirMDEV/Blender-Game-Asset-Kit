"""Recompile shipped design data in a new workspace and compare measured geometry."""
import json
from pathlib import Path
import shutil
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import kit
from portable import plan


def run():
    sample=ROOT/'samples/route'
    drawing=ROOT/'docs/route/Drawing.json'
    expected=kit.read(ROOT/'docs/route/Final.json')
    with tempfile.TemporaryDirectory(prefix='route-replay-') as t:
        dest=Path(t)
        contract=dest/'Contract.json'
        shutil.copyfile(drawing,contract)
        src=dest/'Plan.json'
        shutil.copyfile(sample/'Plan.json',src)
        kit.check(kit.sha(src)==expected['planSHA256'],'Sample changed')
        recipe=plan.compile_file(src,contract)
        blender=[kit.program('BLENDER_EXE','blender'),'--background','--factory-startup',
                 '--disable-autoexec','--threads','4','--python-exit-code','1','--python']
        kit.run([*blender,recipe,'--',ROOT],dest/'build.log')
        kit.run([*blender,ROOT/'portable/accept.py','--',dest/'Master.blend',contract,
                 dest/'Acceptance.json'],dest/'check.log')
        actual=kit.read(dest/'Acceptance.json')
        kit.check(actual['passed'] and actual['geometrySHA256']==expected['paired']['geometry']
                  and actual['triangles']==expected['levels'][0]['triangles'],'Different geometry')
        print('Repeatable geometry',actual['triangles'],actual['geometrySHA256'])


if __name__=='__main__':
    run()
