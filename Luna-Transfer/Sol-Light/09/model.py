import craft as c
import press as p
import patina
import stock as s
import controls as ctl
from make_target import form

def finish(name,color,rough,grain='fine'):
    return c.finish(name,color,0,rough,grain,.085,.005)

navy=finish('Deep ocean polycarbonate',(.026,.065,.094),.38)
black=finish('Graphite overmould',(.018,.023,.026),.56,'rubber')
orange=finish('Signal vermilion',(.78,.083,.018),.42)
grey=finish('Slate switch',(.082,.111,.125),.48)
white=finish('Chalk print',(.85,.89,.82),.42,'plain')
dark=finish('LCD ink',(.012,.037,.042),.37,'plain')
screen=finish('Sea glass LCD',(.23,.43,.36),.23,'plain')
trim=finish('Blue black nylon',(.035,.049,.059),.34)
shadow=finish('Acoustic felt',(.006,.008,.01),.78,'rubber')
metal=c.finish('Marine stainless',(.38,.42,.45),.83,.31,'brushed',.04,.002)
gold=s.material('brass')
def box(n,x,y,z,w,d,h,r,m,l=2):
    return form(n,m,l,'box',(x,y,z),(w,d,h),r)
def label(n,t,x,y,z,h,m=white,f='-Y'):
    return c.label(n,t,(x,y,z),h,m,face=f,resolution=6)
def turn(n,x,y,z,profile,m,axis='Z',l=2):
    return form(n,m,l,'turn',axis,(x,y,z),profile,36)
def case(n,stations,m):
    return p.loft(n,[(y,w,h,r,0,66) for y,w,h,r in stations],m,axis='Y',corner_steps=6)
shell=case('Forward shell',[(-17,57,126,8),(-16,60,129,9),(-13,63,132,10),(-5,64,132,10)],navy)
case('Gasket',[(-5,63,131,10),(-3.8,63,131,10)],black)
case('Chassis',[(-3.8,64,132,10),(7,64,132,10),(9,62,130,9)],navy)
rear=case('Float pack',[(9,60,128,9),(15,60,128,9),(18,55,123,8)],black)
y=s.plane(shell)
def rim(n,z,w,h,r,wall,depth,m):
    return p.frame(n,(0,y-depth/2,z),(w,h,r),(w-2*wall,h-2*wall,r-wall),depth,m,axis='Y')
rim('Display surround',99,52,34,5,2,2.8,black)
rim('Window lip',99,50,32,4,1,2.15,trim)
rim('Display seal',99,48,30,3,1,1.8,grey)
lcd=box('Channel display',0,y-.7,99,46,1.4,28,1.3,screen)
a=s.plane(lcd)
s.marked('Guard channel','16',lcd,8,98,22,dark,essential=True)
label('Channel type','CH',-3,a,107,3.1,dark)
label('Priority','CALL',9,a,87.5,3.1,dark)
box('LCD divider',-7,a-.02,99,.32,.04,23,.015,dark,0)
label('Mode','INT',-14,a,106,4.3,dark)
label('Power','5 W',-14,a,100,4,dark)
label('Standby','DW',-14,a,94,4,dark)
for i in range(4):
    box('Charge bar %d'%i,-18+i*2.5,a-.025,89,1.8,.05,2.7,.02,dark,0)
label('Identity','T I D E   /   V 5',0,y,121,4.7)
for x,z,t in [(-17,71,'16'),(0,71,'SCAN'),(17,71,'+'),(-17,57,'H/L'),(0,57,'WX'),(17,57,'-')]:
    ctl.push_key('Key '+t,(x,y,z),(14,11,3.8),(black,grey,orange if t=='16' else grey,white),t)
rim('Speaker aperture',29,51,39,7,2,2.4,black)
rim('Grille return',29,47,35,5,1.2,1.6,trim)
box('Acoustic membrane',0,y-.26,29,44.6,.52,32.6,3.8,shadow)
for i in range(9):
    z=15+i*3.5
    w=43 if i in (0,8) else 44.6
    box('Speaker vane %02d'%i,0,y-1.39,z,w,1.74,1.65,.5,trim)
for x in (-11,11):
    box('Grille bridge '+str(x),x,y-.72,29,1.4,.45,32.6,.19,black)
label('Water rating','VHF   /   IPX7',0,y,6.5,3)
for side in (-1,1):
    pad=box('Grip flank '+str(side),side*32.4,0,57,1.6,20,78,.78,black)
    face='-X' if side<0 else '+X'
    for i in range(8):
        rib=box('Grip rib %d %d'%(side,i),side*33.35,0,24+5*i,1.1,17,2.4,.49,trim)
        if i in (2,3,4,5,6):
            # The thumb slides up toward transmit. Fingers wrap across the far flank.
            sites=[(.23+.04*i,.54,3.8),(.65,.37,1.7)] if side<0 else [(.72,.56,3.1),(.44,.43,2.2)]
            patina.exposed(rib,'rubber',face=face,sites=sites,seed=i+side,
                           direction='Z' if side<0 else 'Y',intensity=.72+.08*i,floor_wear=False)
