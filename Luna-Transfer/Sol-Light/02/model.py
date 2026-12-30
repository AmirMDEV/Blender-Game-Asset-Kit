from mathutils import Matrix,Vector
import stock as s, press as p, patina
from make_target import form
from math import sin,cos,pi
black=s.material('coated',(.021,.025,.029))
steel=s.material('nickel')
dark=s.material('dark')
hide=s.material('rubber',(.037,.029,.023))
white=s.material('ink',(.87,.79,.61))
red=s.material('enamel',(.58,.036,.011))
glass=s.material('optic',(.009,.025,.037))
gold=s.material('brass')
def box(n,m,x,y,z,w,d,h,b=.4,l=2):
    return form(n,m,l,'box',(x,y,z),(w,d,h),b)
def rotate(o,axis,a):
    center=sum((v.co for v in o.data.vertices),Vector())/len(o.data.vertices)
    o.data.transform(Matrix.Translation(center) @ Matrix.Rotation(a,4,axis) @ Matrix.Translation(-center))
def turn(n,m,x,y,z,profile,a='Y',k=48,l=2):
    return form(n,m,l,'turn',a,(x,y,z),profile,k)
def rim(n,m,x,y,z,r,i,d):
    return s.ring(n,(x,y,z),r,i,d,m)
def printOn(n,t,o,x,z,h,face='-Y',ink=white,e=False):
    s.marked(n,t,o,x,z,h,ink,face=face,essential=e)
def bolt(n,x,y,z,a='Y',direction=-1):
    p.screw(n,(x,y,z),1.5,.78,steel,axis=a,direction=direction,drive='slot',lod=1,segments=16)
def wear(o,face,sites,seed,proc='coated'):
    patina.exposed(o,proc,face=face,sites=sites,seed=seed,intensity=.89)
body=p.loft('Cast chassis',[(3,74,66,5),(5,76,68,5),(114,76,68,5),(116,74,66,5)],black,axis='Z')
foot=box('Base shoe',black,0,0,2,77,69,4,1)
wear(foot,'-Y',[(.87,.45,7),(.14,.25,4)],6)
for x in [-30,30]:
    for y in [-26,26]:
        turn('Foot',steel,x,y,0,[(0,3.8),(.4,4.3),(1.8,4.3),(2.2,3)],'Z',24)
turn('Tripod bush',steel,0,0,0,[(1.5,8),(3,8)],'Z')
turn('Thread well',dark,0,0,0,[(1.4,3.4),(1.6,3.4)],'Z')
lid=box('Hood lid',black,0,0,132,77,68,8,2)
box('Finder collar',steel,0,0,117,76,67,3,.7)
box('Folded finder',dark,0,0,123,73,64,10,1)
for z in [120,124,128]:
    box('Fold seam',black,0,0,z,74,65,1,.35)
wear(lid,'+Z',[(.16,.065,9),(.88,.15,6)],20)
badge=box('Cartouche',steel,0,-34,129,64,3,12,1.4)
name=box('Name enamel',black,0,-35.9,129,60,1,10,.4)
printOn('Signature','V E S P E R',name,0,129,6.7,e=True)
for x in [-27,27]:
    bolt('Badge pin',x,-36.4,129)
top=box('Hood leather',hide,0,0,136.45,69,60,1,.4)
wear(top,'+Z',[(.13,.12,8),(.64,.08,5)],84,'rubber')
box('Finder release',steel,0,-28,137.5,19,3,1.2,.45)
for x in (-24,24):
    box('Lid hinge leaf',dark,x,29,137,13,8,1,.35)
    turn('Lid hinge',steel,x,33,135,[(-7,1.8),(7,1.8)],'X',24)
    p.screw('Lid screw',(x,27,137.5),1.4,.6,steel,axis='Z',direction=1,drive='slot',lod=1,segments=16)
for j in range(5):
    box('Grip rib',dark,j*3-6,-28,138.2,1,2,.3,.1,1)
box('Hood latch',steel,0,-34,119,14,4,5,.7)
for x in [-4,4]:
    bolt('Latch pin',x,-36,119)
