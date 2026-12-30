"""Material-aware, contact-led surface wear for craft meshes (dimensions in mm)."""
import json
from math import isfinite
import os

import craft
import foundry
from aging import Field


_PROCESSES = {
    # foundry process, dirt colour, polished roughness, scratch relief in mm
    'coated': ('coated', (.075, .052, .032), .245, .006),
    'metal': ('metal', (.055, .042, .027), .22, .003),
    'rubber': ('moulded', (.052, .043, .034), .33, .002),
    'plastic': ('moulded', (.055, .043, .031), .215, .002),
    'cast': ('cast', (.075, .053, .033), .35, .006),
}


def _sites(items):
    result = []
    for center, radius in items:
        if len(center) != 3 or not all(isfinite(v) for v in (*center, radius)) or radius <= 0:
            raise ValueError('contacts must be finite local XYZ points with positive mm radii')
        result.append((tuple(float(v) for v in center), float(radius)))
    return result[:4]


def _automatic_contacts(obj):
    """Infer four low, exposed bounding corners; the radius follows object size."""
    bounds = [tuple(v.co) for v in obj.data.vertices]
    lo = tuple(min(v[i] for v in bounds) / craft.MM for i in range(3))
    hi = tuple(max(v[i] for v in bounds) / craft.MM for i in range(3))
    span = [max(hi[i] - lo[i], .2) for i in range(3)]
    radius = max(.8, min(18., sorted(span)[1] * .13))
    # Box corners can miss the entire surface on a turning or a taper.
    from mathutils import Vector
    vertices=[v.co/craft.MM for v in obj.data.vertices]
    sites=[]
    for x,y,h in ((.075,0,.095),(.915,0,.046),(.033,1,.078),(.949,1,.185)):
        aim=Vector((lo[0]+x*span[0],lo[1]+y*span[1],lo[2]+h*span[2]))
        found=min(vertices,key=lambda v:(v-aim).length_squared)
        if all((found-Vector(a)).length>radius*.8 for a,_ in sites):
            sites.append((tuple(found),radius))
    return sites


def exposed(obj, process='coated', *, face='-Y', sites=None, **kwargs):
    """Pick reachable points by casting from outside a local face.

    Coordinates run from zero to one inside the bounding rectangle. A miss
    through an aperture stays a miss. Never stamp its empty centre.
    """
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    if isinstance(obj,str):
        import bpy
        obj=bpy.context.scene.objects[obj]
    if face not in ('+X','-X','+Y','-Y','+Z','-Z'):
        raise ValueError('Expected signed local axis')
    axis='XYZ'.index(face[1])
    a,b=[i for i in range(3) if i!=axis]
    points=[v.co/craft.MM for v in obj.data.vertices]
    low=Vector(tuple(min(p[i] for p in points) for i in range(3)))
    high=Vector(tuple(max(p[i] for p in points) for i in range(3)))
    span=high-low
    tree=BVHTree.FromPolygons(points,[tuple(f.vertices) for f in obj.data.polygons])
    normal=Vector((0.,0.,0.))
    normal[axis]=1 if face[0]=='+' else -1
    if sites is None:
        r=min(18.,max(.6,min(span[a],span[b])*.092))
        sites=[(.15,.055,r),(.94,.132,r*.91),(.021,.46,r*.69)]
    contacts=[]
    for x,y,radius in sites:
        if not (0<=x<=1 and 0<=y<=1 and radius>0):
            raise ValueError('Use normalized coordinates and positive radii in mm')
        origin=(low+high)*.5+normal*(1.+span[axis])
        origin[a]=low[a]+x*span[a]
        origin[b]=low[b]+y*span[b]
        hit=tree.ray_cast(origin,-normal)[0]
        if hit is not None:
            contacts.append((tuple(hit),radius))
    if not contacts:
        raise ValueError(f'{obj.name}: choose sites on a solid part of {face}')
    return auto(obj,process,contacts=contacts,**kwargs)


