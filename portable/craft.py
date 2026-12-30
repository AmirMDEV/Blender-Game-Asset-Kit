"""Small manufacturing operations for Blender. Pass dimensions in millimetres."""
import math
from math import pi, cos, sin
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector

MM = .001


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = 'METRIC'
    bpy.context.scene.unit_settings.scale_length = 1


def finish(name, color, metal, rough, grain='fine', variation=.09, relief=.006):
    """Linear RGB. Physical noise coordinates follow local object axes. Relief in mm."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.diffuse_color = (*color,1)
    tree = mat.node_tree
    bs = tree.nodes.get('Principled BSDF')
    bs.inputs['Metallic'].default_value = metal
    bs.inputs['Roughness'].default_value = rough
    bs.inputs['Base Color'].default_value = (*color,1)
    if grain == 'plain':
        return mat
    make,link = tree.nodes.new,tree.links.new
    tc = make('ShaderNodeTexCoord')
    tc.location=(-1100,0)
    def noise(x,y,z,dy):
        mapping=make('ShaderNodeVectorMath')
        mapping.operation='MULTIPLY'
        mapping.inputs[1].default_value=(1000*x,1000*y,1000*z)
        mapping.location=(-870,dy)
        link(tc.outputs['Object'],mapping.inputs[0])
        node=make('ShaderNodeTexNoise')
        node.location=(-650,dy)
        node.inputs['Scale'].default_value=1
        node.inputs['Detail'].default_value=2.5
        node.inputs['Roughness'].default_value=.62
        link(mapping.outputs[0],node.inputs['Vector'])
        return node.outputs['Fac']
    pitches={'fine':(6,6,6),'cast':(2.8,2.8,2.8),'turned':(13,.25,.25),
             'brushed':(.16,11,11),'rubber':(9,9,9)}
    fine=noise(*pitches[grain],-170)
    large=noise(.28,.28,.28,220)
    together=make('ShaderNodeMixRGB')
    together.inputs[0].default_value=.55
    together.location=(-405,130)
    link(fine,together.inputs[1])
    link(large,together.inputs[2])
    r=make('ShaderNodeMapRange')
    r.location=(-180,180)
    r.inputs['From Min'].default_value=.23
    r.inputs['From Max'].default_value=.77
    r.inputs['To Min'].default_value=max(.035,rough-variation)
    r.inputs['To Max'].default_value=min(1.,rough+variation)
    link(together.outputs[0],r.inputs['Value'])
    link(r.outputs[0],bs.inputs['Roughness'])
    bump=make('ShaderNodeBump')
    bump.location=(-180,-170)
    bump.inputs['Strength'].default_value=.39
    bump.inputs['Distance'].default_value=relief*MM
    link(fine,bump.inputs['Height'])
    link(bump.outputs['Normal'],bs.inputs['Normal'])
    return mat


def solid(name, vertices, faces, material, lod=2, smooth=True):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata([tuple(u*MM for u in v) for v in vertices],[],faces)
    mesh.validate()
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    for face in bm.faces:
        face.smooth=smooth and len(face.verts)<=4
    for edge in bm.edges:
        if edge.is_manifold and edge.calc_face_angle()>math.radians(43):
            edge.smooth=False
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    mesh.materials.append(material)
    obj=bpy.data.objects.new(name,mesh)
    obj['game_lod']=lod
    bpy.context.collection.objects.link(obj)
    return obj


def _rings(name, rings, material, lod, smooth=True):
    n=len(rings[0])
    if len(rings)<2 or any(len(r)!=n for r in rings):
        raise ValueError('Expected two or more rings of the same size')
    faces=[tuple(reversed(range(n)))]
    for row in range(len(rings)-1):
        for i in range(n):
            j=(i+1)%n
            a=row*n
            faces.append((a+i,a+j,a+n+j,a+n+i))
    faces.append(tuple(range(n*(len(rings)-1),len(rings)*n)))
    return solid(name,[v for r in rings for v in r],faces,material,lod,smooth)


def lathe(name, profile, center, mat, lod=2, segments=64):
    """Turn a closed axial part around +X. profile is ordered (x,radius), center is (y,z)."""
    y,z=center
    # A repeated end station at r=0 denotes the cap centre in a CAD section.
    # _rings already closes it. Drop only redundant endpoints, never a cone tip.
    if len(profile)>2 and profile[0][1]==0 and profile[0][0]==profile[1][0]:
        profile=profile[1:]
    if len(profile)>2 and profile[-1][1]==0 and profile[-1][0]==profile[-2][0]:
        profile=profile[:-1]
    if len(profile)<2 or profile[-1][0]<=profile[0][0]:
        raise ValueError('A turned solid needs positive length')
    if any(r<=0 for x,r in profile) or any(a>=b for a,b in zip(profile,profile[1:]) if a[0]!=b[0]):
        raise ValueError('Order lathe sections by increasing X with positive radii')
    rings=[[(x,y-r*cos(i*2*pi/segments),z+r*sin(i*2*pi/segments))
            for i in range(segments)] for x,r in profile]
    return _rings(name,rings,mat,lod)


def bow(name, stations, mat, lod=2, steps=5, sides=16, exponent=3.8):
    """Smooth forged rail in XZ. Stations contain x,z,full in-plane width,full depth."""
    pts=[Vector(p) for p in stations]
    if len(pts)<3 or min(min(p[2],p[3]) for p in pts)<=0:
        raise ValueError('Supply at least three positive cross sections')
    points=[]
    for i in range(len(pts)-1):
        a,b,c,d=pts[max(0,i-1)],pts[i],pts[i+1],pts[min(len(pts)-1,i+2)]
        for k in range(steps):
            t=k/steps
            points.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t))
    points.append(pts[-1])
    def power(x):
        return math.copysign(abs(x)**(2/exponent),x)
    rings=[]
    for i,(x,z,w,h) in enumerate(points):
        v=points[min(i+1,len(points)-1)]-points[max(0,i-1)]
        mag=math.hypot(v.x,v.y)
        if mag<1e-7 or min(w,h)<=0:
            raise ValueError('Folded or pinched rail')
        nx,nz=-v.y/mag,v.x/mag
        rings.append([(x+nx*w*.5*power(cos(2*pi*j/sides)),h*.5*power(sin(2*pi*j/sides)),
                       z+nz*w*.5*power(cos(2*pi*j/sides))) for j in range(sides)])
    return _rings(name,rings,mat,lod)


def return_bend(name, left, right, top, base, radius, end, bridge, mat,
                lod=2, steps=20, sides=24, exponent=3.3):
    """Continuous U section with tangent quarter circles and a straight land.

    End and bridge are (full width in the bend plane, full depth through Y).
    """
    if (right-left<=2*radius or top-base<=radius or min(*end,*bridge)<=0
            or max(end[0],bridge[0])>=2*radius or steps<4 or sides<8 or exponent<2):
        raise ValueError('Leave a straight land and a positive inside bend radius')
    rings=[]
    def add(x,z,nx,nz,k):
        t=k*k*(3-2*k)
        a,b=[(u+(v-u)*t)/2 for u,v in zip(end,bridge)]
        def p(q):
            return math.copysign(abs(q)**(2/exponent),q)
        rings.append([(x+a*nx*p(cos(j*2*pi/sides)),b*p(sin(j*2*pi/sides)),
                       z+a*nz*p(cos(j*2*pi/sides))) for j in range(sides)])
    add(left,top,1,0,0)
    for side in (-1,1):
        cx=left+radius if side==-1 else right-radius
        for i in range(steps+1):
            k=i/steps if side==-1 else 1-i/steps
            nx,nz=-side*cos(k*pi/2),sin(k*pi/2)
            add(cx-radius*nx,base+radius*(1-nz),nx,nz,k)
    add(right,top,-1,0,0)
    obj=_rings(name,rings,mat,lod)
    obj['return_steps']=steps
    obj['return_sides']=sides
    return obj


def knurl(name, left, right, radius, center, mat, teeth=48, rows=6, depth=.19, lod=1):
    """Diamond-patterned solid grip. This part occupies the whole axial interval."""
    y,z=center
    rings=[]
    if not (0<depth<radius and left<right and teeth>=8 and rows>=1):
        raise ValueError('Give the grip a positive span, depth and pattern count')
    n=teeth*2
    for j in range(2*rows+1):
        ring=[]
        for i in range(n):
            angle=i*2*pi/n
            # Alternating peaks on a diamond lattice. Each valley-to-valley
            # diagonal is explicit so triangulation cannot join adjacent peaks.
            r=radius-depth if (i+j)%2 else radius
            if j in (0,rows*2):
                r=radius-depth
            ring.append((left+(right-left)*j/(2*rows),y-r*cos(angle),z+r*sin(angle)))
        rings.append(ring)
    faces=[tuple(reversed(range(n)))]
    for j in range(rows*2):
        for i in range(n):
            a=j*n+i
            b=j*n+(i+1)%n
            faces.extend([(a,b,a+n),(b,b+n,a+n)] if (i+j)%2==0
                         else [(a,b,b+n),(a,b+n,a+n)])
    faces.append(tuple(range(rows*2*n,(rows*2+1)*n)))
    obj=solid(name,[v for ring in rings for v in ring],faces,mat,lod,False)
    obj['relief_mm']=float(depth)
    obj['pattern']='diamond'
    return obj


def print_resolution(height,requested):
    """Scale curved type by its estimated height in the 1280 px studio."""
    span=globals().get('product_span_mm')
    if not span:
        return requested
    pixels=abs(height)*.7*1100/span
    floor=6 if pixels>=54 else 5 if pixels>=32 else 4 if pixels>=19 else 3 if pixels>=12 else 2
    return max(requested,floor)


def ink(name, text, x, y, z, height, mat, lod=0, radius=None, angle=0., rotate=0., resolution=3):
    """Centred text on a front plane or wrapped round a horizontal shaft. Angles in radians."""
    font=bpy.data.curves.new(name,'FONT')
    font.body=text
    font.align_x='CENTER'
    font.align_y='CENTER'
    font.size=height*MM
    font.extrude=.007*MM
    font.resolution_u=print_resolution(height,resolution)
    obj=bpy.data.objects.new(name,font)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.update()
    mesh=bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(obj,do_unlink=True)
    # Font conversion leaves cap and wall vertices separate. Weld coincident
    # points, then limit chord length so wrapped strokes stay above the sleeve.
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-8)
    if radius is not None:
        max_span=math.sqrt(8*radius*.005)*MM
        for _ in range(5):
            edges=[e for e in bm.edges if abs(e.verts[0].co.y-e.verts[1].co.y)>max_span]
            if not edges:
                break
            bmesh.ops.subdivide_edges(bm,edges=edges,cuts=1,use_grid_fill=True)
    bm.to_mesh(mesh)
    bm.free()
    for point in mesh.vertices:
        a,b,c=point.co/MM
        u,v=cos(rotate)*a-sin(rotate)*b,sin(rotate)*a+cos(rotate)*b
        if radius is None:
            position=(x+u,y-c,z+v)
        else:
            t=angle+v/radius
            r=radius+.009+c
            position=(x+u,y-r*cos(t),z+r*sin(t))
        point.co=Vector(position)*MM
    mesh.update()
    mesh.materials.append(mat)
    obj=bpy.data.objects.new(name,mesh)
    obj['game_lod']=lod
    if radius is None:
        obj['game_ink']=True
        obj['ink_default_plane']=True
    bpy.context.collection.objects.link(obj)
    return obj


def label(name, text, center, height, mat, face='-Y', lod=0, resolution=2):
    """Centre type on a measured face. Positive height points up or toward +Y on top."""
    axes={'-Y':((1,0,0),(0,0,1)), '+Y':((-1,0,0),(0,0,1)),
          '+X':((0,1,0),(0,0,1)), '-X':((0,-1,0),(0,0,1)),
          '+Z':((1,0,0),(0,1,0)), '-Z':((1,0,0),(0,-1,0))}
    right,up=map(Vector,axes[face])
    outward=right.cross(up)
    obj=ink(name,text,0,-.009,0,height,mat,lod=lod,resolution=resolution)
    for v in obj.data.vertices:
        x,y,z=v.co
        v.co=Vector(center)*MM+right*x-outward*y+up*z
    obj.data.update()
    obj['ink_direction']=face
    return obj


def tick(name,x0,x1,radius,center,angle,width,mat,lod=0):
    """Thin axial tick on a cylindrical surface."""
    y,z=center
    sides=[]
    for x in (x0,x1):
        sides.append([(x,y-r*cos(a),z+r*sin(a)) for r,a in (
            (radius,angle-width/(2*radius)),(radius,angle+width/(2*radius)),
            (radius+.014,angle+width/(2*radius)),(radius+.014,angle-width/(2*radius)))])
    return _rings(name,sides,mat,lod,False)


def band(name,x,radius,center,start,stop,width,mat,lod=0):
    """Circumferential line at station x, between angles in radians."""
    y,z=center
    steps=max(2,math.ceil(abs(stop-start)*24))
    rings=[]
    for i in range(steps+1):
        a=start+(stop-start)*i/steps
        rings.append([(u,y-r*cos(a),z+r*sin(a)) for u,r in (
            (x-width/2,radius),(x+width/2,radius),(x+width/2,radius+.014),(x-width/2,radius+.014))])
    return _rings(name,rings,mat,lod,False)


def save(path):
    dest=Path(path).resolve()
    if dest.exists():
        raise FileExistsError(dest)
    for im in bpy.data.images:
        if im.source=='FILE' and not im.packed_file:
            im.pack()
    bpy.context.scene.render.filepath='//renders/'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
