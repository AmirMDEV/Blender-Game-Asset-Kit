import math
import stock as s
import craft as c
import press as p
import patina
import controls as ctl
from make_target import form

def finish(name, rgb, rough=.42, grain='fine'):
    return c.finish(name,rgb,0,rough,grain,.08,.005)

blue=finish('Petrol wrinkle enamel',(.045,.145,.18),.43,'cast')
trim=finish('Slate casting',(.075,.105,.12),.38,'cast')
panel=finish('Warm grey instrument enamel',(.49,.52,.49))
black=s.material('seal')
rubber=s.material('rubber')
steel=s.material('steel')
nickel=s.material('nickel')
dark=s.material('dark')
ivory=finish('Ivory legends',(.85,.86,.72),.55,'plain')
ink=finish('Carbon print',(.012,.019,.022),.57,'plain')
orange=finish('Vermilion',(.82,.104,.022))
mint=finish('Phosphor',(.27,.97,.66),.35,'plain')
glass=finish('Smoked green glass',(.004,.019,.016),.31,'plain')
grid=finish('Graticule',(.09,.23,.18),.42,'plain')

def box(name,mat,xyz,dim,b=.4,lod=2):
    return form(name,mat,lod,'box',xyz,dim,b)
def roundpart(name,mat,axis,xyz,profile,n=32,lod=2):
    return form(name,mat,lod,'turn',axis,xyz,profile,n)
def bolt(name,xyz,axis='Y',d=-1,r=2.7):
    p.screw(name,xyz,r,1.6,nickel,drive='slot',axis=axis,direction=d,lod=0,segments=20)
def label(name,t,x,z,h=4,mat=ink,y=-205,face='-Y',lod=0):
    c.label(name,t,(x,y,z),h,mat,face=face,lod=lod)
def wear(obj,face,sites,seed):
    patina.exposed(obj,'coated',face=face,sites=sites,seed=seed,intensity=1.42,floor_wear=False)

