import craft as c, stock as s, press as p, patina
from make_target import form
from math import sin, cos, radians

boot = c.finish('Ochre TPU', (.72,.155,.009),0,.49,'rubber',.18,.026)
case = c.finish('Graphite', (.045,.055,.064),0,.41,'fine',.13,.012)
trim = c.finish('Slate ABS',(.073,.09,.106),0,.36,'fine',.11,.009)
rub = s.material('rubber')
black = s.material('seal')
white = s.material('ink',(.9,.91,.81))
amber = s.material('ink',(1,.58,.08))
red = s.material('plastic',(.66,.028,.012))
metal = s.material('nickel')
lcd = c.finish('Reflective LCD',(.43,.57,.46),0,.29,'fine',.025,.001)
ink = s.material('ink',(.008,.017,.013))

def panel(name,stations,mat,z=0):
    return p.loft(name,[(*row,0,z) for row in stations],mat,axis='Y',corner_steps=6 if name in ('Impact boot','Instrument shell','Back shell','Face seal') else 3)

body = panel('Impact boot',[
    (-19,84,182,12),(-18.7,87,185,13),(-17.8,90,188,14),(-16,92,190,15),
    (-13,92,190,15),(-12,90,188,14),(-10,90,188,14),(-9,92,190,15),
    (-3,92,190,15),(-2,90,188,14),(-1,92,190,15),
    (10,92,190,15),(11,90,188,14),(13,90,188,14),(14,92,190,15),
    (16,92,190,15),(17.8,90,188,14),(18.7,87,185,13),(19,84,182,12)],boot)
panel('Mould split', [(-2.35,91,189,14.5),(-1.65,91,189,14.5)],black)
patina.exposed(body,'rubber',sites=[(.055,.08,7),(.043,.36,5),(.04,.71,7),(.84,.027,6),(.095,.94,5)],seed=14,intensity=.93)
panel('Face seal',[(-19.45,81,178,11),(-16,81,178,11)],black)
face = panel('Instrument shell',[(-20,75,172,9),(-19.7,77,174,9.5),(-19,78,175,10),(-18,78,175,10)],case)
patina.exposed(face,'plastic',sites=[(.05,.66,4),(.87,.94,4),(.16,.05,6)],seed=27,floor_wear=False)
y = s.plane(face)
def print_on(host,name,txt,x,z,h,mat=white,side='-Y'):
    s.marked(name,txt,host,x,z,h,mat,face=side,essential=True)

print_on(face,'Identity','V E R N   /   D38',-14,81,4.7)
print_on(face,'Class','TRUE RMS',22,81,4,amber)
p.frame('Window gasket',(0,y-1,59),(69,37,5),(62,30,3),2,black,axis='Y')
bezel = p.frame('Lens retainer',(0,y-1.55,59),(67,35,4.5),(63,31,3),1.6,trim,axis='Y')
patina.exposed(bezel,'plastic',sites=[(.065,.95,4),(.92,.04,4)],seed=24,floor_wear=False)
screen = panel('LCD',[(y-1.25,62,30,3),(y,62,30,3)],lcd,59)
# Seven-segment electrodes on the reflective substrate.
for x,active in [(-21,'abdeg'),(-11,'abcdg'),(-1,'abcdef'),(12,'bcfg')]:
    for segment,dx,dz,vertical in [('a',0,6,0),('b',3.5,3,1),('c',3.5,-3,1),
                                ('d',0,-6,0),('e',-3.5,-3,1),('f',-3.5,3,1),('g',0,0,0)]:
        if segment in active:
            outline = [(-2.75,0),(-1.95,.8),(1.95,.8),(2.75,0),(1.95,-.8),(-1.95,-.8)]
            points = [(x+dx+u,60+dz+v) if not vertical else (x+dx+v,60+dz+u) for u,v in outline]
            form('LCD electrode',ink,2,'plate','Y',y-1.29,.08,points,0)
