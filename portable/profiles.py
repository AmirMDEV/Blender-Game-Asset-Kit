"""Vertical, rounded, variable-section castings. Positive Z points up."""
import math
import json
import os
from pathlib import Path
import craft as c


def seats(name, rows, planes):
    """Set manufacturing end faces from a common datum before building the mesh."""
    rows=list(rows)
    changes=[]
    for plane in planes:
        index=-1 if name==plane['below'] else 0 if name==plane['above'] else None
        if index is None:
            continue
        height=float(plane['z'])
        delta=height-rows[index][0]
        if not math.isfinite(delta) or abs(delta)>.250001:
            raise ValueError(f'{name} misses its drawing plane by {delta} mm')
        if abs(delta)>1e-8:
            changes.append(dict(z=height,shiftMM=round(delta,6)))
        rows[index]=(height,*rows[index][1:])
    return rows,changes


def loft(name, stations, mat, *, exponent=2., sides=64, lod=2):
    """Rows are (z, X radius, Y radius) in mm. Sections share the world Z axis."""
    drawing=os.getenv('PROP_LOFT_DRAWING')
    planes=json.loads(Path(drawing).read_bytes()).get('seatPlanes',[]) if drawing else []
    stations,shifts=seats(name,stations,planes)
    if (len(stations)<2 or sides<8 or exponent<2 or
            any(a[0]>=b[0] for a,b in zip(stations,stations[1:])) or
            any(min(x,y)<=0 for _,x,y in stations)):
        raise ValueError('Use increasing Z, positive radii and exponent >=2')
    def shape(q):
        return math.copysign(abs(q)**(2/exponent),q) if abs(q)>1e-9 else 0.
    rings=[[(x*shape(math.cos(i*math.tau/sides)),y*shape(math.sin(i*math.tau/sides)),z)
            for i in range(sides)] for z,x,y in stations]
    obj=c._rings(name,rings,mat,lod)
    if shifts:
        obj['seatShifts']=json.dumps(shifts)
    return obj


def grille(name, z0,z1, rx,ry, mat, *, count,thickness, lip=.38, exponent=3.3, sides=56):
    """Horizontal blades anchored in a separate acoustic liner. Leave true air between blades."""
    if count<2 or not 0<2*lip<thickness<(z1-z0)/count or min(rx,ry)<=lip:
        raise ValueError('Allow positive air gaps between bevelled blades')
    blades=[]
    for i in range(count):
        z=z0+i*(z1-z0-thickness)/(count-1)
        # Six annular loops. The inside lip seats 0.2 mm into a liner inset 3 mm.
        def q(v):
            return math.copysign(abs(v)**(2/exponent),v) if abs(v)>1e-9 else 0.
        if min(rx,ry)<=3.2 or sides<8 or exponent<2 or lip>=3:
            raise ValueError('Invalid shell section')
        section=[(3.2,0),(lip,0),(0,lip),(0,thickness-lip),(lip,thickness),(3.2,thickness)]
        vertices=[((rx-d)*q(math.cos(k*math.tau/sides)),(ry-d)*q(math.sin(k*math.tau/sides)),z+h)
                  for d,h in section for k in range(sides)]
        def v(j,k):
            return (j%6)*sides+k%sides
        faces=[(v(j,k),v(j,k+1),v(j+1,k+1),v(j+1,k)) for j in range(6) for k in range(sides)]
        blades.append(c.solid(f'{name} {i+1}',vertices,faces,mat))
    return blades
