import math
import bpy
import craft as c
import press
import patina
import stock as s
from make_target import form

c.reset()

# Restrained workshop black enamel, satin-machined nickel, brass and aged ivory.
case = c.finish('Oxide black enamel', (.031,.038,.039), 0, .42, 'cast', .048, .006)
panel = c.finish('Graphite control enamel', (.105,.119,.119), 0, .36, 'fine', .038, .003)
steel = c.finish('Brushed nickel steel', (.39,.405,.398), 1, .29, 'brushed', .034, .0018)
bright = c.finish('Register bezel nickel', (.57,.548,.48), 1, .235, 'turned', .03, .0014)
dark = c.finish('Blued steel', (.035,.044,.046), .88, .32, 'brushed', .033, .0018)
brass = c.finish('Warm calibration brass', (.48,.286,.092), 1, .27, 'turned', .032, .002)
rubber = c.finish('Black vulcanized foot', (.021,.025,.025), 0, .57, 'rubber', .05, .004)
ivory = c.finish('Warm enamel lettering', (.73,.69,.56), 0, .45, 'plain', 0, 0)
red = c.finish('Vermilion negative register', (.42,.075,.042), 0, .36, 'plain', 0, 0)
paper = c.finish('Aged ledger paper', (.64,.57,.41), 0, .72, 'fine', .028, .001)

# Heavy cast foot with a rolled perimeter, visible parting line and four compliant feet.
base = form('Lower cast base', case, 2, 'box', (0,0,13), (238,180,22), 4.2)
form('Bright base reveal', bright, 1, 'box', (0,0,24), (229,171,2.2), 1.0)
form('Shadowed lower parting', dark, 1, 'box', (0,0,26), (222,164,1.2), .5)
for x in (-96,96):
    for y in (-68,68):
        form('Rubber isolation foot', rubber, 2, 'turn', 'Z', (x,y,1), [(0,7),(1.2,8.7),(5.5,8.7),(7,7.2)], 32)
        form('Foot retaining washer', bright, 1, 'turn', 'Z', (x,y,7.3), [(0,7.4),(1.1,7.4),(1.5,6.2)], 32)

# Deep die-cast upper cover: shallow skirt, drafted sides and narrower rolled crown.
body = press.loft('Main die-cast casing', [
    (25,222,145,6,0,0), (31,232,151,7,0,0), (42,230,149,7,0,1),
    (103,215,137,8,0,3), (118,202,126,9,0,5), (124,194,120,9,0,5)
], case, axis='Z', lod=2, corner_steps=3)
patina.auto(body, 'coated', contacts=[((0,-73,32),14),((113,0,58),14),((0,73,34),13)],
            protected=[((0,-53,120),18)], seed=41, intensity=.8, direction='X')
# Reachable lower front corners and the winding-side cheek carry uneven, handled enamel wear.
patina.exposed(body, 'coated', face='-Y',
               sites=[(.07,.20,9),(.93,.20,8),(.965,.53,7)],
               seed=42, intensity=.72, direction='X')

# Open register carriage. Narrow cross rails leave each drum window unobstructed.
fy = -69.7
form('Eight-place result carriage', panel, 2, 'box', (0,fy,122.2), (202,3.0,6.8), .8)
form('Carriage lower cross rail', panel, 2, 'box', (0,fy,81.2), (202,3.0,5.4), .8)
for x in (-100,100):
    form('Register carriage side rail', bright, 1, 'box', (x,fy-1.5,101.7), (2.0,2.0,42.0), .7)
form('Carriage lower nickel edge', bright, 1, 'box', (0,fy-1.6,81.3), (204,2.0,2.1), .6)
form('Result row divider', dark, 1, 'box', (0,fy-1.7,101.35), (194,1.5,3.7), .35)
for row,(z,label) in enumerate(((111.0,'TOTAL'),(91.7,'TURNS'))):
    c.label('Register row label '+label, label, (-87,fy-1.6,z), 3.3, ivory, '-Y', 0, 2)
    for i in range(8):
        x=-62.5+i*17.5
        # Open bezel with a recessed dark floor and visible, stable numeral.
        press.frame('Register window %s %02d'%(label,i+1), (x,fy-1.5,z),
                    (14.8,15.6,2.3),(11.8,12.5,1.0),2.0,bright,axis='Y',lod=2,steps=3)
        press.frame('Register drum tunnel %s %02d'%(label,i+1), (x,-67.625,z),
                    (14.8,15.6,2.3),(11.8,12.5,1.0),5.15,dark,axis='Y',lod=2,steps=3)
        drum_z=z-.97
        drum_y=-65.55 if row==0 else -71.0
        drum_depth=1.0 if row==0 else 2.6
        digit_y=-66.06 if row==0 else -72.31
        form('Register dark drum %s %02d'%(label,i+1), dark, 2, 'box',
             (x,drum_y,drum_z), (11.75,drum_depth,12.45), .55)
        c.label('Digit %s %02d'%(label,i+1), str((i*3+7)%10 if row==0 else 0),
                (x,digit_y,drum_z), 8.4, ivory if row==0 else red, '-Y', 2, 2)

