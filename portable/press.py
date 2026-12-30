"""Compact manufactured forms for Blender. Dimensions and positions are mm.

Objects are independent closed meshes with a material and game_lod tag, ready
for placement as parts of an artist-authored assembly.
"""
import math

import craft

MM = craft.MM


def _rounded(w, h, radius, steps):
    if min(w, h, steps) <= 0 or radius < 0 or radius > min(w, h) / 2:
        raise ValueError('Rounded section needs positive size and a valid corner radius')
    # Exact half-radius capsules collapse two equal corner samples per ring.
    # Preserve a tiny real straight section to keep the station count constant.
    eps=min(.002,min(w,h)*.001)
    r = min(min(w,h)*.5-eps,max(radius,eps))
    corners = ((w/2-r, h/2-r, 0), (-w/2+r, h/2-r, 90),
               (-w/2+r, -h/2+r, 180), (w/2-r, -h/2+r, 270))
    points = []
    for x, y, deg in corners:
        a0 = math.radians(deg)
        for j in range(steps + 1):
            a = a0 + math.pi*j/(2*steps)
            points.append((x+r*math.cos(a), y+r*math.sin(a)))
    return points


def loft(name, stations, mat, axis='X', lod=2, corner_steps=3):
    """Closed rounded-rectangle solid loft. Stations are (axis_mm,width,depth,radius[,u,v]).

    Sections stay parallel; optional u,v offset the section in its plane.
    """
    if axis not in ('X', 'Y', 'Z') or len(stations) < 2:
        raise ValueError('Use axis X, Y or Z and at least two stations')
    if corner_steps < 1:
        raise ValueError('corner_steps must be positive')
    if all(a[0] > b[0] for a, b in zip(stations, stations[1:])):
        stations=list(reversed(stations))
    if any(a[0] >= b[0] for a, b in zip(stations, stations[1:])):
        raise ValueError(f'{name} stations must be strictly monotonic')
    if any(len(s) not in (4, 6) for s in stations):
        raise ValueError('Stations are position,width,depth,radius[,u,v]')
    rings=[]
    for s in stations:
        t,w,h,r=s[:4]
        u,v=s[4:] if len(s)==6 else (0,0)
        ring=[]
        for a,b in _rounded(w,h,r,corner_steps):
            a,b=a+u,b+v
            ring.append({'X':(t,a,b),'Y':(a,t,b),'Z':(a,b,t)}[axis])
        rings.append(ring)
    return craft._rings(name,rings,mat,lod)


def frame(name, center, outer, inner, thickness, mat, axis='X', lod=2, steps=4, lip=None):
    """Closed rounded rectangular bezel/ring. center is xyz; outer/inner are (w,h,r)."""
    if axis not in ('X','Y','Z') or thickness <= 0 or steps < 1:
        raise ValueError('Frame needs a valid axis, positive thickness and subdivisions')
    ow,oh,orr=outer; iw,ih,irr=inner
    if not (0 < iw < ow and 0 < ih < oh and 0 <= irr <= min(iw,ih)/2):
        raise ValueError('Inner opening must fit inside the outer frame')
    c=list(center); ai='XYZ'.index(axis); uv=[i for i in range(3) if i!=ai]
    def ring(spec,offset):
        pts=_rounded(*spec,steps)
        out=[]
        for a,b in pts:
            p=c.copy(); p[ai]+=offset; p[uv[0]]+=a; p[uv[1]]+=b; out.append(tuple(p))
        return out
    half=thickness/2
    # Roll both edges in section. Insetting the flat land leaves its nominal
    # face, the seated opening and overall dimensions unchanged. Limit the
    # radius by the thinnest web, including where a tight bore meets a sweep.
    a,b=(ow-iw)/2,(oh-ih)/2
    margin=min(a,b)
    diff=orr-irr
    if diff>max(a,b):
        margin=min(margin,diff-math.hypot(diff-a,diff-b))
    if margin<=0:
        raise ValueError(f'{name} opening cuts through outer corners')
    safe=min(thickness*.36,margin*.29,orr*.8)
    if lip is not None and not 0<=lip<=safe:
        raise ValueError(f'{name} lip must be 0 to {safe:.4f} mm')
    radius=min(safe,thickness*.19,margin*.18,1.55) if lip is None else lip
    if radius>=.035 and min(irr,orr)>.045:
        def rolled(spec,side,sign):
            w,h,r=spec
            rows=[]
            for i in range(4):
                angle=i*math.pi/6
                inset=sign*radius*(1-math.cos(angle))
                z=side*(half-radius*(1-math.sin(angle)))
                rows.append(ring((w+2*inset,h+2*inset,r+inset),z))
            return rows
        rings=(rolled(outer,-1,-1)+rolled(inner,-1,1)[::-1]+
               rolled(inner,1,1)+rolled(outer,1,-1)[::-1])
    else:
        rings=[ring(outer,-half),ring(inner,-half),ring(inner,half),ring(outer,half)]
    n=len(rings[0]); verts=[p for row in rings for p in row]; faces=[]
    # Outer skin, inner bore, and the two annular faces.
    for q in range(len(rings)):
        nxt=(q+1)%len(rings)
        for i in range(n):
            j=(i+1)%n
            faces.append((q*n+i,q*n+j,nxt*n+j,nxt*n+i))
    return craft.solid(name,verts,faces,mat,lod)


