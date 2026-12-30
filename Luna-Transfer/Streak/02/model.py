import craft as c
import press as p
import patina
import math
from make_target import form

c.reset()

# A compact professional 6x6 TLR, shown with its viewing hood open and the
# film door closed. All dimensions are millimetres, Z up, lens face toward -Y.
shell = c.finish('Black vulcanite leatherette', (.009, .013, .014), .03, .69,
                 'fine', variation=.055, relief=.004)
enamel = c.finish('Deep charcoal enamel', (.022, .028, .030), .54, .34,
                  'fine', variation=.045, relief=.003)
nickel = c.finish('Brushed nickel', (.34, .37, .38), .91, .25,
                  'brushed', variation=.10, relief=.004)
bright = c.finish('Polished lens alloy', (.48, .49, .46), .94, .19,
                  'turned', variation=.08, relief=.002)
black = c.finish('Optical black', (.009, .013, .015), .15, .23,
                 'plain', variation=.025, relief=.001)
glass = c.finish('Coated optical glass', (.006, .021, .030), .04, .095,
                 'plain', variation=0, relief=0)
groundglass = c.finish('Matte focusing glass', (.12, .15, .155), .035, .46,
                       'fine', variation=.03, relief=.002)
warm = c.finish('Aged brass', (.28, .17, .072), .78, .31,
                'turned', variation=.11, relief=.003)
ivory = c.finish('Warm ivory printing', (.72, .64, .43), .18, .42,
                 'plain', variation=.035, relief=.001)
rubber = c.finish('Control rubber', (.018, .021, .022), .02, .69,
                  'rubber', variation=.08, relief=.008)
red = c.finish('Frame counter red', (.34, .025, .012), .06, .25,
               'plain', variation=.025, relief=.001)

# Die-cast inner chassis and the continuous pebble-grain outer covering.
core = p.loft('Die cast central chassis', [
    (-37.2, 82, 99, 5, 0, 58), (-34.8, 90, 106, 6, 0, 58),
    (31.5, 90, 106, 6, 0, 58), (37.5, 84, 100, 5, 0, 58)], enamel,
    axis='Y', corner_steps=5)
body = p.loft('Vulcanite wrapped camera body', [
    (-39.5, 87, 103, 5.5, 0, 58), (-37.3, 93, 110, 6, 0, 58),
    (34.1, 93, 110, 6, 0, 58), (38.4, 86, 102, 5, 0, 58)], shell,
    axis='Y', corner_steps=5)
patina.auto(body, 'rubber', contacts=[((39,-24,17),4),((-39,-24,17),4),
    ((0,-27,108),3.2),((40,25,15),3)],
    protected=[((0,-40,43),28),((0,-40,85),28)], seed=62, intensity=.32,
    direction='Z')
patina.auto(core, 'coated', contacts=[((42,-25,13),3.5),((-42,-25,13),3.5)],
    protected=[((0,-38,43),26),((0,-38,85),26)], seed=14, intensity=.27,
    direction='Y')

# Front casting: a rolled perimeter lip, black recessed field and four
# countersunk retainers give the face a real serviceable assembly.
front_bezel = p.frame('Front face rolled alloy bezel', (0,-39.7,58),
    (86,101,5.2), (78,93,3.7), 2.5, nickel, axis='Y', steps=5)
front_field = p.loft('Front recessed enamel face', [
    (-42.5,77.2,92.1,3.6,0,58), (-40.1,77.2,92.1,3.6,0,58)],
    enamel, axis='Y', corner_steps=4)
for i,(x,z) in enumerate([(-36,15),(36,15),(-36,101),(36,101)]):
    p.screw('Front face screw %02d'%i, (x,-42.6,z), 1.65, .85,
            bright, drive='slot', axis='Y', direction=-1, segments=20)

