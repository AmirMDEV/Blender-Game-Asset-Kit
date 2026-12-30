"""Assemble a single self-contained HTML viewer using the installed workflow's pinned npm folder."""
from pathlib import Path
import argparse,sys,base64,json,hashlib
here=Path(__file__).resolve().parent
from runtime_probe import studio
root=Path(sys.argv[1]).resolve()
deps=Path(sys.argv[2]).resolve()
dest=root/'Inspect.html'
source=(here/'viewer.html').read_text(encoding='utf-8')
def encode(data):return base64.b64encode(data).decode()
def read(path):return (deps/'node_modules'/path).read_text(encoding='utf-8')
def script(path):
    return read(path).replace('</script','<\\/script')
game=root/'Game'
checks=json.loads((game/'Checks.json').read_text(encoding='utf-8'))
if not checks['pass']:raise ValueError('Game export failed its checks')
data={}
for i in range(3):
    model=(game/f'Relay04_LOD{i}.glb').read_bytes()
    if hashlib.sha256(model).hexdigest()!=checks['levels'][i]['sha256']:
        raise ValueError('Recheck the changed GLB before building the viewer')
    data[str(i)]=encode(model)
data['env']=encode(studio())
html=source.replace('/*ENGINE*/',script('babylonjs/babylon.js')).replace('/*LOADER*/',script('babylonjs-loaders/babylon.glTFFileLoader.min.js')).replace('/*DATA*/null',json.dumps(data))
html+='\n<!--\n'+read('babylonjs/NOTICE.md')+'\n'+read('babylonjs/license.md')+'\n'+read('babylonjs-loaders/license.md')+'\n-->'
with dest.open('x',encoding='utf-8') as f:f.write(html)
print(dest)
