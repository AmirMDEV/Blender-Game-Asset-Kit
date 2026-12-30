"""Short independent readback of a Relay job. Run after the game stage."""
import argparse
import json
from pathlib import Path
import numpy as np
import kit
from mechanics import FANS, HEIGHT
from surface_audit import load
from embreex import rtcore_scene
from embreex.mesh_construction import TriangleMesh


def depth_test(path):
    # Use only the delivered metres and Y-up faces. Fire rays at slot centres
    # and at the adjacent opaque lands, from each end of the product.
    positions, _, _, _, faces, _, _ = load(path)
    mesh_data = np.ascontiguousarray(positions[:, [0,2,1]] * [1000,-1000,1000], 'f')
    scene = rtcore_scene.EmbreeScene()
    mesh = TriangleMesh(scene, mesh_data[faces])
    result = []
    for sign in (-1,1):
        for cx in FANS:
            angle = .115 * np.sign(cx)
            def distances(shifts):
                origins = np.array([[sign * 210, sign * (cx + k*5.32*np.cos(angle)),
                                     HEIGHT + k*5.32*np.sin(angle)] for k in shifts],'f')
                directions = np.tile(np.float32([-sign,0,0]),(len(origins),1))
                return scene.run(origins,directions,query='DISTANCE')
            lands=distances(np.arange(-3.5,4.,1.))
            slots=distances(np.arange(-4.,5.))
            steps=slots-np.median(lands)
            result.append(dict(side='R' if sign>0 else 'L',bankMM=cx,
                               count=int(((steps>4.5)&(steps<8.)).sum()),
                               minMM=round(float(steps.min()),3),maxMM=round(float(steps.max()),3),
                               lands=int((np.abs(lands-30)<.3).sum())))
    return result


def collect(root):
    for stage in ('game','audit','checks','source','master'):
        kit.verify_files(root,stage)
    rows=[]
    for i in range(3):
        prop=root/f'Game/Relay04_LOD{i}.glb'
        check=kit.read(root/'Game/Checks.json')['levels'][i]
        uv=kit.read(root/f'QA/LOD{i}.json')
        basis=kit.read(root/f'QA/Basis{i}.json')
        kit.check(kit.sha(prop)==check['sha256']==basis['sha256']==uv['sha256'],'Changed game file')
        kit.check(not uv['errors'] and basis['passed'],'Inspect UVs or tangent basis')
        density=uv['density']['pxPerMetre']
        rows.append(dict(level=i,**check['measured'],sha256=check['sha256'],
                         densityPxPerMetre=[density['min'],density['max']],
                         overlaps=uv['uv']['overlap']['positiveAreaPairs'],
                         hardWithoutSeam=uv['topology']['hardWithoutUVSplit'],
                         thin=uv['triangles']['belowQuality'],
                         noSample=uv['uv']['raster']['trianglesWithoutSample'],
                         tangentErrors=basis['wrongSign'],review=uv['review']))
    banks=depth_test(root/'Game/Relay04_LOD0.glb')
    return dict(passed=all(b['count']==9 and b['lands']==8 for b in banks),banks=banks,levels=rows)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build',type=Path)
    parser.add_argument('--out',type=Path)
    args=parser.parse_args()
    data=collect(args.build.resolve())
    if args.out:kit.save(args.out,data)
    print(json.dumps(dict(passed=data['passed'],slots=sum(b['count'] for b in data['banks']),
                          triangles=[r['triangles'] for r in data['levels']],
                          review=[r['review'] for r in data['levels']])))
    raise SystemExit(0 if data['passed'] else 1)
