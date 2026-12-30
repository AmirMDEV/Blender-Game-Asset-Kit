"""Optional millimetre-scale operations for nameplates and calibrated rotary controls."""
import math
from math import pi, sin, cos

import craft as c


def rear_badge(name, legend, text, x, z, width, height, inner, outer, radius,
               size, backing, ink):
    """Make a seated flat +Y pad and attach its legend to the same face."""
    pad=plaque(name,x,z,width,height,inner,outer,radius,backing,lod=2)
    label=rear_ink(legend,text,x,outer+.009,z,size,ink,lod=0)
    if any(abs(v.co.x/c.MM-x)>width/2-radius or abs(v.co.z/c.MM-z)>height/2
           for v in label.data.vertices):
        raise ValueError('Rear legend exceeds the safe printing area')
    return pad,label


def rear_ink(name,text,x,y,z,height,mat,lod=0):
    """Upright from +Y. Turning in the face plane would invert the type."""
    obj=c.ink(name,text,0,0,0,height,mat,lod)
    for v in obj.data.vertices:
        v.co.x=x*c.MM-v.co.x
        v.co.y=y*c.MM-v.co.y
        v.co.z+=z*c.MM
    obj.data.update()
    return obj


def end_ink(name,text,x,y,z,height,mat,lod=0,side=1,resolution=3):
    """Upright type on a flat end face along +X or -X."""
    if side not in (-1,1):
        raise ValueError('Choose +1 or -1 for the outward X normal')
    obj=c.ink(name,text,0,0,0,height,mat,lod,resolution=resolution)
    for v in obj.data.vertices:
        u,vdepth,w=v.co
        v.co=(x*c.MM-side*vdepth,y*c.MM+side*u,z*c.MM+w)
    obj.data.update()
    return obj


def rail_wear(obj, site, fraction, radii, **kwargs):
    """Interpolate a real longitudinal edge on a new craft.return_bend rail."""
    steps,sides=obj['return_steps'],obj['return_sides']
    sites={'lower-front':(steps+1,5/8), 'lower-back':(steps+1,3/8),
           'bottom':(steps+1,1/2), 'left-front':(0,3/4), 'left-back':(0,1/4),
           'right-front':(steps*2+2,3/4), 'right-back':(steps*2+2,1/4)}
    if not 0<=fraction<=1 or site not in sites or len(obj.data.vertices)!=(2*steps+4)*sides:
        raise ValueError('Choose a named edge on the original return bend and a fraction from 0 to 1')
    row,angle=sites[site]
    i=row*sides+round(sides*angle)%sides
    vertices=obj.data.vertices
    point=vertices[i].co.lerp(vertices[i+sides].co,fraction)/c.MM
    return wear_on(obj,point,radii,**kwargs)


def wear_on(obj, center, radii, *, max_miss=.5, **kwargs):
    """Anchor a wear mask to an unmodified single-finish mesh in its local mm."""
    from mathutils.bvhtree import BVHTree
    if obj.type!='MESH' or obj.modifiers or len(obj.data.materials)!=1:
        raise ValueError('Use one unmodified mesh with one finish')
    mesh=obj.data
    tree=BVHTree.FromPolygons([v.co/c.MM for v in mesh.vertices],
                              [list(p.vertices) for p in mesh.polygons])
    position,_,index,miss=tree.find_nearest(center)
    if index is None or miss>max_miss:
        raise ValueError(f'{obj.name} wear centre misses the surface by {miss} mm')
    wear(mesh.materials[0],tuple(position),radii,**kwargs)
    return tuple(position)


