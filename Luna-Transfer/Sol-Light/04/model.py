import stock as s
import craft as c
import press as p
import patina
import housing
from make_target import form

paint = c.finish('Baked petrol enamel', (.028,.085,.085),0,.34,'fine',.075,.011)
black = s.material('seal')
steel = s.material('steel')
brass = s.material('brass')
silver = s.material('nickel')
cream = s.material('enamel', (.8,.69,.47))
red = c.finish('Signal enamel', (.47,.022,.009),0,.33,'fine',.054,.007)
ink = s.material('ink', (.91,.84,.62))
dark = s.material('ink', (.015,.016,.014))
dial = c.finish('Black wrinkle lacquer', (.019,.023,.022),0,.46,'cast',.075,.009)
case = housing.cabinet('Dispatch', (0,0,76), 210,132,90,paint,black,door_text='',legend=ink)
y = s.plane(case['body'])
rear = case['door_face_y']

def box(name,x,b,z,w,d,h,mat,r=.5,lod=2):
    return form(name,mat,lod,'box',(x,b,z),(w,d,h),r)

def screw(name,x,b,z,r=2.6,dir=-1):
    p.screw(name,(x,b,z),r,1.55,silver,drive='slot',axis='Y',direction=dir,segments=16,lod=1)

def label(name,word,x,b,z,h,mat=ink,face='-Y'):
    c.label(name,word,(x,b,z),h,mat,face=face,lod=2)

for x in (-76,76):
    for b in (-25,25):
        name = 'Mount %d %d'%(x,b)
        form(name,black,2,'turn','Z',(x,b,0),[(0,10),(1,11),(5,11),(6,9),(12.64,9)],24)
        form(name+' washer',steel,2,'tube','Z',(x,b,0),[(6,12),(9,12),(12.64,11),(12.64,9),(6,9)],24)

panel = box('Instrument mask',0,y-1.5,73,194,3,112,dial,4)
f = s.plane(panel)
for x in (-91,91):
    for z in (23,123):
        if x==-91 and z==123: continue
        screw('Mask %d %d'%(x,z),x,f,z)

def register(name,x,z,word,step,h,main=False):
    width=len(word)*step
    p.frame(name+' surround',(x,f-2.8,z),(width+10,h+10,4),(width+1,h+1,1.5),5.6,silver,axis='Y',lip=.85)
    p.frame(name+' gasket',(x,f-1.7,z),(width+1,h+1,1.5),(width-1,h-1,1),3.4,black,axis='Y',lip=.25)
    for k,letter in enumerate(word):
        u=x+(k-(len(word)-1)/2)*step
        obj=box(name+' drum '+str(k),u,f-1.5,z,step-.95,3,h-.7,cream if main else black,1.25)
        if main:
            s.marked(name+' digit '+str(k),letter,obj,u,z,h*.78,dark,essential=True)
        else:
            label(name+' digit '+str(k),letter,u,s.plane(obj),z,h*.78)
    if main:
        box('Decimal stop',x,f-4,z-h/2+2.5,2.6,2,4,red,.4)
        box('Decimal bridge',x,f-4,z-h/2,3,2,2,red,.25)

register('Fare',-27,89,'0425',25,30,True)
register('Extras',59,89,'50',19,24)
label('Fare caption','FARE   $',-27,f,117,10)
label('Extras caption','EXTRAS',59,f,117,9)
register('Distance',-53,38,'01826',11,14)
register('Trips',10,38,'047',11,14)
label('Miles caption','TOTAL MILES',-53,f,57,7)
label('Trips caption','TRIPS',10,f,57,7)
label('Model','NORTHWAY',62,f,54,8)
label('Series','TYPE  17',62,f,43,6)
label('Rate','25c / MILE',62,f,31,6)
box('Rule',0,f-.35,64,176,.7,1,brass,.2)
# Pivot and semaphore
x=-85
z=121
y=f
s.ring('Flag bush',(x,y,z),10,5,10,brass)
form('Flag axle',steel,2,'turn','Y',(x,y,z),[(-16,6),(-15,6),(-10,6),(-10,5),(0,5)],32)
box('Flag arm',x,y-18,159.5,8,4,85,steel,1)
screw('Pivot pin',x,y-20,z,3.3)
for b in (-1,1):
    screw('Flag stop '+str(b),x+b*8,y-10,z,1.55)
