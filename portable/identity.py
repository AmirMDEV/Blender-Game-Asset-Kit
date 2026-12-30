"""Compare coarse geometry from three orthographic views, without materials."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import numpy as np

GRID=48


def geometry(parts):
    h=hashlib.sha256()
    for name,p in sorted(parts.items()):
        h.update(name.encode()+b'\0')
        for a,kind in [(p.points,'<f8'),(p.tris,'<i4')]:
            h.update(np.asarray(a.shape,dtype='<i8').tobytes())
            h.update(np.ascontiguousarray(a,dtype=kind).tobytes())
    return h.hexdigest()


def sketch(parts):
    low=np.min([p.low for p in parts.values()],axis=0)
    high=np.max([p.high for p in parts.values()],axis=0)
    span=high-low
    if min(span)<=0:
        raise ValueError('Need three-dimensional geometry')
    # Scan each triangle at pixel-centre rows. Interior cavities remain open.
    triangles=np.concatenate([p.points[p.tris] for p in parts.values()])
    scaled=(triangles-(low+high)/2)*((GRID-2)/span.max())+GRID/2
    bitmap=[]
    for i,j in ((0,1),(0,2),(1,2)):
        mask=np.zeros((GRID,GRID),bool)
        u,v=scaled[:,:,i],scaled[:,:,j]
        u1,v1=np.roll(u,1,axis=1),np.roll(v,1,axis=1)
        slope=np.divide(u1-u,v1-v,out=np.zeros_like(v),where=v1!=v)
        for y in range(GRID):
            s=y+.5
            crossing=(v<=s)!=(v1<=s)
            rows=crossing.any(axis=1)
            if not rows.any():
                continue
            hits=np.where(crossing[rows],u[rows]+(s-v[rows])*slope[rows],np.nan)
            start=np.ceil(np.nanmin(hits,axis=1)-.5).astype(int)
            end=np.ceil(np.nanmax(hits,axis=1)-.5).astype(int)
            mask[y]=(np.bincount(start,minlength=GRID)-np.bincount(end,minlength=GRID)).cumsum()>0
        bitmap.append(np.packbits(mask).tobytes().hex())
    return dict(grid=GRID,planes=bitmap)


def similarity(a,b):
    """Compare under axis permutations and mirrors. Report shape overlap only."""
    import itertools
    def unpack(s):
        if s['grid']!=GRID or len(s['planes'])!=3:
            raise ValueError('Incompatible projection record')
        return [np.unpackbits(np.frombuffer(bytes.fromhex(p),dtype=np.uint8)).reshape(GRID,GRID)
                for p in s['planes']]
    left,right=unpack(a),unpack(b)
    pairs=[(0,1),(0,2),(1,2)]
    best=0.
    for perm in itertools.permutations(range(3)):
        for steps in itertools.product((-1,1),repeat=3):
            shared=total=0
            for mask,(i,j) in zip(left,pairs):
                u,v=perm[i],perm[j]
                other=right[pairs.index(tuple(sorted((u,v))))]
                if u>v:
                    other=other.T
                other=other[::steps[j],::steps[i]]
                shared+=int((mask&other).sum())
                total+=int((mask|other).sum())
            best=max(best,shared/max(1,total))
    return round(best,5)


def inspect(parts,bank):
    shape=sketch(parts)
    scores={key:similarity(shape,other) for key,other in bank['exclude'].items()}
    threshold=bank['maxIoU']
    if not scores or not 0<threshold<1:
        raise ValueError('Supply unrelated comparison silhouettes and a threshold between 0 and 1')
    return dict(scores=scores,maxIoU=threshold,passed=max(scores.values())<threshold,signature=shape)


if __name__=='__main__':
    import bpy
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from fit_probe import inventory
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('master',type=Path)
    p.add_argument('output',type=Path)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    bpy.ops.wm.open_mainfile(filepath=str(a.master.resolve(strict=True)),load_ui=False,use_scripts=False)
    parts,_,_=inventory()
    with a.output.open('x',encoding='utf8') as dst:
        json.dump(sketch(parts),dst,indent=2)