def _drive_radius(angle, drive, half):
    c,s=abs(math.cos(angle)),abs(math.sin(angle))
    if drive=='slot':
        return min(half*.26/max(c,1e-6),half/max(s,1e-6))
    if drive=='cross':
        # Union of two rectangular driver arms, ray-intersected from the center.
        return max(min(half/max(c,1e-6),half*.24/max(s,1e-6)),
                   min(half*.24/max(c,1e-6),half/max(s,1e-6)))
    # Regular hexagon radial intersection; flat-to-flat is about 1.55 * half.
    return half*.78/max(math.cos((angle+math.pi/6) % (math.pi/3)-math.pi/6),.3)


def screw(name, center, radius, height, mat, drive='cross', lod=2, segments=32,
          recess=.45, axis='X', direction=1):
    """Shouldered fastener at xyz center, pointing along +/- axis, with a modeled drive."""
    if (min(radius,height,segments) <= 0 or drive not in ('slot','cross','hex')
            or not 0 < recess < height or axis not in ('X','Y','Z') or direction not in (-1,1)):
        raise ValueError('Invalid screw dimensions, drive or recess depth')
    if len(center)!=3: raise ValueError('center must be (x,y,z)')
    ai='XYZ'.index(axis); uv=[i for i in range(3) if i!=ai]; n=max(12,segments)
    # Axial stations: flat back, shoulder, crown, top socket boundary, recessed floor.
    profile=[(0,radius*.72),(height*.12,radius),(height*.72,radius),
             (height,radius*.78)]
    verts=[]; faces=[]; c=list(center)
    for t,r in profile:
        for i in range(n):
            a=math.tau*i/n; p=c.copy(); p[ai]+=direction*t
            p[uv[0]]+=r*math.cos(a); p[uv[1]]+=r*math.sin(a); verts.append(tuple(p))
    for q in range(len(profile)-1):
        for i in range(n): faces.append((q*n+i,q*n+(i+1)%n,(q+1)*n+(i+1)%n,(q+1)*n+i))
    # True polygonal drive opening with vertical pocket walls and a flat floor.
    start=len(verts); half=radius*.43
    for t in (height, height-recess):
        for i in range(n):
            a=math.tau*i/n; r=_drive_radius(a,drive,half); p=c.copy(); p[ai]+=direction*t
            p[uv[0]]+=r*math.cos(a); p[uv[1]]+=r*math.sin(a); verts.append(tuple(p))
    top=start; bottom=start+n
    for i in range(n):
        faces.append((3*n+i,3*n+(i+1)%n,top+(i+1)%n,top+i))
        faces.append((top+i,top+(i+1)%n,bottom+(i+1)%n,bottom+i))
    faces.append(tuple(reversed(range(n))))
    faces.append(tuple(range(bottom,bottom+n)))
    obj=craft.solid(name,verts,faces,mat,lod)
    obj['drive']=drive; obj['recess_mm']=float(recess); obj['axis']=axis; obj['direction']=direction
    return obj


def grip(name, left, right, radius, center, mat, teeth=40, rows=5, depth=.18, lod=1):
    """Diamond knurl on an axial turning; dimensions in mm, same axis as craft.lathe."""
    return craft.knurl(name,left,right,radius,center,mat,teeth,rows,depth,lod)


def moulding(name, stations, mat, axis='X', lod=2, corner_steps=4):
    """Soft edged moulded rib, pad or rail from the same compact station format as loft."""
    return loft(name,stations,mat,axis,lod,corner_steps)
