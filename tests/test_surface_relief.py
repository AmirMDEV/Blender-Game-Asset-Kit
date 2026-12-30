"""Geometry regression cases and a portable GLB for independent browser proof."""
import hashlib
import json
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'tools'))
import relief
from surface_relief import scan, boundary


def grille(depth=.00017):
    # Three real slots with solid walls. Two pressed chevrons and a scored line.
    # The press stops short of the slots and of the plate's outer edge.
    x,y = np.meshgrid(np.arange(81)*.002, np.arange(51)*.002)
    d = np.minimum(abs(x-.026+.52*abs(y-.05)), abs(x-.044+.52*abs(y-.05)))
    detail = np.maximum(0, 1-d/.0035)*np.clip((.033-abs(y-.05))/.006, 0, 1)
    groove = np.maximum(0,1-abs(x-.057)/.003)*np.clip((.044-abs(y-.05))/.005,0,1)
    points = np.stack([x-.08,y-.05,depth*(detail-groove)],axis=-1).reshape(-1,3)
    tris=[]
    for row in range(50):
        for col in range(80):
            if 35<=col<74 and any(a<=row<a+6 for a in (9,22,35)):
                continue
            i = row*81+col
            tris.extend([(i,i+1,i+82),(i,i+82,i+81)])
    return points, np.array(tris)


def fixture(path,bend=0.):
    from shapely import build_area, multilinestrings, constrained_delaunay_triangles, get_coordinates
    vertices, faces = grille()
    if bend:
        vertices[:,2]+=bend*(1-(vertices[:,1]/.05)**2)
    edges = np.array(sorted(boundary(faces)))
    region = build_area(multilinestrings(vertices[edges,:2]))
    back = get_coordinates(constrained_delaunay_triangles(region)).reshape(-1,4,2)[:,:3]
    reverse = np.linalg.det(back[:,1:]-back[:,:1])>0
    back[reverse]=back[reverse,::-1]
    back = np.concatenate([back,np.full((*back.shape[:2],1),-.004)],axis=2)
    front = vertices[faces]
    pos=[front,back]
    coords=[(front[:,:,:2]+[.082,.052])*2.8, (back[:,:,:2]+[.082,.164])*2.8]
    # One UV strip per straight side, including the internal slot walls.
    strips={}
    for a,b in edges:
        start,end = vertices[[a,b]]
        axis = np.argmax(abs(end-start))
        strips.setdefault((axis,start[1-axis],np.sign(end[axis]-start[axis])),[]).append((a,b))
    for i,((axis,_,sign),side) in enumerate(strips.items()):
        a,b=vertices[np.array(side)].transpose(1,0,2)
        lower_a,lower_b=a.copy(),b.copy()
        lower_a[:,2]=lower_b[:,2]=-.004
        quads=np.stack((b,a,lower_a,lower_b),axis=1)
        tri=quads[:,[0,1,2,0,2,3]].reshape(-1,3,3)
        pos.append(tri)
        coords.append(np.stack((.24+tri[:,:,axis]*2.8,.63+i*.022-tri[:,:,2]*(2 if bend else 2.8)),axis=-1))
    pos,uv=map(np.vstack,(pos,coords))
    norms=relief.unit(np.cross(pos[:,1]-pos[:,0],pos[:,2]-pos[:,0]))
    n=np.repeat(norms[:,None],3,axis=1)
    t=relief.tangent_field(pos,n,uv)
    dim=1024
    images={k:np.full((dim,dim,3),rgb,np.uint8) for k,rgb in
            [('base',[81,112,127]),('orm',[255,116,48]),('normal',[128,128,255])]}
    images['base'][0:305,0:147]=[181,149,98]
    images['orm'][0:305,0:147]=[255,90,217]
    # The writer fills all buffer views and bounds from actual arrays.
    m={'indices':0,'attributes':{'POSITION':1,'NORMAL':2,'TEXCOORD_0':3,'TANGENT':4},'material':0}
    material={'normalTexture':{'index':2},'pbrMetallicRoughness':
              {'baseColorTexture':{'index':0},'metallicRoughnessTexture':{'index':1}}}
    doc=dict(asset={'version':'2.0'}, scene=0, scenes=[{'nodes':[0]}], nodes=[{'mesh':0}],
             meshes=[{'primitives':[m]}], buffers=[{}], bufferViews=[{'buffer':0} for _ in range(8)],
             materials=[material],textures=[{'source':i} for i in range(3)],
             images=[{'bufferView':i+5,'mimeType':'image/png'} for i in range(3)],
             accessors=[{'bufferView':i,'componentType':5126,'type':kind}
                        for i,kind in enumerate(('SCALAR','VEC3','VEC3','VEC2','VEC4'))])
    doc['accessors'][1]['min']=[]
    return relief.write_glb(path,doc,m,None,dict(base=5,orm=6,normal=7),images,pos,n,uv,t)


