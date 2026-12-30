"""Vesper 9D. Blender --background --factory-startup --python build.py -- KIT NEW_FOLDER [--clean]"""
import sys
from math import cos, sin, pi
from pathlib import Path
from mathutils import Vector

args = sys.argv[sys.argv.index('--')+1:]
sys.path.insert(0, str(Path(args[0]).resolve()/'portable'))
import craft as c
import aging
import instrument

out = Path(args[1]).resolve()
out.mkdir(parents=True, exist_ok=False)
c.reset()
used = '--clean' not in args[2:]
process = '--process' in args[2:]


def wear(material, *sites, **kwargs):
    if used:
        aging.contact(material, sites, **kwargs)
    return material


def outline(rx, ry, r, steps=8):
    for sx, sy, a in ((1,1,0),(-1,1,pi/2),(-1,-1,pi),(1,-1,3*pi/2)):
        for i in range(steps+1):
            t = a + pi*i/(2*steps)
            yield sx*(rx-r)+r*cos(t), sy*(ry-r)+r*sin(t)


def shell(name, rows, mat, y=0, slope=0, x=0, lod=2, steps=8):
    return c._rings(name, [[(x+u,y+v,z+slope*v) for u,v in outline(a,b,r,steps)]
                           for z,a,b,r in rows], mat, lod)


def turn(name, rows, mat, x=0, y=0, lod=2, n=32):
    return c._rings(name,[[(x+r*cos(i*2*pi/n),y+r*sin(i*2*pi/n),z)
                           for i in range(n)] for z,r in rows],mat,lod)


def disc(name, rows, z, mat, x=0, lod=1, n=36):
    return c._rings(name, [[(x+r*cos(i*2*pi/n), y, z+r*sin(i*2*pi/n))
                            for i in range(n)] for y,r in rows],mat,lod)


def type_top(name, text, x, y, z, size, mat):
    ob = c.ink(name, text, 0, 0, 0, size, mat, lod=2 if name=='Action' else 1)
    for vert in ob.data.vertices:
        u,d,v = vert.co/c.MM
        vert.co = ((x+u)*c.MM,(y+v)*c.MM,(z+v*S-d+.009)*c.MM)
    ob.data.update()


def screw(name, x, y, z, rear=False, angle=.46):
    sign = 1 if rear else -1
    disc(name+' well', [(y-sign*.06,2.48),(y+sign*.05,2.48)], z, shadow, x,1,24)
    dome=disc(name+' dome', [(y,2.1),(y+sign*.28,2.1),(y+sign*.61,1.72)],
              z, steel, x,1,24)
    if process and rear:
        import decals
        host='Flute 00' if name=='Cage lock' else 'Bell'
        decals.fastener(dome,host,'+Y',slot_angle=angle)
    rings = [[(x+u*cos(angle)-v*sin(angle),y+sign*d,z+v*cos(angle)+u*sin(angle))
              for u,v in outline(1.66,.35,.26,2)] for d in (.59,.65)]
    c._rings(name+' drive',rings,shadow,0,False)


# A public-address desk set. Work in one shared millimetre frame across parts.
S = .157
shadow = c.finish('Deep socket',(.004,.005,.006),.14,.71,'plain')
rubber = c.finish('Vulcanite',(.011,.013,.014),0,.56,'rubber',.14,.011)
steel = c.finish('Blued nickel',(.33,.31,.285),1,.32,'brushed',.15,.009)
alloy = c.finish('Faded champagne trim',(.52,.337,.142),1,.32,'brushed',.16,.009)
ivory = c.finish('Warm silkscreen',(.72,.64,.45),0,.53)
stamp = c.finish('Printer black',(.023,.028,.024),0,.53)
enamel = wear(c.finish('Oatmeal baked enamel',(.642,.511,.319),0,.35,'cast',.12,.012),
    ((-23,-25.8,101.2),(5.7,3.1,1.75)), ((-15,-27,101.4),(2,2,.8)),
    ((-29,-22.5,98.2),(1.25,1.8,1.55)), ((20,-26.6,107),(3.6,2.1,1.3)),
    ((-32,-18.5,174),(3.5,3.2,6)),
    *([] if process else [((-23,-23.6,181),(2.4,2.2,1.1)),((19,-26.6,176.6),(3.1,1.1,.92))]),
    ((-38,7,168),(1.7,2.5,5.5)),
    ((25,31,100),(3.8,2.5,2)), ((-9,32,179),(4,2,2.5)),
    ((-5,-27,121),(.85,1.2,6)), ((0,-27,171.5),(5,1.7,1.1)),
    core=(.38,.31,.21))
