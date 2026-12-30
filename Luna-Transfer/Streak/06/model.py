import craft as c, stock as s, controls as ctl, press as p, patina, math
import housing
from make_target import form

c.reset()
shell=s.material('coated',(0.30,0.245,0.145),'Warm grey enamel')
edge=s.material('dark',name='Oxidised dark steel')
steel=s.material('steel',name='Machined nickel steel')
nickel=s.material('nickel',name='Soft nickel')
brass=s.material('brass',name='Aged brass')
rubber=s.material('rubber',name='Black elastomer')
cream=s.material('enamel',(0.83,0.75,0.56),'Ivory enamel')
ink=s.material('ink',(0.91,0.82,0.61),'Warm print')
red=s.material('enamel',(0.57,0.12,0.075),'Signal vermilion')
reel=s.material('plastic',(0.42,0.46,0.43),'Smoked clear reel resin')
tape=s.material('coated',(0.105,0.047,0.022),'Oxide tape')
head=s.material('dark',name='Head alloy')

# 340 x 245 x 142 mm die-cast cabinet, with formed shoulder and removable rear service door.
body=housing.cabinet('Luna ST-06 die-cast cabinet',(0,0,124),340,246,142,shell,edge,door=True,door_text='SERVICE / 24V',lod=2,legend=ink)
front=body['front_y']
# Floated perimeter reveal and broad flush front deck.
form('Front pressed control deck',shell,2,'box',(0,front-2.6,124),(320,5.2,225),5)
form('Front shadow gasket',rubber,2,'box',(0,front-5.7,124),(316,1.2,221),2)
form('Lower cast rail',edge,2,'box',(0,front-5.1,22),(310,3.8,13),3)
form('Upper bright lip',steel,1,'box',(0,front-5.0,234),(306,2.8,2.0),.8)

# The operator's plane is a shared datum; paired 4 inch reels and six-spoke webs.
fy=front-5.25
for idx,x in enumerate((-76,76)):
    tag='Supply' if idx==0 else 'Takeup'
    z=176
    # Resin reel is an open, genuinely hollow flanged frame. Nested rings remain visible.
    s.ring(tag+' reel outer flange',(x,fy-0.15,z),55,46,2.4,reel,lod=2,segments=72)
    s.ring(tag+' reel inner web',(x,fy-2.65,z),45.5,40.5,1.6,reel,lod=2,segments=64)
    s.ring(tag+' hub collar',(x,fy-4.15,z),18,10,2.2,steel,lod=2,segments=48)
    s.ring(tag+' spindle ferrule',(x,fy-6.25,z),10.5,5.1,3.4,brass,lod=2)
    form(tag+' spindle',steel,2,'turn','Y',(x,fy-8,z),[(-3,5.4),(0,6),(2,5.4),(3,4.8)],32)
    # Radial bridge spokes join the inner and outer reel rings, each with seated rivets.
    for j in range(6):
        a=math.radians(j*60)
        r0,r1=18.0,40.0
        form(tag+' web spoke %02d'%j,steel,1,'rod',(x+r0*math.cos(a),fy-3.35,z+r0*math.sin(a)),(x+r1*math.cos(a),fy-3.35,z+r1*math.sin(a)),1.35,10)
        form(tag+' spoke pin %02d'%j,brass,0,'turn','Y',(x+r0*math.cos(a),fy-4.5,z+r0*math.sin(a)),[(-.8,2.1),(.3,2.1),(.7,1.5)],16)

# Continuous tape passes the three polished head faces between the reels.
path=[(-121,163),(-112,139),(-74,130),(-46,126),(-35,128),(-28,119),(-8,119),(8,119),(29,121),(35,131),(72,137),(111,146),(121,166)]
verts=[]
for x,z in path:
    # The stock rides in front of the head poles, where it visibly contacts them.
    verts.extend([(x,fy-8.1,z-1.5),(x,fy-8.1,z+1.5),
                  (x,fy-7.1,z+1.5),(x,fy-7.1,z-1.5)])