flag = box('Semaphore',-42,y-21.5,188,100,3,35,red,1.45)
s.marked('Availability front','FOR HIRE',flag,-36,188,15,ink,essential=True)
for i in range(3):
    box('Flag finger rib '+str(i),-33,y-19.6,183+i*5,76,.8,1.8,red,.35)
for z in (177,198):
    screw('Flag return '+str(z),x,y-16,z,2,1)
p.frame('Flag rolled guard',(-42,y-21.5,188),(104,39,4),(99,34,2),4.6,steel,axis='Y',lip=.65)
for z in (177,198):
    screw('Flag rivet '+str(z),x,y-23,z,2)
# Drive and calibration
for x,z in [(74,53),(-74,53)]:
    rear=s.plane(case['body'],'+Y')
    name='Drive' if x>0 else 'Clock'
    s.ring(name+' saddle',(x,rear,z),18,10,5,steel,face='+Y')
    for offset in (-16.5,16.5):
        screw(name+' lock '+str(offset),x,rear+5,z+offset,1.4,1)
    s.ring(name+' bushing',(x,rear,z),10,6,13,brass,face='+Y')
    form(name+' coupling',silver,2,'tube','Y',(x,rear,z),[(5,15),(7,15),(8,13),(16,13),(17,12),(17,7),(13,7),(13,10),(5,10)],32)
    form(name+' spindle shoulder',steel,2,'turn','Y',(x,rear,z),[(0,6),(5,6)],24)
    box(name+' spindle',x,rear+7,z,8,14,8,steel,.35)
    label(name+' text',name.upper(),x,rear,z+25,7,ink,'+Y')
rear=case['door_face_y']
plate=box('Calibration plate',0,rear+.65,89,76,1.3,26,brass,.55)
mark=s.plane(plate,'+Y')
for x in (-34,34):
    screw('Plate rivet '+str(x),x,mark,89,1.6,1)
label('Serial','No.  17384',0,mark,94,9,dark,'+Y')
label('Calibration','1000 REV / MILE',0,mark,83,6,dark,'+Y')
side = s.plane(case['body'],'-X')
s.ring('Winding collar',(side,-9,83),16,9,5,brass,face='-X')
form('Clock stem',steel,2,'turn','X',(side,-9,83),[(-14,7),(-5,7),(-5,9),(0,9)],32)
winder=form('Clock winder',silver,2,'turn','X',(side,-9,83),[(-23,10.8),(-22,12),(-15,12),(-14,10.8)],36)
patina.exposed(winder,'metal',face='-X',sites=[(.26,.74,5),(.68,.22,4)],seed=71,intensity=.85)
from math import cos,sin,pi
for i in range(24):
    angle = i*pi/12
    b = -9+12*cos(angle)
    z = 83+12*sin(angle)
    form('Winder flute '+str(i),silver,1,'rod',(side-22,b,z),(side-15,b,z),.7,8)
p.screw('Winder screw',(side-23,-9,83),3,1.5,steel,drive='slot',direction=-1)
label('Winder legend','WIND',side,-9,106,7,ink,'-X')
for b in (-22,22):
    for z in (33,117):
        p.screw('Shell head %d %d'%(b,z),(side,b,z),3,1.6,steel,drive='slot',direction=-1,segments=16)
patina.exposed(case['door'],'coated',face='+Y',sites=[(.07,.47,6),(.58,.1,9)],intensity=1.25,seed=85)
patina.exposed(case['body'],'coated',face='-X',sites=[(.23,.16,8),(.74,.76,6),(.38,.65,10),(.19,.54,7)],seed=8,intensity=1.3)
patina.exposed(panel,'coated',sites=[(.04,.08,8),(.92,.14,6)],seed=39,intensity=1.3)
patina.exposed(flag,'coated',sites=[(.94,.86,8),(.79,.1,5),(.96,.52,6)],seed=14,intensity=1.35,floor_wear=False)