petrol = wear(c.finish('Ink blue wrinkle paint',(.013,.057,.071),0,.42,'cast',.16,.029),
    ((-45.6,-51.4,14.4),(4.6,3.7,2.7)), ((-38.2,-54.4,16.1),(6.4,3,1.46)),
    ((-49,-48,12.2),(2,3.3,2.2)), ((-21,-55.3,15.9),(2.7,2.3,.96)),
    ((28,-55.2,15.2),(9,2.6,.89)), ((43,-53,14),(2.5,2,1.1)),
    ((-48,44,28),(2,6,2.6)), ((11,57,10),(7,2,2.5)),
    ((-14,1,39),(3,4,3)), ((-17,15,66),(3.4,8.2,2.7)),
    ((-13,-1,65),(4,3.4,2.1)), ((-49,-17,19),(2,5,1.2)),
    primer=(.118,.053,.022), core=(.54,.475,.356), polish=.27)
key = wear(c.finish('Vermilion phenolic',(.58,.06,.022),0,.31,'fine',.15),
    ((-11,-44,28),(11,3,2)), ((12,-43,28),(4,3,1.5)),
    ((-8,-35,29),(9,6,.8)), primer=None, core=(.423,.039,.014), metal=0, polish=.2)
wear(alloy, ((-4,-28.6,137),(1,2,20)), ((-8,-30.2,128),(5,2,2.8)),
     ((-44,-55,8.1),(5,4,1.4)), ((32,-57,8.1),(8,2,1.7)),
     ((-15,-4,38),(7,5,3)), primer=None, core=(.118,.069,.031),metal=.54,polish=.54)
mesh = aging.braid(c.finish('Interlaced blackened screen',(.007,.006,.005),.21,.58,'plain'),
                   115,1.56,3)
if used:
    aging.abrasion(enamel, [
        ((-30,-22.3,107.7),(-22,-26.1,108.4),.69),
        ((-19,-26.9,107.94),(-7,-27,107.94),.33),
        ((-12.4,-27,114),(-12.3,-27,132),.40),
        ((-27.93,-23.98,143),(-27.5,-24.1,155),.39),
        ((-27.62,-23.96,157),(-27.61,-23.98,160),.18),
        ((-22,-26.1,138),(-21,-26.4,134),.3),
        ((18,-27,111),(22,-26.1,108.5),.35),
        ((6,-27,175.6),(29,-23,175.6),.58),
        ((-13,-27,175.6),(-23,-26,175.6),.48),
        ((14,-24,184.9),(23,-23.2,184.1),.29),
        ((-7,-25.4,95.8),(5,-26.3,99.8),.33),
        ((-36,21,109.9),(-29,29,108.4),.94),
        ((-10,33,175.7),(23,32.6,175.5),.32),
        ((17,33,144),(17,33,161),.43)], tint=(.064,.038,.024),bright=.32)
    aging.abrasion(petrol, [
        ((-39,-53.7,16.3),(13,-53.7,16.3),.62),
        ((-21,-56.2,11.7),(-5,-56.2,11.7),.34),
        ((-43,-51,16),(-38,-41,19),.64),
        ((-45,-34,19.4),(-45,7,25.85),.72),
        ((-33,-46,18.55),(-17,-49,18.1),.24),
        ((-44,-24,21.8),(-38,-20,22.6),.25),
        ((-41,-9,24.2),(-36,-7,24.6),.21),
        ((19,-54.9,14.5),(33,-52.9,16.47),.52),
        ((-17,-4,59),(-17,6,56),.58),
        ((-42,41,31.95),(-34,42,32.42),.23),
        ((31,57.35,10),(-14,57.35,10),.83)],
        tint=(.146,.093,.041),bright=.72)
    aging.abrasion(key, [((-20,-38.1,27.9),(-10,-38.1,27.9),.32),
                         ((-14,-35,28.95),(-8,-33,29.2),.18)],
                   tint=(.185,.017,.009),metal=0,bright=.27)
    # Dust catches on the shelves and in the roots of the grille.
    aging.contact(enamel, [((0,3,110.35),(59,51,1.6)), ((0,3,172.24),(65,55,.97)),
                           ((-26,-21,108),(13,7,4)), ((12,33,104),(3,3,4))],
                  soil=(.055,.027,.012),primer=None,core=None)
    aging.contact(petrol, [((0,-30,20.4),(43,16,5)), ((-15,9,31),(9,22,5))],
                  soil=(.009,.007,.002),primer=None,core=None)
    aging.contact(ivory,[((-6,-32.5,29.2),(2.4,1.4,1.4)),((4,-29.24,29.9),(1.5,1.1,1))],
                  primer=None,core=(.42,.039,.014),metal=0,polish=.24)