def wear(material, center, radii, *, strength=.65, exposed=(.30,.28,.25), rough=.39,
         metal=.82, frequency=3.5):
    """One irregular contact patch on a dedicated finish, in local millimetres."""
    if min(radii)<=0 or not 0 < strength <= 1:
        raise ValueError('Positive radii and a strength from 0 to 1 are required')
    tree=material.node_tree
    make,link=tree.nodes.new,tree.links.new
    bs=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
    def binary(op,a,b):
        n=make('ShaderNodeMath')
        n.operation=op
        for i,v in enumerate((a,b)):
            if isinstance(v,(int,float)):
                n.inputs[i].default_value=v
            else:
                link(v,n.inputs[i])
        return n.outputs[0]
    coord=make('ShaderNodeTexCoord').outputs['Object']
    delta=make('ShaderNodeVectorMath')
    delta.operation='SUBTRACT'
    delta.inputs[1].default_value=tuple(q*c.MM for q in center)
    link(coord,delta.inputs[0])
    scale=make('ShaderNodeVectorMath')
    scale.operation='DIVIDE'
    scale.inputs[1].default_value=tuple(q*c.MM for q in radii)
    link(delta.outputs[0],scale.inputs[0])
    dist=make('ShaderNodeVectorMath')
    dist.operation='LENGTH'
    link(scale.outputs[0],dist.inputs[0])
    noise=make('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value=frequency/c.MM
    noise.inputs['Detail'].default_value=3
    link(coord,noise.inputs['Vector'])
    threshold=binary('ADD',.43,binary('MULTIPLY',dist.outputs['Value'],.24))
    mask=binary('MULTIPLY',binary('SUBTRACT',noise.outputs['Fac'],threshold),12.)
    mask.node.use_clamp=True
    mask=binary('MULTIPLY',mask,strength)
    for parameter,target in [('Base Color',exposed),('Roughness',rough),('Metallic',metal)]:
        if target is None:
            continue
        socket=bs.inputs[parameter]
        mix=make('ShaderNodeMixRGB')
        link(mask,mix.inputs[0])
        if socket.is_linked:
            link(socket.links[0].from_socket,mix.inputs[1])
        elif parameter=='Base Color':
            mix.inputs[1].default_value=socket.default_value
        else:
            mix.inputs[1].default_value=(*([socket.default_value]*3),1)
        mix.inputs[2].default_value=(*target,1) if parameter=='Base Color' else (target,target,target,1)
        link(mix.outputs[0],socket)
    return material


def plaque(name, x, z, width, height, front, back, radius, mat, lod=2):
    """Solid rounded rectangle, XZ face. Front is the more negative Y."""
    if not (0 < radius < min(width,height)/2 and front < back):
        raise ValueError('Check the plaque extents')
    edge=min(.16, .38*(back-front),radius*.35)
    rings=[]
    for y,offset in ((front,edge),(front+edge*.3,edge*.3),(front+edge,0),(back,0)):
        ring=[]
        for sx,sz,angle in [(1,1,0),(-1,1,pi/2),(-1,-1,pi),(1,-1,3*pi/2)]:
            for i in range(7):
                theta=angle+pi*i/12
                ring.append((x+sx*(width/2-radius)+(radius-offset)*cos(theta),
                             y,z+sz*(height/2-radius)+(radius-offset)*sin(theta)))
        rings.append(ring)
    return c._rings(name,rings,mat,lod)


def rivet(name,x,y,z,radius,mat,lod=1):
    """Low domed head sitting on a flat front face."""
    rings=[]
    for height,k in ((.02,1),(-.12,1),(-.23,.91),(-.31,.76),(-.36,.42)):
        rings.append([(x+radius*k*cos(i*pi/14),y+radius*height,z+radius*k*sin(i*pi/14))
                      for i in range(28)])
    return c._rings(name,rings,mat,lod)


def scale(name, center, fixed_radius, moving_radius, zero_x, value, pitch,
          count, land, ink, *, mark_every=5, major_every=5, lod=0):
    """Index on existing horizontal fixed/moving lands. Return axial reading edge in mm.

    Fixed sleeve extends from zero_x through zero_x+value. A rotating land of
    length land begins at this reading edge. Angle zero points to negative Y.
    Does not create the underlying shaft. Use a separate grip interval.
    """
    if min(pitch,count,value) <= 0 or land < 4:
        raise ValueError('Positive setting, pitch, count and at least 4 mm of marking land required')
    edge=zero_x+value
    y,z=center
    def label(text,x,r,angle,h,title):
        return c.ink(name+' '+title+' '+text,text,x,y,z,h,ink,lod,radius=r,angle=angle)
    c.tick(name+' datum',zero_x-1.15,edge-.04,fixed_radius,center,0,.095,ink,1)
    for i in range(math.floor((value+.0001)/pitch)+1):
        d=i*pitch
        x=min(zero_x+d,edge-.065)
        major=abs(d/mark_every-round(d/mark_every))<1e-6
        integer=abs(d-round(d))<1e-6
        a,b=(.0,.43 if major else .29) if integer else (-.28,0.)
        c.band(f'{name} linear {i}',x,fixed_radius,center,a,b,.105 if major else .07,ink,lod)
        if major and x < edge-.85:
            label(f'{d:g}',x,fixed_radius,.62,1.88,'fixed')
    phase=(value/pitch)%1
    for i in range(count):
        angle=2*pi*(i/count-phase)
        major=i%major_every==0
        start=edge+.19
        stop=edge+land*(.49 if major else .285)
        c.tick(f'{name} rotary {i}',start,stop,moving_radius,center,angle,
               .112 if major else .07,ink,lod)
        if major:
            label(str(i),edge+land*.72,moving_radius,angle,min(1.85,land*.255),'rotary')
    return edge
