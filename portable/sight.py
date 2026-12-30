"""Trace named front or back features against the whole evaluated assembly."""
import argparse
import json
import sys
import hashlib
from pathlib import Path
import numpy as np
import bpy
from mathutils.bvhtree import BVHTree

sys.path.insert(0,str(Path(__file__).resolve().parent))
from fit_probe import inventory, select_group


def measure(parts, queries):
    # Sample the feature itself so small labels are represented. Subdivide large
    # projected triangles so one letter cannot obscure half a panel numerically.
    points, faces, owners = [], [], []
    for name, part in parts.items():
        faces.extend((part.tris+len(points)).tolist())
        points.extend(part.points.tolist())
        owners.extend([name]*len(part.tris))
    scene = BVHTree.FromPolygons(points,faces,all_triangles=True)
    span = float(np.linalg.norm(np.ptp(np.asarray(points),axis=0))+1)
    result = []
    for item in queries:
        names = select_group(parts,item['parts'])
        side = item['from']
        if isinstance(side, list):
            axis = np.asarray(side, dtype=float)
            length = np.linalg.norm(axis)
            if axis.shape != (3,) or not np.isfinite(length) or length <= 0:
                raise ValueError('Supply a finite nonzero XYZ vector towards the observer')
            axis /= length
            side = str(side)
        elif side in ('-X','+X','-Y','+Y','-Z','+Z'):
            axis = np.eye(3)['XYZ'.index(side[-1])]*(-1 if side[0]=='-' else 1)
        else:
            raise ValueError('Supply a signed axis or an XYZ vector towards the observer')
        threshold = float(item.get('visible_fraction',.5))
        if not 0 < threshold <= 1:
            raise ValueError('Visibility must be positive and at most one')
        for name in sorted(names):
            triangles = parts[name].points[parts[name].tris]
            normals = np.cross(triangles[:,1]-triangles[:,0],triangles[:,2]-triangles[:,0])
            weights = normals@axis
            eligible = weights>1e-11
            all_area = float(weights[eligible].sum())
            visible, blocked = 0., {}
            rays = 0
            for tri,weight in zip(triangles[eligible],weights[eligible]):
                # Midpoints of equal-area subtriangles on a barycentric lattice.
                n = max(1, int(np.ceil(np.sqrt(1600*weight/all_area))))
                step = float(weight)/(n*n)
                points = [((i+1/3)/n,(j+1/3)/n)
                          for i in range(n) for j in range(n-i)]
                points.extend(((i+2/3)/n,(j+2/3)/n)
                              for i in range(n-1) for j in range(n-1-i))
                rays += len(points)
                for u,v in points:
                    point=tri[0]*(1-u-v)+tri[1]*u+tri[2]*v
                    hit = scene.ray_cast(point+span*axis,-axis)
                    cover = 'miss' if hit[2] is None else owners[hit[2]]
                    if cover == name:
                        visible += step
                    else:
                        blocked[cover] = blocked.get(cover,0.) + step
            fraction = visible/all_area if all_area else 0.
            result.append(dict(part=name,view=side,rays=rays,visible=round(fraction,5),minimum=threshold,
                               occluders=sorted(blocked,key=blocked.get,reverse=True)[:4],
                               passed=fraction>=threshold))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('master',type=Path)
    parser.add_argument('config',type=Path)
    parser.add_argument('report',type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    p = args.master.resolve(strict=True)
    queries = json.loads(args.config.read_text(encoding='utf-8-sig'))['views']
    if not queries:
        parser.error('Supply at least one view test')
    bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
    parts, _, _ = inventory()
    rows = measure(parts,queries)
    if not rows:
        parser.error('No matched parts')
    failures = [q['part'] for q in rows if not q['passed']]
    with args.report.open('x',encoding='utf8') as f:
        json.dump(dict(sha256=hashlib.sha256(p.read_bytes()).hexdigest(),samples=rows,
                       failures=failures),f,indent=2)
    print(json.dumps(dict(tests=len(rows),failed=failures)))
    if failures:
        sys.exit(3)


if __name__ == '__main__':
    main()
