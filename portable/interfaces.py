"""Geometric checks on a trusted Blender recipe. Coordinates in world millimetres."""
import numpy as np
import re
from mathutils import Vector
import bpy
import fit_probe
from mathutils.bvhtree import BVHTree


def hidden(parts,hero=None,access=None):
    """Find components with no visible face sample. Review only, not proof of burial."""
    names=[]
    vertices=[]
    faces=[]
    owners=[]
    for name,p in parts.items():
        if not len(p.tris) or bpy.data.objects[name].get('game_ink'):
            continue
        owners.extend([name]*len(p.tris))
        faces.extend((p.tris+len(vertices)).tolist())
        vertices.extend(p.points.tolist())
        names.append(name)
    tree=BVHTree.FromPolygons(vertices,faces,all_triangles=True)
    distance=2*float(np.ptp(vertices,axis=0).max())
    if access is not None:
        # Project a conservative driver clearance cylinder. A covered rim is
        # meaningful even when the centre of a screw is still visible.
        for name in names:
            ob=bpy.data.objects[name]
            if not ob.get('drive') or ob.get('axis') not in ('X','Y','Z'):
                continue
            p=parts[name]
            axis='XYZ'.index(ob['axis'])
            vec=Vector((0,0,0))
            vec[axis]=ob['direction']
            direction=(ob.matrix_world.to_3x3()@vec).normalized()
            if max(abs(i) for i in direction)<.999:continue
            k=int(np.argmax(np.abs(direction)))
            u,v=[j for j in range(3) if j!=k]
            origin=Vector((p.high+p.low)*.5)
            origin[k]=p.high[k] if direction[k]>0 else p.low[k]
            r=min(p.high[u]-p.low[u],p.high[v]-p.low[v])*.44
            hits={}
            for i in range(17):
                pt=origin+direction*.025
                if i:
                    pt[u]+=r*np.sin(i*np.pi/8)
                    pt[v]+=r*np.cos(i*np.pi/8)
                index=tree.ray_cast(pt,direction,max(3.,6*r))[2]
                if index is not None and owners[index]!=name:
                    other=owners[index]
                    hits[other]=hits.get(other,0)+1
            if hits:
                access.append(dict(fastener=name,by=max(hits,key=hits.get),rays=sum(hits.values())))
    if hero is not None:
        # Screen normal clearance is insufficient when a tall handle stands
        # beside a legend. Sample the glyph surface toward the hero lens.
        eye=Vector((-.45,-1,.37)).normalized()
        for name,p in parts.items():
            ob=bpy.data.objects[name]
            if not ob.get('game_ink') or not len(p.used) or ob.get('ink_direction','-Y')!='-Y':
                continue
            if int(np.argmin(p.high-p.low))!=1:
                continue
            points=p.used[np.linspace(0,len(p.used)-1,min(40,len(p.used))).astype(int)]
            blocked={}
            for point in points:
                index=tree.ray_cast(Vector(point)+eye*.03,eye,distance)[2]
                if index is not None:
                    other=owners[index]
                    blocked[other]=blocked.get(other,0)+1
            ratio=sum(blocked.values())/len(points)
            if ratio>=.10:
                hero.append(dict(label=name,occluded=round(ratio,2),by=max(blocked,key=blocked.get)))
    directions=[Vector(d).normalized() for d in
                [(0,-1,0),(0,1,0),(0,0,1),(0,0,-1),(1,0,0),(-1,0,0),
                 (-.32,-1,.37),(.33,1,.3),(.5,-1,-.31),(-.45,.92,-.36)]]
    missing=[]
    for name in names:
        p=parts[name]
        tri=p.points[p.tris]
        normals=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
        areas=np.linalg.norm(normals,axis=1)
        candidates=np.unique(np.r_[np.argsort(areas)[-12:],np.linspace(0,len(tri)-1,
                                  min(len(tri),16)).astype(int)])
        visible=False
        for i in candidates[::-1]:
            center=Vector(tri[i].mean(axis=0))
            for direction in directions:
                if direction.dot(Vector(normals[i]))<=0:
                    continue
                index=tree.ray_cast(center+direction*distance,-direction,distance*1.01)[2]
                if index is not None and owners[index]==name:
                    visible=True
                    break
            if visible:break
        if not visible:
            missing.append(name)
    return missing


def preserve_patterns(body,contacts,span,limit=8000):
    """Protect visible-size repeated structures supported by persistent geometry."""
    families={}
    kept=set()
    candidates={}
    for name,p in body.items():
        obj=bpy.data.objects[name]
        if obj.get('game_lod',2)==2:
            kept.add(name)
        elif obj.get('game_lod')==1 and not obj.get('allow_pattern_drop'):
            stem=re.sub(r'[.]\d{3}$','',name)
            stem=re.sub(r'\d+','#',stem)
            candidates.setdefault(stem,[]).append(name)
    supports={n:set() for n in body}
    for w in contacts['witnesses']:
        supports[w['a']].add(w['b'])
        supports[w['b']].add(w['a'])
    for stem,names in candidates.items():
        if len(names)<3:
            continue
        largest=[sorted((body[n].high-body[n].low)*150/span) for n in names]
        area=sum(a[2]*a[1] for a in largest)
        if area<14 or max(a[2] for a in largest)<1.2:
            continue
        # Budget the actual projected ring reduction. A repeated pattern
        # may cost several times less at 150 pixels than in the master.
        import adaptive
        cost=0
        state=dict(protected=[],spanUnits=span/1000.,pixels=150,limitPx=.4,parts=[])
        for n in names:
            obj=bpy.data.objects[n]
            original=obj.data
            coords=np.asarray([tuple(v.co) for v in original.vertices])
            proxy=adaptive.reduce_part(n,original,coords,obj.matrix_world,state)
            cost+=len(proxy.loop_triangles)
            if proxy!=original:
                bpy.data.meshes.remove(proxy)
        families[stem]=dict(names=names,triangles=cost,boxAreaPx=round(float(area),1))
    for key in sorted(families,key=lambda k:-families[k]['boxAreaPx']/max(1,families[k]['triangles'])):
        row=families[key]
        if row['triangles']>limit:
            row['status']='review budget'
        elif not all(supports[n]&kept for n in row['names']):
            row['status']='review host'
        else:
            for name in row['names']:
                bpy.data.objects[name]['game_lod']=2
                kept.add(name)
            limit-=row['triangles']
            row['status']='retained'
    return families


