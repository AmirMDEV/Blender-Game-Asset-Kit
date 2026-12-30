"""Compact operator controls. All dimensions and positions are millimetres; front is -Y."""
import math
import bpy

import craft
import press

MM = craft.MM


def _parts(before):
    return [obj for obj in bpy.context.scene.objects if obj.as_pointer() not in before]


def _turned(name, x, z, stations, mat, lod=2, segments=64, scallops=0, depth=0):
    """Closed radial profile along Y. Stations run from panel to operator (-Y)."""
    if len(stations) < 2 or segments < 24 or any(a[0] <= b[0] for a, b in zip(stations, stations[1:])):
        raise ValueError('Stations must run toward -Y and segments must be at least 24')
    if any(r <= 0 for y, r in stations) or not 0 <= depth < min(r for y, r in stations):
        raise ValueError('Radii must be positive and scallop depth must fit')
    rings=[]
    for y,r in stations:
        ring=[]
        for i in range(segments):
            a=2*math.pi*i/segments
            cut=depth*(.5+.5*math.cos(scallops*a)) if scallops else 0
            q=r-cut
            ring.append((x+q*math.sin(a),y,z+q*math.cos(a)))
        rings.append(ring)
    return craft._rings(name,rings,mat,lod,not scallops)


def _front(name, x, y, z, width, height, mat, lod=0, thickness=.42):
    """Small raised front-facing rectangle with bevel-like stepped shoulders."""
    if min(width,height) <= 0: raise ValueError('Face dimensions must be positive')
    if thickness<=0: raise ValueError('Face thickness must be positive')
    edge=min(.3,thickness*.2,width*.06,height*.06)
    r=min(1.8,min(width,height)*.16)
    sections=[(y-t,width-2*d,height-2*d,r-d,x,z)
              for t,d in [(thickness,edge),(thickness-edge,0),(edge,0),(0,edge)]]
    return press.loft(name,sections,mat,'Y',lod,corner_steps=3)


def _mark(name, points, y, mat, lod):
    """Closed thin inlay extruded from a front-plane polygon."""
    back=[(a,y+.014,c) for a,_,c in points]
    n=len(points)
    faces=[tuple(range(n)),tuple(reversed(range(n,2*n)))]
    faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    obj=craft.solid(name,points+back,faces,mat,lod,False)
    obj['game_ink']=True
    return obj


