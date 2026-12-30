"""Turn an inert artist design into a new measured worn Blender master."""
import bpy
import json
import math
from mathutils import Vector, Euler
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import craft as c
import fit_probe
from math import sin,cos,pi


def point(axis,station,u,v):
    return {'X':(station,u,v),'Y':(u,station,v),'Z':(u,v,station)}[axis.upper()]


def outline(pairs):
    """Uncross a polygon in place without inventing or deleting control points."""
    p=[v for i,v in enumerate(pairs) if v!=pairs[i-1]]
    def turn(a,b,c):
        return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    for _ in range(len(p)**2):
        edited=False
        for i in range(len(p)):
            for j in range(i+2,len(p)):
                a,b=p[i],p[i+1]
                d,e=p[j],p[(j+1)%len(p)]
                if turn(a,b,d)*turn(a,b,e)<0 and turn(d,e,a)*turn(d,e,b)<0:
                    p[i+1:j+1]=reversed(p[i+1:j+1])
                    edited=True
                    break
            if edited:break
        if not edited:return p
    raise ValueError('Unresolved perimeter crossings')


def rail(name,mat,lod,offset,stations,exp):
    # Corner cutting prevents high curvature overshoot from uneven spline stations.
    points=[Vector(p) for p in stations]
    for _ in range(2):
        points=[points[0]]+[a.lerp(b,f) for a,b in zip(points,points[1:]) for f in (.25,.75)]+[points[-1]]
    def power(t):return math.copysign(abs(t)**(2/exp),t)
    rings=[]
    for i,p in enumerate(points):
        a=points[max(i-1,0)].xy
        b=points[min(i+1,len(points)-1)].xy
        u=(p.xy-a).normalized() if i else (b-p.xy).normalized()
        v=(b-p.xy).normalized() if i+1<len(points) else u
        direction=(u+v).normalized()
        width=p.z*.5
        if (v-u).length>1e-6:
            width=min(width,.72*min((b-p.xy).length,(p.xy-a).length)/(v-u).length)
        rings.append([(p.x-direction.y*width*power(cos(t)),offset+p.w*.5*power(sin(t)),
                       p.y+direction.x*width*power(cos(t))) for t in (k*pi/8 for k in range(16))])
    return c._rings(name,rings,mat,lod)