panel=box('Focus carriage',black,0,-36,61,72,6,110,2)
wear(panel,'-Y',[(.91,.04,8),(.06,.13,4),(.04,.84,5)],33)
skin=box('Lens leather',hide,0,-39,62,67,1.4,103,.6)
y=s.plane(skin)
for x in [-30,30]:
    for z in [15,110]:
        bolt('Carriage screw',x,y,z)
for n,z,r,g in [('Viewing',83,20,14),('Taking',38,24,11)]:
    rim(n+' mount',steel,0,y,z,r,r-2,4)
    rim(n+' seat',dark,0,y,z,r-2,g,3)
    rim(n+' bezel',black,0,y-3,z,r-2,g,5)
    rim(n+' lip',steel,0,y-8,z,r-2,r-3,1.3)
    baffle=rim(n+' baffle',dark,0,y-8,z,r-3,g,1)
    rim(n+' trim',gold,0,y-9,z,g+1,g,.65)
    turn(n+' glass',glass,0,y-9,z,[(-1.4,g*.68),(-1.3,g*.77),(-1,g*.89),(-.55,g),(.5,g)],'Y')
    rim(n+' inner bevel',dark,0,y-10.3,z,g*.77,g*.69,.34)
    turn(n+' pupil',s.material('optic',(.004,.009,.016)),0,y-10.4,z,[(-1.2,1),(-1.06,g*.32),(-.62,g*.54),(0,g*.7)],'Y')
    for j in range(2):
        rim(n+' thread',black,0,y-9-j*.45,z,g+.55,g,.46)
    for j in range(3):
        a=2*pi*j/3+(.95 if n=='Viewing' else .4)
        rotate(box('Bayonet ear',steel,(r-1.6)*cos(a),y-5,z+(r-1.6)*sin(a),4,3,4,.55),'Y',-a)
    if n=='Taking':
        box('Aperture index bed',steel,0,y-8.8,z+22,4,3.6,3,.4)
        form('Aperture index',red,2,'plate','Y',y-10.6,.3,[(-1.4,z+23),(1.4,z+23),(0,z+20)],.06)
        for j in range(32):
            a=j*pi/16
            rotate(box('Graduation',white,19*cos(a),y-9.08,z+19*sin(a),2.1 if j%4==0 else 1.1,.2,.35,.04,2),'Y',-a)
        for j,t in enumerate(['3.5','4','5.6','8','11','16','22','32']):
            a=(j-1)*pi/4
            printOn('Engraving',t, baffle,15*cos(a),z+15*sin(a),3.1)
for x,t in [(-19,'125'),(19,'8')]:
    box('Scale bezel',steel,x,y-1,62.5,15,2,7,.6)
    scale=box('Scale window',black,x,y-2.5,62.5,13,1,5,.35)
    printOn('Setting',t,scale,x,62.5,3.9,e=True)
for x,z,t in [(-28,48,'S'),(28,48,'F')]:
    turn('Lever pivot',steel,x,y,z,[(-5,3),(0,3)])
    box('Shutter lever',dark,x*.9,y-4,z,9,2,3,.5)
    bolt('Lever screw',x,y-5,z)
    printOn('Selector',t,skin,x,z+6,4)
