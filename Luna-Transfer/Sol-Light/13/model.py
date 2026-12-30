import stock as s
import controls as ctl
import patina
import press
import craft as c
from make_target import form
import math

def finish(kind,color):
    return s.material(kind,color)
black=s.material('seal')
steel=c.finish('Satin nickel',(.42,.46,.49),.88,.34,'brushed',.037,.002)
ink=s.material('ink')
blue=c.finish('Marine enamel',(.055,.13,.165),0,.38,'fine',.14,.015)
rubber=c.finish('Moulded grip',(.028,.035,.04),0,.49,'rubber',.16,.024)
deck=c.finish('Powder coat',(.042,.055,.064),0,.41,'fine',.15,.016)
cap=c.finish('Key tops',(.059,.075,.081),0,.35,'fine',.12,.009)
knurl=c.finish('Gain knurl',(.095,.116,.122),.65,.34,'fine',.15,.013)
rim=c.finish('Bead blasted trim',(.062,.077,.082),.68,.36,'cast',.16,.012)
red=finish('enamel',(.72,.045,.018))
mint=finish('ink',(.32,.88,.72))
glass=c.finish('Smoked lens',(.009,.024,.031),0,.18,'fine',.045,.001)
def box(n,m,x,y,z,w,d,h,b=1,l=2):
    return form(n,m,l,'box',(x,y,z),(w,d,h),b)
def disc(n,m,x,y,z,r,d,a='Y',l=2):
    bevel=min(.25,d*.25)
    segments=16 if r<=2.7 else 32
    return form(n,m,l,'turn',a,(x,y,z),[(0,r-bevel),(bevel,r),(d-bevel,r),(d,r-bevel)],segments)
def mark(n,t,o,x,z,h,m=ink,f='-Y',e=False):
    s.marked(n,t,o,x,z,h,m,face=f,essential=e)
body=box('Chassis',blue,0,0,65,72,34,126,4)
front=box('Control deck',deck,0,-18,65,67,2,120,.65)
patina.exposed(front,'coated',sites=[(.08,.05,4),(.91,.68,3)],floor_wear=False,intensity=1.1)
patina.exposed(body,'coated',face='-X',sites=[(.32,.13,7),(.74,.87,5)],floor_wear=False)
for i,x in enumerate((-36,36)):
    side=['Left','Right'][i]
    guard=box(side+' bumper',rubber,x,0,65,7,36,126,3)
    patina.track(guard,'rubber',face='-X' if not i else '+X',start=(.24+i*.47,.22+i*.15),end=(.59-i*.23,.71-i*.13),radius=7,seed=12+i)
    for j in range(7):
        tread=box(side+' tread '+str(j),rubber,x*1.103,0,29+j*8,3,25,4.6,1.35,1)
        if 1<=j<=5:
            start,end,pressure=[(.18,.51,.68),(.28,.77,1.1),(.39,.81,1.45),(.32,.63,1.27),(.16,.44,.82)][j-1]
            if i:
                start,end,pressure=1-end,1-start,pressure*.72
            patina.track(tread,'rubber',face='-X' if not i else '+X',start=(start,.35+j*.04),end=(end,.68-j*.03),radius=2.4,seed=40+j+i*8,intensity=pressure)
    for z in (12,118):
        n=side+' mount '+str(z)
        s.ring(n,(x*.78,-19,z),3.3,2.45,1,black)
        disc(n+' bolt',steel,x*.78,-20,z,2.4,1.1,l=1)
        box(n+' slot',black,x*.78,-20.04,z,3,.1,.55,.04,0)
    base=box(side+' post',blue,x*.56,0,131,28,28,6,1.5)
    rail=box(side+' wind guard',blue,x*1.01,0,143,5,29,30,2)
    patina.exposed(rail,'coated',face='-X' if not i else '+X',sites=[(.24+i*.46,.87-i*.16,6),(.72-i*.53,.21+i*.22,4)],floor_wear=False,intensity=1.4,seed=31+i)
    box(side+' guard foot',black,x*1.01,0,128,5,29,2,.6)
    for z in (135,151):
        disc(side+' guard bolt '+str(z),steel,x*1.01,-15.1,z,1.6,.6,l=1)
    for j,(z,r,d,m) in enumerate([(134,12,4,black),(138,11,2,red),(140,11.5,3,steel),(143,9.55,21,rubber),(164,11.5,2,steel)]):
        disc(side+(' capsule' if j==3 else ' mount ring '+str(j)),m,x*.54,0,z,r,d,'Z')
    for j in range(7):
        s.ring(side+' grille '+str(j),(x*.54,0,143+j*3),11.5,9.5,1.25,steel,2,24,'+Z')
    for j in range(6):
        angle=j*math.pi/3
        box(side+' grille stay '+str(j),knurl,x*.54+9.65*math.cos(angle),9.65*math.sin(angle),153.5,1.1,1.1,21,.22,1)
    s.ring(side+' inlet',(x*.54,0,166),10,8,1,black,2,32,'+Z')
    disc(side+' mesh',black,x*.54,0,166,8.1,.45,'Z')
    for j in range(-4,5):
        span=2*math.sqrt(64-(j*1.6)**2)
        box(side+' wire '+str(j),knurl,x*.54,j*1.6,166.55,span,.38,.2,.06,0)
        box(side+' cross wire '+str(j),knurl,x*.54+j*1.6,0,166.75,.38,span,.2,.06,0)
    collar=s.ring(side+' combo',(x*.5,0,2),13,10,2.3,black,2,40,'-Z')
    patina.exposed(collar,'plastic',face='-Z',sites=[(.49,.08+i*.84,4)],floor_wear=False,seed=55+i)
    s.ring(side+' socket',(x*.5,0,2),10,9.3,1.4,steel,2,32,'-Z')
    s.ring(side+' jack',(x*.5,0,2),4.5,3.25,1.5,steel,2,32,'-Z')
    disc(side+' jack well',black,x*.5,0,1.75,9.35,.25,'Z')
    for j,(a,b) in enumerate([(-6,2),(6,2),(0,-6.5)]):
        s.ring(side+' contact '+str(j),(x*.5+a,b,1.75),1.6,1.05,1.25,knurl,1,16,'-Z')
    box(side+' keyway',black,x*.5,8.4,1.2,3,2,1.1,.18,1)
    mark(side+' channel',str(i+1),front,x*.5,10,5)