def form(name,mat,lod,op,*args):
    if op in ('turn','tube'):
        axis,ctr,stations,n=args
        if op=='turn' and stations[-1][0]==stations[0][0] and stations[-1][1]>0:
            op='tube'
        assert 3<=n<=128 and 2<=len(stations)<256
        if op=='tube' and stations[0]==stations[-1]:
            stations=stations[:-1]
        if op=='tube' and stations[0][1]==stations[-1][1]==0:
            # A hollow vessel with an integral floor returns to the axis.
            # Closing its two profiles with fans preserves both sides of the floor.
            op='turn'
        if op=='turn':
            if stations[-1][1]==0 and stations[-1][0]==stations[-2][0]:stations=stations[:-1]
            if stations[0][1]==0 and stations[0][0]==stations[1][0]:stations=stations[1:]
            # A real axial apex needs a triangle fan, never a zero-area ring.
            if stations[0][1]==0 or stations[-1][1]==0:
                flip=stations[-1][1]==0
                profile=list(reversed(stations)) if flip else stations
                tip=tuple(a+b for a,b in zip(ctr,point(axis,profile[0][0],0,0)))
                rows=[[tuple(a+b for a,b in zip(ctr,point(axis,t,r*cos(i*2*pi/n),r*sin(i*2*pi/n))))
                       for i in range(n)] for t,r in profile[1:]]
                faces=[(0,i+1,(i+1)%n+1) for i in range(n)]
                for j in range(len(rows)-1):
                    for i in range(n):
                        k=1+j*n+i
                        h=1+j*n+(i+1)%n
                        faces.append((k,h,h+n,k+n))
                faces.append(tuple(range(1+(len(rows)-1)*n,1+len(rows)*n)))
                return c.solid(name,[tip]+[q for row in rows for q in row],faces,mat,lod,smooth=n>8)
        rows=[]
        for t,r in stations:
            if r<=0:
                raise ValueError(name+' needs strictly positive radii')
            rows.append([tuple(a+b for a,b in zip(ctr,point(axis,t,r*cos(i*2*pi/n),r*sin(i*2*pi/n)))) for i in range(n)])
        if op=='turn':
            return c._rings(name,rows,mat,lod,smooth=n>8)
        faces=[]
        for i in range(len(rows)):
            k=i*n
            h=(i+1)%len(rows)*n
            for j in range(n):
                a=(j+1)%n
                faces.append((k+j,h+j,h+a,k+a))
        return c.solid(name,[p for row in rows for p in row],faces,mat,lod,smooth=n>8)
    if op=='ink':
        text,center,size=args
        return c.ink(name,text,*center,size,mat,lod=lod,resolution=7)
    if op=='rod':
        origin,end,r,n=args
        vec=Vector(end)-Vector(origin)
        length=vec.length
        rot=vec.to_track_quat('Z','Y').to_matrix()
        rr=min(r*.15,length*.1)
        rows=[[Vector(origin)+rot@Vector((radius*cos(i*2*pi/n),radius*sin(i*2*pi/n),z))
               for i in range(n)] for z,radius in [(0,r-rr),(rr,r),(length-rr,r),(length,r-rr)]]
        return c._rings(name,rows,mat,lod,smooth=n>8)
    if op=='bow':
        return rail(name,mat,lod,*args)
    if op=='box':
        if len(args[0])==6:args=(args[0][:3],args[0][3:],*args[1:])
        center,sizes,bevel,*rotation=args
        bevel=min(bevel,.42*min(sizes))
        x,y,z=[s/2 for s in sizes]
        rot=Euler([math.radians(v) for v in rotation[0]] if rotation else (0,0,0)).to_matrix()
        rows=[[Vector(center)+rot@Vector((u,v,h)) for u,v in ((-x,-y),(x,-y),(x,y),(-x,y))] for h in (-z,z)]
    elif op=='plate':
        axis,mid,thick,pairs,bevel=args
        # An XYZ centre is accepted as a depth datum. The 2D outline already
        # contains absolute in-plane coordinates, never translate it twice.
        if isinstance(mid,(tuple,list,Vector)):
            if len(mid)!=3:raise ValueError('Plate needs an axial coordinate or XYZ centre')
            mid=mid['XYZ'.index(axis.upper())]
        bevel=min(bevel,.42*thick)
        pairs=outline(pairs)
        rows=[[point(axis,t,u,v) for u,v in pairs] for t in [mid-thick/2,mid+thick/2]]
    else:
        raise ValueError('Unsupported operation '+op)
    obj=c._rings(name,rows,mat,lod,smooth=False)
    if bevel>0:
        bpy.context.view_layer.objects.active=obj
        initial=obj.data.copy()
        mod=obj.modifiers.new('Rolled edges','BEVEL')
        mod.width=bevel*c.MM
        mod.segments=3
        mod.limit_method='ANGLE'
        mod.angle_limit=math.radians(17)
        mod.use_clamp_overlap=True
        bpy.ops.object.modifier_apply(modifier=mod.name)
        obj.data.calc_loop_triangles()
        if any(tri.area<1e-15 for tri in obj.data.loop_triangles):
            rejected=obj.data
            obj.data=initial
            bpy.data.meshes.remove(rejected)
            obj['unsafeBevelOmitted']=True
            return obj
        bpy.data.meshes.remove(initial)
        for f in obj.data.polygons:
            f.use_smooth=len(f.vertices)<=4
        mod=obj.modifiers.new('Planar highlights','WEIGHTED_NORMAL')
        mod.keep_sharp=True
        bpy.ops.object.modifier_apply(modifier=mod.name)
    return obj