# Two independent machined lens cells. Turned stepped housings, retaining
# rings, recessed coatings and aperture blades build depth without fake glass.
def lens_cell(prefix, z, radius, label, aperture_label):
    form(prefix+' seat barrel', bright, 2, 'tube', 'Y', (0,-42.3,z),
         [(-1.8,radius-2.0),(-1.4,radius+1.4),(-.4,radius+2.0),
          (1.0,radius+1.7),(2.3,radius+1.5),(2.8,radius-.9),
          (2.8,radius-3.8),(-1.8,radius-4.1)], 64)
    form(prefix+' outer black seal', black, 2, 'tube', 'Y', (0,-42.3,z),
         [(-2.4,radius-1.7),(-1.5,radius-1.7),(-1.5,radius-3.6),
          (-2.4,radius-3.6)], 64)
    form(prefix+' knurled retainer', nickel, 2, 'tube', 'Y', (0,-44.0,z),
         [(-2.2,radius+.25),(-.6,radius-.45),(-.6,radius-1.45),
          (-2.2,radius-1.45)], 72)
    # Shallow radial cuts are physical machining on the exposed retainer rim.
    for j in range(36):
        a=6.28318530718*j/36
        import math
        x=math.sin(a); zz=math.cos(a)
        form(prefix+' rim flute %02d'%j, black, 1, 'turn', 'Y',
             (x*(radius-.10),-45.0,z+zz*(radius-.10)),
             [(-.12,.34),(.12,.34)], 8)
    form(prefix+' inner retaining ring', nickel, 2, 'tube', 'Y', (0,-44.8,z),
         [(-1.2,radius-3.4),(.1,radius-4.0),(.1,radius-5.3),
          (-1.2,radius-4.8)], 56)
    form(prefix+' glass seat', black, 2, 'tube', 'Y', (0,-44.8,z),
         [(-.1,radius-4.1),(.45,radius-4.1),(.45,radius-5.6),
          (-.1,radius-5.6)], 56)
    form(prefix+' coated lens element', glass, 2, 'turn', 'Y', (0,-45.25,z),
         [(-.22,radius-4.25),(-.08,radius-3.95),(.02,1.2)], 56)
    # Dark annular iris seat and opaque pupil sit just proud of the optical
    # element, keeping the aperture readable without glass transmission.
    form(prefix+' iris annular seat', black, 2, 'tube', 'Y', (0,-45.58,z),
         [(-.16,9.2),(.08,9.2),(.08,7.45),(-.16,7.45)], 56)
    form(prefix+' recessed aperture pupil', black, 2, 'turn', 'Y', (0,-45.60,z),
         [(-.08,7.35),(.04,7.35),(.06,1.0)], 48)
    form(prefix+' iris inner highlight', bright, 1, 'turn', 'Y',
         (-1.4,-45.72,z+2.2), [(-.035,.74),(.035,.48)], 20)
    form(prefix+' iris reflection', glass, 1, 'turn', 'Y',
         (-5.2,-45.52,z+5.2), [(-.035,2.15),(.035,1.35)], 32)
    for j in range(6):
        import math
        a=6.28318530718*j/6
        sx=math.sin(a)*(radius-1.9); sz=z+math.cos(a)*(radius-1.9)
        p.screw(prefix+' rim fastener %02d'%j, (sx,-46.02,sz), .52, .52,
                warm, drive='slot', axis='Y', direction=-1, segments=16)

lens_cell('Viewing lens 75mm', 85, 20.8, 'VIEW 75 1:3.5', 'FOCUS')
lens_cell('Taking lens 75mm', 43, 22.2, 'LUNA 75 1:3.5', 'SYNCHRO 1/500')

# Legible face legends sit on the actual enamel substrate beyond the lens rims.
c.label('Taking lens operator legend', 'TAKE 75  SYNCHRO 1/500',
        (0,-42.5,13.3), 1.75, ivory, face='-Y', lod=2, resolution=2)

# View screen under a short, folded-back waist-level hood. The four sheet-metal
# cheeks have rolled top edges and leave the screen plainly visible from above.
form('Finder screen silver frame', nickel, 2, 'plate', 'Z', 113.6, 1.15,
     [(-34,-31),(-32,-33),(32,-33),(34,-31),(34,17),(32,19),(-32,19),(-34,17)], .85)
form('Finder screen gasket', rubber, 2, 'plate', 'Z', 114.25, .65,
     [(-30,-28),(-28,-30),(28,-30),(30,-28),(30,14),(28,16),(-28,16),(-30,14)], .65)
form('Ground glass viewing screen', groundglass, 2, 'plate', 'Z', 114.72, .55,
     [(-27,-26),(-25,-28),(25,-28),(27,-26),(27,12),(25,14),(-25,14),(-27,12)], .6)
screen_etch = c.finish('Finder grid etch', (.035,.047,.050), .10, .48,
                       'plain', variation=.01, relief=.0005)
for i,x in enumerate([-14,0,14]):
    form('Ground glass vertical grid %d'%i, screen_etch, 2, 'rod',
         (x,-25,114.995),(x,11,114.995),.12,12)
for i,y in enumerate([-16,-2,10]):
    form('Ground glass horizontal grid %d'%i, screen_etch, 2, 'rod',
         (-24,y,114.995),(24,y,114.995),.12,12)