# Actual carriage rail, paired clamp shoes, travel stop and thumb release buttons.
form('Carriage slide rail', steel, 2, 'box', (0,-72.2,79.0), (202,4.4,4.2), 1.5)
for x in (-91,91):
    form('Rail end stop', dark, 2, 'box', (x,-72.5,79), (13,7.0,12), 2.2)
    form('Carriage stop screw', bright, 2, 'turn', 'Y', (x,-76.0,79),
         [(-1.0,3.6),(0,4.0),(1.8,3.0),(2.0,1.6)], 24)
for x in (-91,91):
    form('Carriage release collar', bright, 2, 'turn', 'Y', (x,-73.7,64.8),
         [(-1.5,5.2),(0,6.0),(2.2,4.6)], 32)
    form('Carriage release key', dark, 2, 'turn', 'Y', (x,-75.4,64.8),
         [(-2,3.5),(0,4.0),(2.0,2.8)], 32)
    c.label('Carriage direction mark', 'L' if x<0 else 'R', (x,-77.5,64.8), 2.8, ivory, '-Y')

# Eight input pinwheel selectors, each with a real open retaining rim, numbered dial and finger pin.
input_y = fy - 2.0
form('Input setting deck', panel, 2, 'plate', 'Y', (0,fy,0), 2.3,
     [(-101,39), (101,39), (101,78), (-101,78)], 1.0)
c.label('Input deck heading', 'SET VALUE  /  PULL TO INDEX', (0,fy-1.2,74.2), 4.3, ivory, '-Y')
for i in range(8):
    x=-77+i*22
    z=55.4
    s.ring('Selector bearing %02d'%(i+1),(x,input_y,z),9.1,5.1,2.5,bright,2,40,'-Y')
    form('Preset pinwheel %02d'%(i+1), dark, 2, 'turn', 'Y', (x,input_y-1.2,z),
         [(-1.2,5.7),(0,7.8),(1.2,7.8),(2.0,6.0)], 40)
    form('Preset wheel face %02d'%(i+1), steel, 2, 'turn', 'Y', (x,input_y-2.7,z),
         [(-.8,5.9),(0,6.6),(.8,5.9)], 40)
    # Finger-polished arcs on the exposed wheel face; keep the pointer and numeral clear.
    patina.exposed(bpy.data.objects['Preset wheel face %02d'%(i+1)], 'metal', face='-Y',
                   sites=[(.22,.50,1.8),(.78,.50,1.8)],
                   seed=60+i, intensity=.65, direction='X')
    # Ten index teeth around the perimeter and a contrasting selected-digit pointer.
    for tick in range(10):
        a=math.radians(tick*36)
        tx=x+8.2*math.sin(a); tz=z+8.2*math.cos(a)
        form('Wheel index tooth %02d-%02d'%(i+1,tick), bright, 1, 'box',
             (tx,input_y-2.9,tz), (1.25,1.4,2.2), .38, (0,tick*36,0))
    form('Selected digit pointer %02d'%(i+1), brass, 2, 'box',
         (x,input_y-3.85,z+3.45), (2.0,1.0,3.6), .48)
    form('Selector centre rivet %02d'%(i+1), bright, 2, 'turn','Y',
         (x,input_y-4.1,z),[(-.55,1.4),(0,2.0),(.7,1.35)],24)
    c.label('Preset readout %02d'%(i+1), str(i%10),
            (x,input_y-3.51,z-4.4), 3.0, ivory, '-Y')

# Clear and carry controls occupy their own lower row, below the selector wheels.
for x,text in ((-54,'CLEAR'),(0,'CARRY'),(54,'ZERO')):
    press.frame(text+' key escutcheon',(x,fy-1.4,31.0),(40,15,2.1),(32,8,1.0),1.6,bright,axis='Y',lod=2,steps=3)
    form(text+' push key',dark,2,'box',(x,fy-3.0,31.0),(24,7.1,5.2),1.8)
    c.label(text+' legend',text,(x,fy-6.56,31.0),3.8,ivory,'-Y')

# Workshop identity, service data and signed direction marks.
form('Luna identity plaque', dark, 2, 'plate', 'Z', 125.0, 1.8,
     [(-51,-53),(51,-53),(51,-29),(-51,-29)], .65)
