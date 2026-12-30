import stock as s
import press as p
import craft as c
import patina
from aging import Field, abrasion as score
from make_target import form
from math import sin, cos, radians

case = c.finish('Slate moulding',(.055,.086,.108),0,.44,'cast',.15,.024)
coal = s.material('seal')
grip = c.finish('Graphite grip',(.034,.041,.049),0,.61,'rubber',.12,.012)
silver = s.material('nickel')
orange = s.material('enamel', (.78,.16,.025))
white = s.material('ink', (.85,.87,.78))
black = s.material('ink', (.012,.025,.022))
glass = c.finish('Polariser', (.31,.5,.39),0,.33,'fine',.02,.001)
opal = c.finish('Opal diffuser',(.87,.87,.81),0,.42,'fine',.02,.001)

def shell(n,stations,m):
    return p.loft(n,[(y,w,h,r,0,58) for y,w,h,r in stations],m,axis='Y',corner_steps=6)

def abrasion(obj,axis,pressure,tone,contacts=()):
    field = Field(obj.active_material)
    op = field.op
    grain = field.noise(2.9)
    field.height(grain,.064,.9)
    field.coat(op('MULTIPLY',field.noise(.45),.48),tone,.49,None)
    contact = None
    for center, radii in contacts:
        distance = field.distance(center,radii)
        contact = distance if contact is None else op('MINIMUM',contact,distance)
    if contact is not None:
        contact = op('SUBTRACT',1,op('ADD',contact,op('MULTIPLY',field.noise(.68),.95)))
        contact.node.use_clamp = True
        field.coat(contact,tone,.27,0.)
    stretch = field.make('ShaderNodeVectorMath')
    stretch.operation = 'MULTIPLY'
    stretch.inputs[1].default_value = tuple(.11 if a==axis else 1 for a in 'XYZ')
    field.link(field.p,stretch.inputs[0])
    field.p = stretch.outputs[0]
    streaks = op('MULTIPLY',op('SUBTRACT',field.noise(1.55),.045),pressure)
    if contact is not None:
        streaks = op('MULTIPLY',streaks,op('ADD',.14,contact))
    streaks.node.use_clamp = True
    field.coat(streaks,tone,.32,None)
    field.height(streaks,.014,.53,True)

face = shell('Face moulding',[(-12,59,109,9),(-11,63,113,11),(-9,65,115,12),(-1,66,116,12)],case)
shell('Joint',[(-1,65,115,11),(0,65,115,11)],coal)
rear = shell('Rear moulding',[(0,66,116,12),(9,65,115,12),(12,62,112,11),(13,58,108,9)],case)
def pocket(obj,contacts,strokes):
    obj.data.materials[0] = case.copy()
    abrasion(obj,'Z',3.2,(.15,.19,.21),contacts)
    score(obj.active_material,strokes,tint=(.115,.132,.135),metal=0,bright=.31)

pocket(face,[((-30,-11,19),(3,3,19)),((-32,-8,40),(2,3,10)),
             ((-31,-11,64),(1.8,2,12)),((-31,-11,89),(2,2,7)),
             ((-23,-10,4),(7,4,3)),((29,-11,28),(3,3,13)),
             ((-26,-11,108),(4,3,5))],
       [((-29.4,-12,12),(-29.2,-12,34),.19),
        ((-26.2,-12,9),(-27.4,-12,21),.095),
        ((-31,-11,23),(-31,-11,42),.27),
        ((-31,-11,55),(-31,-11,72),.24),
        ((-30.4,-11.4,58),(-30.4,-11.4,67),.11),
        ((-31,-11,85),(-31,-11,93),.2),
        ((-32.8,-4,44),(-32.8,-4,52),.21),
        ((-18,-11,1.5),(-24,-11,2.2),.22),
        ((29.3,-12,22),(29.3,-12,32),.17)])
pocket(rear,[((29,12,33),(3,3,18)),((-28,12,10),(4,3,8)),
             ((-20,12,3),(8,4,3)),((27,12,87),(5,3,12))],
       [((28.8,13,20),(28.8,13,45),.23),
        ((24,13,26),(22.7,13,40),.12),
        ((-27,13,13),(-28,13,24),.16),
        ((-16,13,4),(-22,13,4.4),.19)])

