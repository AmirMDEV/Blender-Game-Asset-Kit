"""Resume UV and glTF audits after studio completion on a simple target job."""
import argparse
import json
import os
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
sys.path.insert(0,str(Path(__file__).resolve().parent))
import kit,grade,deliver
from PIL import Image


def audit(run):
    out=run/'Delivery'
    if (out/'Delivery.json').exists() or (out/'Browser').exists():
        raise ValueError('Already audited or timed job')
    log=(out/'Review.log').read_text(encoding='utf8',errors='replace')
    if 'Blender quit' not in log or not (out/'Review/Studio.json').is_file():
        raise ValueError('Incomplete studio run')
    views={}
    for label in grade.GAME:
        p=out/'Review'/(label+'.png')
        if p.name not in log:raise ValueError('View absent from render log')
        with Image.open(p) as im:im.verify()
        views[label]=kit.sha(p)
    exp=kit.read(out/'Game/Export.json')
    master=kit.sha(run/'Master.blend')
    if exp['source_sha256']!=master or exp.get('normalTransfers'):
        raise ValueError('Rebuild the source or use the full normal transfer checks')
    parts=kit.read(run.parent/'Design.json')['critical']
    deliver.check_retained(exp['levels'],parts,exp['decalTransfers'])
    deps=Path(os.environ.get('RELAY_DEPS',str(deliver.ROOT))).resolve(strict=True)
    levels=[deliver.inspect_level(out,deps,r) for r in exp['levels']]
    errors=[s['file'] for s in levels if s['surfaceErrors'] or s['validationErrors'] or s['truncated']]
    result=dict(master=master,levels=levels,warnings=exp['warnings'],desktop={},timing='unmeasured',
        gameViews=views,adaptive=exp['adaptive'],decalTransfers=exp['decalTransfers'],requiredParts=parts,
        decalSkipped=exp['decalSkipped'],checksFailed=errors,recovered=True)
    if 'normalMap' in exp:
        deliver.material_policy.check_mode(exp,exp['normalMap'],[])
        result.update(normalMap=exp['normalMap'],normalGeometry=exp['normalGeometry'])
    kit.save(out/'Delivery.json',result)
    if errors:raise ValueError('Review '+str(errors))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('run',type=Path)
    audit(p.parse_args().run.resolve())