form('Decimal',ink,2,'box',(5.5,y-1.29,54),(1.55,.08,1.55),.02)
print_on(screen,'Units','V',24,63,6,ink)
print_on(screen,'Current mode','AC',24,57,3.6,ink)
print_on(screen,'Range','AUTO',-23,70,3.1,ink)
for i in range(31):
    x = -26+i*1.72
    h = 2.4 if i%5==0 else 1.6
    form('Scale '+str(i),ink if i<13 else lcd,2,'box',(x,y-1.29,48+h/2),(.98,.08,h),.02)
for i,txt in enumerate(['FUNC','RANGE','REL','HOLD']):
    x = -25.5+i*17
    panel_key = p.loft('Key seat '+txt,[(y-1,14,9,3,x,33),(y,14,9,3,x,33)],black,axis='Y')
    key = p.loft('Switch '+txt,[(y-3.8,11.8,6.8,2,x,33),(y-3.2,12.7,7.8,2.4,x,33),(y-.6,12.7,7.8,2.4,x,33)],boot if i==0 else rub,axis='Y')
    print_on(key,'Key '+txt,txt,x,33,3.25,black if i==0 else white)
z = -11
s.ring('Selector seat',(0,y,z),19,15.5,2,black)
dial = form('Selector',rub,2,'turn','Y',(0,y,z),[(-7,14.7),(-6.5,15.7),(-3,16),(-2,17.4),(-1.4,17.4),(-1,15.5),(0,15.5)],48)
s.ring('Index band',(0,y-7,z),14,12.6,.36,trim)
bar = panel('Thumb vane',[(y-14,6,25,2.5),(y-13.6,7.6,26.4,3),(y-13,8,27,3),(y-8,9,28,3),(y-6.9,10,28,3)],trim,z)
patina.exposed(bar,'plastic',sites=[(.16,.18,4),(.78,.73,3)],seed=51,intensity=.56,floor_wear=False)
pointer = [(-1.25,5.5),(1.25,5.5),(1.25,10),(0,12),(-1.25,10)]
form('Index',amber,2,'plate','Y',y-14.12,.24,[(x,z+t) for x,t in pointer],.06)
for i in range(36):
    angle = radians(i*10)
    x,t = 15.85*sin(angle),15.85*cos(angle)
    form('Reed '+str(i),rub,2,'rod',(x,y-3.25,z+t),(x,y-6.15,z+t),.53,8)
for i,txt in enumerate(['V~','V DC','mV','OHM','Hz','TEMP','uA','mA','A','OFF']):
    angle = radians(i*30)
    a,b = sin(angle),cos(angle)
    form('Detent '+str(i),amber if not i else white,2,'rod',(20*a,y-.15,z+20*b),(22*a,y-.15,z+22*b),.38,8)
    print_on(face,'Mode '+txt,txt,28*a,z+28*b,4.7 if len(txt)<3 else 4.15,amber if not i else white)
panel('Terminal gasket',[(y-.6,71,36,6),(y,71,36,6)],black,-62)
ports = panel('Terminal block',[(y-1.7,68,33,4.5),(y-1.3,69,34,5),(y-.5,69,34,5)],trim,-62)
py = s.plane(ports)
patina.exposed(ports,'plastic',sites=[(.09,.15,4),(.68,.24,4),(.85,.7,4)],seed=18,floor_wear=False)
for i,txt in enumerate(['10A','mA','COM','V Hz']):
    x = -25.5+i*17
    print_on(ports,'Port '+txt,txt,x,-50.5,4.2)
    pos = (x,py,-62)
    s.ring('Jack seat '+txt,pos,7.9,6.9,.6,black)
    s.ring('Jack '+txt,pos,7.4,5.4,2.8,black if i==2 else red)
    s.ring('Insulator '+txt,pos,5.4,3.15,1.7,rub)
    s.ring('Contact '+txt,pos,3.15,2.15,.9,metal)
    form('Socket floor '+txt,ink,2,'turn','Y',pos,[(-.2,2.2),(0,2.2)],24)