faces=[]
for i in range(len(path)-1):
    a,b=4*i,4*(i+1)
    faces.extend([(a,a+1,b+1,b),(a+3,a+2,b+2,b+3),
                  (a+1,a+2,b+2,b+1),(a+3,a,b,b+3)])
faces.extend([(0,3,2,1),(4*(len(path)-1),4*(len(path)-1)+1,
                           4*(len(path)-1)+2,4*(len(path)-1)+3)])
c.solid('Threaded oxide tape',verts,faces,tape,lod=2,smooth=True)
# Three separate head shoes and bevelled working tips, safely below reel hubs.
for i,(x,z,w) in enumerate(((-17,119,9),(0,119,8),(17,119,9))):
    form(('Erase','Record','Playback')[i]+' head shoe',steel,2,'box',(x,fy-4.2,z),(w,5.0,17),1.6)
    form(('Erase','Record','Playback')[i]+' polished pole',nickel,2,'box',(x,fy-7.1,z),(w*.54,1.0,7.2),.48)
    form('Head guard foot %d'%i,edge,2,'box',(x,fy-4.4,z-9.5),(w+3,5.8,2.8),.7)
# Tape guides: open polished eyelets on both sides of the head stack.
for x,z in ((-35,128),(35,131)):
    s.ring('Tape guide eyelet',(x,fy-3.0,z),4.4,2.0,3.8,nickel,lod=2,segments=32)
c.ink('Supply reel legend','SUPPLY',-76,front-6.309,109,2.8,ink,lod=2)
c.ink('Takeup reel legend','TAKE-UP',76,front-6.309,109,2.8,ink,lod=2)
c.ink('Transport family legend','TAPE PATH / THREE HEAD',0,front-6.309,104,2.7,ink,lod=2)

# Functional territories remain clear: speaker left, controls center, meter and ports right.
# Perforated acoustic grille with cavity, rolled perimeter and matching slot geometry.
p.frame('Speaker rolled bezel',(-107,front-6.0,68),(86,75,6),(77,66,4),2.3,steel,axis='Y',lod=2,steps=5)
form('Speaker dark well',edge,2,'box',(-107,front-4.4,68),(75,1.1,64),3)
for row in range(7):
    z=40+row*9
    for col in range(7):
        x=-134+col*9
        # Short dark perforations read as stamped grille holes; bright pressed lip at edges.
        s.ring('Speaker perforation', (x,front-5.55,z),2.8,1.65,.8,edge,lod=1,segments=16)

# Small VU instrument with open bezel, actual scale and retained pointer.
mx,mz=-3,72
p.frame('VU cast bezel',(mx,front-6.0,mz),(78,48,7),(69,39,4),2.5,edge,axis='Y',lod=2,steps=6)
scale=form('VU ivory scale',cream,2,'box',(mx,front-6.0,mz),(67,1.4,37),3)
# Scale ticks and the red pointer are physical and remain at functional LOD.
for i in range(9):
    x=mx-28+i*7
    form('VU graduation %02d'%i,ink,2,'box',(x,front-7.0,mz+13),(0.9,1.2,5 if i%2==0 else 3),.25)
form('VU red needle',red,2,'rod',(mx-20,front-7.5,mz-13),(mx+20,front-7.5,mz+11),.85,12)
form('VU pivot cap',brass,2,'turn','Y',(mx,front-8.2,mz-13),[(-.9,2.2),(.8,2.2)],24)
c.ink('Meter legend','LEVEL / VU',mx,front-6.709,mz-10.0,2.0,ink,lod=2)

