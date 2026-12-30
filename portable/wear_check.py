"""Measure visibility of a controlled finish change in named image regions."""
import argparse
import json
from pathlib import Path
import hashlib
import numpy as np
from PIL import Image


def audit(worn, clean, spec):
    def read(folder):
        studio = json.loads((folder/'Studio.json').read_text(encoding='utf8'))
        image = folder/'Master-Hero.png'
        with Image.open(image) as im:
            return (studio['frames']['Hero'], studio['models']['Master'], im.convert('RGB'),
                    hashlib.sha256(image.read_bytes()).hexdigest())

    a, b, used, first = read(worn)
    x, y, new, second = read(clean)
    if (a,b,used.size) != (x,y,new.size):
        raise ValueError('Different camera, bounds, vertex count or resolution')
    width = spec['frameWidth']
    if type(width) is not int or not 1 <= width <= used.width:
        raise ValueError('Use a positive frame width within the source resolution')
    def pixels(im):
        return np.asarray(im.resize((width,round(width*im.height/im.width)),
                                    Image.Resampling.LANCZOS), dtype=np.int16)
    delta = np.max(np.abs(pixels(used)-pixels(new)), axis=2)
    changed = delta >= 24
    rows = {}
    for name, bounds in spec['regions'].items():
        left, top, right, bottom = bounds
        if not (0 <= left < right <= 1 and 0 <= top < bottom <= 1):
            raise ValueError('Supply normalized left, top, right, bottom')
        crop = changed[round(top*len(delta)):round(bottom*len(delta)),
                       round(left*width):round(right*width)]
        if not crop.size:
            raise ValueError('Empty region at the requested size')
        rows[name] = dict(changed=int(crop.sum()), pixels=crop.size)
    if not rows:
        raise ValueError('Select at least one feature')
    return dict(worn=first, clean=second, spec=spec, channelDelta=24, regions=rows,
                visible=all(r['changed'] >= 4 for r in rows.values()))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    for key in ['worn','clean','spec']:
        p.add_argument(key,type=Path)
    args = p.parse_args()
    result = audit(args.worn, args.clean, json.loads(args.spec.read_text(encoding='utf8')))
    print(json.dumps(result, indent=2))
    if not result['visible']:
        raise SystemExit(3)