class Surfaces(unittest.TestCase):
    def test_decisions(self):
        root=Path(__file__).resolve().parents[1]/'docs/relief'
        for key,accepted in [('grille',True),('studio-1',False)]:
            record=json.loads((root/key/'decision.json').read_bytes())
            proof=json.loads((root/key/'trial-1.json').read_bytes())
            self.assertEqual(proof['passed'],accepted)
            self.assertEqual(record['source'],proof['sha256']['original'])
            self.assertEqual('candidate' in record,accepted)
            if accepted:
                self.assertEqual(record['sha256'],proof['sha256']['optimized'])
                self.assertEqual(record['scan']['eligible'][0]['openings'],3)
                self.assertTrue(all(r['passed'] for r in proof['views']))
            else:
                self.assertIn('View mismatch',record['trials'][0]['reasons'])
        plate=json.loads((root/'plate/checks.json').read_bytes())
        self.assertEqual(len({v['source_sha256'] for v in plate.values()}),1)
        for mode,record in plate.items():
            counts=[r['triangles'] for r in record['levels']]
            self.assertEqual(counts,[8960]*3 if mode=='Off' else [8960,14,14])
            for row in record['levels']:
                self.assertFalse(row['validationErrors'] or row['overlaps'] or row['surfaceErrors'])

    def test_plan_and_opt_out(self):
        import tempfile
        from portable.luna import treatments
        from screen_delivery import screen
        self.assertEqual(treatments({'bakeParts':['Badge'],'protectParts':['Fork']}),
                         ['--bake-parts','Badge','--protect-parts','Fork'])
        with self.assertRaises(ValueError):
            treatments({'bakeParts':['Badge'],'protectParts':['Badge']})
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            data=b'opt-out must not try to read or bake the GLB'
            levels=[]
            for i in range(3):
                name=f'LOD{i}.glb'
                (root/name).write_bytes(data)
                levels.append(dict(parts=['A'],file=name,sha256=hashlib.sha256(data).hexdigest()))
            (root/'Export.json').write_text(json.dumps(dict(normalMap='off',levels=levels)))
            for row in screen(root,[1024,320,150]):
                self.assertEqual(row['decision'],'Keep geometry')
            (root/'LOD2.glb').write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError,'does not match'):
                screen(root,[1024,320,150])

    def test_closed_holes_and_rotated_geometry(self):
        v,f=grille()
        q,_=np.linalg.qr(np.array([[1.,2,1],[3,1,0],[3,4,8]]))
        for points in (v,v@q):
            (p,),summary=scan(points,f,np.full(len(f),7),420)
            self.assertEqual(p['holes'],3)
            self.assertLess(len(p['low']),len(f)/5)
            self.assertEqual(len(f),summary['eligible'][0]['before'])
            self.assertEqual(len(boundary(f)),len(np.unique(p['low'].reshape(-1,3),axis=0)))
            self.assertEqual(len(f),sum(summary['keptTriangles'].values())+len(p['indices']))

    def test_protected_depth_and_flat(self):
        v,f=grille()
        labels=np.full(len(f),7)
        for screen,protected,reason in ((420,[7],'protected'), (1024,[],'depth budget')):
            patches,summary=scan(v,f,labels,screen,protected=protected)
            self.assertFalse(patches)
            self.assertEqual(summary['keptTriangles'][reason],len(f))
        self.assertFalse(scan(*grille(0),labels,420)[0])

    def test_real_export_and_known_failure(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'Grille.glb'
            report=fixture(path)
            (patch,),rings,_=relief.opportunities(path,420)
            self.assertEqual(rings,[])
            self.assertEqual(patch['holes'],3)
            path.with_suffix('.groups.json').write_text(json.dumps({'sha256':'obsolete','groups':[]}))
            with self.assertRaisesRegex(ValueError,'Stale'):
                relief.opportunities(path,420)
            self.assertEqual(report['sha256'],hashlib.sha256(path.read_bytes()).hexdigest())


if __name__=='__main__':
    if len(sys.argv) in (2,3) and sys.argv[1].endswith('.glb'):
        dest=Path(sys.argv[1])
        if dest.exists():raise SystemExit('Use a new file')
        if len(sys.argv)==3 and sys.argv[2]!='--curved':raise SystemExit('Expected --curved')
        print(fixture(dest,.0046 if '--curved' in sys.argv else 0.))
    else:
        unittest.main()