# Desk shoe. Upper casting has one planar inclined seat and a level bottom.
shell('Isolation shoe', [(0,48,54,15),(.7,49,55,16),(2,50,56,17),
      (5,50,56,17),(6,49,55,16)],rubber)
shell('Lower pan',[(5.3,49.4,55.4,16.4),(5.8,50.5,56.5,17.5),
      (6.5,51,57,18),(8.1,51,57,18)],petrol)
shell('Pin line',[(8.1,50.7,56.7,17.7),(8.34,51.15,57.15,18.15),
      (9.28,51.15,57.15,18.15),(9.4,50.6,56.6,17.6)],alloy)
shell('Case reveal',[(9.4,50.4,56.4,17.4),(10.12,50.4,56.4,17.4)],rubber)
deck=[]
for h,drop,inset in [(10.12,0,0),(11,0,-.75),(21,1,.65),(23,1,2.0),
                     (24.6,1,3.7),(25.45,1,5.5),(25.7,1,7.6),(25.7,1,9.3)]:
    deck.append([(u,v,h+drop*S*v) for u,v in outline(51-inset,57-inset,18-inset,10)])
c._rings('Sloping casting',deck,petrol,2)
Y = -31
H = 25.7+Y*S


def seat(name, profile, mat, y=Y, lod=2, x=0):
    shell(name, [(25.7+y*S+z,a,b,r) for z,a,b,r in profile],mat,y,S,x=x,lod=lod,steps=5)


seat('Switch gasket',[(-.1,35,12.8,6),(.55,35,12.8,6),(.9,34,12,5.5)],shadow)
seat('Switch bezel',[(.9,34,12,5.5),(1.3,34,12,5.5),(2,33.3,11.3,5.1),
     (2.28,32.6,10.6,4.4)],steel)
seat('Key travel',[(2.28,31,9.65,3.9),(2.6,31,9.65,3.9)],shadow)
seat('Transmit paddle',[(2.6,29.5,8.3,3),(4.2,29.5,8.3,3),
     (7,29.1,7.9,3),(7.9,28.6,7.4,2.7),(8.4,27.8,6.6,2.4),(8.6,26.5,5.3,2)],key)
type_top('Action','T A L K',0,Y,H+8.6,6.1,ivory)
for side in (-1,1):
    for i in range(3):
        shell('Grip groove',[(H+8.59,.5,3.8,.45),(H+8.85,.43,3.74,.41)],
              key,Y,S,x=side*(16+i*3),steps=3,lod=1)
type_top('Channel','CH. 07',-31,-10,25.7-10*S,4.6,ivory)
type_top('Right print','LIVE',31,8.5,25.7+8.5*S,4.4,ivory)
seat('Pilot ferrule',[(-.2,4,4,3.85),(.6,4,4,3.85),(1.24,3.6,3.6,3.45)],alloy,-1,x=31)
seat('Pilot bezel',[(1.24,3,3,2.85),(1.48,3,3,2.85)],shadow,-1,x=31)
seat('Ruby lens',[(1.48,2.5,2.5,2.46),(2.3,2.5,2.5,2.46),(3,2,2,1.96),(3.4,1.1,1.1,1.06)],
     c.finish('Ruby pilot',(.58,.009,.004),.15,.15),-1,x=31)

# Swept pedestal. A split hinge with two outer cheeks and a moving centre tongue.
shell('Inclined flange',[(27.7,23,17,12),(29.6,23,17,12),(31,21,15,11)],rubber,17,S)
shell('Stem trim',[(30.95,21,15,11),(32,21,15,11),(33,20,14,10)],alloy,17,S)
c._rings('Cast gooseneck', [[(u,y+v,z+t*v) for u,v in outline(a,b,r)]
    for z,y,a,b,r,t in [(33,17,20,14,10,S),(34,17,19,13,10,S),(37,16,17,12,9,.07),
                        (44,13,14,10,8,0),(52,9,13,9,7,0),(58,5,15,10,8,0),
                        (61,3,17,10,8,0),(62,3,17,10,8,0)]],petrol,2)
