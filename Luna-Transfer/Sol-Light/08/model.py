import craft as c
import stock as s
import press, patina
from make_target import form
from math import sin, cos, radians

black = c.finish('Crackle lacquer',(.024,.027,.029),0,.45,'cast',.13,.009)
case = c.finish('Slate enamel',(.056,.075,.087),0,.46,'fine',.18,.011)
dark = s.material('dark')
metal = s.material('nickel')
brass = s.material('brass')
seal = s.material('seal')
cream = c.finish('Ivory',(.85,.76,.53),0,.42,'plain')
orange = c.finish('Signal amber',(.96,.32,.034),0,.4,'plain')
sky = s.material('enamel',(.061,.21,.31))
earth = s.material('enamel',(.19,.079,.035))

def turn(name,mat,x,z,profile,n=64,lod=2):
    return form(name,mat,lod,'turn','Y',(x,0,z),profile,n)

def ring(name,mat,x,z,profile,n=64):
    return form(name,mat,2,'tube','Y',(x,0,z),profile,n)

def plate(name,mat,y,t,points,lod=2,b=.1):
    return form(name,mat,lod,'plate','Y',y,t,points,b)

def bar(name,mat,x,y,z,w,d,h,angle=0,lod=2):
    o=form(name,mat,lod,'box',(x,y,z),(w,d,h),min(.12,h*.2,d*.2))
    o.rotation_euler.y=radians(angle)
    return o

def screw(name,x,y,z,side):
    press.screw(name,(x,y,z),2.15,1.15,metal,drive='slot',axis='Y',direction=side,lod=1,segments=20)

body=turn('Gyroscope can',case,0,0,[(0,40),(1,42),(5,42),(6,40),(94,40),(96,39),(98,36)])
for i,y in enumerate((7,89)):
    ring('Case band '+str(i),dark,0,0,[(y,40),(y+.4,41),(y+2.6,41),(y+3,40)])
ring('Rear gasket',seal,0,0,[(98,36),(99,36),(99,33),(98,33)])
turn('Service cap',black,0,0,[(99,36),(100,37),(103,37),(104,36)])
for i in range(6):
    a=radians(i*60+30)
    screw('Cover screw '+str(i),33*sin(a),104,33*cos(a),1)
for i,x in enumerate((-17,17)):
    name=('Suction','Inlet')[i]
    turn(name+' boss',dark,x,7,[(104,10),(105,11),(108,11),(109,9)],32)
    union=turn(name+' union',brass,x,7,[(109,8),(109.4,9),(113.6,9),(114,8)],6)
    patina.exposed(union,'metal',face='+X',sites=[(.55,.36 if i else .7,3)],seed=13+i,floor_wear=False)
    ring(name+' seat',metal,x,7,[(108.6,9.4),(109.2,9.4),(109.2,8),(108.6,8)],32)
    ring(name+' ferrule',dark,x,7,[(115,7),(115.3,7.3),(116,7.3),(116.3,7)],32)
    port=ring(name+' port',brass,x,7,[(114,7),(120,7),(121,7.6),(123,7.6),(124,7),(124,5),(114,5)],32)
    patina.exposed(port,'metal',face='+Y',sites=[(.86,.63 if i else .31,2.5)],seed=23+i,floor_wear=False)
    turn(name+' throat',seal,x,7,[(114,5),(114.2,5)],32)
    c.label(name+' stamp',name.upper(),(x,104,21),3.7,cream,face='+Y')
press.frame('Data frame',(0,104.6,-16),(43,16,2),(40,13,1),1.2,metal,axis='Y')
bar('Data plate',dark,0,104.4,-16,41,.8,14)
for i,(line,z,h) in enumerate([('AEROLITE   H 42',-13,4.1),('VAC   4.5 IN HG',-18,3.1),('NO.  3816',-21,2.3)]):
    c.label('Spec '+str(i),line,(0,104.8,z),h,cream,face='+Y')
for i,x in enumerate((-18,18)):
    screw('Plate screw '+str(i),x,104.8,-16,1)
for i in range(3):
    ring('Stiffener '+str(i),case,0,0,[(14+i*3,40),(15+i*3,40.8),(16+i*3,40)])
flange=ring('Panel flange',black,0,0,[(-6,47),(-5,47),(-1,47),(0,46),(0,36),(-6,36)])
for i,(x,z) in enumerate([(-38,38),(38,38),(38,-38),(-38,-38)]):
    sx,sz=x/38,z/38
    plate('Lug web '+str(i),black,-3,5.6,[(sx*u,sz*v) for u,v in [(26,35),(35,26),(39,30),(34,35),(30,39)]],b=.25)
    ring('Mount lug '+str(i),black,x,z,[(-6,7),(-5,8),(-1,8),(0,7),(0,4),(-6,4)],32)
    if i==3: continue
    ring('Eyelet '+str(i),metal,x,z,[(-6.4,5),(-6,5.4),(-6,4),(-5.9,4),(-5.9,3.1),(-6.4,3.1)],32)