def track(obj, process='coated', *, face='-Y', start, end, radius, **kwargs):
    """Follow one continuous hand path on a solid face. Radius is in mm."""
    if len(start)!=2 or len(end)!=2 or start==end or not isfinite(radius) or radius<=0:
        raise ValueError('Use distinct start and end pairs and a positive radius')
    if face not in ('+X','-X','+Y','-Y','+Z','-Z'):
        raise ValueError('Expected signed local axis')
    axes=[c for c in 'XYZ' if c!=face[1]]
    if isinstance(obj,str):
        import bpy
        obj=bpy.context.scene.objects[obj]
    travel=[abs(a-b)*obj.dimensions['XYZ'.index(axis)] for a,b,axis in zip(start,end,axes)]
    kwargs.setdefault('direction',axes[travel.index(max(travel))])
    sites=[(*(a+(b-a)*t for a,b in zip(start,end)),radius*size)
           for t,size in [(0.,.72),(.28,1.),(.68,.92),(1.,.62)]]
    return exposed(obj,process,face=face,sites=sites,trail=True,floor_wear=False,**kwargs)


def _contact_finish(mat, contacts, protected, process, intensity, direction, trail=False):
    f = Field(mat)
    op = f.op
    distance = None
    for center, radius in contacts:
        # Ellipsoids follow the object's proportion, while their vertical reach
        # stays compact so the marks read as handling rather than a full coat.
        radii = (radius, radius, max(radius * .62, .5))
        d = f.distance(center, radii)
        distance = d if distance is None else op('MINIMUM', distance, d)
    if distance is None:
        return
    if trail:
        # Project onto each short segment. A slight lateral wobble breaks up
        # straight boundaries without moving the mark onto another component.
        from mathutils import Vector
        for (first,r1),(last,r2) in zip(contacts,contacts[1:]):
            a=Vector(first)*craft.MM
            v=Vector(last)*craft.MM-a
            if v.length_squared<1e-15:
                continue
            rel=foundry._vector(f,'SUBTRACT',f.p,a)
            t=foundry._vector(f,'DOT_PRODUCT',rel,v/v.length_squared)
            t=foundry._clamp(op('ADD',t,0.))
            target=foundry._vector(f,'MULTIPLY',t,v)
            gap=foundry._vector(f,'DISTANCE',rel,target)
            d=op('DIVIDE',gap,.5*(r1+r2)*craft.MM)
            distance=op('MINIMUM',distance,d)
    distance=op('ADD',distance,op('MULTIPLY',f.noise(.21),.96))
    allow = None
    for center, radius in protected:
        d = f.distance(center, (radius, radius, radius))
        m = op('MULTIPLY', op('SUBTRACT', d, .82), 6.)
        m.node.use_clamp = True
        allow = m if allow is None else op('MULTIPLY', allow, m)
    # Leave a discontinuous deposit near the actual contact.
    patina=op('ADD',op('MULTIPLY',f.noise(.36),3.1),op('MULTIPLY',f.noise(2.8),2.7))
    trace=op('SUBTRACT',op('ADD',patina,.49),distance)
    trace=op('MULTIPLY',trace,5.*intensity)
    trace.node.use_clamp=True
    if allow is not None:
        trace=op('MULTIPLY',trace,allow)
    # Dust in a crease and a finger-wiped track have different responses.
    tint=.05 if trail else (.16 if process in ('plastic','rubber') else .22)
    f.coat(op('MULTIPLY',trace,tint),(.135,.10,.072),.62,.0)
    f.height(trace,.023,.38)
    # Fractured broad halo, with the highest concentration near the contact centre.
    breakup = op('ADD', op('MULTIPLY', f.noise(.65), .13), op('MULTIPLY', f.noise(3.7), .065))
    halo = op('SUBTRACT', op('ADD', 1.52, breakup), distance)
    halo = op('MULTIPLY', halo, .72 * intensity)
    halo.node.use_clamp = True
    if allow is not None:
        halo = op('MULTIPLY', halo, allow)
    dirty = op('MULTIPLY',halo,.02 if trail else .085)
    f.coat(dirty, _PROCESSES[process][1], .68, 0.)

    # Broad thumb/handling polish blends the existing substrate response.
    polish = op('SUBTRACT', op('ADD', .9, breakup), distance)
    polish = op('MULTIPLY', polish, 2.6 * intensity)
    polish.node.use_clamp = True
    if allow is not None:
        polish = op('MULTIPLY', polish, allow)
    # Keep manufacturing variation visible through the polished contact.
    # Vary the pressure across the footprint instead of flattening roughness.
    pressure=op('ADD',.74,op('MULTIPLY',f.noise(.56),1.6))
    pressure.node.use_clamp=True
    f.coat(op('MULTIPLY',pressure,polish), None, _PROCESSES[process][2], None)

    # Sparse, directional fine scores: stretched noise creates broken lines;
    # contact gating keeps the scratches off sheltered faces.
    coords = f.make('ShaderNodeTexCoord').outputs['Object']
    mapping = f.make('ShaderNodeVectorMath')
    mapping.operation = 'MULTIPLY'
    # Coarser than brush grain so a few scores survive close atlas sampling.
    axes = {'X': (.17, 3.4, 3.4), 'Y': (3.4, .17, 3.4), 'Z': (3.4, 3.4, .17)}
    mapping.inputs[1].default_value = tuple(v / craft.MM for v in axes[direction])
    f.link(coords, mapping.inputs[0])
    grain = f.make('ShaderNodeTexNoise')
    grain.inputs['Scale'].default_value = 1.
    grain.inputs['Detail'].default_value = 2.1
    grain.inputs['Roughness'].default_value = .72
    f.link(mapping.outputs['Vector'], grain.inputs['Vector'])
    threshold = op('SUBTRACT', grain.outputs['Fac'], .67)
    scratch = op('MULTIPLY', threshold, 25. * intensity)
    scratch = op('MULTIPLY', scratch, polish)
    scratch.node.use_clamp = True
    if process in ('coated', 'metal', 'cast'):
        # Substrate-dependent glint: painted coating can reveal steel; metal and
        # cast surfaces only shift roughness/colour, never acquire fake bare metal.
        if process == 'coated':
            f.coat(scratch, (.34, .29, .23), .32, .82)
        else:
            f.coat(scratch, None, .24, None)
    else:
        f.coat(scratch, None, .48, None)
    f.height(scratch, _PROCESSES[process][3], .33, True)
    # Wider, interrupted rubs survive ordinary viewing distances. They follow
    # the declared movement and stay inside the protected contact mask.
    sweep=f.make('ShaderNodeTexNoise')
    sweep.inputs['Scale'].default_value=.218
    sweep.inputs['Detail'].default_value=2.5
    f.link(mapping.outputs['Vector'],sweep.inputs['Vector'])
    drag=op('MULTIPLY',op('SUBTRACT',sweep.outputs['Fac'],.586),11.)
    drag.node.use_clamp=True
    burnish=op('MULTIPLY',drag,polish)
    if process=='coated':
        f.coat(op('MULTIPLY',burnish,.54),(.27,.242,.19),.33,.61)
    elif process in ('rubber','plastic'):
        f.coat(op('MULTIPLY',burnish,.34),(.19,.156,.12),.41,0.)
    else:
        f.coat(burnish,None,.155,None)
    f.height(burnish,.021,.43,True)


