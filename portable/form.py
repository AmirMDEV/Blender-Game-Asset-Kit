"""Scale a measured convex outline into a repeatable manufacturing section."""
import argparse
import hashlib
import json
import math
from pathlib import Path


def area(points):
    return sum(x*v-y*u for (x,y),(u,v) in zip(points,points[1:]+points[:1]))/2


def offset(points, gap):
    """Parallel inset with mitered corners, for a simple convex CCW outline."""
    def normal(a,b):
        x,y=b[0]-a[0],b[1]-a[1]
        length=math.hypot(x,y)
        if length<1e-6:
            raise ValueError('Repeated section vertex')
        return -y/length,x/length
    def validate(p):
        if len(p)<3 or not area(p)>1e-5:
            raise ValueError('Need a counterclockwise convex section')
        for i,a in enumerate(p):
            nx,ny=normal(a,p[(i+1)%len(p)])
            if any((x-a[0])*nx+(y-a[1])*ny < -1e-6 for x,y in p):
                raise ValueError('Concave or crossed section, reduce offset or divide the pressing')
    validate(points)
    out=[]
    for i,(x,y) in enumerate(points):
        a,b=normal(points[i-1],points[i]),normal(points[i],points[(i+1)%len(points)])
        den=1+a[0]*b[0]+a[1]*b[1]
        if den < .01:
            raise ValueError('Unsupported sharp miter')
        out.append((x+gap*(a[0]+b[0])/den,y+gap*(a[1]+b[1])/den))
    validate(out)
    for i,p in enumerate(out):
        q=out[i-1]
        if sum((p[k]-q[k])*(points[i][k]-points[i-1][k]) for k in (0,1))<=0:
            raise ValueError('Offset collapses an edge')
    return out


def compile_plan(ref):
    """Build a dimensioned section from normalized line / elliptical arc landmarks."""
    sources=ref['sources']
    if len(sources)<2 or len({s['url'] for s in sources})<2:
        raise ValueError('Two distinct references are required')
    for s in sources:
        if not s['url'].startswith(('https://','file:')) or not s['fact'].strip():
            raise ValueError('Identify each drawing or photo and the fact used')
    w,h=ref['sizeMM']
    x,y=ref['originMM']
    if not min(w,h)>0 or not all(math.isfinite(i) for i in (x,y,w,h)):
        raise ValueError('Supply physical extents and origin')
    path=[]
    for item in ref['outline']:
        if 'point' in item:
            path.append(item['point'])
        else:
            cx,cy,rx,ry,start,end,steps=item['arc']
            if type(steps)!=int or not 2<=steps<=128 or min(rx,ry)<=0:
                raise ValueError('Bad arc subdivision or radii')
            for i in range(steps+1):
                a=math.radians(start+(end-start)*i/steps)
                path.append([cx+rx*math.cos(a),cy+ry*math.sin(a)])
    if not 3<=len(path)<=512:
        raise ValueError('Expected 3 to 512 landmarks')
    for c in zip(*path):
        if not all(math.isfinite(q) for q in c) or abs(min(c))>1e-5 or abs(max(c)-1)>1e-5:
            raise ValueError('Normalized landmarks must span each dimension')
    marks=[(round(x+u*w,6),round(y+v*h,6)) for u,v in path]
    offset(marks,0)
    return dict(section=marks,areaMM2=round(area(marks),4),sources=sources,
                inputs=hashlib.sha256(json.dumps(ref,sort_keys=True,allow_nan=False).encode()).hexdigest())


def section(drawing):
    rules=json.loads(Path(drawing).read_text(encoding='utf-8-sig'))
    return compile_plan(rules['reference'])['section']


def press(name, path, stations, mat, axis='X', lod=2, closed=False):
    """Ordered (station_mm, inset_mm) pairs. Closed sweeps form a hollow bead."""
    import craft
    if axis not in ('X','Y','Z'):
        raise ValueError('Axis X, Y or Z required')
    def point(t,u,v):
        return {'X':(t,u,v),'Y':(u,t,v),'Z':(u,v,t)}[axis]
    if closed:
        if len(stations)<3 or abs(area(stations))<1e-6:
            raise ValueError('Supply a nonzero closed lip profile without repeating the first row')
    elif len(stations)<2 or any(a[0]>=b[0] for a,b in zip(stations,stations[1:])):
        raise ValueError('Use increasing axial positions')
    rings=[[point(t,u,v) for u,v in offset(path,d)] for t,d in stations]
    if not closed:
        return craft._rings(name,rings,mat,lod)
    n,m=len(path),len(rings)*len(path)
    faces=[]
    for i in range(m):
        j=i-i%n+(i+1)%n
        faces.append((i,j,(j+n)%m,(i+n)%m))
    return craft.solid(name,[p for row in rings for p in row],faces,mat,lod)


def measure(parts, ref):
    import numpy as np
    target=parts[ref['part']]
    shape=compile_plan(ref)
    axis='XYZ'.index(ref['axis'])
    i,j=[i for i in range(3) if i!=axis]
    angles=np.arange(128)*math.tau/128
    normal=np.array([np.cos(angles),np.sin(angles)])
    expected=(np.array(shape['section'])@normal).max(axis=0)
    actual=(target.used[:,[i,j]]@normal).max(axis=0)
    d=float(abs(actual-expected).max())
    limit=float(ref['toleranceMM'])
    if not math.isfinite(limit) or limit<=0:
        raise ValueError('A positive profile tolerance is required')
    return dict(inputSHA256=shape['inputs'],part=ref['part'],directions=len(angles),
                maxErrorMM=round(d,6),passed=d<=limit,limitMM=limit)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('drawing',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--blank',type=Path,help='Optional raw blank in a new Blender file')
    p.add_argument('--span',nargs=2,type=float,metavar=('START_MM','END_MM'))
    import sys
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else None)
    ref=json.loads(a.drawing.read_text(encoding='utf-8-sig'))['reference']
    plan=compile_plan(ref)
    if a.blank:
        if not a.span or 'bpy' not in sys.modules:
            p.error('Run in background Blender with --span START_MM END_MM')
        sys.path.insert(0,str(Path(__file__).parent))
        import craft
        craft.reset()
        mat=craft.finish('Design blank',(.34,.34,.34),0,.5,'plain')
        press(ref['part'],plan['section'],[(n,0) for n in a.span],mat,ref['axis'])
        craft.save(a.blank)
        plan['blankSpanMM']=a.span
    with a.output.open('x',encoding='utf8') as fp:
        json.dump(plan,fp,indent=2)
