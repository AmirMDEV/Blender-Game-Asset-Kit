"""Geometric and shipping checks for automated curved receivers."""
import hashlib
import json
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from curved import crossings
from surface_relief import boundary,scan,proxy
from test_surface_relief import grille


def bowed():
    points,faces=grille()
    points[:,2]+=.0046*(1-(points[:,1]/.05)**2)
    return points,faces


class Curved(unittest.TestCase):
    def test_proof(self):
        root=ROOT/'docs/relief'
        def read(path):return json.loads((root/path).read_bytes())
        self.assertFalse(read('flute/first-target.json')['passed'])
        report=read('flute/checks.json')
        self.assertEqual([x['triangles'] for x in report['on']['levels']],[8192,4096,4096])
        self.assertEqual([x['triangles'] for x in report['off']['levels']],[8192]*3)
        for name in ('target','macro'):
            p=read('flute/'+name+'.json')
            self.assertTrue(p['passed'] and p['calibrated'])
            self.assertEqual(p['sha256']['optimized'],report['on']['levels'][1]['sha256'])
        for px in (1024,420,190):
            folder=f'arch{px}/'
            test=read(folder+'trial-1.json')
            self.assertTrue(test['passed'] and read(folder+'calibration.json')['passed'])
            self.assertEqual(test['sha256']['optimized'],read(folder+'decision.json')['sha256'])
            self.assertEqual(read(folder+'bake.json')['surfaces'][0]['openings'],3)
            self.assertEqual(read(folder+'after-uv.json')['errors'],[])

    def test_saddle_crossing(self):
        # Endpoints agree exactly. Reversing the diagonal changes the height
        # by two units at the centre, which a vertex-only check would miss.
        q=np.array([[0.,0],[1,0],[1,1],[0,1]])
        heights=np.array([1.,-1.,1.,-1.])
        high=np.array([[0,1,2],[0,2,3]])
        low=np.array([[0,1,3],[1,2,3]])
        self.assertEqual(crossings(q,heights,high,low),2.)
        self.assertEqual(crossings(q,heights,high,high),0.)

    def test_shape_and_distance(self):
        points,faces=bowed()
        source=points.copy()
        sizes=[]
        labels=np.ones(len(faces),int)
        for px in (1024,420,190):
            (p,),detail=scan(points,faces,labels,px)
            self.assertEqual(p['kind'],'curved')
            self.assertEqual(p['holes'],3)
            self.assertEqual(p['locked'],len(boundary(faces)))
            self.assertLessEqual(p['deviation_px'],.5)
            self.assertGreater(p['bend'],.004)
            pos,n,t,uv=proxy(p)
            self.assertTrue(np.allclose(np.linalg.norm(n,axis=2),1))
            self.assertTrue(np.allclose((n*t[:,:,:3]).sum(2),0))
            self.assertTrue((np.linalg.det(uv[:,1:]-uv[:,:1])>0).all())
            self.assertTrue((t[:,:,3]==-1).all())
            # Match directed contours with original 3D coordinates, including slots.
            unique,inverse=np.unique(pos.reshape(-1,3),axis=0,return_inverse=True)
            def segments(vertices,f):
                return {(tuple(vertices[a]),tuple(vertices[b])) for a,b in boundary(f)}
            self.assertEqual(segments(unique,inverse.reshape(-1,3)),segments(points,faces))
            sizes.append(len(pos))
        self.assertTrue(len(faces)>sizes[0]>sizes[1]>sizes[2])
        self.assertTrue(np.array_equal(points,source))
        self.assertFalse(scan(points,faces,labels,420,protected=[1])[0])

    def test_repeated_fit(self):
        v,f=bowed()
        # Rigidly rotate a panel so no projection axis is supplied by the artist.
        q,_=np.linalg.qr(np.array([[1.,2,1],[3,1,0],[3,4,8]]))
        def result():
            (p,),_=scan(v@q,f,np.zeros(len(f),int),420)
            return hashlib.sha256(p['low'].tobytes()+p['projected'].tobytes()).hexdigest()
        self.assertEqual(result(),result())

    def test_disjoint_charts_on_wrapped_shell(self):
        a=np.arange(64)*np.pi/32
        xyz=np.array([(np.cos(t),np.sin(t),z) for z in np.linspace(-1,1,15) for t in a])
        faces=[]
        for layer in range(14):
            for col in range(64):
                i=layer*64+col
                j=layer*64+(col+1)%64
                faces.extend([[i,j,j+64],[i,j+64,i+64]])
        f=np.array(faces)
        patches,report=scan(xyz,f,np.zeros(len(f),int),190)
        self.assertGreaterEqual(len(patches),2)
        taken=np.concatenate([p['indices'] for p in patches])
        self.assertEqual(len(taken),len(set(taken.tolist())))
        self.assertEqual(len(taken)+sum(report['keptTriangles'].values()),len(f))
        self.assertTrue(all(p['deviation_px']<=.5 for p in patches))


if __name__=='__main__':
    unittest.main()