for x in (-33,33):
    box('Foot '+str(x),rubber,x,0,.5,8,28,3,.8)
screen=box('Stereo window',glass,0,-19.75,91,56,1.5,40,.65)
press.frame('Display seal',(0,-20,91),(61,45,3.5),(56,40,2),2,black,axis='Y')
press.frame('Display lip',(0,-21.25,91),(60,44,3.2),(54,38,1.8),.5,rim,axis='Y',steps=7)
mark('Timer','00:17:42',screen,0,104,7,ink,e=True)
mark('Rate','48 kHz   24 BIT',screen,0,77,3.4,mint)
for i,z in enumerate((95,87)):
    mark('Track '+str(i),'LR'[i],screen,-23,z,4)
    for j in range(24):
        h=1+4*abs(math.sin(j*.47+i)*math.cos(j*.95))
        box('Peak %d %d'%(i,j),mint if j<21 else red,-18+j*1.78,-20.55,z,.99,.12,h,.05,2)
mark('Model','FJORD   R4',front,0,117,5)
for x,t in [(-20,'STOP'),(0,'PLAY'),(20,'MARK')]:
    parts=ctl.push_key(t,(x,-19,60),(16,9,4),(black,blue,cap,ink),t)
    for part in parts:
        if part.type=='MESH' and part.active_material==cap:
            start,end,pressure={-20:((.26,.57),(.62,.38),1.18),0:((.35,.29),(.74,.62),1.42),20:((.55,.52),(.79,.68),.62)}[x]
            patina.track(part,'plastic',start=start,end=end,radius=2.4,seed=70+x,intensity=pressure)
dial=ctl.selector('Input',(0,-19,35),10,8,(steel,knurl,blue),black,red,ink,ticks=10,lod=2,segments=40)
for part in dial:
    if part.type=='MESH' and part.active_material==blue:
        patina.exposed(part,'coated',sites=[(.21,.71,2.4),(.78,.37,2)],floor_wear=False,seed=65)
mark('Gain','GAIN',front,0,15,3.8)
s.ring('Record guard',(-22,-19,35),9,7,3,black)
rec=disc('Record key',red,-22,-24,35,6.6,5)
mark('Record','REC',rec,-22,35,4)
patina.track(rec,'plastic',start=(.3,.35),end=(.61,.64),radius=3,seed=72)
ctl.push_key('Menu',(22,-19,35),(14,10,4),(black,blue,cap,ink),'MENU')
rear=box('Battery door',rubber,0,18,45,52,2,74,.8)
mark('Cell legend','4 x AA',rear,0,56,5,ink,'+Y')
mark('Voltage','6 V   DC',rear,0,49,3,ink,'+Y')
for i,x in enumerate((-15,-5,5,15)):
    cell=box('Cell '+str(i),black,x,19.3,36,8,.6,13,.25,1)
    mark('Pole '+str(i),'+' if i%2 else '-',cell,x,36,4,ink,'+Y')
patina.exposed(rear,'rubber',face='+Y',sites=[(.08,.1,6),(.77,.84,5)],floor_wear=False)
for j in range(5):
    ridge=box('Latch ridge '+str(j),rubber,0,19.5,18+j*2.4,20,1,1.4,.4,1)
    patina.track(ridge,'rubber',face='+Y',start=(.32+j*.03,.42),end=(.72+j*.02,.6),radius=1.6,seed=80+j,intensity=.7+j*.15)
clip=box('Belt spring',steel,0,22,101,25,2,45,.8)
patina.track(clip,'metal',face='+Y',start=(.2,.13),end=(.28,.75),radius=4)
box('Clip root',black,0,19,116,25,4,12,1)
box('Clip return',steel,0,20.75,80,25,3.5,4,.7)
for x in (-8,8):
    disc('Spring screw '+str(x),black,x,23,116,2.7,1.2)
    box('Spring slot '+str(x),steel,x,24.21,116,3.3,.05,.55,.02,0)
tag=box('Serial plate',deck,0,23.25,101,21,.5,7,.2,1)
mark('Serial','R4 / 0182',tag,0,101,3.2,ink,'+Y')


