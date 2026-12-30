import math
import craft as c, stock as s, press as p, patina, controls as ctl
from make_target import form

def finish(n,col,m,r,g='fine'):
    return c.finish(n,col,m,r,g,.04 if m else .12,.002 if m else .009)

silver=finish('Satin aluminium',(.53,.49,.42),.85,.34,'brushed')
chrome=finish('Bright turning',(.65,.67,.69),.95,.24,'turned')
black=finish('Black oxide',(.026,.03,.032),.6,.39)
paint=finish('Graphite enamel',(.055,.065,.07),0,.41)
case=finish('Tobacco wrinkle',(.17,.063,.026),0,.43,'cast')
rubber=s.material('rubber')
cream=s.material('plastic',(.78,.65,.42))
red=s.material('enamel',(.58,.035,.019))
white=s.material('ink',(.94,.86,.66))
ink=s.material('ink',(.01,.012,.015))
tape=c.finish('Oxide',(.068,.024,.012),0,.34,'turned',.055,.002)
def box(n,x,y,z,w,d,h,m,b=.6,l=2):
    return form(n,m,l,'box',(x,y,z),(w,d,h),b)
def disc(n,x,y,z,r,d,m,l=2):
    return form(n,m,l,'turn','Y',(x,y,z),[(-d,r-.35),(-d+.35,r),(0,r)],40)
def screw(n,x,y,z,back=False):
    p.screw(n,(x,y,z),3,1.5,chrome,axis='Y',direction=1 if back else -1,drive='slot',segments=16,lod=1)
def label(n,t,x,y,z,h,m=white,back=False):
    c.label(n,t,(x,y,z),h,m,face='+Y' if back else '-Y')
def wear(o,kind,sites,seed,face='-Y',floor=False):
    patina.exposed(o,kind,sites=sites,seed=seed,face=face,floor_wear=floor)

body=p.loft('Wrap',[( -74,402,324,9,0,175),(-70,406,328,11,0,175),(65,406,328,11,0,175),(71,403,325,10,0,175),(74,396,318,8,0,175)],case,axis='Y')
wear(body,'coated',[(.06,.96,14),(.24,.08,9),(.83,.04,11)],21,'-X')
for side in [-1,1]:
    mount=box('Handle seat '+str(side),side*96,0,341,39,38,4,black,1.6)
    box('Handle ferrule '+str(side),side*96,0,346,32,30,6,silver,2)
    box('Handle lug '+str(side),side*96,0,353,23,23,10,black,3)
    for offset in [-14,14]:
        p.screw('Handle fix %s %s'%(side,offset),(side*96,offset,343),3,1.5,chrome,axis='Z',direction=1,drive='slot',segments=16,lod=1)
form('Carry strap',black,2,'bow',0,[(-96,356,14,19),(-93,371,14,19),(-82,382,14,19),(-63,386,14,19),(63,386,14,19),(82,382,14,19),(93,371,14,19),(96,356,14,19)],2)
grip=box('Leather grip',0,0,386,120,25,19,case,7)
wear(grip,'coated',[(.25,.64,9),(.65,.22,11),(.92,.5,8)],32,'+Z')
for x in [-59,59]:
    box('Grip band '+str(x),x,0,386,6,26,20,chrome,2.8)
for side in [-1,1]:
    for j,y in enumerate([-54,52]):
        foot=form('Foot %s %s'%(side,j),rubber,2,'turn','Z',(side*171,y,0),[(0,16),(2,17),(9,15),(11,13)],24)
        wear(foot,'rubber',[(.25,.09,5)],j+4,floor=True)
    bead=box('Side bead '+str(side),side*195,-75,175,9,2,301,chrome)
    wear(bead,'metal',[(.25,.06,7),(.75,.91,8)],31+side)
panel=box('Deck',0,-76,211,378,4,246,silver,2)
y=s.plane(panel)
wear(panel,'metal',[(.025,.34,11),(.93,.09,14),(.11,.98,11)],9)
console=box('Console',0,-76,51,378,4,74,paint,2)
wear(console,'coated',[(.02,.2,9),(.72,.12,10),(.96,.77,8)],17)
for x in [-181,181]:
    for z in [25,80,101,321]:
        screw('Deck screw %s %s'%(x,z),x,y,z)