# Three-position transport selector, record-safe key and mic input in their own lower zones.
ctl.selector('Transport speed',(78,front-7.0,76),17,13,(steel,nickel,edge),rubber,red,ink,ticks=8,labels=['STOP','PLAY','REC','FF'],unit='IPS',lod=2)
ctl.selector('Input gain',(78,front-7.0,39),13,11,(steel,nickel,edge),rubber,cream,ink,ticks=10,labels=None,unit='GAIN',lod=2)
ctl.push_key('Record lock',(127,front-7.0,39),(22,15,7),(edge,red,cream,ink),'SAFE',lod=2)
# Real DIN-style socket with stepped metal sleeve and dark female bore.
s.ring('Microphone socket rim',(127,front-5.2,76),8.2,4.3,4.8,steel,lod=2,segments=32)
s.ring('DIN socket insulator',(127,front-9.2,76),4.2,2.3,1.6,edge,lod=2,segments=24)
for a in range(3):
    ang=math.radians(90+a*120)
    form('DIN pin recess %d'%a,brass,1,'turn','Y',(127+1.25*math.cos(ang),front-10.15,76+1.25*math.sin(ang)),[(-.3,.45),(.3,.45)],12)

# Prominent model identity and operating data, with quiet margins.
ctl.nameplate('Model identity',(-2,front-6.3,37),(74,19),(edge,brass,ink),'LUNA ST-06','MONO / 1 7/8 IPS',screws=True,lod=2)
c.ink('Power instruction','6 x 1.5 V / 4 IN REEL',-2,front-7.009,22,2.6,ink,lod=2)
for x in (-145,145):
    for z in (26,220):
        p.screw('Deck captive screw',(x,front-5.3,z),2.5,2.3,steel,drive='slot',lod=2,axis='Y',direction=-1)

# Carry handle stows flat along the crown; feet and side panels establish believable support.
form('Top handle saddle left',edge,2,'box',(-83,0,249),(34,40,14),5)
form('Top handle saddle right',edge,2,'box',(83,0,249),(34,40,14),5)
form('Stowed carry handle',red,2,'bow',0,[(-83,249,18,15),(-83,268,18,15),(-70,278,18,15),(70,278,18,15),(83,268,18,15),(83,249,18,15)],3.4)
for x in (-128,128):
    form('Rubber isolation foot',rubber,2,'box',(x,0,11),(56,94,14),3)
    form('Foot retaining cup',steel,2,'box',(x,0,20),(48,78,5),2)
# Side ventilation ports with open bores on the observed reference side.
for side in (-1,1):
    x=side*166.5
    for row in range(5):
        z=94+row*11
        p.frame('Side exhaust slot',(x,15,z),(5.0,48,2.0),(2.6,40,1.0),1.0,edge,axis='X',lod=1,steps=3)
    p.screw('Side service screw',(x,44,47),3,2.6,brass,drive='cross',lod=1,axis='X',direction=-side)

# Rear closure is useful and serviceable: hinges, latch, wiring relief and vent field.
rear=body['rear_y']
for x in (-128,128):
    for z in (54,190):
        p.screw('Rear door captive screw',(x,body['door_face_y'],z),3,3,steel,drive='cross',lod=2,axis='Y',direction=1)
for row in range(4):
    z=88+row*10
    form('Rear cooling rib %d'%row,edge,1,'box',(0,rear+2.1,z),(88,2.5,2.0),.8)
form('Rear service plate',brass,1,'box',(0,rear+1.25,51),(116,1.0,24),1.8)
c.label('Rear service legend','ST-06 / SERIES A / 24 V DC',(0,rear+1.75,51),3.0,ink,face='+Y',lod=1)

# Unequal wear tells the operator history: lifted enamel at carry contacts, clean plate seats,
# thumb-polished selectors and less handled side metal. One coherent finish pass per large part.
for obj in (body['body'],body['frame'],body['door']):
    if obj:
        patina.auto(obj,'coated',protected=[((0,70,0),20)],seed=606,intensity=.78,direction='X')
patina.auto(c.bpy.data.objects.get('Front pressed control deck'),'coated',seed=706,intensity=.62,direction='X')
for obj in c.bpy.context.scene.objects:
    if obj.type=='MESH' and ('selector' in obj.name.lower() or 'gain' in obj.name.lower()):
        patina.auto(obj,'metal',seed=1606,intensity=.5,direction='X')
