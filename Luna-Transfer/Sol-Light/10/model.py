import craft as c, stock as s, press as p, patina
from make_target import form
from math import sin, cos, radians

def textured(name,color,pitch,relief):
    mat=c.finish(name,color,0,.48,'cast',.17,relief)
    tree=mat.node_tree
    bump=tree.nodes.get('Bump')
    grain=bump.inputs['Height'].links[0].from_node
    grain.inputs['Scale'].default_value=pitch/2.8
    tint=tree.nodes.new('ShaderNodeMixRGB')
    tint.inputs[0].default_value=1
    tint.inputs[1].default_value=(*(v*.28 for v in color),1)
    tint.inputs[2].default_value=(*(v*1.72 for v in color),1)
    tree.links.new(grain.outputs['Fac'],tint.inputs[0])
    tree.links.new(tint.outputs[0],tree.nodes.get('Principled BSDF').inputs['Base Color'])
    return mat

hide=textured('Petrol grain',(.028,.103,.112),.34,.26)
leather=textured('Grained strap',(.052,.035,.024),.32,.31)
scraped=textured('Abraded boot',(.12,.082,.054),.41,.26)
black=s.material('rubber')
steel=c.finish('Brushed nickel',(.48,.45,.39),.84,.34,'brushed',.04,.002)
gold=c.finish('Honey brass',(.62,.34,.105),.78,.32,'brushed',.04,.002)
cream=s.material('enamel',(.83,.695,.46))
ink=s.material('ink',(.016,.021,.023))
ivory=s.material('ink',(.94,.83,.64))
red=s.material('optic',(.55,.013,.006))
dark=s.material('dark')
grip=c.finish('Moulded phenolic',(.023,.019,.016),0,.36,'fine',.14,.016)
panel_finish=c.finish('Ivory enamel',(.83,.695,.46),0,.4,'fine',.08,.008)

def box(n,m,x,y,z,w,d,h,b=.5,l=2):
    return form(n,m,l,'box',(x,y,z),(w,d,h),b)
def turn(n,m,x,y,z,profile,axis='Y',seg=24,l=2):
    return form(n,m,l,'turn',axis,(x,y,z),profile,seg)
def screw(n,x,y,z,axis='Y',direction=-1):
    p.screw(n,(x,y,z),4,2,steel,axis=axis,direction=direction,drive='slot',segments=12,lod=1)
def wear(o,mode,side,sites,seed,axis='X'):
    patina.exposed(o,mode,face=side,sites=sites,seed=seed,direction=axis,floor_wear=False,intensity=1.05)
def mark(n,t,x,y,z,h,m=ink,side='-Y',l=0):
    c.label(n,t,(x,y,z),h,m,face=side,lod=l,resolution=4)

cab=p.frame('Cabinet',(0,0,120),(620,210,14),(578,168,6),240,hide,axis='Y',lip=4)
patina.exposed(cab,'rubber',face='-Y',sites=[(.016,.052,13),(.041,.026,9),(.085,.022,8),(.17,.031,7),(.29,.018,5),(.89,.029,7),(.978,.053,10),(.014,.946,12),(.057,.978,9),(.134,.984,6),(.965,.972,8)],seed=17,direction='X',floor_wear=False,intensity=1.5)
for side in [-1,1]:
    p.frame('Piping '+str(side),(0,side*116,120),(578,168,6),(571,161,4),8,gold,axis='Y',lip=1)
    for x in [-1,1]:
        for z in [24,216]:
            shoe=box('Corner shoe',scraped if z==24 and x==side else black,x*286,side*121.5,z,44,3,15,1.3)
            box('Corner return',black,x*311,side*109.5,z,2,27,15,.7,1)
            patina.track(shoe,'rubber',face='-Y' if side<0 else '+Y',start=(.13,.18),end=(.88,.37 if x<0 else .62),radius=6,seed=z+3*x+side,intensity=1.5)
    for x in [-299,299]:
        for z in [29,211]:
            screw('Case anchor',x,side*123,z,direction=side)
