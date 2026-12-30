import stock as s
import press as p
import patina
import controls
import craft as c
from make_target import form
from mathutils import Vector
from math import cos, sin, tau

def finish(name, color, rough=.4, metal=0, grain='fine'):
    return c.finish(name, color, metal, rough, grain, .04, .002)

slate = finish('Graphite ABS', (.038,.052,.065))
blue = c.finish('Petrol enamel', (.035,.18,.22),0,.34,'fine',.024,.0015)
orange = finish('Vermilion', (.85,.13,.025))
black = s.material('rubber')
steel = finish('Satin nickel',(.48,.5,.52),.34,1,'brushed')
dark = s.material('dark')
brass = s.material('brass')
white = s.material('ink')
glass = finish('Smoked lens', (.006,.016,.019), .19)
mint = finish('Green phosphor', (.24,.95,.59), .48, grain='plain')

def turn(name, mat, x, y, z, profile, axis='Y', tube=False, segments=32):
    return form(name,mat,2,'tube' if tube else 'turn',axis,(x,y,z),profile,segments)

def box(name,mat,pos,size,r=.5,lod=2):
    return form(name,mat,lod,'box',pos,size,r)

def screw(name,x,y,z,axis='Y',direction=-1):
    p.screw(name,(x,y,z),2.6,1.25,steel,axis=axis,direction=direction,segments=16,lod=1)

base = p.loft('Bench casting',[(6,213,155,12),(8,218,160,14),(16,218,160,14),(19,212,154,11)],slate,axis='Z')
for x in (-89,89):
    for y in (-60,60):
        turn('Foot',black,x,y,0,[(0,9),(1,10),(5,10),(6,8)],'Z')
patina.exposed(base,'coated',sites=[(.06,.5,18),(.92,.4,12)],floor_wear=True)
case = p.loft('Transformer cover',[(19,128,145,9,-39,0),(24,132,150,11,-39,0),(97,132,150,11,-39,0),(103,128,146,10,-39,0),(106,122,140,8,-39,0)],blue,axis='Z')
patina.exposed(case,'coated',face='+Z',sites=[(.07,.08,17),(.15,.85,12)],floor_wear=False)
face = s.plane(case)
for i in range(6):
    box('Side heat fin',slate,(-105.75,24,35+7*i),(1.5,68,3.5),.65)
for z in (29,92):
    box('Side hem',dark,(-105.4,0,z),(.8,122,1.6),.34)
for x in (-85,7):
    for depth in (-55,55):
        screw('Crown retainer',x,depth,106,'Z',1)
panel = box('Console',slate,(-39,face-2,60),(119,4,70),1.7)
y = s.plane(panel)
for x in (-92,14):
    for z in (31,89):
        screw('Console screw',x,y,z)
p.frame('Display surround',(-57,y-1.5,70),(68,34,5),(61,27,3),3,black,axis='Y')
lens = box('Temperature window',glass,(-57,y-.8,70),(60,1.6,26),.65)
s.marked('Process temperature','350',lens,-63,70,23,mint,essential=True)
s.marked('Units','C',lens,-37,73,9,mint)
s.marked('Heating','HEAT',lens,-37,65,4,mint)
s.marked('Series','ARC 70',panel,-53,39,8,white)
s.marked('Model','ESD',panel,-31,39,5,white)
controls.selector('Setpoint',(-5,y,70),14,16,(steel,black,slate),black,orange,white,ticks=10,segments=40)
s.marked('Adjustment','SET',panel,-5,90,5,white)
patina.exposed(panel,'plastic',sites=[(.09,.06,6),(.87,.78,4)],seed=44,floor_wear=False)
controls.push_key('Power',(-81,y,40),(14,12,5),(black,slate,orange,white),'I',lod=2)
s.marked('Degree','o',lens,-42,77,4,mint)
turn('Cable socket',dark,-6,y,37,[(-5,9),(-4,10),(0,10),(0,7),(-5,7)],tube=True)
collar = turn('Cable collar',steel,-6,y,37,[(-16,7.5),(-15,9),(-13,9),(-12.5,8.4),(-8,8.4),(-7.5,9),(-6,9),(-5,7),(0,7)])
patina.track(collar,'metal',face='+Z',start=(.32,.12),end=(.55,.54),radius=3,seed=51)
turn('Cable boot',black,-6,y,37,[(-34,3.2),(-31,4),(-30,3.6),(-27,5),(-26,4.4),(-23,5.5),(-22,5),(-16,6)])

# Axial hot guard and captive handpiece
x,z = 66,76
for depth in (0,49):
    box('Cradle pier',slate,(x,depth,37),(43,13,36),2)
    turn('Guard clamp',slate,x,depth,z,[(-7,23),(-6,24),(6,24),(7,23),(7,21),(-7,21)],tube=True)
    for side in (-1,1):
        box('Mounting ear',slate,(x+side*25,depth,21),(12,14,4),1)
        screw('Pier bolt',x+side*26,depth,23,'Z',1)
