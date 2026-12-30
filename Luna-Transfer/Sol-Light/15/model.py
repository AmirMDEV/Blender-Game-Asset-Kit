import math
import craft as c
import press as p
import stock as s
import patina
from make_target import form

paint = c.finish('Blue graphite enamel',(.065,.091,.109),0,.41,'fine',.14,.012)
black = s.material('dark')
steel = c.finish('Satin nickel',(.42,.44,.45),.84,.31,'brushed',.04,.002)
turned = c.finish('Lathe cut nickel',(.34,.36,.38),.9,.28,'turned',.045,.002)
polished = c.finish('Burnished lands',(.19,.20,.21),.87,.28,'brushed',.04,.002)
brass = s.material('brass')
rubber = s.material('seal')
dial = c.finish('Blackened dial',(.014,.019,.022),0,.58,'fine')
light = s.material('ink',(.84,.88,.69))
gold = s.material('ink',(.96,.31,.07))
red = s.material('enamel',(.62,.06,.025))
white = s.material('ink',(.72,.76,.78))

def turn(name,x,y,z,profile,mat,lod=2,n=64):
    return form(name,mat,lod,'turn','Y',(x,y,z),profile,n)

def ring(name,x,y,z,r,b,d,mat,lod=2,face='-Y'):
    return s.ring(name,(x,y,z),r,b,d,mat,lod,64,face)

def ink(name,value,x,y,z,h,mat=light,essential=False,face='-Y'):
    obj=c.label(name,value,(x,y,z),h,mat,face=face,resolution=4)
    if essential:
        obj['essential']=True

def screw(name,x,y,z,r=1.8,side=-1):
    p.screw(name,(x,y,z),r,.85,steel,drive='slot',axis='Y',direction=side,lod=1,segments=20)

def flange():
    vertices, faces, indices = [], [], {}
    def vertex(x,y,z):
        key=round(x,5),y,round(z,5)
        if key not in indices:
            indices[key]=len(vertices)
            vertices.append(key)
        return indices[key]
    for sx in (-1,1):
        for sz in (-1,1):



            edge=[(54,0),(54,32),(54,48),(53.6,50.3),(52.2,52.2),(50.3,53.6),(48,54),(32,54),(0,54),(0,32),(0,0),(32,0)]
            edge.sort(key=lambda pt: math.atan2(pt[1]-46,pt[0]-46))
            points=[]
            for i,(x,z) in enumerate(edge):
                u,v=edge[(i+1)%len(edge)]
                for k in range(6):
                    points.append((x+(u-x)*k/6,z+(v-z)*k/6))
            edge=points
            loops=[]
            for y,r,outer in [(-3,3.9,True),(-3,3.5,False),(-2.6,3.1,False),(0,3.1,False),(0,3.9,True)]:
                row=[]
                for x,z in edge:
                    a=math.atan2(z-46,x-46)
                    if not outer:
                        x,z=46+r*math.cos(a),46+r*math.sin(a)
                    row.append(vertex(sx*x,y,sz*z))
                loops.append(row)
            for k in range(4):
                for i in range(len(edge)):
                    j=(i+1)%len(edge)
                    quad=[loops[k][i],loops[k][j],loops[k+1][j],loops[k+1][i]]
                    faces.append(quad if sx==sz else quad[::-1])
            for i,(x,z) in enumerate(edge):
                j=(i+1)%len(edge)
                if min(x,edge[j][0])==0 and max(x,edge[j][0])==0 or z==edge[j][1]==0:
                    continue
                quad=[loops[4][i],loops[4][j],loops[0][j],loops[0][i]]
                faces.append(quad if sx==sz else quad[::-1])
    return c.solid('Panel flange',vertices,faces,paint,smooth=False)

