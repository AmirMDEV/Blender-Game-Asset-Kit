"""Exercise the production operations on a sample scale and two opposing faces."""
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'portable'))
import craft as c
import instrument as ins

c.reset()
coat = c.finish('Oxide',(.26,.024,.016),0,.43,'cast')
ins.wear(coat,(8,-4,-5),(2,.6,1))
metal = c.finish('Steel',(.56,.55,.52),.99,.31,'turned')
ink = c.finish('Ink',(.006,.009,.01),0,.5,'plain')
rail=c.return_bend('Rail',0,32,5,-5,8,(6,7),(9,8),coat,steps=10,sides=16)
anchor=ins.wear_on(rail,(16,0,-9.6),(1,.45,.3))
assert abs(anchor[2]+9.5)<.001
left=ins.rail_wear(rail,'left-front',.5,(.5,.3,.4))
assert abs(left[1]+3.5)<.001 and abs(left[2]-4)<.001
low=ins.rail_wear(rail,'lower-front',.3,(1,.35,.5))
assert low[1]<-3 and low[2]<-8
try:
    ins.wear_on(rail,(16,0,20),(1,.45,.3))
except ValueError as e:
    assert 'misses the surface' in str(e)
else:
    raise AssertionError('Detached mask passed')
c.lathe('Stop',[(-3,2),(-2.8,2.2),(4,2.2)],(0,7),metal,segments=32)
c.lathe('Tube',[(9,2.8),(9.2,3),(16,3)],(0,7),metal,segments=40)
c.lathe('Collar',[(16,4),(22,4)],(0,7),metal,segments=48)
c.knurl('Grip',22,35,4,(0,7),metal,teeth=24,rows=5,lod=2)
mark=ins.end_ink('End mark','E',35.009,0,7,1.5,ink)
assert max(abs(v.co.x/c.MM-35.009) for v in mark.data.vertices)<.01
ins.scale('Test',(0,7),3,4,11,5,.5,20,6,ink)
ins.plaque('Plate',15,-5,13,5,-4.5,-3,1,metal)
ins.rivet('Head',10,-4.5,-5,.6,ink)
ins.rear_badge('Reverse pad','Test inscription','G3',16,-5,12,5,3.7,4.25,1,2,metal,ink)
c.save(Path(sys.argv[-1]))