def _sill(obj,process,amount,protected):
    """Break up lower-edge grime and rubbed through paint at real support edges."""
    if process=='metal':
        return
    height=[v.co.z/craft.MM for v in obj.data.vertices]
    span=max(height)-min(height)
    if span<20:
        return
    f=Field(obj.active_material)
    op=f.op
    xyz=f.make('ShaderNodeSeparateXYZ')
    f.link(f.p,xyz.inputs['Vector'])
    z=op('SUBTRACT',op('MULTIPLY',xyz.outputs['Z'],1000.),min(height))
    height_mm=min(17.,span*.118)
    grad=op('DIVIDE',z,height_mm)
    def ramp(a,threshold,slope):
        node=op('MULTIPLY',op('SUBTRACT',a,threshold),slope)
        node.node.use_clamp=True
        return node
    # Three physical scales distinguish the irregular tide line, patches of
    # compacted dirt and a thin core of harder abrasion on the lowest edges.
    broad=op('ADD',op('MULTIPLY',f.noise(.064),2.42),op('MULTIPLY',f.noise(.37),1.46))
    spot=op('SUBTRACT',op('ADD',broad,.52),grad)
    fine=op('MULTIPLY',f.noise(2.25),2.9)
    mottled=op('ADD',spot,fine)
    keep=1.
    for center,radius in protected:
        keep=op('MULTIPLY',keep,ramp(f.distance(center,(radius,)*3),.82,6.))
    factor=op('MULTIPLY',keep,min(amount,.72))
    stain=op('MULTIPLY',ramp(spot,-.24,1.38),factor)
    dirt=op('MULTIPLY',ramp(mottled,.51,3.65),factor)
    f.coat(op('MULTIPLY',stain,.54),(.026,.019,.011),.63,0.)
    f.coat(op('MULTIPLY',dirt,.8),(.18,.131,.084),.75,0.)
    f.height(dirt,.075,.55)
    if process=='coated':
        rub=ramp(op('SUBTRACT',mottled,op('MULTIPLY',grad,1.9)),.99,6.)
        core=op('MULTIPLY',rub,factor)
        f.coat(core,(.33,.29,.23),.39,.82)
        f.height(core,.095,.65,True)