def inventory():
    parts,_,_=fit_probe.inventory()
    physical={k:v for k,v in parts.items() if not bpy.data.objects[k].get('game_ink')}
    return physical,fit_probe.contacts(physical)['groups']


def gaps(body,groups,tolerance,repair=False):
    """Closest sampled vertex to a face on the largest body, in mm."""
    def weight(g):
        a,b=fit_probe.bounds(body,g)
        return float(np.prod(b-a)),len(g)
    core=max(groups,key=weight)
    for group in groups:
        if group is core or (repair and any(bpy.data.objects[n].get('fixed_mount') for n in group)):
            continue
        best=tolerance
        match=None
        for name in group:
            a=body[name]
            for host in core:
                b=body[host]
                if np.any(a.low-b.high>best) or np.any(b.low-a.high>best):
                    continue
                for source,target,sign in ((a,b,1),(b,a,-1)):
                    mask=((source.used>=target.low-best)&(source.used<=target.high+best)).all(1)
                    for point in source.used[mask]:
                        pos,_,_,distance=target.tree.find_nearest(point,best)
                        if pos is not None and distance<best:
                            best=distance
                            match=(name,host,sign*(np.array(pos)-point))
        if match:
            yield (best,group,*match)


def seat(tolerance):
    """Seat small gaps only, with the largest physical component fixed.

    Translate each cluster rigidly along its shortest measured vertex/face vector.
    Don't bridge a large gap, infer a missing bracket or resize a part.
    """
    body,groups=inventory()
    log=[]
    for _ in range(len(groups)-1):
        options=list(gaps(body,groups,tolerance,repair=True))
        if not options:
            break
        # Batch separated clusters. Neighbouring sweeps wait for a fresh
        # inventory so a new seat can serve as their closer support.
        sweeps=[]
        for gap,cluster,name,host,move in sorted(options,key=lambda item:(item[0],item[1])):
            low,high=fit_probe.bounds(body,cluster)
            low+=np.minimum(0,move)
            high+=np.maximum(0,move)
            if any(np.all(low<=b+tolerance) and np.all(a<=high+tolerance) for a,b in sweeps):
                continue
            for n in cluster:
                ob=bpy.data.objects[n]
                if ob.parent or ob.constraints:
                    raise ValueError('Automatic seats require independent meshes')
                ob.location+=Vector(move)*.001
            sweeps.append((low,high))
            log.append(dict(part=name,host=host,cluster=cluster,mm=move.tolist(),gap=gap))
        bpy.context.view_layer.update()
        body,updated=inventory()
        if len(updated)>len(groups)-len(sweeps):
            raise ValueError('Failed to seat '+name)
        groups=updated
    return log


def labels(parts,adjustments=None):
    """Identify unsupported, hidden and reversed flat type by tracing its substrate."""
    physical=[p for n,p in parts.items() if not bpy.data.objects[n].get('game_ink')]
    low,high=fit_probe.bounds(parts,parts)
    reports=[]
    for name,p in parts.items():
        ob=bpy.data.objects[name]
        if not ob.get('game_ink') or not len(p.used):
            continue
        axis=int(np.argmin(p.high-p.low))
        if (p.high-p.low)[axis]>.02:
            continue
        center=(p.high+p.low)/2
        sign=1 if center[axis]>(low[axis]+high[axis])/2 else -1
        normal=np.eye(3)[axis]*sign
        # At most 32 deterministic witness points across the actual glyph vertices.
        points=p.used[np.linspace(0,len(p.used)-1,min(32,len(p.used))).astype(int)]
        props=[q for q in physical if all(p.high[j]>=q.low[j] and p.low[j]<=q.high[j]
                                        for j in range(3) if j!=axis)]
        gaps=[]
        for point in points:
            hits=[]
            for q in props:
                start=point+normal*((q.high[axis] if sign>0 else q.low[axis])-point[axis])*sign+normal
                hit=q.tree.ray_cast(start,-normal)[0]
                if hit is not None:
                    hits.append(float((center[axis]-hit[axis])*sign))
            gaps.append(min(hits,default=1e6))
        # Rigidly re-seat floating print only over an unbroken coplanar face.
        # Reject partial obstructions, deep offsets and curved substrates.
        if (adjustments is not None and not ob.parent and not ob.constraints and
                min(gaps)>.025 and max(gaps)<1.2 and max(gaps)-min(gaps)<.002):
            move=normal*(.009-float(np.mean(gaps)))
            ob.location+=Vector(move)*.001
            adjustments.append(dict(part=name,mm=move.tolist()))
            continue
        issues=[]
        if max(gaps)>.5:issues.append('unsupported')
        if min(gaps)<-.01:issues.append('buried or obstructed')
        if ob.get('ink_default_plane') and 'ink_direction' not in ob and axis==1:
            direction=ob.matrix_world.to_3x3()@Vector((0,-1,0))
            if direction[1]*sign<0:issues.append('check mirrored back type')
        if issues:
            reports.append(dict(name=name,issues=issues,minGap=round(min(gaps),3),maxGap=round(max(gaps),3)))
    return reports