# The hood is intentionally low and swept toward the rear, leaving the waist
# level composition characteristic visible while retaining storage clearance.
form('Finder hood front wall', enamel, 2, 'plate', 'Y', -37.0, 1.25,
     [(-32,112),(-29,114),(29,114),(32,112),(32,128),(29,130),(-29,130),(-32,128)], 1.2)
form('Finder hood rear wall', enamel, 2, 'plate', 'Y', 22.8, 1.25,
     [(-32,112),(-29,114),(29,114),(32,112),(32,126),(29,128),(-29,128),(-32,126)], 1.2)
form('Finder hood left return', nickel, 2, 'plate', 'X', -32.4, 1.05,
     [(-35,113),(-32,115),(20,115),(23,117),(22,125),(19,127),(-33,127),(-36,124)], .75)
form('Finder hood right return', nickel, 2, 'plate', 'X', 32.4, 1.05,
     [(-35,113),(-32,115),(20,115),(23,117),(22,125),(19,127),(-33,127),(-36,124)], .75)
# Recessed waist magnifier support with turned hinge pins and a usable lift tab.
form('Finder magnifier hinge barrel', nickel, 2, 'turn', 'X', (0,18.0,116.0),
     [(-34,2.0),(-32,2.9),(32,2.9),(34,2.0)], 32)
form('Finder magnifier glass', groundglass, 1, 'plate', 'Z', 116.0, .55,
     [(-23,-6),(-21,-8),(21,-8),(23,-6),(23,13),(21,15),(-21,15),(-23,13)], .8)
form('Finder lift tab', nickel, 1, 'bow', -35.2,
     [(-7,116,3.3,2.2),(0,115.6,3.3,2.2),(7,116,3.3,2.2)], 2.0)
c.label('Finder screen identity', 'GROUND GLASS 6x6', (0,-37.68,122),
        1.8, ivory, face='-Y', lod=2, resolution=2)

# Right-side film transport: indexed crank hub, lock collar, folding arm and
# broad polished knob with a real turned rim and radial finger scallops.
form('Advance bearing escutcheon', nickel, 2, 'turn', 'X', (45.8,1.2,63),
     [(-1.0,9.4),(-.2,12.0),(1.4,12.8),(2.5,11.6),(3.2,8.0)], 56)
form('Advance hub black annulus', black, 2, 'turn', 'X', (49.0,1.2,63),
     [(-1.4,7.8),(-.7,9.4),(1.0,9.4),(1.4,7.4)], 48)
form('Advance hub stepped cap', bright, 2, 'turn', 'X', (50.1,1.2,63),
     [(-1.3,4.8),(-.7,7.0),(.6,7.3),(1.5,6.4),(1.8,3.4)], 48)
form('Crank pivot screw', warm, 0, 'turn', 'X', (52.0,1.2,63),
     [(-.6,2.5),(-.1,3.3),(.6,3.2),(.9,2.4)], 32)
form('Crank arm forged bow', nickel, 2, 'bow', 1.2,
     [(51.1,63,5,3.5),(55,61,4.8,3.2),(59.6,56.5,4.5,3),
      (63.7,52.5,4.3,2.8),(68,50.5,4.8,3.1)], 1.75)
form('Crank end shoulder', warm, 1, 'turn', 'X', (67.5,1.2,50.5),
     [(-1.4,4.2),(-.8,5.3),(.8,5.2),(1.4,4.0)], 36)
form('Crank folding knob', rubber, 2, 'turn', 'X', (70.2,1.2,50.5),
     [(-5.0,5.7),(-4.3,7.1),(-2.4,7.5),(1.9,7.5),(4.1,6.5),(5.0,4.8)], 48)
form('Crank knob nickel end', bright, 1, 'turn', 'X', (75.15,1.2,50.5),
     [(-.5,2.7),(-.2,4.3),(.35,4.2),(.6,2.4)], 32)
# A long leaf-shaped focusing scale plate on the opposite, hero-visible side.
form('Focus scale side plaque', nickel, 2, 'plate', 'X', -46.35, .8,
     [(-25,14),(-22,11),(22,11),(25,14),(25,35),(22,38),(-22,38),(-25,35)], 1.1)
form('Focus scale dark inset', black, 2, 'plate', 'X', -46.82, .45,
     [(-21,17),(-19,15),(19,15),(21,17),(21,32),(19,34),(-19,34),(-21,32)], .75)
c.label('Focus distance scale', '1m  2m  5m  INF', (-47.045,0,25),
        2.8, ivory, face='-X', lod=2, resolution=2)
form('Focus scale index line', red, 2, 'plate', 'X', -47.09, .38,
     [(0,27),(-1.0,25),(1.0,25)], .2)

