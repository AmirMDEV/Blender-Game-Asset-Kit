"""Offline Relay master inspection. Requires a reviewed set of images before projection."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
from PIL import Image

def sha(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()

def components(file):
    asset=np.load(file,allow_pickle=False)
    a=b=0
    p=asset['pos'].astype(float)
    f=asset['face']
    n=asset['norm']
    for group,name,mat,axis,chart,v,t in json.loads(str(asset['desc'])):
        yield group,name,mat,chart,p[a:a+v],f[b:b+t],n[a:a+v]
        a+=v;b+=t

def measure(file,revision=4):
    limits=[];issues=[];count=tris=0;profiles={};objects=[]
    for group,name,mat,chart,p,f,n in components(file):
        count+=1;tris+=len(f)
        label=group+' / '+name
        edges=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]])
        keys=edges[:,0].astype('int64')*len(p)+edges[:,1]
        backward=edges[:,1].astype('int64')*len(p)+edges[:,0]
        if len(np.unique(keys))!=len(keys) or not np.array_equal(np.sort(keys),np.sort(backward)):
            issues.append(label+' open or inconsistent winding')
        a,b,c=p[f[:,0]],p[f[:,1]],p[f[:,2]]
        cross=np.cross(b-a,c-a)
        # Sub-millimetre stamped contacts have smaller valid rim triangles.
        tiny=1e-6 if revision==4 and name in ('AC blade','Line contact') else 2e-4
        if ((np.linalg.norm(cross,axis=1)<tiny).any() or (np.linalg.norm(a-b,axis=1)<1e-4).any()
                or not np.isfinite(n).all() or
                (a*cross).sum()<=0):issues.append(label+' invalid normals, area or volume')
        lo,hi=p.min(0),p.max(0)
        limits.append((lo,hi));objects.append((group,name,p))
        profiles.setdefault(name,[]).append([lo,hi])
    def bounds(name):return np.array(profiles[name])
    if revision==4:
        from shapely.geometry import MultiPoint,Point
        clearance=float(min(v[0,2] for v in bounds('Herringbone grip'))-max(b[1][2] for b in profiles['Grip flute']))
        reach=[]
        for g,label,p in objects:
            if g.startswith('Seat ') and label=='T20 drive':
                center=(p.min(0)+p.max(0))/2
                for other,title,q in objects:
                    if g==other and title=='Compression gasket':
                        reach.append(Point(center[:2]).distance(MultiPoint(q[:,:2]).convex_hull))
        if clearance<55 or len(reach)!=4 or min(reach)<5:issues.append('Access failed')
        quads=sum(map(len,json.loads(str(np.load(file)['pairs']))))
        dims=np.ptp(np.vstack([p for g,label,p in objects]),axis=0)
        return dict(components=count,transferTriangles=tris,stripQuads=quads,planarTriangles=tris-2*quads,
                    handleClearanceMM=round(clearance,3),mountToGasketMM=round(min(reach),3),
                    dimensionsMM=np.round(dims,3).tolist(),errors=issues)