c.label('Luna model legend','LUNA  /  M8',(0,-39.5,125.91),6.2,ivory,'+Z',2,2)
c.label('Luna serial legend','NO. 48-031  /  8 PLACE',(0,-48.2,125.91),3.0,brass,'+Z')

# Rear service cover with actual fasteners, folded return seam, latch and ventilated motor bay.
ry=76.44
form('Rear service cover', panel, 2, 'plate', 'Y', (0,ry,0), 2.4,
     [(-80,45),(80,45),(80,103),(-80,103)], 1.4)
# Four narrow gasket rails sit outside the cover seam rather than masking its service face.
form('Rear gasket upper rail',rubber,1,'box',(0,78.44,104),(164,2.0,2.0),.6)
form('Rear gasket lower rail',rubber,1,'box',(0,78.44,44),(164,2.0,2.0),.6)
for x in (-81,81):
    form('Rear gasket side rail',rubber,1,'box',(x,78.44,74),(2.0,2.0,58.0),.6)
for x in (-72,72):
    for z in (51,97):
        form('Rear cover screw socket',dark,2,'turn','Y',(x,78.64,z),[(-1,3.3),(0,4.0),(1.0,3.1)],24)
        form('Rear cover slotted screw',bright,2,'turn','Y',(x,79.54,z),[(-.7,2.1),(0,2.6),(.7,2.0)],24)
        form('Rear screw slot',dark,1,'box',(x,80.34,z),(2.8,.45,.48),.12)
for i in range(9):
    x=-34+i*8.5
    form('Rear cooling slot rim %02d'%i,bright,1,'box',(x,78.39,84),(3.2,1.5,17),1.4)
    form('Rear cooling slot well %02d'%i,dark,1,'box',(x,78.54,84),(1.2,.5,12),.5)
c.label('Rear service instruction','LIFT COVER AFTER RELEASE',(0,77.65,59),4.0,ivory,'+Y')
c.label('Rear workshop serial','LUNA WORKS  /  EST. 1948',(0,77.65,49),3.2,brass,'+Y')
form('Rear quarter-turn latch',bright,2,'turn','Y',(0,78.64,101),[(-1.2,5),(0,6),(1.0,4.3)],32)
form('Rear latch slot',dark,2,'box',(0,79.94,101),(5,.6,1.0),.2)
# The cover is handled at its lower corners and around the latch while the fastener seats stay clean.
patina.exposed(bpy.data.objects['Rear service cover'], 'coated', face='+Y',
               sites=[(.12,.12,8),(.88,.12,8),(.50,.76,5)],
               seed=71, intensity=.68, direction='X')

# Right-side winding drive: seated boss, bearing shoulder, shaft, web crank, rotating grip and keeper.
form('Crank mounting boss',case,2,'turn','X',(114,0,92),[(-4.5,10),(-2.4,13),(1,13),(4.5,9)],48)
form('Crank bearing bezel',bright,2,'turn','X',(117,0,92),[(-2.5,8.1),(-1.2,9.4),(1,9.4),(2.5,7.2)],40)
form('Crank spindle',steel,2,'turn','X',(119.6,0,92),[(0,4.5),(9,4.5),(11,3.6)],32)
form('Forged crank arm',dark,2,'bow',0,[(126,92,9,8),(132,88,9,8),(141,79,9,8),(150,68,8,7)],3.2)
form('Crank elbow ferrule',bright,1,'turn','X',(150,0,68),[(-3,5.5),(-1,6.4),(3,6.4),(5,5.2)],32)
grip = form('Crank hand grip',rubber,2,'turn','X',(154,0,68),[(0,5.5),(3,7.1),(20,7.1),(24,5.3)],40)
form('Grip end cap',bright,1,'turn','X',(178,0,68),[(0,4.2),(1.4,5.7),(2.5,4.2)],32)

# Small rear handhold is a real bent bar seated into two machined shoes.
for x in (-73,73):
    form('Rear carry shoe',dark,2,'box',(x,67,115),(17,19,11),2.2)
    form('Carry shoe stud',bright,2,'turn','Z',(x,67,120),[(0,3),(2.0,3.7),(3.2,2.8)],24)
form('Rear carry bow',bright,2,'bow',64, [(-73,120,8,7),(-67,139,8,7),(0,143,8,7),(67,139,8,7),(73,120,8,7)],3.6)

# Small assembly-specific contact wear: wheel fingers and crank grip get polish, sheltered faces stay clean.
patina.auto(base,'cast',contacts=[((-111,-76,22),9),((105,-70,22),8)],protected=[((0,0,15),35)],seed=43,intensity=.62,direction='X')
patina.auto(grip,'rubber',contacts=[((163,-5.5,69),5)],
            protected=[((154,0,68),2)],seed=46,intensity=.75,direction='X')
