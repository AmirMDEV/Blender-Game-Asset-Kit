"""Check the Vesper Studio rear heads against embedded GLB pixels and face groups."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np

from check_decals import kit, run_blender, surface_audit, textures


def inspect(folder):
    report = kit.read(folder/'Export.json')
    heads = [r for r in report['decalTransfers'] if r.get('kind')=='fastener']
    assert len(heads)==4 and all(r['level']==2 and r['axis']=='+Y' for r in heads)
    assert sorted(r['host'] for r in heads)==['Bell','Bell','Flute 00','Flute 00']
    for level,row in enumerate(report['levels']):
        path = folder/row['file']
        pos,uv,_,_,faces,_,sha = surface_audit.load(path)
        groups = kit.read(path.with_suffix('.groups.json'))
        assert sha==groups['sha256']==row['sha256']
        ids = np.array(groups['groups'])
        for r in heads:
            assert (ids==r['markIndex']).sum()==(r['removedTriangles'] if level<2 else 0)
            assert 0<=r['maxGapMm']<=.5 and r['changedTexels']>=8
    base, data = textures(path)
    pos = pos[:,[0,2,1]]*np.array([1000,-1000,1000])
    for r in heads:
        origin = np.array(r['centerMm'])
        target = faces[ids==r['hostIndex']]
        c,s = np.cos(r['slotAngleRad']),np.sin(r['slotAngleRad'])
        def sample(along, across):
            x,z = origin[[0,2]]+[c*along-s*across,s*along+c*across]
            for tri in target:
                p = pos[tri]
                matrix = np.vstack((p[:,0],p[:,2],np.ones(3)))
                if abs(np.linalg.det(matrix))<1e-8:
                    continue
                w = np.linalg.solve(matrix,[x,z,1])
                if min(w)>=-1e-6 and abs(w @ p[:,1]-origin[1])<.5:
                    i,j = ((w @ uv[tri])*base.shape[0]).astype(int)
                    return np.r_[base[j,i],data[j,i,1:]]
            raise AssertionError('No receiver beneath '+r['mark'])

        slot = np.mean([sample(d,0) for d in (-1.,0.,1.)],axis=0)
        metal = np.mean([sample(0,d) for d in (-1.,1.)],axis=0)
        print(r['mark'], 'slot vs metal RGB/roughness/metallic',slot.astype(int),metal.astype(int))
        assert metal[-1]>200 and metal[-2]<120 and slot[-1]<120
        assert slot[0]<metal[0] and slot[-2]>metal[-2]


if __name__=='__main__':
    if len(sys.argv)==2:
        inspect(Path(sys.argv[1]))
    else:
        with TemporaryDirectory(prefix='head-check-') as folder:
            root = Path(folder)
            run_blender('samples/studio/build.py',Path(__file__).resolve().parents[1],root/'source','--process')
            run_blender('portable/export_game.py',root/'source/Master.blend',root/'game',
                        '--size',2048,'--decals','auto','--adaptive',420,190)
            inspect(root/'game')