def selector(name, center, radius, height, metals, gasket, accent, ink,
             *, ticks=12, labels=None, unit=None, lod=2, segments=72):
    """Layered selector on a panel. center=(x,panel_y,z); exposed face points -Y.

    `metals` is (mount, grip, cap) material tuple. Optional labels are strings,
    evenly spaced clockwise from top; `unit` sits below the dial.
    """
    x, py, z = center
    before={obj.as_pointer() for obj in bpy.context.scene.objects}
    mount, grip, cap = metals
    if min(radius,height) <= 0 or ticks < 0 or segments < 32:
        raise ValueError('Selector dimensions, ticks or segment count are invalid')
    # The rear gasket penetrates the panel by .12 mm to make a reliable seat.
    _turned(name+' gasket',x,z,[(py+.12,radius*.94),(py-.48,radius*.94)],gasket,lod,segments)
    _turned(name+' returned bezel',x,z,[(py-.22,radius),(py-.38,radius),
        (py-.55,radius*.91),(py-.67,radius*.91),(py-.76,radius*.83)],mount,lod,segments)
    _turned(name+' grip core',x,z,[(py-.64,radius*.80),(py-height*.72,radius*.80),
        (py-height*.79,radius*.74)],grip,lod,segments)
    _turned(name+' reeded grip',x,z,[(py-.72,radius*.86),(py-height*.70,radius*.86)],
        grip,lod,segments,scallops=segments//3,depth=min(.32,radius*.045))
    _turned(name+' cap',x,z,[(py-height*.74,radius*.79),(py-height*.86,radius*.76),
        (py-height*.92,radius*.70),(py-height,radius*.68)],cap,lod,segments)
    _turned(name+' accent line',x,z,[(py-height*.77,radius*.875),
        (py-height*.81,radius*.875)],accent,lod,segments)
    face_y=py-height-.025
    # High contrast pointer is a tapered triangular index, seated on the cap.
    pts=[(x,face_y,z+radius*.31),(x-radius*.052,face_y,z+radius*.18),
         (x+radius*.052,face_y,z+radius*.18)]
    _mark(name+' pointer',pts,face_y,accent,lod)
    if ticks:
        for i in range(ticks):
            a=2*math.pi*i/ticks
            outer=radius*.62; inner=outer-(.38 if i%3 else .68)
            half=.12 if i%3 else .18
            _mark(name+' tick %02d'%i,[
                (x+inner*math.sin(a)-half*math.cos(a),face_y-.012,z+inner*math.cos(a)+half*math.sin(a)),
                (x+outer*math.sin(a)-half*math.cos(a),face_y-.012,z+outer*math.cos(a)+half*math.sin(a)),
                (x+outer*math.sin(a)+half*math.cos(a),face_y-.012,z+outer*math.cos(a)-half*math.sin(a)),
                (x+inner*math.sin(a)+half*math.cos(a),face_y-.012,z+inner*math.cos(a)-half*math.sin(a))],
                face_y-.012,ink,lod)
    if labels:
        for i,label in enumerate(labels):
            a=2*math.pi*i/len(labels)
            craft.ink(name+' marking '+str(i+1),str(label),x+radius*.51*math.sin(a),
                      face_y-.012,z+radius*.51*math.cos(a),max(1.2,radius*.085),ink,lod)
    if unit:
        craft.ink(name+' unit',str(unit),x,face_y-.012,z-radius*.25,
                  max(1.1,radius*.07),ink,lod)
    return _parts(before)


def push_key(name, center, size, materials, text, led=None, lod=2):
    """Layered rectangular push key. center=(x,panel_y,z); size=(width,height,depth)."""
    x,py,z=center; w,h,d=size
    before={obj.as_pointer() for obj in bpy.context.scene.objects}
    recess,body,highlight,letter=materials
    if min(w,h,d)<=0: raise ValueError('Push key size must be positive')
    _front(name+' recess',x,py+.12,z,w+1.4,h+1.4,recess,lod)
    _front(name+' key housing',x,py-.23,z,w+.65,h+.65,body,lod)
    if d<.55: raise ValueError('Key needs .55 mm for the shoulder and cap')
    face_depth=d-.40
    _front(name+' key highlight',x,py-.40,z,w,h,highlight,lod,face_depth)
    # Label is slightly proud of key face, centered in the visible panel.
    face_y=py-.40-face_depth-.02
    if text:
        size=min(.46*h,1.22*w/len(str(text)))
        craft.ink(name+' legend',str(text),x,face_y,z,size,letter,0)
    if led:
        rr=max(.55,min(w,h)*.055)
        _turned(name+' LED',x+w*.34,z-h*.31,
                [(face_y+.22,rr),(face_y+.08,rr*.9),(face_y,rr*.76)],led,lod,32)
    return _parts(before)


def nameplate(name, center, size, materials, title, spec=None, screws=False, lod=0):
    """Fitted inset name/spec plate. center=(x,panel_y,z), size=(w,h)."""
    x,py,z=center; w,h=size; bed,face,letter=materials
    before={obj.as_pointer() for obj in bpy.context.scene.objects}
    if min(w,h)<=0: raise ValueError('Plate size must be positive')
    _front(name+' inset bed',x,py+.12,z,w+1.2,h+1.2,bed,lod)
    _front(name+' plate',x,py-.22,z,w,h,face,lod)
    craft.ink(name+' title',str(title),x,py-.66,z+(h*.16 if spec else 0),max(1.5,h*.23),letter,lod)
    if spec:
        craft.ink(name+' specification',str(spec),x,py-.67,z-h*.22,max(1.2,h*.14),letter,lod)
    if screws:
        for sx in (x-w*.42,x+w*.42):
            for sz in (z-h*.36,z+h*.36):
                press.screw(name+' screw',(sx,py-.62,sz),min(.77,h*.1,w*.06),.28,
                            bed,'slot',0,20,.14,axis='Y',direction=-1)
    return _parts(before)