# Focus control shares the front-side optical plane: three stepped collars,
# deeply cut flutes and a separate tactile rim give it actual finger purchase.
form('Focus wheel receiver', black, 2, 'turn', 'X', (-46.0,-2.0,63),
     [(-1.0,15),(-.1,18.2),(1.0,18.6),(2.2,16.2),(3,12.5)], 64)
form('Focus wheel metal shoulder', bright, 2, 'turn', 'X', (-48.0,-2.0,63),
     [(-1.0,13.4),(-.1,16.7),(1.0,16.9),(2.0,14.8)], 64)
form('Focus wheel grip crown', rubber, 2, 'turn', 'X', (-49.9,-2.0,63),
     [(-2.3,14.6),(-1.8,17.3),(1.2,17.3),(2.0,15.2)], 64)
for j in range(48):
    import math
    a=6.28318530718*j/48
    yy=-2.0+math.sin(a)*16.9
    zz=63+math.cos(a)*16.9
    form('Focus wheel flute %02d'%j, black, 1, 'turn', 'X', (-50.75,yy,zz),
         [(-.38,.56),(.38,.56)], 10)
form('Focus wheel centre button', nickel, 1, 'turn', 'X', (-52.1,-2.0,63),
     [(-.5,4.4),(.0,6.8),(.8,6.6),(1.2,3.4)], 40)
form('Focus button screw', warm, 0, 'turn', 'X', (-53.3,-2.0,63),
     [(-.4,2.2),(.0,2.8),(.35,2.0)], 24)

# Top shoulder: cold-shoe dovetail, frame counter, and a recessed exposure
# reminder dial. These controls are low-profile and readable from above.
form('Cold shoe foot', nickel, 2, 'plate', 'Z', 112.9, 2.2,
     [(-19,-28),(-17,-31),(17,-31),(19,-28),(19,-21),(17,-19),(-17,-19),(-19,-21)], .7)
form('Cold shoe channel', black, 1, 'plate', 'Z', 114.1, 1.15,
     [(-14,-29),(-12,-30),(12,-30),(14,-29),(14,-22),(12,-21),(-12,-21),(-14,-22)], .55)
counter_window = p.frame('Frame counter bezel', (33,-42.5,96),
    (11,7,1.6), (8.1,4.8,1.0), 1.2, nickel, axis='Y', steps=4)
form('Frame counter enamel bed', black, 2, 'plate', 'Y', -43.12, .32,
     [(29.1,93.7),(36.9,93.7),(36.9,98.3),(29.1,98.3)], .25)
counter_ink = c.finish('Counter numeral ivory', (.78,.66,.43), .18, .4,
                       'plain', variation=.01, relief=.001)
def counter_bar(name,cx,cy,length,width,angle=0):
    import math
    ca=math.cos(angle); sa=math.sin(angle); pts=[]
    for u,v in [(-length/2,-width/2),(length/2,-width/2),
                (length/2,width/2),(-length/2,width/2)]:
        pts.append((cx+u*ca-v*sa,cy+u*sa+v*ca))
    form(name,counter_ink,2,'plate','Y',-43.31,.12,pts,.05)
def digit_one(name,x,y):
    counter_bar(name+' upper',x+.65,y+1.1,1.8,.42,math.pi/2)
    counter_bar(name+' lower',x+.65,y-.95,1.8,.42,math.pi/2)
    counter_bar(name+' foot',x+.2,y-1.95,1.5,.42)
def digit_two(name,x,y):
    counter_bar(name+' top',x,y+1.95,2.1,.42)
    counter_bar(name+' upper right',x+.85,y+1.0,1.75,.42,math.pi/2)
    counter_bar(name+' middle',x,y,2.1,.42)
    counter_bar(name+' lower left',x-.85,y-.95,1.75,.42,math.pi/2)
    counter_bar(name+' bottom',x,y-1.9,2.1,.42)
digit_one('Counter digit one',31.0,96)
digit_two('Counter digit two',34.1,96)
form('Film reminder dial base', nickel, 2, 'tube', 'Z', (-39.3,-36.8,112.9),
     [(-1.1,4.8),(-.2,6.0),(1.0,6.2),(1.7,5.0),
      (1.7,4.2),(-1.1,4.4)], 40)
form('Film reminder dial centre', warm, 1, 'turn', 'Z', (-39.3,-36.8,114.8),
     [(-.4,3.9),(0,4.5),(.5,4.2)], 32)
form('Film dial pointer', red, 2, 'plate', 'Z', 115.35, .3,
     [(-40.3,-35.8),(-38.3,-35.8),(-39.3,-38.8)], .15)