def seat(objects,spec):
    """Join free clusters by their smallest measured clearance. Limit motion and log it."""
    import numpy as np
    log=[]
    for attempt in range(len(objects)):
        parts,_,_=fit_probe.inventory()
        groups=fit_probe.contacts(parts)['groups']
        if len(groups)==1:break
        def weight(group):
            low,high=fit_probe.bounds(parts,group)
            return (np.prod(high-low),len(group))
        groups.sort(key=weight,reverse=True)
        best=None
        distance=min(40.,float(spec['size'])*.115)
        for i,big in enumerate(groups):
            for small in groups[i+1:]:
                for a in big:
                    for b in small:
                        l,r=parts[a],parts[b]
                        if np.any(l.low-r.high>distance) or np.any(r.low-l.high>distance):continue
                        for source,dest,sign in ((l,r,-1),(r,l,1)):
                            for pt in source.used:
                                res=dest.tree.find_nearest(pt,distance)
                                if res[0] is not None and res[3]<distance:
                                    distance=res[3]
                                    best=(small,sign*(np.asarray(res[0])-pt),a,b)
        if not best:break
        group,move,a,b=best
        if any(n in spec.get('locked',[]) for n in group):break
        shift=Vector(move)*c.MM
        for obj in objects:
            if obj.name not in group:continue
            for v in obj.data.vertices:v.co+=shift
            obj.data.update()
            for p in spec['contacts'].get(obj.name,[]):p[:3]=(np.array(p[:3])+move).tolist()
        log.append(dict(anchor=a,part=b,group=group,deltaMM=move.tolist()))
        bpy.context.view_layer.update()
    return log


def graduations(spec,mats,objects):
    # An uncalibrated game dial. No fabricated units or calibration claims.
    pointers=[p for p in spec['parts'] if 'pointer' in p[0].lower() or 'needle' in p[0].lower()]
    dials=[p for p in spec['parts'] if p[3]=='turn' and 'dial' in p[0].lower() and p[4]=='Y']
    if not pointers or not dials or spec.get('autoTicks',True) is False:return
    p=max(dials,key=lambda p:max(r for _,r in p[6]))
    radius=max(r for _,r in p[6])
    if radius<12:return
    x,y,z=p[5]
    y+=min(t for t,_ in p[6])-.018
    verts=[]
    faces=[]
    for i in range(51):
        t=math.radians(-135+i*5.4)
        w=radius*(.010 if i%5==0 else .0045)
        r0=radius*(.741 if i%5==0 else .821)
        start=len(verts)
        for depth in [y-.015,y+.015]:
            for r,u in [(r0,-w),(r0,w),(.906*radius,w),(.906*radius,-w)]:
                verts.append((x+r*sin(t)+u*cos(t),depth,z+r*cos(t)-u*sin(t)))
        faces.extend(tuple(start+k for k in row) for row in
            [(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    ob=c.solid('Graduations',verts,faces,mats[pointers[0][1]],2,smooth=False)
    ob['game_ink']=True
    objects.append(ob)


def build(folder,output,clean=False):
    spec=json.loads((folder/'Design.json').read_bytes())
    c.reset()
    mats={k:c.finish(k,v[:3],*v[3:]) for k,v in spec['materials'].items()}
    objects=[]
    for name,key,lod,operation,*args in spec['parts']:
        try:
            obj=form(name,mats[key],lod,operation,*args)
        except Exception as error:
            raise ValueError(name+' '+str(error)) from error
        if obj.name!=name:raise ValueError('Duplicate or truncated object '+name)
        objects.append(obj)
    graduations(spec,mats,objects)
    bpy.context.view_layer.update()
    import repair,runoff
    repaired=repair.apply(objects)
    movements=seat(objects,spec)
    bpy.context.view_layer.update()
    parts,scale,warnings=fit_probe.inventory()
    groups=fit_probe.contacts(parts)['groups']
    lo,hi=fit_probe.bounds(parts,parts)
    import identity
    metrics=dict(repair=repaired,movements=movements,groups=groups,sizeMM=(hi-lo).tolist(),geometry=identity.geometry(parts),
                 omittedBevels=[ob.name for ob in objects if ob.get('unsafeBevelOmitted')],
                 triangles=sum(p.report['triangles'] for p in parts.values()),warnings=warnings)
    if not clean:
        metrics['runoff']=runoff.apply(objects,seed=47,contacts=spec['contacts'])
    output.mkdir(exist_ok=True,parents=True)
    (output/'Build.json').write_text(json.dumps(metrics,indent=2,allow_nan=False),encoding='utf8')
    c.save(output/'Master.blend')


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    build(Path(args[0]),Path(args[1]),'--clean' in args)