for side in [-1,1]:
    for y in [-88,88]:
        bumper=box('Side bumper',black,side*312,y,120,4,26,172,1.7)
        if side<0:
            patina.track(bumper,'rubber',face='-X',start=(.44,.09),end=(.63,.65 if y<0 else .42),radius=7,seed=32 if y<0 else 43,intensity=1.3)
        for z in [48,192]:
            screw('Bumper screw',side*314,y,z,'X',side)
for side in [-1,1]:
    heel=box('Lower edge binding',black,0,side*121,22,528,2,11,.9)
    patina.track(heel,'rubber',face='-Y' if side<0 else '+Y',start=(.03,.32),end=(.42 if side<0 else .64,.21),radius=5,seed=29+side,intensity=1.5)
    for start,length in [(-264,61),(-193,26),(-134,11),(214,31)]:
        outline=[]
        for i in range(14):
            x=start+i*length/13
            z=17.4+(.65+1.3*sin(i*1.7+side)**2)*sin(i*3.14159/13)
            outline.append((x,z))
        outline.extend([(start+length,17.1),(start,17.1)])
        form('Scuffed binding',scraped,0,'plate','Y',side*122.04,.12,outline,0)
for x in [-265,265]:
    for y in [-84,84]:
        turn('Stack foot',black,x,y,15,[(-15,15),(-14,17),(-3,19),(0,18)],'Z')
        turn('Foot washer',steel,x,y,0,[(-1,6),(0,7)],'Z',16,1)
for x in [-202,202]:
    box('Vent bed',dark,x,12,226,116,126,2,.7)
    for j in range(9):
        box('Vent louvre',steel,x,12+(j-4)*11,228,110,4,2,.3)
    for y in [-44,68]:
        screw('Vent screw',x,y,227,'Z',1)
for x in [-112,112]:
    box('Strap saddle',steel,x,0,229,42,39,8,3)
    box('Strap keeper',dark,x,0,236,24,32,6,2)
    screw('Keeper bolt',x,0,239,'Z',1)
strap=p.loft('Carry strap',[(x,29,11,4,0,z) for x,z in [(-112,231),(-96,235),(-80,254),(-55,266),(-28,269),(0,270),(28,269),(55,266),(80,254),(96,235),(112,231)]],leather)
for x,z in [(-54,266),(-38,268),(-22,269),(-6,270),(10,270),(26,269),(42,267)]:
    rib=box('Grip rib',leather,x,0,z,7,30,12,1,1)
    patina.track(rib,'rubber',face='-Y',start=(.19,.24),end=(.67,.8),radius=4,seed=x+80,intensity=1.4)
patina.exposed(strap,'rubber',face='+Z',sites=[(.26,.16,7),(.33,.11,9),(.44,.19,12),(.52,.27,10),(.63,.12,8),(.72,.23,6),(.4,.68,9),(.57,.76,7)],seed=23,direction='X',floor_wear=False,intensity=1.5)
for x in [-96,96]:
    turn('Strap rivet',steel,x,0,240,[(0,4),(1,4),(2,3)],'Z',16,1)
box('Chassis',dark,0,0,71,578,204,70,2)
panel=box('Control plate',panel_finish,0,-103,73,578,2,74,.4)
front=s.plane(panel)
wear(panel,'coated','-Y',[(.133,.63,9),(.857,.45,9),(.31,.83,6),(.75,.23,5)],31)
baffle=box('Baffle',hide,0,-91,157,578,18,94,3)
patina.track(baffle,'rubber',face='-Y',start=(.08,.94),end=(.26,.89),radius=6,seed=41,intensity=1.22)
box('Baffle bead',gold,0,-101,112,578,2,4,.8)
box('Badge shadow',dark,0,-102,158,236,4,58,1.6)
badge=box('Badge',cream,0,-105,158,232,2,54,.7)
s.marked('Brand','MARLOW',badge,0,162,37,ink,essential=True)
mark('Series','ATLAS   /   30',0,-106,140,11,ink,l=1)
for x in [-108,108]:
    screw('Badge pin',x,-106,158)
