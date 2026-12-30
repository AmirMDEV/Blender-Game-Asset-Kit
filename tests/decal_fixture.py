"""Prints on perpendicular sides, a floating label, a bad binding and a tiny dot."""
from math import pi
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'portable'))
import craft as c
import decals

c.reset()
paint = c.finish('Paint', (.02,.02,.02), 0., .8, 'plain')
ink = c.finish('Ink', (.8,.15,.04), 1., .2, 'plain')


def box(name, x, y, z, a, b, d, material):
    rows = [[(x+dx,y+dy,z+dz) for dx,dy in ((-a,-b),(a,-b),(a,b),(-a,b))]
            for dz in (-d,d)]
    return c._rings(name,rows,material,2,False)


host = box('Receiver',0,0,0,10,10,10,paint)
other = box('Neighbor',23,0,0,10,10,10,paint)
decals.bind(box('Patch',0,-10.009,0,3,.007,4,ink), host)
side = c.ink('Side','A',0,-10.009,0,9,ink,lod=2)
side.rotation_euler.z = -pi/2
assert side['game_ink']
c.ink('Floating','F',0,-15,0,5,ink,lod=2)
decals.bind(box('Wrong',15,-10.009,0,1,.007,1,ink), host)
decals.bind(box('Tiny',19,-10.009,0,.03,.007,.03,ink), other)
decals.bind(box('Overhang',33,-10.009,0,2,.007,2,ink), other)
decals.bind(box('Relief',25,-11,0,1,1,1,ink), other)
box('Untagged',6,-10.009,0,1,.007,1,ink)
bad = decals.fastener(box('Square head',23,10.2,0,2,.2,2,ink),other,'+Y')
bad['game_lod'] = 1
c.save(sys.argv[-1])