def auto(obj, process='coated', *, contacts=None, protected=(), seed=7,
         intensity=.72, direction='X', floor_wear=None, trail=False):
    """Apply physically plausible finish and localized handling to a craft mesh.

    Process is coated, metal, rubber, plastic or cast. Contacts and protected
    are ``[((x,y,z), radius), ...]`` in object-local millimetres. With no explicit
    contacts, four restrained sites are inferred near the bottom bounding corners.
    Direction is the long axis of brushing/scratching. Returns placement evidence.
    """
    if process not in _PROCESSES:
        raise ValueError('process must be coated, metal, rubber, plastic or cast')
    if direction not in ('X', 'Y', 'Z') or type(seed) is not int:
        raise ValueError('direction must be X, Y or Z and seed must be an integer')
    if not isfinite(intensity) or not 0 <= intensity <= 1.5:
        raise ValueError('intensity must be finite and between 0 and 1.5')
    if isinstance(obj,str):
        import bpy
        obj=bpy.context.scene.objects[obj]
    if obj.type != 'MESH' or not obj.active_material:
        raise ValueError('patina needs a mesh with one active craft material')
    contacts = _sites(_automatic_contacts(obj) if contacts is None else contacts)
    # Contact centres should touch the finished skin. A rough point drawn
    # slightly inside the casting is projected to its actual local surface.
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    tree=BVHTree.FromPolygons([v.co/craft.MM for v in obj.data.vertices],
                              [tuple(p.vertices) for p in obj.data.polygons])
    resolved=[]
    missed=[]
    from random import Random
    from zlib import crc32
    # A shared seed across a row of controls must not stamp the same wear map.
    seed=crc32(obj.name.encode('utf8'),seed)
    rng=Random(seed)
    for i,(point,radius) in enumerate(contacts):
        hit,_,_,_=tree.find_nearest(Vector(point),radius)
        if hit is None:
            missed.append(point)
        # Vary the size of repeated contacts, keeping the requested centre.
        # Do not invent a handprint away from the actual load-bearing surface.
        if i:
            radius*=rng.uniform(.57,.94)
        resolved.append((tuple(hit) if hit is not None else point,radius))
    contacts=resolved
    if trail and (len(contacts)!=4 or missed):
        raise ValueError('Track crosses a void. Use four solid sites on one face.')
    protected = _sites(protected)
    core = _PROCESSES[process][0]
    report = foundry.finish(obj, process=core, seed=seed, contacts=contacts,
                            protected=protected, used=True, strength=intensity, refined=True, direction=direction)
    mat = obj.active_material
    if intensity and os.getenv('PROP_CLEAN') != '1':
        _contact_finish(mat, contacts, protected, process, intensity, direction,trail)
        if floor_wear is True or (floor_wear is None and process in ('coated','cast','rubber')
                                   and contacts):
            _sill(obj,process,intensity,protected)
    report.update(api='patina.auto', contacts=len(contacts), sites=contacts, missed=missed, direction=direction,
                  intensity=float(intensity), trail=trail,nodes=len(mat.node_tree.nodes))
    obj['patina_report'] = json.dumps(report, sort_keys=True, separators=(',', ':'))
    return report