for i,(x,y) in enumerate([(-39.3,-33.3),(-35.8,-36.8),(-39.3,-40.3),(-42.8,-36.8)]):
    form('Film dial index %d'%i, ivory, 2, 'plate', 'Z', 115.36, .12,
         [(x-.38,y-.18),(x+.38,y-.18),(x+.38,y+.18),(x-.38,y+.18)], .06)
# Fully resolved back door with a captured gasket, hinge knuckles, lock dogs,
# serial plaque, dark ruby frame window and spool / pressure-plate detail.
back = p.loft('Removable film door', [
    (38.0,82,97,4.0,0,58),(40.0,86,101,4.5,0,58),
    (42.3,84,99,4.4,0,58)], enamel, axis='Y', corner_steps=4)
form('Film door perimeter gasket', black, 2, 'plate', 'Y', 42.45, .45,
     [(-38,12),(-35,9),(35,9),(38,12),(38,104),(35,107),(-35,107),(-38,104)], .8)
door_edge = p.frame('Film door bright sealing lip', (0,42.55,58),
    (88,103,4.6), (83,98,3.6), .82, nickel, axis='Y', steps=4)
form('Back door inner pressure plate', nickel, 2, 'plate', 'Y', 42.78, .48,
     [(-27,31),(-24,28),(24,28),(27,31),(27,83),(24,86),(-24,86),(-27,83)], .75)
form('Pressure plate brushed centre', bright, 1, 'plate', 'Y', 43.05, .24,
     [(-22,34),(-20,32),(20,32),(22,34),(22,80),(20,82),(-20,82),(-22,80)], .55)
for i,z in enumerate([18,98]):
    form('Door hinge barrel %d'%i, nickel, 2, 'turn', 'X', (-39.2,41.0,z),
         [(-5.3,2.8),(-4.6,3.8),(4.6,3.8),(5.3,2.8)], 28)
    form('Door hinge pin %d'%i, warm, 1, 'turn', 'X', (-44.6,41,z),
         [(-.45,1.2),(0,1.7),(.45,1.2)], 20)
for i,z in enumerate([19,97]):
    p.screw('Film door quarter-turn lock %d'%i, (0,43.25,z), 2.4, 1.0,
            warm, drive='slot', axis='Y', direction=1, segments=24)
form('Frame window outer collar', nickel, 2, 'turn', 'Y', (0,43.25,93),
     [(-.8,4.4),(-.2,5.8),(.9,5.6),(1.4,4.0)], 36)
form('Frame window ruby glass', red, 1, 'turn', 'Y', (0,44.55,93),
     [(-.15,3.8),(.08,3.8),(.12,1.1)], 32)
c.label('Back format legend', '120 FILM  6x6', (0,43.02,38),
        2.8, ivory, face='+Y', lod=2, resolution=2)
c.label('Back serial engraving', 'SERIAL  00642', (0,42.675,22),
        2.1, warm, face='+Y', lod=2, resolution=2)
c.label('Back frame window legend', 'FRAME', (0,42.675,101),
        1.7, ivory, face='+Y', lod=2, resolution=2)
# Recessed rear door opening lever and its stepped escutcheon.
form('Back door release escutcheon', nickel, 2, 'plate', 'Y', 43.4, .75,
     [(29,49),(31,47),(36,47),(38,49),(38,65),(36,67),(31,67),(29,65)], .85)
form('Back door release thumb tab', warm, 1, 'bow', 44.0,
     [(32,52,3,2),(34,53,4,2.5),(36,56,3.2,2.2),(35,61,2.5,2)], 1.6)

# Underbody service cover, tripod bush and two rubber rails. The body rests on
# these pads; the central metal thread is recessed into a real socket ring.
form('Base plate seam lip', nickel, 2, 'plate', 'Z', 3.9, 1.0,
     [(-37,-28),(-34,-31),(34,-31),(37,-28),(37,28),(34,31),(-34,31),(-37,28)], .9)
form('Tripod socket raised boss', nickel, 2, 'turn', 'Z', (0,0,3.4),
     [(-2.2,8.2),(-1.6,10.2),(-.2,10.4),(1.2,8.8),(1.4,5.8)], 48)
form('Tripod thread dark bore', black, 2, 'turn', 'Z', (0,0,4.6),
     [(-1.4,5.8),(-.3,5.8),(.7,5.0),(1.0,1.0)], 40)
for i,x in enumerate([-27,27]):
    form('Base rubber skid %d'%i, rubber, 2, 'plate', 'Z', 2.7, 2.2,
         [(x-6,-30),(x-4,-32),(x+4,-32),(x+6,-30),
          (x+6,30),(x+4,32),(x-4,32),(x-6,30)], 1.0)

