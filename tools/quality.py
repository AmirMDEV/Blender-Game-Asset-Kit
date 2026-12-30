"""Run the reproducible checks for the Relay 04 example."""
import argparse,json,subprocess,sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
import surface_audit
from measure import sha,measure
from images import put,pixels,score,read
import os

def basis_check(root,i):
    """Match each exported corner back to authored position and UV independently of order."""
    p,uv,n,t,f,_,digest=surface_audit.load(root/f'Game/Relay04_LOD{i}.glb')
    low=np.load(root/f'Retopology/Relay04_LOD{i}.npz')
    b=np.load(root/f'Basis/LOD{i}.npz')
    def yup(x):return x[..., [0,2,1]]*[1,1,-1]
    q=yup(low['pos'][low['face']])*.001
    st=low['uv'].copy();st[...,1]=1-st[...,1]
    def corners(x,y):return np.concatenate([x,y],axis=-1).reshape(-1,5)
    ref=corners(q,st);delivered=corners(p[f],uv[f])
    distance,idx=cKDTree(ref).query(delivered)
    if len(delivered)!=len(ref) or distance.max()>1e-6:raise ValueError('Position or UV changed')
    def angle(x,y):
        x=x.reshape(-1,3);y=y.reshape(-1,3)[idx]
        return float(np.degrees(np.arctan2(np.linalg.norm(np.cross(x,y),axis=1),np.sum(x*y,axis=1))).max())
    normals=angle(n[f],yup(b['normal']))
    tangents=angle(t[f,:3],yup(b['tangent']))
    # Blender writes UVs with V inverted for image addressing. Its glTF
    # frames still point along -dP/dV (checked separately by surface_audit).
    # Compare the actual transported bitangents, without a second flip.
    bitan=np.cross(n[f],t[f,:3])*t[f,3:4]
    original=yup(np.cross(b['normal'],b['tangent'])*b['bitangent_sign'])
    reversed_sign=int((np.sum(bitan.reshape(-1,3)*original.reshape(-1,3)[idx],axis=1)<=0).sum())
    bitangents=angle(bitan,original)
    return dict(sha256=digest,corners=len(idx),maxNormalDegrees=normals,maxTangentDegrees=tangents,
                maxBitangentDegrees=bitangents,wrongSign=reversed_sign,
                passed=bool(max(normals,tangents,bitangents)<.1 and not reversed_sign))
def audit(root):
    dest=root/'QA';dest.mkdir(exist_ok=True)
    reports=read(root/'Retopology/Geometry.json');all_ok=True
    for i,item in enumerate(reports):
        path=dest/f'LOD{i}.json';game=root/f'Game/Relay04_LOD{i}.glb'
        result=subprocess.run([sys.executable,'-B',surface_audit.__file__,str(game),'--out',str(path),
          '--px-per-m',str(item['texelsPerMetre']),'--max-stretch','1.005','--density-tolerance','.001',
          '--gutter-px',str([32,8,4][i]),'--border-px',str([16,4,2][i]),
          '--require-closed','--include-faces','--strict'],creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0),stdout=subprocess.DEVNULL)
        if result.returncode not in (0,3):raise RuntimeError('Export audit failed')
        report=read(path);basis=basis_check(root,i)
        put(dest/f'Basis{i}.json',basis)
        print(i,basis,report['errors'],report['review'],flush=True)
        all_ok &= basis['passed'] and not report['errors']
    if not all_ok:raise SystemExit(3)
def regress(root):
    rows=[]
    for i,widths in enumerate([(960,600),(420,310),(190,120)]):
        for v in ('Hero','Grazing'):
            ref=root/'Master'/(v+'.png');out=root/f'Review/LOD{i}'/(v+'.png')
            x,y=map(pixels,(ref,out))
            for w in widths:
                data=score(x,y,w)
                ok=data['ssim']>=(.84,.82,.79)[i] and data['meanAbsRGB']<=12 and data['fractionOver32']<.09
                rows.append(dict(lod=i,view=v,passed=ok,master=sha(ref),image=sha(out),
                                 glb=sha(root/'Game'/f'Relay04_LOD{i}.glb'),**data))
                print(i,v,w,*list(data.values())[1:],ok)
    result=dict(passed=all(x['passed'] for x in rows),results=rows)
    put(root/'Review/Metrics.json',result)
    if not result['passed']:raise SystemExit(3)