p.frame('PTT bezel',(-34.2,0,86),(21,30,4),(17,24,3),2.4,trim,axis='X')
box('Paddle boot',-34.2,0,86,2.4,17,24,2.8,black)
ptt=box('Transmit paddle',-36.4,0,86,2.2,15.6,22,1,orange)
label('Talk','PTT',-37.5,0,85,5.1,white,'-X')
for i in range(3):
    box('Paddle rib %d'%i,-37.68,0,90+i*2,.4,10,.92,.17,orange)
p.frame('Port surround',(34.2,0,92),(19,24,4),(15,20,3),2.4,trim,axis='X')
box('Accessory hatch',35,0,92,4,15,20,1.8,black)
label('Port','MIC',37,0,92,5,white,'+X')
box('Hatch pull',36.8,0,83,1.8,10,2.8,.77,grey)
box('Hatch tether',34.6,0,104,2,10,5,.92,black)
for x in (-19,19):
    box('Dock skid '+str(x),x,-5,-1,15,11,2, .95,black)
for x in (-10,0,10):
    s.ring('Charge insulator '+str(x),(x,4,0),3.5,2.65,.8,black,face='-Z')
    turn('Charge contact '+str(x),x,4,0,[(-1,2.2),(-.8,2.6),(0,2.6)],gold)
turn('Antenna seat',-18,0,132,[(0,9),(1,9),(2,8),(4,8)],black)
turn('Coupling',-18,0,136,[(0,7),(1,7.5),(4,7.5),(5,6)],metal)
s.ring('Coupling seal',(-18,0,136),8,7.5,.6,orange,face='+Z')
turn('Whip',-18,0,141,[(0,6.3),(2,7),(10,7),(13,5),(19,4),(96,3.1),(102,3.1),(104,2.6),(105,1.3)],black)
for i in range(4):
    s.ring('Strain relief %d'%i,(-18,0,143+i*2),7.6,6.95,1,grey,face='+Z')
turn('Volume boot',15,0,132,[(0,11),(2,11),(3,9),(5,9)],black)
turn('Volume crown',15,0,137,[(0,9),(2,10),(13,10),(15,8)],grey)
import math
for i in range(24):
    t=i*math.tau/24
    x=15+9.9*math.cos(t)
    y=9.9*math.sin(t)
    form('Volume rib %02d'%i,black,2,'rod',(x,y,139),(x,y,150),.65,10)
box('Pointer',15,-5,152.1,1.4,5,.2,.09,white)

for x in (-21,21):
    for z in (21,111):
        s.ring('Pack recess %d %d'%(x,z),(x,18,z),3.7,2.75,1.1,trim,face='+Y')
        p.screw('Pack screw %d %d'%(x,z),(x,18,z),2.65,.86,metal,axis='Y',segments=24,drive='hex')
for x in (-20,20):
    for i in range(3):
        box('Pack rail %d %d'%(x,i),x+i*2.5-2.5,18.45,65,1.3,1,57,.46,trim)
box('Clip mount',0,20,106,32,4,20,1.6,navy)
for x in (-14,14):
    box('Hinge lug '+str(x),x,24,106,4,6,12,1.8,navy)
turn('Hinge axle',0,25,106,[(-17,2),(-16,2.2),(16,2.2),(17,2)],metal,'X')
clip=p.loft('Spring clip',[(39,18,3,1.4,0,23),(43,20,3,1.4,0,20.3),(48,21,3,1.4,0,20.3),(63,22,3,1.4,0,26),(99,23,3,1.4,0,27),(106,23,3,1.4,0,27),(111,23,3,1.4,0,28),(120,20,3,1.4,0,31)],grey,axis='Z')
for i in range(4):
    box('Thumb grip %d'%i,0,29.95+i*.53,113+i*1.6,15,1.7,.95,.42,black)
box('Pack ID',0,18.5,25,32,1,16,.45,trim)
label('Serial','V5   /   042',0,19,29,4.3,white,'+Y')
label('Battery','7.4 V   1.8 Ah',0,19,24,3.4,white,'+Y')
label('Charge','DOCK ONLY',0,19,20,3,white,'+Y')
s.ring('Microphone lip',(22,-17,121),2.9,1.8,1.2,black,segments=32)
turn('Microphone mesh',22,-17,121,[(-.45,1.8),(0,1.8)],shadow,'Y')
for i in range(3):
    box('Mesh wire %d'%i,22,-17.53,120.2+.8*i,3,.16,.19,.07,metal,0)
for x in (-14,14):
    s.ring('Hinge collar '+str(x),(x*16/14,25,106),4.1,2.3,1,black,face='+X' if x>0 else '-X')
    p.screw('Hinge pin '+str(x),(x*17/14,25,106),2.3,.8,metal,axis='X',direction=1 if x>0 else -1,segments=24)
for i in range(3):
    box('Clip stop %d'%i,0,18.4,43+i*2,15,.8,1,.38,grey)
patina.exposed(shell,'plastic',sites=[(.065,.21,5),(.07,.52,3),(.88,.065,2)],direction='Z',seed=11,floor_wear=False)
patina.exposed(clip,'plastic',face='+Y',sites=[(.36,.07,4),(.61,.35,2.5)],direction='Z',seed=3,floor_wear=False)
patina.exposed(ptt,'plastic',face='-X',sites=[(.36,.68,4),(.56,.79,2.5)],direction='Z',seed=7,floor_wear=False)