def disc(n,x,z,m,profile,lod=2):
    return form(n,m,lod,'turn','Y',(x,-12,z),profile,48)

def ring(n,x,z,y,r,b,d,m):
    return s.ring(n,(x,y,z),r,b,d,m)

ring('Collector seat',-15,96,-12,13.6,10.9,2,coal)
ring('Collector rim',-15,96,-14,12.6,10.9,1.4,silver)
disc('Incident dome',-15,96,opal,[(-3.4-10.95*cos(radians(i)),10.95*sin(radians(i))) for i in range(4,91,4)]+[(-2,10.95),(-1.5,10.8)])
ring('Wheel recess',15,96,-12,13.6,11.8,1.2,coal)
disc('Wheel spindle',15,96,silver,[(-2,11.5),(0,11.5)])
wheel = disc('Exposure wheel',15,96,grip,[(-6.3,10.7),(-5.5,11.9),(-2,11.9)])
for i in range(36):
    t = radians(i*10)
    flute = form('Flute %02d'%i,grip.copy(),1,'rod',(15+11.88*cos(t),-14.4,96+11.88*sin(t)),(15+11.88*cos(t),-17.2,96+11.88*sin(t)),.48,8)
    if 10 <= i <= 23:
        abrasion(flute,'Y',1.6+1.2*sin(t*4),(.17,.17,.15),
                 [((15+12.3*cos(t),-16.4,96+12.3*sin(t)),(.8,1.2,.8))])
fascia = disc('Dial fascia',15,96,case,[(-6.7,9.6),(-6.3,10)])
marking = s.marked('Dial legend','SET',fascia,15,95,4.6,white)
for x,txt in [(10,'-'),(20,'+')]:
    s.marked('Direction '+txt,txt,fascia,x,90.8,3.3,white)
form('Index',orange,2,'box',(15,-18.85,102),(1.35,.3,5),.12)
patina.track(wheel,'rubber',start=(.13,.76),end=(.17,.22),radius=3.5,intensity=1.35)
abrasion(fascia,'Z',2.3,(.16,.19,.22),[((6,-18.7,97),(1.8,1,5))])
score(fascia.active_material,[((6.4,-18.7,99),(6.2,-18.7,94),.12),
                             ((7.1,-18.7,97),(6.9,-18.7,94),.07)],metal=0,bright=.24)
for i in range(12):
    t = radians(i*30)
    form('Scale %02d'%i,white,1,'rod',(15+12.5*sin(t),-13.2,96+12.5*cos(t)),(15+13.15*sin(t),-13.2,96+13.15*cos(t)),.18,8)

def panel(n,x,y,z,w,h,r,d,m):
    return p.loft(n,[(y-d,w-.6,h-.6,r-.3,x,z),(y-d+.35,w,h,r,x,z),(y,w,h,r,x,z)],m,axis='Y')
def bezel(n,x,z,w,h,r,d,m):
    return p.frame(n,(x,-12-d/2,z),(w,h,r),(w-3,h-3,r-1.5),d,m,axis='Y')
bezel('Display shroud',0,64,55,28,5,2.4,coal)
lcd = panel('LCD',0,-12,64,52.1,25.1,3.5,1.45,glass)
def mark(n,txt,host,x,z,size,m=white,face='-Y',essential=False):
    s.marked(n,txt,host,x,z,size,m,face=face,essential=essential)
mark('Sensitivity','ISO 100',lcd,-13,71.5,4.8,black)
mark('Mode','EV',lcd,17,71.5,4.8,black)
mark('Reading','12.3',lcd,0,61,15,black,essential=True)
mark('Aperture','f 5.6',lcd,-18,58,4.2,black)
mark('Shutter','1/160',lcd,18,58,4.2,black)
for i,(x,txt) in enumerate([(-18,'ISO'),(0,'EV'),(18,'HOLD')]):
    bezel(txt+' seat',x,39,15,11,4,1.2,coal)
    key = panel(txt+' key',x,-12,39,12.1,8.1,2.5,2.4,orange if i==2 else grip)
    mark(txt+' legend',txt,key,x,39,3.6,black if i==2 else white)
    patina.track(key,'plastic' if i==2 else 'rubber',start=(.22,.73),end=(.65,.61),
                 radius=2.2,intensity=(.61,1.26,.89)[i],seed=17+i)
    abrasion(key,'X',2.8,(.9,.29,.08) if i==2 else (.14,.15,.15),
             [((x-2+i,-14.4,40),(3+i,1.2,2.4))])