print_on(ports,'Fuse','FUSED',-17,-74,3.8,amber)
print_on(ports,'Limit','600 V MAX',17,-74,3.8)
for side in (-1,1):
    for i in range(9):
        x = side*46
        rib = p.loft('Grip %d %d'%(side,i),[(x-side*1.5,27,8,3,0,-56+i*14),(x+side*.8,26,7,3,0,-56+i*14),(x+side*1.8,23,6,2.8,0,-56+i*14),(x+side*2.3,21,5,2.3,0,-56+i*14)],boot)
        if side<0 and i in (1,4,7):
            patina.exposed(rib,'rubber',face='-X',sites=[(.25,.55,4)],seed=i)
rear = panel('Back shell',[(18,77,174,10),(20,77,174,10),(20.7,76,173,9.5),(21,74,171,9)],case)
r = s.plane(rear,'+Y')
for x in (-30,30):
    for z in (-76,76):
        s.ring('Shell screw collar',(x,r,z),3.1,2.65,.55,black,face='+Y')
        p.screw('Shell screw',(x,r,z),2.7,1,metal,axis='Y',segments=24)
panel('Service seam',[(r,59,63,6),(r+.55,59,63,6)],black,-49)
door = panel('Battery door',[(r+.55,57,61,5),(r+2,57,61,5),(r+2.6,55,59,4)],case,-49)
for x in (-20,20):
    s.ring('Door screw collar',(x,r+2.6,-70),3.5,2.95,.55,black,face='+Y')
    p.screw('Door screw',(x,r+2.6,-70),3,1.2,metal,axis='Y')
print_on(door,'Battery','2 x AA',0,-62,4,white,'+Y')
print_on(door,'Caution','REMOVE LEADS',0,-70,3,amber,'+Y')
panel('Hinge bed',[(r,54,13,4),(r+5,52,12,4)],rub,63)
for x in (-19,19):
    form('Trunnion',case,2,'turn','X',(x,r+7,63),[(-6,4.4),(6,4.4)],24)
form('Pivot pin',metal,2,'turn','X',(0,r+7,63),[(-26,2.5),(26,2.5)],24)
stand = panel('Foldout support',[(r+4,25,108,5),(r+9,25,108,5),(r+10,23,106,4)],trim,12)
patina.exposed(stand,'plastic',face='+Y',sites=[(.1,.07,5),(.9,.85,4)],seed=32,floor_wear=False)
panel('Foot pad',[(r+9.8,21,9,3),(r+11,21,9,3)],rub,-35)
print_on(stand,'Stand','PULL',0,-25,3.6,white,'+Y')
for i in range(5):
    panel('Stand grip '+str(i),[(r+10,15,1.5,.65),(r+10.55,14,1.2,.55)],rub,38-i*4)
for x in (-33,33):
    for z in (-54,45):
        foot = form('Rest',rub,2,'box',(x,r+5.8,z),(6,11.6,19),2)
        patina.exposed(foot,'rubber',face='+Y',sites=[(.35 if x<0 else .68,.24 if z<0 else .74,3)],seed=int(x+z+100),floor_wear=False)
form('Stand knuckle',case,2,'turn','X',(0,r+7,63),[(-12.98,4.1),(12.98,4.1)],32)
print_on(door,'Fuse type','F1  10 A  /  F2  400 mA',0,-54,2.8,white,'+Y')
for side in (-1,1):
    x = side*27
    for z in (-12,27):
        p.loft('Lead saddle %d %d'%(side,z),[(r,10,9,2,x,z),(r+2,9,8,2,x,z)],case,axis='Y')
        for dx in (-3.3,3.3):
            p.loft('Clip jaw %d %d %s'%(side,z,dx),[(r+1.8,2.2,8,1,x+dx,z),(r+7,2.2,8,1,x+dx,z),(r+8.5,2.6,7,1.1,x+dx*.83,z)],rub,axis='Y')