for sign,name,R,angle in [(-1,'Supply',66,.34),(1,'Takeup',43,.81)]:
    x=sign*97
    z=245
    disc(name+' table',x,y,z,57,6,black)
    s.ring(name+' trim',(x,y-6,z),55,52,1,chrome)
    disc(name+' hub',x,y-6,z,25,5,chrome)
    disc(name+' back',x,y-11,z,30,2,black)
    s.ring(name+' back rim',(x,y-11,z),88,80,2,silver,segments=64)
    disc(name+' pack',x,y-13,z,R,7,tape)
    disc(name+' core',x,y-20,z,30,2,chrome)
    s.ring(name+' flange',(x,y-20,z),88,80,2,silver,segments=64)
    s.ring(name+' roll',(x,y-22,z),87,85,1,chrome)
    for i in range(3):
        a=angle+i*math.tau/3
        def xy(u,v):
            return (x+u*math.cos(a)-v*math.sin(a),z+u*math.sin(a)+v*math.cos(a))
        outline=[xy(28,-9),xy(81,-18),xy(81,18),xy(28,9)]
        form(name+' rear arm '+str(i),silver,2,'plate','Y',y-12,2,outline,.45)
        arm=form(name+' arm '+str(i),silver,2,'plate','Y',y-21,2,outline,.45)
        if i==1 and sign<0:
            wear(arm,'metal',[(.25,.7,4)],24)
        screw(name+' stud '+str(i),xy(36,0)[0],y-22,xy(36,0)[1])
    disc(name+' clamp',x,y-22,z,21,4,black)
    disc(name+' lock',x,y-26,z,13,5,chrome)
    lock=box(name+' grip',x,y-34,z,23,6,7,paint,2)
    wear(lock,'coated',[(.18,.58,4),(.78,.48,3)],43+sign)
    # External tangent between pack and guide
    dx,dz=-12,103
    a=math.atan2(dx,dz)+math.asin((R-8)/math.hypot(dx,dz))
    nx,nz=sign*math.cos(a),-math.sin(a)
    gx, gz=sign*85,142
    disc(name+' post',gx,y,gz,11,12,chrome)
    disc(name+' guide',gx,y-12,gz,8,9,chrome)
    disc(name+' lip',gx,y-21,gz,11,2,black)
    pts=[(x+nx*R,z+nz*R),(gx+nx*8,gz+nz*8)]
    for j in range(1,13):
        b=a+(math.pi/2-a)*j/12
        pts.append((gx+sign*8*math.cos(b),gz-8*math.sin(b)))
    outline=pts+[(gx+sign*8.22*math.cos(a+(math.pi/2-a)*j/12),gz-8.22*math.sin(a+(math.pi/2-a)*j/12)) for j in range(12,-1,-1)]
    outline.append((x+nx*(R+.22),z+nz*(R+.22)))
    disc(name+' guide cap',gx,y-23,gz,8,2,silver)
    screw(name+' guide screw',gx,y-25,gz)
    form(name+' lead',tape,2,'plate','Y',y-16.5,6.35,outline,0)
box('Tape span',0,y-16.5,133.9,170,6.35,.22,tape,0)
bridge=box('Head bridge',-11,y-6,132,108,12,42,paint,4)
wear(bridge,'coated',[(.11,.87,8),(.8,.14,7)],12)
for i,x in enumerate([-46,-11,24]):
    box('Head '+str(i),x,y-16,141,22,8,14,chrome,2)
    box('Gap '+str(i),x,y-20.3,141,1, .6,12,black,.12)
    screw('Mount '+str(i),x,y-12,119)
for x,t in zip([-46,-11,24],['ERASE','REC','PLAY']):
    label('Head '+t,t,x,y-12,126,6)
disc('Capstan base',56,y,138,7,12,black)
disc('Capstan',56,y-12,138,4,12,chrome)
disc('Pinch mount',56,y,121,14,12,black)
disc('Pinch tyre',56,y-12,121,13,10,rubber)
disc('Pinch cap',56,y-22,121,9,2,silver)
screw('Pinch pivot',56,y-24,121)
plate=box('Badge',-6,y-1,99,106,2,18,black,2)
s.marked('Identity','ORION  7',plate,-23,99,12,white,essential=True)
label('Format','STEREO',25,y-2,102,5)
label('Tracks','4 TRACK',25,y-2,96,5)
for i,(x,t) in enumerate(zip([-151,-113,113,151],['REW','PLAY','STOP','REC'])):
    key=box(t+' bed',x,y-2,125,33,4,26,black,2)
    cap=box(t+' key',x,y-9,125,29,10,22,red if i==3 else cream,3)
    wear(cap,'plastic',[(.22+.14*i,.22,7),(.72,.83,5)],i+31)
    s.marked(t+' legend',t,cap,x,125,8,white if i==3 else ink,essential=True)