mark('Name','VELA',face,-11,20,9)
mark('Model','M 12',face,15,20,6,orange)
mark('Type','INCIDENT',face,0,11,3.8)
for i,z in enumerate([22,26,30,34,38,42]):
    for side,y in enumerate((-5,4)):
        rib = form('Grip %d %d'%(i,side),grip,2,'box',(-32.95,y,z),(1.7,7.4,2.6),.72)
        patina.track(rib,'rubber',face='-X',start=(.17,.62),end=(.77,.48),
                     radius=1.55,intensity=(.65,1.2,1.48,1.36,.87,.53)[i]-.24*side,seed=9+i+side)
        abrasion(rib,'Y',(1.1,2.8,4.2,3.3,1.6,.95)[i],(.19,.19,.17),
                 [((-33.8,y+.9,z),(1.2,3.4,1.1))])
        if i in (1,2,3) and side==0:
            score(rib.active_material,[((-33.8,y-2.5,z+.4),(-33.8,y+1,z+.2),.14)],metal=0,bright=.27)
form('Trigger gasket',coal,2,'box',(-32.5,-5,81),(2,7.6,22),.95)
trigger = form('Measure',orange,2,'box',(-34,-5,81),(2,6.5,18),.95)
patina.track(trigger,'plastic',face='-X',start=(.62,.8),end=(.47,.27),radius=2.5,intensity=1.25)
for i,z in enumerate([76,79,82,85]):
    ridge = form('Trigger rib %d'%i,orange,2,'box',(-35.2,-5,z),(.4,4.6,1),.18)
    patina.track(ridge,'plastic',face='-X',start=(.2,.5),end=(.81,.5),radius=.83,intensity=.87+i*.14)
    abrasion(ridge,'Y',2.2,(.86,.39,.15),[((-35.4,-5,z),(.7,2.1,.7))])

p.frame('Battery rebate',(0,13.6,29),(39,40,6),(36,37,4.5),1.2,coal,axis='Y')
door = p.loft('Battery cover',[(13,36.1,37.1,4.5,0,29),(14.4,36.1,37.1,4.5,0,29),(15,34.9,35.9,4,0,29)],case,axis='Y')
patina.track(door,'plastic',face='+Y',start=(.64,.29),end=(.61,.09),radius=4.8,intensity=1.37)
abrasion(door,'Z',2.8,(.14,.17,.19),[((3,15,19),(7,2,8)),((-14,15,12),(4,2,3))])
mark('Cell','2 x AAA',door,0,35,4,white,'+Y')
mark('Polarity','+    -',door,0,29,5,white,'+Y')
for i,z in enumerate([17,19,21]):
    slide = form('Slide %d'%i,grip,2,'box',(0,15.35,z),(18,.7,1.2),.3)
    patina.track(slide,'rubber',face='+Y',start=(.32,.53),end=(.79,.49),radius=1.2,intensity=.86+i*.25)
    abrasion(slide,'Z',3.4,(.18,.18,.16),[((2-i,15.7,z),(7,1,1))])
for i,(x,z) in enumerate([(-24,101),(24,101),(-24,14),(24,14)]):
    s.ring('Washer %d'%i,(x,13,z),3,2.25,1,coal,face='+Y')
    p.screw('Case screw %d'%i,(x,13,z),2.3,1.3,silver,axis='Y',segments=20)
for i,(txt,z,h) in enumerate([('VELA   M 12',92,6),('INCIDENT LIGHT',84,4),('EV  -2  TO  20',74,4),('ISO  25  TO  6400',68,4),('S N  04618',57,3.5)]):
    mark('Data %d'%i,txt,rear,0,z,h,white,'+Y')