case=p.loft('Drawn cabinet',[(-193,314,166,11),(-190,320,172,12),(190,320,172,12),(193,314,166,11)],blue,axis='Y')
wear(case,'-X',[(.11,.09,17),(.39,.92,12),(.83,.04,20)],12)
for x in (-144,144):
    box('Runner gasket '+str(x),black,(x,0,86.5),(13,364,1),.35)
    runner=box('Cabinet runner '+str(x),trim,(x,0,88.5),(11,362,3),1.35)
    wear(runner,'+Z',[(.5,.08,10),(.5,.71,13)],32+x//12)
    for y in (-169,169):
        bolt('Runner screw '+str((x,y)),(x,y,90),'Z',1,2.3)
for sign in (-1,1):
    tag='Front' if sign<0 else 'Rear'
    gasket=p.frame(tag+' seal',(0,194*sign,0),(320,172,12),(301,153,7),2,black,axis='Y')
    rim=p.frame(tag+' bumper',(0,201*sign,0),(332,182,15),(303,155,8),12,trim,axis='Y')
    wear(rim,'-Y' if sign<0 else '+Y',[(.045,.035,22),(.24,.045,13),(.79,.024,17),(.93,.06,23),(.17,.97,18),(.98,.7,12)],sign+17)
    face=p.loft(tag+' chassis',sorted([(193*sign,304,156,8),(204*sign,304,156,8),(205*sign,302,154,7)]),panel,axis='Y')
    if sign<0:
        front=face
    for x in (-145,145):
        for z in (-70,70):
            bolt(tag+str((x,z)),(x,205*sign,z),d=sign)
for x in (-131,131):
    for y in (-170,170):
        roundpart('Isolation foot '+str((x,y)),rubber,'Z',(x,y,-86),[(-14,12),(-13,14),(-3,15),(0,13)])
for side in (-1,1):
    for y in (-112,112):
        k=str((side,y))
        roundpart('Handle pivot '+k,black,'X',(160*side,y,0),[(0,24),(side*3,24),(side*4,22)])
        roundpart('Pivot boss '+k,steel,'X',(164*side,y,0),[(0,17),(side*2,18),(side*7,16)])
        bolt('Bail screw '+k,(175*side,y,0),'X',side,5)
        box('Bail tang '+k,dark,(173*side,y,0),(4,28,28),1)
        box('Grip ferrule '+k,steel,(173*side,y*100/112,0),(14,9,25),2)
    grip=box('Folding handle '+str(side),rubber,(173*side,0,0),(13,200,24),4)
    for j in range(-7,8):
        box('Grip rib '+str((side,j)),rubber,(179.5*side,j*10,0),(1.4,3,17),.5,1)
    for j in range(22):
        y=38+j*6
        box('Side louvre '+str((side,j)),dark,(160.4*side,y,51),(1,3,30),.35)
        box('Louvre lip '+str((side,j)),blue,(161.2*side,y-1.8,51),(2.4,2.6,32),.7)
for j in range(21):
    x=12+j*6
    box('Top slot '+str(j),black,(x,133,86.25),(3,71,.6),.2)
    box('Top flange '+str(j),blue,(x-2,133,87),(2.7,72,2.3),.7)

# Filter cartridge and reticle
cx=-75
def frame(name,y,out,inside,depth,mat):
    return p.frame(name,(cx,y,15),out,inside,depth,mat,axis='Y')
frame('CRT gasket',-206,(137,116,10),(116,96,6),2,black)
hood=frame('CRT shade',-213,(135,114,9),(111,91,5),12,trim)
frame('Inner return',-216,(113,93,6),(106,86,4),5,black)
frame('Filter retainer',-219,(137,116,10),(110,90,5),2,steel)
screen=p.loft('Phosphor window',[(-215,109,89,5,0,15),(-214,111,91,5,0,15),(-205,111,91,5,0,15)],glass,axis='Y')
screen.location.x -= .075
for x in [-136,-14]:
    for z in [-36,66]:
        bolt('Screen screw '+str((x,z)),(x,-220,z),r=2.2)
for j in range(-5,6):
    x=cx+j*10
    box('Vertical '+str(j),grid,(x,-215.03,15),(.26,.065,80),0,1)
for j in range(-4,5):
    z=15+j*10
    box('Horizontal '+str(j),grid,(cx,-215.03,z),(100,.065,.26),0,1)
for j in range(-24,25):
    if j==0:
        continue
    box('Time tick '+str(j),grid,(cx+j*2,-215.04,15),(.19,.08,1.5),0,0)
    if abs(j)<20:
        box('Volt tick '+str(j),grid,(cx,-215.04,15+j*2),(1.5,.08,.19),0,0)
for ch in (1,2):
    points=[]
    for i in range(121):
        x=i/120
        z=10+19*math.sin(4*math.pi*x) if ch==1 else -10+5*math.sin(4*math.pi*x+.6)
        points.append((cx-50+100*x,-215.12,z+5))
    for i,(a,b) in enumerate(zip(points,points[1:])):
        form('Trace '+str((ch,i)),mint,2,'rod',a,b,.51,6)
def dial(name,x,z,r,scale,legend,accent=False):
    s.ring(name+' seat',(x,-205,z),r+1.7,r-1,2,dark,segments=32)
    roundpart(name+' skirt',steel,'Y',(x,-205,z),[(-5,r-.5),(-4,r),(-1,r),(0,r-1)])
    roundpart(name+' grip',black,'Y',(x,-205,z),[(-18,r*.72),(-17,r*.8),(-6,r*.8),(-5,r*.72)])
    for j in range(18):
        a=math.pi*j/9
        boxxy=(x+.79*r*math.sin(a),-216,z+.79*r*math.cos(a))
        form(name+' flute '+str(j),dark,1,'rod',(boxxy[0],-211,boxxy[2]),(boxxy[0],-221,boxxy[2]),.65,6)
    box(name+' index',ivory,(x,-210.1,z+r*.88),(1.5,.25,r*.22),0,2)
    roundpart(name+' insert',nickel,'Y',(x,-205,z),[(-19,r*.62),(-18,r*.67)])
    if accent:
        roundpart(name+' gain',orange,'Y',(x,-205,z),[(-27,5.5),(-26,6.4),(-19,6.4)])
        label(name+' cal','CAL',x,z,3.8,ivory,-232)
    if scale:
        for j,t in enumerate(scale):
            a=math.radians(32*j-160)
            label(name+' division '+str(j),t,x+(r+6)*math.sin(a),z+(r+6)*math.cos(a),3.7)
    if r>7:
        label(name+' caption',legend,x,z+r+12,5.2)
def socket(name,x,z,y=-205,side=-1):
    pos=(x,y,z)
    def sleeve(part,mat,profile):
        form(name+part,mat,2,'tube','Y',pos,[(d*side,r) for d,r in profile],36)
    roundpart(name+' nut',steel,'Y',pos,[(0,10),(side*3,10)],6)
    sleeve(' collar',nickel,[(3,8),(6,8),(6,6.1),(3,6.1)])
    sleeve(' barrel',steel,[(6,6.5),(17,6.5),(18,6),(18,5.2),(6,5.2)])
    roundpart(name+' ceramic',ivory,'Y',pos,[(side*3,5.2),(side*10,5.2)])
    sleeve(' contact',s.material('brass'),[(10,1.8),(15,1.8),(15,.85),(10,.85)])
    for k in (-1,1):
        roundpart(name+' bayonet '+str(k),nickel,'X',(x,y+side*13,z),[(k*6,1.4),(k*8,1.4)],12)
badge=box('Model plate',trim,(23,-206,65),(48,2,18),.9)
s.marked('Model identity','S 80',badge,23,65,13,ivory,essential=True)
label('Bandwidth','DUAL TRACE   80 MHz',96,65,7.4,lod=2)
for ch,x in enumerate((21,76),1):
    name='CH '+str(ch)
    dial(name,x,19,16,['5','2','1','.5','.2','.1','.05','.02','.01','.005','.002'],'V / DIV',True)
    socket(name,x,-49)
    label(name+' source',name,x,-30,8,lod=2)
    label(name+' rating','1M   20pF',x,-66)
    box(name+' slot',black,(x,-206,-11),(35,2,6),1)
    box(name+' switch',trim,(x-10,-211,-11),(8,9,7),1)
    label(name+' mode','AC    GND    DC',x,-19,4.1)
dial('Sweep',126,19,16,['50','20','10','5','2','1','.5','.2','.1','.05','.02'],'ms / DIV',True)
dial('Trigger',126,-53,10,[],'LEVEL')
for j,(x,t) in enumerate(zip((-126,-92,-57,-23),('INTENS','FOCUS','X POS','Y POS'))):
    dial(t,x,-57,7,[],t)
    label(t+' legend',t,x,-70,4.6)

# Power switch and reference terminal
box('Power escutcheon',black,(126,-206,-11),(29,2,14),.9)
box('Rocker',orange,(126,-210,-11),(21,6,10),1.3)
label('Switch','I     O',126,-11,5.2,ivory,-213)
label('Main','POWER',126,-22,4.4)
roundpart('Calibration seat',dark,'Y',(49,-205,-49),[(-3,7),(0,7)])
roundpart('Calibration post',nickel,'Y',(49,-205,-49),[(-12,4),(-10,4.5),(-9,2.5),(-4,2.5),(-3,4)])
label('Reference','CAL',49,-35,5.2)
label('Pulse','1 V',49,-64,4.2)
for x in (21,76,126):
    box('Scale underline '+str(x),ink,(x,-205.03,45),(28,.065,.48),0,1)
for x in (49,101):
    box('Panel divider '+str(x),ink,(x,-205.03,6),(.4,.065,78),0,1)
box('Channel group',trim,(48,-205.03,-24),(99,.065,.65),0,1)
# Rear service panel
def rear(name,text,x,z,h=5,mat=ink,y=205):
    label(name,text,x,z,h,mat,y,'+Y')
box('Fan recess',black,(-76,206,0),(122,2,112),.9)
p.frame('Fan guard',(-76,209,0),(127,116,6),(116,105,3),4,trim,axis='Y')
for i in range(16):
    box('Cooling vane '+str(i),trim,(-76,209,-49+i*6.5),(119,5,3.1),1.2)
for x in (-134,-18):
    for z in (-52,52):
        bolt('Fan fastener '+str((x,z)),(x,211,z),d=1,r=2)
rear('Vent legend','KEEP CLEAR',-76,65)
for x,t in ((14,'Z INPUT'),(60,'CH 2 OUT')):
    socket(t,x,39,205,1)
    rear(t+' label',t,x,59)
box('Power inlet flange',black,(104,208,-31),(65,6,55),2)
box('Mains recess',dark,(104,212,-31),(40,2,25),.7)
p.frame('Mains shroud',(104,218,-31),(40,25,4),(34,19,2),10,black,axis='Y')
for x,z in [(97,-34),(111,-34),(104,-27)]:
    box('Pin '+str(x),nickel,(x,218,z),(2,10,4),.4)
for x in (77,131):
    bolt('Power screw '+str(x),(x,211,-31),d=1)
rear('Mains','115 V   60 Hz',104,4)
rear('Input','65 W MAX',104,-67)
roundpart('Fuse body',black,'Y',(42,205,-31),[(0,13),(5,13),(6,11),(11,11)])
bolt('Fuse cap',(42,216,-31),d=1,r=8)
rear('Fuse','FUSE   1 A',42,-12)
rear('Slow','SLOW',42,-51)
box('Serial plate',trim,(110,206,42),(61,2,33),.8)
rear('Series','S 80',110,50,8,ivory,207)
rear('Number','NO.  01243',110,35,5,ivory,207)
for x in (84,136):
    bolt('Plate '+str(x),(x,207,42),d=1,r=1.6)