plate=flange()
patina.exposed(plate,'coated',sites=[(.03,.35,8),(.89,.96,6),(.14,.06,7),(.04,.65,5),(.35,.025,9)],floor_wear=True)
turn('Movement can',0,0,0,[(0,45.5),(1,46),(5,46),(5.5,45.5),(49,45.5),(50,44.6)],paint)
ring('Panel seal',0,0,0,49,46,1.1,rubber,face='+Y')
ring('Case seam',0,50,0,44.2,40,1,rubber,face='+Y')
lid=turn('Service lid',0,51,0,[(0,45),(1,45.5),(3,45.5),(4,44.5),(4,39),(5,38),(5,30)],black)
patina.exposed(lid,'metal',face='+Y',sites=[(.11,.27,6),(.79,.88,7)],floor_wear=False)
for i in range(6):
    a=math.tau*i/6
    screw('Cover screw %02d'%i,41*math.sin(a),55,41*math.cos(a),2,1)
ring('Stamped rim',0,56,0,29.6,28.8,.35,steel,1,'+Y')
for i,(value,z,h) in enumerate([('MERIDIAN',16,7),('M  /  08',7,5),('8 DAY   -   15 JEWELS',-2,3.6),('S/N  04127',-12,4.4),('SERVICE  06  78',-19,3)]):
    ink('Service legend %d'%i,value,0,56,z,h,white,face='+Y')
for i,x in enumerate((-13,13)):
    ring('Rear access seat %d'%i,x,56,-23,2.3,1.8,.4,steel,1,'+Y')
    screw('Calibrator %d'%i,x,56,-23,1.8,1)

ring('Bezel gasket',0,-3,0,44,39,1,rubber)
turn('Dial bed',0,-3,0,[(-5,40),(-4.9,41.8),(0,41.8)],dial)
bezel=form('Chapter ring',paint,2,'tube','Y',(0,-4,0),[(0,43.8),(-1,44.1),(-7,44.1),(-8.5,43.5),(-8.5,42.3),(-8,41.8),(-1,41.8),(0,42.8)],96)
patina.exposed(bezel,'coated',sites=[(.055,.24,6),(.26,.91,7),(.9,.78,4)],floor_wear=False)
form('Crystal retainer',turned,2,'tube','Y',(0,-12,0),[(0,42.1),(-.7,42.1),(-1.3,41.7),(-1.3,41.3),(-1.18,41.2),(-1.3,41.1),(-1.3,40.5),(-.9,40.1),(0,40.1)],96)
ring('Inner shadow',0,-8,0,41.8,39.7,4,black)
for i in range(60):
    a=math.tau*i/60
    length=3.8 if i%5==0 else 1.8
    width=.62 if i%5==0 else .24
    def point(r,t):
        return (r*math.sin(a)+t*math.cos(a),r*math.cos(a)-t*math.sin(a))
    form('Minute division %02d'%i,light,0,'plate','Y',-8.018,.024,[point(39,-width),point(39,width),point(39-length,width),point(39-length,-width)],0)
for i in range(1,13):
    a=math.tau*i/12
    radius=31.5 if i==6 else 30.1
    ink('Hour %02d'%i,str(i),radius*math.sin(a),-8,radius*math.cos(a),9.3 if i%3==0 else 7.4,essential=True)
ink('Brand','MERIDIAN',0,-8,18.5,5.1)
ink('Duration','8 DAYS',0,-8,12.7,3.5,white)
turn('Elapsed face',0,-8,-15,[(-.45,10.7),(0,10.7)],black)
ring('Elapsed flange',0,-8,-15,11.5,10.7,.55,steel)
for i in range(30):
    a=math.tau*i/30
    r=9.9
    x,z=r*math.sin(a),r*math.cos(a)-15
    form('Elapsed tick %02d'%i,white,0,'rod',(x,-8.45,z),(x,-8.54,z),.34 if i%5==0 else .18,8)
for i in range(0,30,5):
    a=math.tau*i/30
    ink('Elapsed %02d'%i,str(i or 30),6.7*math.sin(a),-8.45,6.7*math.cos(a)-15,3.1,white)
ink('Register','MIN',0,-8.45,-18.2,2.6,white)