c.lathe('Hinge barrel',[(-17,9.8),(-16.35,10.55),(16.35,10.55),(17,9.8)],(3,66),petrol,2,40)
for side in (-1,1):
    def cheek(name, profile, mat, lod=2):
        c.lathe(name, sorted((side*x,r) for x,r in profile),(3,66),mat,lod,32)
    cheek('Parting ring',[(9.9,10.75),(10.62,10.75)],rubber)
    cheek('Clamp cup',[(16.8,8.6),(17.7,8.6),(18.5,8.1),(18.8,7.4)],alloy)
    cheek('Inset',[(18.8,6.5),(19.1,6.5)],shadow)
    cheek('Clutch bolt',[(19.1,5.3),(20,5.3),(20.65,4.6)],steel)
    c._rings('Bolt slot',[[(side*x,3+u*.82-v*.57,66+v*.82+u*.57)
        for u,v in outline(4.46,.65,.58,3)] for x in (20.61,20.69)],shadow,2)
shell('Hinge tongue',[(70,9.8,8,4),(77,9.8,8,4),(81,12,10,5),(83,15,13,7)],alloy,3)
shell('Acoustic break',[(83,15.2,13.2,7),(85,15.2,13.2,7)],rubber,3)

# The capsule has a continuous dark screen behind a formed, open slotted cage.
shell('Bell',[(85,16,14,9),(86,18,16,10),(89,25,21,15),(93,31.4,25,19),
     (98,36,28.2,21.2),(102,38.2,29.65,22.65),(105,39,30,23),(107,39,30,23)],enamel,3,steps=12)
shell('Lower shadow',[(107,38.1,29.1,22.1),(107.8,38.1,29.1,22.1)],shadow,3)
shell('Screen',[(107.7,34.8,25.8,18.8),(175,34.8,25.8,18.8)],mesh,3,steps=12)
shell('Crown break',[(174.8,38.4,29.4,22.4),(175.45,38.4,29.4,22.4)],shadow,3)
shell('Crown',[(175.45,39,30,23),(177,39,30,23),(180.4,38.3,29.3,22.3),
      (184,36,27,20),(187.3,32.1,23.1,16.1),(189.4,27,18,11),(190.5,22,13,8),
      (190.9,17,8,5)],enamel,3,steps=12)
arc = 16+23*pi/2+7


def perimeter(s, inset):
    # Continuous offset along the four tangent corners of the case.
    side = 1 if s >= 0 else -1
    s = abs(s)
    back = s > arc
    if back:
        s = 2*arc-s
    if s < 16:
        x,y = s,30-inset
    elif s < arc-7:
        theta=(s-16)/23
        x,y = 16+(23-inset)*sin(theta),7+(23-inset)*cos(theta)
    else:
        x,y = 39-inset,arc-s
    return side*x, 3+(y if back else -y)


def rim(name, profile):
    n = 96
    vertices = [(*perimeter(4*arc*i/n-2*arc,d),z) for z,d in profile for i in range(n)]
    m = len(vertices)
    quads = [(a,a-i+(i+1)%n,(a-i+(i+1)%n+n)%m,(a+n)%m)
             for a in range(m) for i in (a%n,)]
    c.solid(name,vertices,quads,enamel)


rim('Lower rolled lip',[(107.8,3.8),(107.8,.48),(108.4,0),(109.6,0),(110.2,.6),(110.2,3.8)])
rim('Upper rolled lip',[(172.4,3.8),(172.4,.6),(173,0),(174.2,0),(174.8,.48),(174.8,3.8)])
for k in range(-12,12):
    # 24 flutes. Broader keels either side, eased corners opening into each slot.
    width = 5.24 if k in (0,-12) else (3.6 if k%6==0 else 2.57)
    rings=[]
    for z,extra in [(109.78,1.4),(110.7,.62),(112,.12),(113.5,0),
                    (169.1,0),(170.6,.12),(171.9,.62),(172.82,1.4)]:
        # Terminate the flared roots inside the rolled lips, behind the bevel.
        recess = max(0,extra-.55)*.68
        rings.append([(*perimeter(k*arc/6+u,1.95+v+recess*(1.95-v)/3.9),z)
                      for u,v in outline(width+extra,1.95,.76,3)])
    c._rings('Flute %02d'%(k+12),rings,enamel,2)

# A winged V cast into the front of the keystone. No riveted product plaque.
instrument.plaque('Keel stripe',0,141.1,5.7,60.9,-27.89,-26.96,2.7,alloy)
instrument.plaque('Keel inlay',0,141.1,2.3,57.4,-28.08,-27.86,1.1,petrol)
disc('Coin rim',[(-27.05,10),(-28.9,10),(-29.8,9.4),(-30,8.75)],134,alloy,lod=2,n=48)
disc('Coin enamel',[(-30,8.15),(-30.28,8.15),(-30.5,7.92)],134,petrol,lod=2,n=48)


