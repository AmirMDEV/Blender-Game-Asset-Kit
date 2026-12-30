import craft as c
import stock as s
import press as p
import patina
from make_target import form

body = c.finish('Deep petrol enamel',(.026,.095,.105),0,.37,'fine',.12,.009)
trim = c.finish('Satin champagne',(.58,.39,.18),.86,.34,'brushed',.045,.002)
steel = c.finish('Bright nickel',(.53,.55,.56),.92,.28,'brushed',.042,.002)
black = c.finish('Oxide',(.018,.022,.023),.45,.46,'fine')
ivory = c.finish('Ivory fill',(.79,.73,.55),0,.42,'plain')
red = c.finish('Vermilion',(.55,.032,.015),0,.35,'fine')
cream = c.finish('Cream celluloid',(.81,.72,.53),0,.32,'fine')
handle = c.finish('Brown ebonite',(.10,.039,.019),0,.31,'fine',.12,.008)

def box(n,m,x,y,z,w,d,h,b=.25,l=2):
    return form(n,m,l,'box',(x,y,z),(w,d,h),b)

def plate(n,m,y,d,outline,b=.3):
    return form(n,m,2,'plate','Y',y,d,outline,b)

def mark(n,t,o,x,z,h,m=ivory,face='-Y',essential=False):
    s.marked(n,t,o,x,z,h,m,face=face,essential=essential)

def wear(o,sites,seed,face='-Y',process='coated'):
    patina.exposed(o,process,face=face,sites=sites,seed=seed,floor_wear=False)

def screw(n,x,y,z,side):
    p.screw(n,(x,y,z),2.25,.95,steel,drive='slot',lod=1,segments=20,axis='Y',direction=side)

back = p.loft('Back casting',[(3,147,181,6),(3.6,150,184,7),(5.6,150,184,7),(6,149,183,6.5)],body,axis='Y')
box('Internal bed',black,0,2,0,142,2,175,.6)
box('Clearing slide',steel,0,.5,82,126,1,8,.3)
for side in (-1,1):
    x=side*72
    rail=box('Rolled side rail',trim,x,-.25,0,6,6.5,182,1.1)
    box('Side housing',body,x,1.5,0,6,3,180,.6)
    edge=box('Front return',body,x,-4.75,0,6,2.5,182,.65)
    wear(edge,[(.5,.09 if side<0 else .82,7)],11+side)
    for z in (-82,82):
        screw('Case screw',x,-6,z,-1)
        screw('Rear screw',x,6,z,1)

top=box('Register hood',body,0,-4.75,78,138,2.5,28,.6)
box('Window sill',body,0,-4.75,46,138,2.5,4,.35)
box('Window margin',body,68,-4.75,56,2,2.5,16,.3)
bottom=box('Lower apron',body,0,-4.75,-64,138,2.5,56,.6)
for z in (-90,90):
    box('End return',trim,0,-.25,z,138,6.5,4,.7)
wear(top,[(.06,.94,6),(.91,.95,5)],17)
wear(bottom,[(.025,.16,6),(.73,.035,5),(.97,.71,4)],23)
mark('Brand','MERIDIAN',top,0,80,12)
mark('Series','DECIMAL     /     No. 7',top,0,69,5)
mark('Operation','+   ADDITION   +',bottom,0,-55,9)
mark('Hint','RED   :   UP AND LEFT',bottom,0,-68,5)
mark('Reset instruction','PULL BAR TO CLEAR',bottom,0,-78,4)
for z in (-86,88):
    box('Border rule',trim,0,-6.25,z,126,.5,.85,.15,1)