rim=ring('Rolled bezel',black,0,0,[(-6,42),(-8,42),(-9.5,41.5),(-10.6,40.5),(-11,39),(-11,36),(-10,35),(-6,35)])
ring('Lens retainer',metal,0,0,[(-10.3,35.4),(-10.6,35.2),(-10.6,34.6),(-10,34.6),(-10,35.4)])
ring('Lens gasket',seal,0,0,[(-10,35),(-10,34),(-6,34),(-6,35)])
turn('Scale bed',dark,0,0,[(-6,36),(0,36)])
scale=ring('Bank scale',black,0,0,[(-9,34),(-6,34),(-6,28),(-9,28)])
for angle in (-60,-45,-30,-20,-10,0,10,20,30,45,60):
    a=radians(angle)
    h=3.1 if angle%30==0 else 1.9
    radius=33.6-h/2
    bar('Bank tick '+str(angle),cream,radius*sin(a),-9.12,radius*cos(a),1,.24,h,angle,1)
for side in (-1,1):
    bar('Level mark '+str(side),cream,side*32,-9.12,0,3.2,.24,2.5)
def rotate(x,z):
    a=radians(14)
    return x*cos(a)-z*sin(a),x*sin(a)+z*cos(a)
for sign,mat in [(1,sky),(-1,earth)]:
    points=[rotate(28*cos(radians(i)),sign*28*sin(radians(i))) for i in range(0,181,5)]
    plate('Sky drum' if sign==1 else 'Earth drum',mat,-6.5,1,points)
for i in range(-3,4):
    x,z=rotate(0,i*6)
    w=55 if not i else 18 if abs(i)==2 else 13
    bar('Pitch '+str(i),cream,x,-7.15,z,w,.3,1.1 if not i else .68,-14)
    if abs(i)==2:
        for side in (-1,1):
            u,v=rotate(16*side,i*6)
            c.ink('Pitch numeral '+str(i)+str(side),'10',u,-7.009,v,4,cream)
ring('Roll track',dark,0,0,[(-9.25,29),(-9,29),(-9,28),(-9.25,28)])
plate('Bank pointer',orange,-9.5,.5,[rotate(x,z) for x,z in [(0,30.1),(-1.35,28),(1.35,28)]])
bar('Aircraft bridge',dark,0,-8.45,0,58,1.1,1.25)
for side in (-1,1):
    bar('Wing '+str(side),orange,side*17.5,-9.45,0,18,.9,1.45)
    bar('Wing tip '+str(side),orange,side*9,-9.45,-1.6,1.45,.9,3.4)
turn('Aircraft hub',orange,0,0,[(-10,2.6),(-9.6,3),(-9,3)],32)
turn('Hub centre',dark,0,0,[(-10.2,1),(-10,1)],24)
s.marked('Legend','GYRO',scale,0,-30.8,4.3,cream,essential=True)
s.marked('Type','H 42',flange,0,44,3.8,cream)
x,z=-38,-38
turn('Trim bearing',dark,x,z,[(-6.4,5),(-6,5),(-5.6,3.8),(-.5,3.8),(0,4.5)],32)
turn('Trim collar',metal,x,z,[(-10,5.6),(-9,6.2),(-6,6.2)],32)
turn('Trim shaft',brass,x,z,[(-14,3),(-10,3)],24)
ring('Trim locknut',metal,x,z,[(-12,4.5),(-10,4.5),(-10,3),(-12,3)],6)
grip=turn('Pitch grip',black,x,z,[(-24,6),(-23,7.4),(-15,7.4),(-14,6)],48)
for i in range(24):
    a=radians(i*15)
    form('Grip flute '+str(i),black,1,'rod',(x+7.25*sin(a),-22.8,z+7.25*cos(a)),(x+7.25*sin(a),-15.2,z+7.25*cos(a)),.54,8)
turn('Trim cap',dark,x,z,[(-25,5),(-24,5.7)],32)
bar('Trim witness',cream,x,-25.15,z+2,1,.3,5)
patina.exposed(rim,'coated',sites=[(.08,.77,5),(.67,.06,4),(.95,.38,5)],floor_wear=False)
patina.exposed(grip,'coated',face='-X',sites=[(.24,.39,3),(.51,.68,3)],floor_wear=False)
patina.exposed(body,'coated',face='-X',sites=[(.27,.53,9),(.76,.29,8),(.62,.75,11),(.84,.58,7)],direction='Y',intensity=.93,floor_wear=False)
patina.exposed(flange,'coated',sites=[(.02,.5,4),(.86,.22,5)],floor_wear=False)