guard = turn('Heat shield',steel,x,0,z,[(-21,19),(-20,21),(65,21),(67,19),(67,16),(65,17),(-20,17),(-21,16)],tube=True,segments=48)
turn('Insulating mouth',black,x,0,z,[(-32,18),(-31,20),(-22,20),(-21,19),(-21,12),(-32,12)],tube=True)
patina.exposed(guard,'metal',face='+Z',sites=[(.27,.84,6),(.65,.19,3)],seed=13,floor_wear=False)
stop = turn('Finger stop',orange,x,0,z,[(-43,12),(-41,17),(-34,17),(-32,15),(-32,9),(-43,9)],tube=True)
patina.track(stop,'plastic',face='-X',start=(.18,.62),end=(.69,.79),radius=4,seed=93)
turn('Heater shank',dark,x,0,z,[(-43,9),(-22,9),(-19,6),(-15,6),(-13,4),(37,4),(40,3),(51,1)])
handle = turn('Pencil grip',black,x,0,z,[(-132,6),(-127,8),(-92,9),(-86,11),(-55,11),(-45,10),(-43,9)])
for i in range(6):
    a = -78+i*5
    rib = turn('Grip rib',black,x,0,z,[(a,11),(a+.6,11.8),(a+1.7,11.8),(a+2.3,11)],tube=True,segments=24)
    if i in (1,2,3,4):
        patina.track(rib,'rubber',face='+Z',start=(.22+.04*i,.25),end=(.51+.05*i,.64),radius=2+i*.6,seed=21+i)
patina.track(handle,'rubber',face='-X',start=(.49,.36),end=(.72,.48),radius=5)
turn('Iron relief',slate,x,0,z,[(-151,3.2),(-146,4),(-143,3.5),(-139,5),(-136,4.5),(-132,6)])
cup = turn('Wool cup',slate,x,-49,19,[(0,20),(2,23),(13,25),(15,24),(15,21),(13,20),(2,20)],'Z',True)
turn('Wool bed',brass,x,-49,19,[(0,20),(2,20),(10,20),(13,18)],'Z')
for i in range(62):
    angle = i*2.4
    radius = 2.25*i**.5
    u,v = x+radius*cos(angle),-49+radius*sin(angle)
    turn('Brass curls',brass,u,v,30,[(0,1.6),(3,2),(4+i%3,1.4)],'Z',segments=8)
patina.exposed(cup,'plastic',face='-Y',sites=[(.42,.79,7)],floor_wear=False)

# Flexible cable through a broad loop on the bench.
path = [(-6,y-34,37),(-6,-143,35),(10,-179,19),(37,-202,5),(78,-207,3.2),(103,-201,5),(116,-192,15),(119,-187,35),(109,-186,55),(91,-184,70),(73,-178,76),(66,-168,76),(66,-151,76)]
points = [Vector(q) for q in path]
curve = []
for i,(a,b) in enumerate(zip(points,points[1:])):
    m = (b-points[max(i-1,0)])*.5
    n = (points[min(i+2,len(points)-1)]-a)*.5
    for j in range(8):
        t = j/8
        curve.append(a.lerp(b,t*t*(3-2*t))+t*(1-t)*(m*(1-t)-n*t))
curve.append(points[-1])
verts,faces = [],[]
normal = Vector((1,0,0))
for i,q in enumerate(curve):
    tangent = (curve[min(i+1,len(curve)-1)]-curve[max(0,i-1)]).normalized()
    side = tangent.cross(normal).normalized()
    normal = side.cross(tangent)
    for j in range(12):
        angle = j*tau/12
        verts.append(tuple(q+3.2*(normal*cos(angle)+side*sin(angle))))
        if i:
            a = (i-1)*12+j
            b = (i-1)*12+(j+1)%12
            faces.append((a,b,b+12,a+12))
faces.extend([tuple(reversed(range(12))),tuple(range(len(verts)-12,len(verts)))])
c.solid('Silicone lead',verts,faces,black)

rear = s.plane(case,'+Y')
back = box('Service cover',slate,(-39,rear+1,60),(116,2,70),.8)
r = s.plane(back,'+Y')
for x in (-91,13):
    for z in (31,89):
        screw('Rear screw',x,r,z,'Y',1)
for i in range(8):
    box('Cooling recess',glass,(-56,r+.3,40+i*6),(54,.6,3),.25)
    box('Cooling louvre',slate,(-56,r+1.7,41+i*6),(56,2.2,2),.65)
p.frame('Input trim',(-7,r+2,48),(33,27,4),(27,21,3),4,black,axis='Y')
box('Input recess',glass,(-7,r+.8,48),(26,1.6,20),.7)
for x,z in [(-14,45),(0,45),(-7,53)]:
    box('Power contact',steel,(x,r+3,z),(2,3,5),.45)
s.marked('Supply','24 V',back,-7,70,7,white,face='+Y')
s.marked('Rated power','70 W',back,-7,80,6,white,face='+Y')