for x in [-250,250]:
    for z in [62,178]:
        base=front if z==62 else -100
        turn('Guard boss',steel,x,base,z,[(-24,7),(-23,8),(-19,9),(-16,8),(-5,7),(-3,10),(0,10)])
        turn('Guard stud',dark,x,base-24,z,[(-2,4),(0,5)],seg=16,l=1)
        turn('Guard rivet',steel,x,base-26,z,[(-2,2),(-1.5,3.4),(0,4)],seg=16,l=1)
    rail=form('Guard rail',steel,2,'rod',(x,-123,62),(x,-123,178),6,24)
    patina.track(rail,'metal',face='-Y',start=(.42,.19),end=(.63,.79 if x<0 else .58),radius=5,seed=52 if x<0 else 62,intensity=1.3)
for x in [-215,215]:
    for z in [124,190]:
        screw('Baffle screw',x,-100,z)
for x in [-211,-176]:
    turn('Toggle washer',dark,x,front,72,[(-1,10),(0,10)])
    turn('Toggle nut',steel,x,front-1,72,[(-4,7),(-3,8),(0,8)],seg=6)
    turn('Switch pivot',dark,x,front-5,72,[(-4,3),(-3,5),(0,5)])
    form('Switch lever',steel,2,'rod',(x,front-8,72),(x,front-23,80),2.6,16)
    tip=turn('Toggle tip',steel,x,front-23,80,[(-5,2),(-4,3.5),(-2,4),(0,3)],seg=16)
    wear(tip,'metal','-Y',[(.39,.57,3)],44 if x<0 and x==-211 else 47)
    mark('Toggle legend','POWER' if x==-211 else 'STBY',x,front,46,8)
s.ring('Pilot bezel',(-143,front,72),11,8,6,gold)
turn('Ruby pilot',red,-143,front,72,[(-10,3),(-8,6),(-5,8),(0,8)])
mark('Pilot legend','ON',-143,front,46,8)
for i,(name,x) in enumerate(zip(['MASTER','PRES','TREBLE','MID','BASS','GAIN'],[-99,-49,1,51,101,151])):
    z=76
    turn(name+' collar',dark,x,front,z,[(-4,13),(-1,16),(0,16)])
    knob=turn(name+' grip',grip,x,front,z,[(-19,12),(-18,14),(-8,14),(-5,16),(-4,15)])
    for k in range(12):
        a=radians(k*30)
        form(name+' flute',grip,1,'rod',(x+14*sin(a),front-17,z+14*cos(a)),(x+14*sin(a),front-8,z+14*cos(a)),1.1,5)
    cap=turn(name+' cap',gold,x,front-19,z,[(-1.4,9.5),(-1.1,10.7),(-.8,11),(0,11)])
    a=radians([-32,52,24,-61,4,78][i])
    form(name+' index',ink,2,'rod',(x,front-20.4,z),(x+9*sin(a),front-20.4,z+9*cos(a)),1.3,8)
    for k in range(11):
        a=radians(k*26-130)
        form(name+' tick',ink,1,'rod',(x+18*sin(a),front,z+18*cos(a)),(x+21*sin(a),front,z+21*cos(a)),.65,4)
    mark(name+' legend',name,x,front,46,8,l=1)
    if i in [0,5]:
        patina.track(knob,'plastic',face='-Y',start=(.09,.27),end=(.24,.83),radius=4,seed=30+i,intensity=1.35)
        patina.track(cap,'metal',face='-Y',start=(.24,.2),end=(.81,.32 if i else .56),radius=3,seed=61+i,intensity=1.25)