def hand(name,z,y,angle,length,width,tail,mat,lume=False):
    a=math.radians(angle)
    def point(r,t):
        return (r*math.sin(a)+t*math.cos(a),z+r*math.cos(a)-t*math.sin(a))
    outline=[(-tail,-width*.45),(0,-width),(length*.8,-width*.72),(length,0),(length*.8,width*.72),(0,width),(-tail,width*.45)]
    form(name,mat,2,'plate','Y',y-.18,.36,[point(r,t) for r,t in outline],.055)
    if lume:
        form(name+' lume',light,1,'plate','Y',y-.38,.04,[point(r,t) for r,t in [(4,-width*.62),(length*.78,-width*.42),(length*.91,0),(length*.78,width*.42),(4,width*.62)]],0)

turn('Elapsed arbor',0,-8.45,-15,[(-.81,.88),(-.75,1.1),(0,1.1)],brass)
hand('Elapsed hand',-15,-9,45,9.5,.46,2,red)
turn('Central arbor',0,-8,0,[(-3.7,1.3),(-3.2,1.65),(-2.2,1.65),(-2.2,2.2),(0,2.2)],brass)
hand('Hour hand',0,-9.5,307.5,24,2.15,5,steel,True)
hand('Minute hand',0,-10.25,75,37,1.5,6,steel,True)
hand('Sweep',0,-10.9,282,38,.43,11,red)
turn('Sweep counterweight',9.78,-11.26,-2.08,[(-.22,1.7),(.1,1.7)],red)
turn('Pivot cap',0,-11.26,0,[(-.55,1.0),(-.3,1.6),(0,1.6)],steel)

for i,x in enumerate((-38,38)):
    z=-35
    title=('Winding crown','Chronograph pusher')[i]
    ring(title+' washer',x,-3,z,7.6,5.8,1.3,rubber)
    turn(title+' collar',x,-3,z,[(-4,5.8),(-3.7,6.8),(-3.35,6.9),(-3.2,6.76),(-3.05,6.98),(-1.3,7.4),(-1.3,5.8),(0,5.8)],turned)
    turn(title+' stem',x,-7,z,[(-4,4.1),(0,4.1)],brass)
    vertices=[]
    faces=[]
    for y,r in [(-20,7),(-19.5,7.65),(-11.5,7.65),(-11,7)]:
        for k in range(120):
            a=math.tau*k/120
            radius=r-(.47 if k%3==0 else 0)
            vertices.append((x+radius*math.cos(a),y,z+radius*math.sin(a)))
    for j in range(3):
        for k in range(120):
            a=120*j+k
            b=120*j+(k+1)%120
            faces.append((a,a+120,b+120,b))
    faces.extend([tuple(range(120)),tuple(reversed(range(360,480)))])
    grip=c.solid(title,vertices,faces,black,smooth=False)
    patina.track(grip,'metal',face='-X',start=(.09,.36),end=(.84,.69) if i==0 else (.35,.27),radius=3.2 if i==0 else 1.5,seed=14+i)
    for k in range(47,78,3):
        a=math.tau*k/120
        start=-19.4+.28*(k%5)
        end=-13.5-.46*(k%4) if i==0 else -17.7
        if i==0 or k%2==0:
            form(title+' crest %02d'%k,polished,0,'rod',(x+7.64*math.cos(a),start,z+7.64*math.sin(a)),(x+7.64*math.cos(a),end,z+7.64*math.sin(a)),.09,6)
    band=ring(title+' band',x,-20,z,7.45,6.3,.6,brass if i==0 else red)
    patina.exposed(band,'metal' if i==0 else 'coated',sites=[(.07,.32,3),(.16,.82,2)] if i==0 else [(.84,.18,1.5)],floor_wear=False)
    turn(title+' cap',x,-20,z,[(-.75,5.95),(-.45,6.3),(0,6.3)],black)
    ink(title+' symbol',('W','T')[i],x,-20.75,z,6,light if i==0 else gold)
    ink(title+' legend',('WIND','TIMER')[i],x*.47,-3,-49,3.6,white)
    ink(title+' action',('PULL','PUSH')[i],x*1.28,-3,-25,3.1,white)
for x in (-36,36):
    screw('Bezel lock %d'%x,x,-3,36,2)