def relief(name, pts, mat):
    c._rings(name, [[(u,d,134+v) for u,v in pts] for d in (-30.49,-30.89)],mat,2,False)


relief('Flight', [(-6.8,2.9),(-1.65,2.9),(-1.25,1.86),(-3.28,1.86),(0,-2.4),
                  (3.28,1.86),(1.25,1.86),(1.65,2.9),(6.8,2.9),(0,-5.65)],alloy)
relief('Star',[(0,5.98),(-.92,3.05),(0,.04),(.92,3.05)],ivory)
for sign in (-1,1):
    for i in range(2):
        a=sign*(5.9-i*1.62)
        relief('Chevrons',[(a,.9-i*1.68),(a+sign*1.55,.9-i*1.68),
              (a+sign*.69,-.25-i*1.68),(a-sign*.89,-.25-i*1.68)],alloy)
for z in (116,166):
    screw('Cage lock',0,33,z,True,.28 if z==166 else -.78)
for x in (-11.5,11.5):
    screw('Rear case',x,32.98,104,True,.51 if x>0 else -.48)
instrument.rear_ink('Pattern','9 D',0,33.009,104,4.7,stamp)
c.ink('Brand','V E S P E R',0,-27.009,104.5,4.9,stamp,lod=2,resolution=5)

# Captive lead with a moulded boot and a shielded two-contact quarter-inch plug.
disc('Cord port',[(54,6.45),(57.4,6.45),(58.2,5.7)],20,steel,lod=2)
disc('Cable gland',[(58.2,5.25),(60.4,5.25),(61,4.68),(71.7,3.53),
     (72.4,3.25)],20,rubber,lod=2,n=24)
for i in range(4):
    y=62+2.4*i
    r=4.9-.26*i
    disc('Boot rib',[(y,r-.18),(y+.15,r),(y+1,r),(y+1.15,r-.18)],20,rubber,n=20)


def bezier(p0,p1,p2,p3,count):
    for i in range(count):
        t=i/count
        yield sum((Vector(p)*w for p,w in zip((p0,p1,p2,p3),
                  ((1-t)**3,3*t*(1-t)**2,3*t*t*(1-t),t**3))),Vector())


lead = [*bezier((0,72.4,20),(0,107,20),(53,106,2.58),(70,85,2.58),19),
        *bezier((70,85,2.58),(87,64,2.58),(69,44,5.62),(69,24,5.62),18),
        Vector((69,24,5.62))]
wire=[]
for i,p in enumerate(lead):
    t=(lead[min(i+1,len(lead)-1)]-lead[max(0,i-1)]).normalized()
    a=t.cross(Vector((0,0,1))).normalized()
    b=t.cross(a)
    wire.append([p+2.58*(a*cos(j*pi/8)+b*sin(j*pi/8)) for j in range(16)])
c._rings('Line cable',wire,rubber,2)


def plug(name, profile, mat, lod=2):
    disc(name,profile,5.62,mat,69,lod,28)


plug('Tail',[(24.4,3.28),(23.7,3.7),(13,4.24),(12,4.6)],rubber)
plug('Sleeve',[(12,5.2),(11,5.62),(-11,5.62),(-12,5.17)],petrol)
for y in (9,6,-7,-10):
    plug('Engraved ring',[(y,5.65),(y-1,5.65)],alloy,1)
plug('Shield',[(-12,5.04),(-14,5.04),(-14.45,4.53),(-14.45,3.175),(-36,3.175)],steel)
plug('Separator',[(-36,3.16),(-37.7,3.16)],shadow)
plug('Tip',[(-37.7,3.17),(-38.7,3.17),(-41,2.23),(-43,3.17),
     (-44,3.17),(-45.5,2.6),(-46.8,.9)],steel)
if process:
    import bpy
    import foundry
    for name,kind,seed,sites in (
        ('Crown','coated',13,[((-25,-25,176),9),((19,-27,175.5),11)]),
        ('Bell','coated',7,[((-28,-22,100),7)]),
        ('Sloping casting','coated',23,[((-42,-53,15),16),((17,-54,16),13)]),
        ('Cast gooseneck','cast',12,[((-16,4,60),6)]),
        ('Transmit paddle','moulded',53,[((-13,-38.9,28),12)]),
        ('Switch bezel','metal',31,[((-21,-42,21),11)])):
        foundry.finish(bpy.data.objects[name],kind,seed,contacts=sites,used=used)
c.save(out/'Master.blend')
