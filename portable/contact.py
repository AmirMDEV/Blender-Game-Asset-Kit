"""Local millimetres. Project named use events onto one visible face."""
import json
import math
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import craft as c
import instrument as ins

# Exposed linear RGB, final roughness, metal fraction, mask strength, noise/mm.
PRESETS={
    'chip': ((.28,.26,.23),.39,.91,.94,5.8),
    'brass': ((.52,.31,.09),.27,.96,.87,5.0),
    'polish': (None,.14,None,.79,1.2),
    'oil': (None,.24,None,.72,2.5),
    'dust': ((.16,.124,.081),.81,0.,.51,7.8),
    'grime': ((.025,.018,.011),.69,0.,.61,3.4),
    'scuff': (None,.62,None,.87,6.2),
}


def mark(obj, event, side, point, radii, cause, strength=None):
    """Cast from a signed axis. point gives the other two local coordinates in XYZ order."""
    if event not in PRESETS or side not in ('-X','+X','-Y','+Y','-Z','+Z'):
        raise ValueError('Unknown contact event or approach direction')
    if (not isinstance(cause,str) or not cause.strip() or len(point)!=2 or len(radii)!=3
            or not all(math.isfinite(v) for v in (*point,*radii)) or min(radii)<=0):
        raise ValueError('Supply a physical cause, two coordinates and three positive radii')
    if obj.type!='MESH' or len(obj.data.materials)!=1 or obj.modifiers:
        raise ValueError('Apply modifiers and use a single material on the contact receiver')
    mesh=obj.data
    axis='XYZ'.index(side[1])
    sign=1 if side[0]=='+' else -1
    vs=[v.co/c.MM for v in mesh.vertices]
    origin=list(point)
    origin.insert(axis,sign*(max(sign*v[axis] for v in vs)+1))
    ray=Vector((0.,0.,0.))
    ray[axis]=-sign
    target,normal,idx,_=BVHTree.FromPolygons(vs,[list(f.vertices) for f in mesh.polygons]).ray_cast(origin,ray)
    if idx is None or normal.dot(ray)>-.08:
        raise ValueError(f'{obj.name}: contact missed or grazed the surface')
    mat=mesh.materials[0]
    if mat.users>1:
        mat=mat.copy()
        mesh.materials[0]=mat
    color,rough,metal,power,noise=PRESETS[event]
    ins.wear(mat,tuple(target),radii,strength=power if strength is None else strength,
             exposed=color,rough=rough,metal=metal,frequency=noise)
    row=dict(event=event,cause=cause,side=side,localMM=list(target),radii=list(radii))
    obj['contacts']=json.dumps([*json.loads(obj.get('contacts','[]')),row])
    return tuple(target)