for i,value in enumerate([0,0,0,1,2,4,3]):
    x=-50+18*i
    n=str(i+1)
    rack=box('Register '+n,steel,x,-1.45,14-value*7.5,17.6,2.9,146,.3)
    if i in (1,4,6):
        wear(rack,[(.48,.69+value*.05,4),(.67,.75+value*.05,3)],50+i,process='metal')
    for j in range(10):
        z=-32+j*7.5
        signal=red if j>=10-value else steel
        form('Stylus socket '+n,signal,2,'tube','Y',(x,-2.9,z),[(0,2.55),(-.48,2.55),(-.57,2.36),(-.57,1.72),(0,1.72)],12)
        form('Socket floor '+n,black,2,'turn','Y',(x,-2.9,z),[(-.12,1.72),(0,1.72)],12)
    cell=form('Counter strip '+n,cream,2,'turn','Y',(x,0,56),[(-6.34,6.15),(-6.24,6.25),(-2.9,6.25)],32)
    mark('Reading '+n,str(value),cell,x,56,8.1,black,essential=True)
    p.frame('Window frame '+n,(x,-4.75,56),(18,16,1.4),(12.6,12.6,6.1),2.5,body,axis='Y')
    s.ring('Window seat '+n,(x,-6,56),7.55,6.25,.32,black,segments=32)
    s.ring('Window rim '+n,(x,-6.32,56),7.2,6.15,.45,trim,segments=32)
    # The face is open between the stationary scales.
    scale=box('Scale '+n,body,x-6.5,-4.75,2.25,8,2.5,76.5,.35)
    for j in range(10):
        z=-32+j*7.5
        mark('Index '+n+' '+str(j),str(j),scale,x-6.2,z,6.5,essential=True)
    box('Scale lip '+n,trim,x-2.9,-6.16,1,.55,.32,72,.12,1)
    if i<6:
        divider=box('Track divider '+n,body,x+5,-4.75,-6.5,4.8,2.5,59,.32)
        # Carry channel ends one pitch below the upper stop.
        box('Carry stop '+n,trim,x+5,-4.75,25.4,4.8,2.5,4.8,.4)
        box('Carry guide '+n,black,x+5,-3.05,35.5,3.5,.3,15,.14)
        form('Transfer socket '+n,steel,2,'tube','Y',(x+5,-3.2,31),[(0,1.68),(-.38,1.68),(-.44,1.54),(-.44,1.3),(0,1.3)],12)
        # The stylus crosses the open gap above the last index.
        box('Carry channel '+n,black,x+12.25,-3.05,41.75,11.5,.3,2.5,.12)
        if i in (1,4):
            wear(divider,[(.28,.94,2.8)],92+i)
    else:
        box('Right margin',body,64.8,-4.75,2,8.4,2.5,76,.35)
    box('Hook bridge '+n,trim,x-4,-4.75,43.5,18,2.5,1,.22)
    box('Heel '+n,trim,x-4,-4.75,-35,18,2.5,2,.35)
    if i in (0,3,5):
        wear(scale,[(.81,.06,2.6),(.86,.97,2.2)],31+i)
box('Left margin',body,-64.75,-4.75,4,8.5,2.5,80,.4)
box('Left window margin',body,-64,-4.75,56,10,2.5,16,.3)
box('Right return',body,66,-4.75,42,6,2.5,4,.35)
box('Lower return',body,66,-4.75,-35,6,2.5,2,.35)
for x in (-61,61):
    box('Reset guide',black,x,1.6,89,5,3.2,6,.5)
    box('Pull linkage',steel,x,.5,88,3,1,8,.25)
    form('Reset pull',steel,2,'turn','Z',(x,1.6,0),[(92,2.2),(95,2.2),(96,1.8)],20)
bow=form('Reset bow',trim,2,'bow',1.6,[(-61,96,5,4),(-52,97,5,4),(-20,99,6,5),(20,99,6,5),(52,97,5,4),(61,96,5,4)],2)
wear(bow,[(.43,.64,5),(.55,.52,6)],41,process='metal')

for z in (-44,45):
    box('Pencil saddle',trim,-77,0,z,6,7,7,.75)
    form('Pencil clip',steel,2,'tube','Z',(-81,0,z),[(-3.5,4.4),(-3,4.8),(3,4.8),(3.5,4.4),(3.5,3.5),(-3.5,3.5)],24)
grip=form('Stylus grip',handle,2,'turn','Z',(-81,0,0),[(-51,3.3),(-50,3.5),(-31,3.5),(-28,4.1),(32,4.1),(36,3.5),(54,3.5),(55,3)],32)
wear(grip,[(.35,.32,5),(.59,.43,7),(.64,.49,4)],31,process='plastic')
form('Stylus point',steel,2,'turn','Z',(-81,0,0),[(-81,.45),(-78,.65),(-58,1.45),(-54,3.4),(-51,3.3)],24)
form('Stylus cap',trim,2,'turn','Z',(-81,0,0),[(55,3),(55.5,3.7),(60,3.7),(61,3.1)],24)
for z in (-28,-25,-22,30,33):
    s.ring('Finger band',(-81,0,z),4.27,4,.65,trim,segments=24,face='+Z')

panel=box('Instruction plate',trim,0,6.7,4,116,1.4,132,1)
for x in (-53,53):
    for z in (-56,64):
        screw('Plate rivet',x,7.4,z,1)
for j,(t,z,h) in enumerate([('MERIDIAN',54,12),('DECIMAL ADDER',41,6),('TO ADD',22,8),('DRAW THE PIN DOWN',11,5.6),('IF RED',-5,8),('PUSH UP AND OVER',-16,5.6),('DRAW DOWN ONE PLACE',-25,5.6),('TO CLEAR',-40,8),('PULL THE TOP BAR',-51,5.6)]):
    mark('Guide '+str(j),t,panel,0,z,h,black,'+Y')
for z in (32,-32):
    box('Etched rule',black,0,7.55,z,96,.3,.65,.12,1)
mark('Serial','No.  02184',back,0,-77,6,ivory,'+Y')
wear(back,[(.06,.08,6),(.94,.32,7),(.87,.96,5)],47,'+Y')
wear(panel,[(.08,.04,4),(.96,.84,5)],71,'+Y','metal')