for x,t in [(-147,'INPUT'),(147,'OUTPUT')]:
    ctl.selector(t,(x,y,51),19,17,(chrome,black,silver),rubber,red,white,ticks=11,unit='',segments=40)
    label(t+' label',t,x,y,81,7)
    for j in range(11):
        a=(j-5)*.43
        def tick(r):
            return (x+r*math.sin(a),y-.35,51-r*math.cos(a))
        form(t+' graduation '+str(j),white,1,'rod',tick(22),tick(25),.45,6)
for x,t in [(-45,'L'),(45,'R')]:
    n='Meter '+t
    face=box(n,x,y-1,51,78,2,47,cream,3)
    p.frame(n+' bezel',(x,y-3,51),(84,53,5),(74,43,3),6,black,axis='Y')
    for j in range(21):
        a=(j-10)*.064
        length=5 if j%5==0 else 3
        def point(r):
            return (x+r*math.sin(a),y-2.3,30+r*math.cos(a))
        form(n+' tick '+str(j),red if j>15 else ink,1,'rod',point(33-length),point(33),.45,6)
    for j,tick in enumerate(['-20','-10','-5','0','3']):
        a=(j-2)*.32
        label(n+' scale '+str(j),tick,x+38*math.sin(a),y-2,30+38*math.cos(a),4.6,ink)
    label(n+' unit',t+'  VU',x+11,y-2,43,7,ink)
    a=-.21 if x<0 else -.09
    form(n+' needle',red,2,'rod',(x,y-3,32),(x+31*math.sin(a),y-3,32+31*math.cos(a)),.55,8)
    disc(n+' pivot',x,y-2,32,3,2,black)
rear=box('Service panel',0,76,175,374,4,303,paint,5)
b=s.plane(rear,'+Y')
wear(rear,'coated',[(.09,.06,13),(.93,.92,11)],45,'+Y')
for x in [-175,175]:
    for z in [34,155,316]:
        screw('Rear %s %s'%(x,z),x,b,z,True)
for x in [-94,94]:
    box('Grille bed '+str(x),x,b+1,235,150,2,128,black,3)
    for z in [170.5,299.5]:
        for u in [-68,68]:
            screw('Grille fixing %s %s %s'%(x,u,z),x+u,b+6,z,True)
    p.frame('Grille trim '+str(x),(x,b+3,235),(156,134,6),(146,124,4),6,silver,axis='Y')
    for j in range(16):
        box('Vane %s %s'%(x,j),x,b+5,175+j*8,148,6,4,paint,1)
bay=box('Patch bay',0,b+2,89,310,4,86,black,3)
wear(bay,'metal',[(.87,.41,8),(.1,.46,9)],71,'+Y')
for x in [-147,147]:
    for z in [54,124]:
        screw('Bay screw %s %s'%(x,z),x,b+4,z,True)
for i,t in enumerate(['LINE IN','LINE OUT']):
    for j in range(2):
        x=-123+i*82+j*32
        n=t+str(j)
        s.ring(n,(x,b+4,88),12,6,7,chrome,face='+Y')
        s.ring(n+' collar',(x,b+4,88),6,2,8,red if j else cream,face='+Y')
        label(n+' channel','R' if j else 'L',x,b+4,66,7,back=True)
    label(t,t,-107+i*82,b+4,113,8,back=True)
label('Power','AC  240 V',116,b+4,113,8,back=True)
p.frame('Mains',(116,b+9,84),(48,32,5),(38,22,3),10,paint,axis='Y')
for x,z in [(107,82),(125,82),(116,90)]:
    box('Pin '+str(x),x,b+8,z,3,8,5,chrome)
label('Rating','ORION 7    50 Hz    65 W',43,b+4,96,5,back=True)
label('Serial','NO.  07146',43,b+4,81,7,back=True)

