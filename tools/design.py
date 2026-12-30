"""Create the master from millimetre sections, with no imported mesh or source maps."""
import json,sys
from pathlib import Path
from assembly import Factory
from measure import measure
from legends import print_art
from finish import generate
from cages import build

def make(root):
    folder=root/'Design'
    folder.mkdir(exist_ok=False)
    Factory().make(folder)
    report=measure(folder/'Master.npz')
    from fit import inspect
    mechanical=inspect(folder/'Master.npz')
    (folder/'Fit.json').write_text(json.dumps(mechanical,indent=2),encoding='utf-8')
    if not mechanical['passed']:raise ValueError(mechanical['errors'])
    (folder/'Geometry.json').write_text(json.dumps(report,indent=2))
    if report['errors']:raise ValueError(report['errors'])
    if not 55<=report['handleClearanceMM']<=68:raise ValueError('Check the grip section')
    print_art(folder)

def low(root):
    folder=root/'Retopology'
    folder.mkdir(exist_ok=False)
    data=[build(root,i) for i in range(3)]
    (folder/'Geometry.json').write_text(json.dumps(data,indent=2))

if __name__=='__main__':
    root=Path(sys.argv[2]).resolve(strict=True)
    {'sections':make,'surface':lambda r:generate(r/'Design'),'low':low}[sys.argv[1]](root)