def jack(n,x,y,z,side):
    face='-Y' if side<0 else '+Y'
    turn(n+' recess',ink,x,y,z,[(0,3.3),(side*.15,3.3)],seg=24)
    s.ring(n+' gasket',(x,y,z),11,3.3,1,black,face=face,segments=32)
    s.ring(n+' collar',(x,y+side,z),9,4.6,4,steel,face=face,segments=24)
    s.ring(n+' bush',(x,y+side*4.7,z),6,3.3,3.3,dark,face=face,segments=24)
    s.ring(n+' seat',(x,y+side*8,z),4.9,3.3,1,steel,face=face,segments=24)
jack('Input',208,front,72,-1)
mark('Input legend','INPUT',208,front,46,9)
rear=box('Rear plate',panel_finish,0,103,73,578,2,74,.4)
back=s.plane(rear,'+Y')
for x in [-267,267]:
    for z in [47,97]:
        screw('Rear screw',x,back,z,direction=1)
mark('Load warning','CONNECT SPEAKER',-181,back,96,8,ink,'+Y')
mark('Loop legend','FX LOOP',-64,back,96,8,ink,'+Y')
mark('Fuse legend','FUSES',107,back,96,8,ink,'+Y')
for x,t in [(-201,'16 OHM'),(-161,'8 OHM'),(-84,'SEND'),(-44,'RETURN'),(20,'FOOT')]:
    jack(t,x,back,73,1)
    mark(t+' legend',t,x,back,49,8,ink,'+Y')
for x,t in [(87,'HT'),(128,'MAINS')]:
    turn(t+' fuse',grip,x,back,73,[(0,12),(4,12),(5,10),(12,10),(13,8)])
    box(t+' slot',steel,x,back+13,73,13,1,2,.2,1)
    mark(t+' fuse legend',t,x,back,49,8,ink,'+Y')
box('Inlet floor',black,202,back+.5,73,34,1,24,.3)
p.frame('Power inlet',(202,back+4,73),(52,34,5),(34,24,4),8,grip,axis='Y',lip=1)
for x,z in [(192,70),(212,70),(202,80)]:
    box('Power pin',steel,x,back+3,z,2,6,5,.25)
mark('Mains voltage','230 V   AC',202,back,49,8,ink,'+Y')
for x in [-214,210]:
    box('Transformer',dark,x,22,147,98,90,82,5)
    for y in [65]:
        box('Lamination clamp',steel,x,y,147,100,14,84,2)
        for u in [-41,41]:
            screw('Clamp bolt',x+u,y+7,153,'Y',1)
glass=s.material('optic',(.14,.085,.04))
for i,x in enumerate([-125,-69,-13,43,99]):
    n='Valve '+str(i+1)
    r=18 if i<2 else 12
    turn(n+' socket',grip,x,39,106,[(0,r+4),(4,r+4),(5,r+2),(22,r+2)],'Z')
    turn(n+' collar',steel,x,39,128,[(0,r+2),(3,r+2),(4,r)],'Z')
    turn(n,glass,x,39,132,[(0,r),(6,r),(10,r-2),(39,r-2),(46,r-4),(49,r-8),(50,2)],'Z',16)
    turn(n+' getter',dark,x,39,182,[(0,2),(1,1)],'Z',12,1)
    for j in [-1,1]:
        turn(n+' clip',gold,x+j*(r+2),39,106,[(0,1.6),(35,1.6),(37,2)],'Z',10,1)
for z in [115,140,170,193]:
    box('Rear grille bar',dark,0,103,z,578,8,6,1)
    for x in [-275,275]:
        screw('Grille screw',x,107,z,direction=1)
for side in [-1,1]:
    for z in [30,210]:
        trim=box('Case skid',black,side*311,0,z,2,152,10,.8)
        if side<0:
            patina.track(trim,'rubber',face='-X',start=(.08,.55),end=(.83 if z==30 else .42,.32),radius=4,seed=z,intensity=1.4)
        for y in [-65,65]:
            screw('Skid screw',side*312,y,z,'X',side)
for side in [-1,1]:
    for z in [124,190]:
        box('Baffle cord',gold,side*176,-101,z,64,2,2,.6,1)
        box('Baffle cord',gold,side*176,-101,z+(4 if z==124 else -4),54,2,1,.4,1)
