"""Mechanical fit witnesses in mm, measured on the assembled triangles before surfacing."""
import json
from pathlib import Path
import sys

import numpy as np
from embreex import rtcore_scene
from embreex.mesh_construction import TriangleMesh

from measure import components
from mechanics import FANS, HEIGHT, BORE, SCREWS


def inspect(path):
    parts = list(components(path))
    problems, values = [], {}

    def gate(name, value, threshold):
        values[name] = round(float(value), 5)
        if not np.isfinite(value) or value < threshold:
            problems.append(f'{name} = {value:.4f}, need at least {threshold}')

    def pick(label):
        return [p for g,n,m,c,p,f,v in parts if n == label]

    def trace(selection, starts, vector):
        triangles, labels = [], []
        for g,n,m,c,p,f,v in parts:
            if selection(g,n):
                triangles.append(p[f])
                labels.extend([n]*len(f))
        scene = rtcore_scene.EmbreeScene()
        mesh = TriangleMesh(scene, np.ascontiguousarray(np.vstack(triangles),'f'))
        orig = np.ascontiguousarray(starts,'f')
        direction = np.tile(np.float32(vector),(len(orig),1))
        ids = scene.run(orig,direction,query='INTERSECT')
        return np.array([labels[i] if i >= 0 else '' for i in ids])

    # Straight paths through both end plates, the housing and the protective grille.
    # This is a geometric free-area test. It says nothing about airflow at load.
    grid = np.arange(-24.75,25,.5)
    sample = [(u,v) for u in grid for v in grid if u*u+v*v < (BORE-.3)**2]
    for cx in FANS:
        rays = [[210,cx+u,HEIGHT+v] for u,v in sample]
        shell = trace(lambda g,n:n in ('Gas assisted moulding','Air duct','Seal','Blackout'),rays,[-1,0,0])
        gate(f'clearBore{cx}',np.mean(shell == ''),.999)
        exposed = trace(lambda g,n:True,rays,[-1,0,0])
        gate(f'openThroughAssembly{cx}',np.mean(exposed == ''),.055)
    for s in (-1,1):
        rays = [[s*210,s*(u+2.03),v] for u,v in SCREWS]
        hits = trace(lambda g,n:True,rays,[-s,0,0])
        gate(f'visiblePlateHeads{s}',np.sum(hits=='T20 drive'),4)
    guards = np.vstack(pick('Wraparound crush guard')+pick('Grip welt'))
    plates = np.vstack(pick('Air duct')+pick('Seal')+pick('Air intake return'))
    gate('guardToPlateMM',np.abs(guards[:,1]).min()-np.abs(plates[:,1]).max(),.6)
    lip = np.vstack(pick('Wraparound impact lip'))
    gate('guardToConsoleMM',np.abs(guards[:,0]).min()-np.abs(lip[:,0]).max(),.2)
    vane = np.vstack(pick('Swept vane'))
    wheel = np.hypot(np.abs(vane[:,1])-abs(FANS[0]),vane[:,2]-HEIGHT)
    gate('runningGapMM',BORE-wheel.max(),1.)
    panel = np.vstack(pick('Raked open louvres'))
    gate('vaneToPanelMM',np.abs(panel[:,0]).min()-np.abs(vane[:,0]).max(),2.)
    motor = np.vstack(pick('Motor plate'))
    gate('motorToVaneMM',np.abs(vane[:,0]).min()-np.abs(motor[:,0]).max(),.3)
    gate('bridgeBaseGapMM',np.vstack(pick('Tapered aluminium yoke'))[:,2].min()
         - np.vstack(pick('Throat'))[:,2].max(),-.001)
    gate('displaySupportCount',len(pick('Bonded display spacer')),1)
    for p in pick('Safety shutter'):
        gate('shutterLandMM'+str(round(p[:,0].mean())),min((8.33-np.ptp(p[:,0]))/2,
                                                             (5.31-np.ptp(p[:,2]))/2),.14)
    hits = trace(lambda g,n:n == 'Recessed dash',[[79,-140,136],[72,-140,136],[86,-140,136]],[0,1,0])
    gate('switchRelief',np.sum(hits==''),3)
    hits = trace(lambda g,n:True,[[s*120+2.2,t*48,360] for s in (-1,1) for t in (-1,1)],[0,0,-1])
    gate('visibleShoeHeads',np.sum(hits=='T20 drive'),4)
    return dict(passed=not problems,measured=values,errors=problems,
                scope='Selected mechanical interfaces. Buried assembly joins are allowed. No thermal certification.')


if __name__ == '__main__':
    result = inspect(Path(sys.argv[1]))
    print(json.dumps(result,indent=2))
    sys.exit(0 if result['passed'] else 1)