turn('Sync socket',steel,-27,y,25,[(-4,4),(-3,5),(0,5)])
rim('Socket lip',dark,-27,y-4,25,3.4,2.1,1)
turn('Socket insert',black,-27,y-4,25,[(-.3,2.1),(0,2.1)])
turn('Sync contact',gold,-27,y-4,25,[(-.7,.65),(0,.65)])
turn('Ready light',red,27,y,87,[(-2,2),(-1,3),(0,3)])
rim('Indicator bezel',steel,27,y,87,4,3,1.4)
rim('Release collar',steel,27,y,25,5.4,4,3)
turn('Release plunger',dark,27,y,25,[(-5,3.8),(-3,4),(0,4)])
rim('Cable socket',steel,27,y-5,25,3.6,1.4,.6)
turn('Cable recess',black,27,y-5,25,[(-.1,1.4),(0,1.4)])
tag=box('Lens plate',black,0,y-.6,106,39,1.2,6,.45)
printOn('Lens data','75 mm  1:3.5',tag,0,106,3.6)
for side in [-1,1]:
    face='-X' if side<0 else '+X'
    leather=box('Side grip',hide,side*38.6,0,60,1.5,58,103,.6)
    wear(leather,face,[(.28,.73,9),(.76,.18,6)] if side<0 else [(.84,.59,8),(.21,.09,5)],55+side,'rubber')
    x=side*39.3
    box('Strap anchor',steel,x+side*1.5,12,106,3,15,11,1)
    p.frame('Strap eye',(x+side*4,12,107),(13,18,3),(8,12,2),2,steel)
    for u in [8,16]:
        bolt('Strap stud',x+side*5,u,105,'X',side)
    z=64 if side<0 else 84
    r=20 if side<0 else 15
    def knob(n,m,profile):
        turn(n,m,x,0,z,[(side*a,b) for a,b in profile],'X')
    knob('Spindle',dark,[(0,r-3),(3,r-3)])
    knob('Grip drum',steel,[(3,r-1),(4,r),(11,r),(12,r-1)])
    knob('Dial insert',black,[(12,r-3),(13,r-3)])
    cap=turn('Dial centre',dark,x+side*13,0,z,[(0,r-6),(side*1,r-6)],'X')
    printOn('Dial legend','FOCUS' if side<0 else 'WIND',cap,0,z,4,face)
    for j in range(36):
        a=j*pi/18
        rotate(box('Reed',dark,x+side*7.5,(r-.12)*cos(a),z+(r-.12)*sin(a),7,.68,.55,.12,2),'X',a)
    for j in range(16):
        a=j*pi/8
        rotate(box('Index',white,x+side*13.1,(r-4)*cos(a),z+(r-4)*sin(a),.3,2,.55,.05,2),'X',a)
    box('Pointer',red,x+side*.6,0,z+r+3,1.3,3,4,.35)
    if side>0:
        counter=box('Exposure counter',black,x+2,0,49,4,16,14,1)
        box('Counter eyebrow',steel,x+2,0,56,4,17,1.2,.4)
        printOn('Frame','06',counter,0,49,7,face,e=True)
    else:
        distance=box('Distance plate',black,x-.65,0,35,1.4,46,12,.5)
        for j,t in enumerate(['1','2','5','INF']):
            printOn('Distance',t,distance,-18+j*11,34,4.7,face)
            box('Range tick',white,x-1.4,-18+j*11,38.5,.2,.6,2,.04,1)
        printOn('Units','m',distance,18,34,4,face)
door=box('Rear shell',black,0,35,60,74,4,110,1.5)
wear(door,'+Y',[(.08,.06,8),(.91,.24,5)],41)
back=box('Back leather',hide,0,37.7,58,67,1.5,94,.65)
wear(back,'+Y',[(.8,.67,11),(.11,.16,6)],22,'rubber')
for x in [-25,0,25]:
    turn('Hinge barrel',steel,x,37,112,[(-11,2.6),(11,2.6)],'X',24)
    box('Hinge leaf',dark,x,36,108,17,3,7,.55)
    bolt('Hinge screw',x,37.5,107,'Y',1)
box('Catch bed',steel,0,37,8,26,4,8,.8)
box('Catch tongue',dark,0,39,7,18,3,10,.65)
box('Base keeper',steel,0,36.2,2.5,20,4,3,.6)
for j in range(3):
    box('Catch grip',steel,0,40.6,4+j*1.2,8,.4,.5,.12)
for x in [-13,13]:
    turn('Hinge pin',dark,x,37,112,[(-2,1.6),(2,1.6)],'X',24)
for x in [-6,6]:
    bolt('Catch pin',x,40.5,7,'Y',1)
chart=box('Exposure guide',steel,0,39,66,54,2,50,1.5)
table=box('Guide enamel',black,0,40.4,66,51,1,47,.8)
for j,t in enumerate(['ISO 100   1/125','SUN       16','HAZE      11','CLOUD      8','SHADE    5.6']):
    printOn('Exposure row',t,table,0,82-j*8,4.6,'+Y')
for j in range(4):
    box('Guide ruling',steel,0,40.98,78-j*8,38,.2,.26,.05,1)
for x in [-24,24]:
    for z in [44,88]:
        bolt('Guide rivet',x,40.9,z,'Y',1)

