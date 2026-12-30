import math
import craft as c
import stock as s
import press as p
import controls as ctl
import patina
from make_target import form

c.reset()

case = s.material('coated', (.105,.155,.133), 'Deep petrol enamel')
steel = s.material('steel', name='Turned steel')
nickel = s.material('nickel', name='Warm nickel')
brass = s.material('brass', name='Aged brass')
dark = s.material('dark', name='Blackened steel')
rubber = s.material('rubber', name='Moulded gasket')
seal = s.material('seal', name='Window seal')
glass = s.material('optic', name='Smoked meter glass')
ivory = s.material('ink', (.84,.78,.60), 'Warm dial enamel')
red = c.finish('Signal vermilion', (.57,.045,.018), 0, .32, 'fine', .04, .003)
black = c.finish('Counter black', (.012,.018,.019), .13, .29, 'fine', .035, .002)

# Main cast shell. Sections define the folded shoulder and slightly tapered back.
body = p.loft('Main cast housing', [
    (-122,164,82,13,0,0), (-117,184,106,17,0,0), (-109,190,116,18,0,0),
    (92,190,116,18,0,0), (116,182,108,17,0,0), (124,164,94,15,0,0)
], case, axis='Z', lod=2, corner_steps=4)
patina.auto(body, 'coated', contacts=[((-84,-53,-82),7),((78,-53,-88),7),((90,-38,88),5)],
            protected=[((0,-58,50),35),((0,-58,-50),28)], seed=42, intensity=1.08, direction='X')

# Thin front retaining escutcheon and a dark gasket line follow the real front datum.
front = s.plane(body)
form('Front gasket reveal', seal, 2, 'plate', 'Y', front-1.0, 1.1,
     [(-84,-105),(84,-105),(84,105),(-84,105)], .35)
front_plate = form('Front instrument plate', steel, 2, 'plate', 'Y', front-2.4, 2.0,
                   [(-80,-101),(80,-101),(80,101),(-80,101)], .7)
patina.auto(front_plate, 'metal', seed=56, intensity=.68, direction='X')
fy = s.plane('Front instrument plate')

# Fare mechanism: recessed dark chamber, glazed opening, substantial open bezel,
# visible brass roller faces, and high-contrast mechanical numeral strips.
form('Fare counter chamber', black, 2, 'box', (-20,fy-1.0,62), (105,9,48), 3)
form('Fare window gasket', seal, 2, 'box', (-20,fy-5.0,62), (99,1.5,41), 2)
p.frame('Fare window machined bezel', (-20,fy-7.1,62), (109,51,7), (95,37,4), 3.2, nickel, axis='Y', lod=2, steps=5)
for i, digit in enumerate('0840'):
    x = -50 + i*20
    form('Fare roller %d' % (i+1), brass, 2, 'turn', 'Y', (x,fy+.2,62),
         [(-6.15,5.8),(-5.8,6.3),(-.6,6.3),(-.25,5.8)], 40)
    c.label('Fare digit %d' % (i+1), digit, (x,fy-5.959,62), 7.6, ivory, face='-Y', lod=2, resolution=3)
form('Fare roller divider left', dark, 1, 'box', (-40,fy-6.0,62), (1.0,1.2,14), .35)
form('Fare roller divider right', dark, 1, 'box', (0,fy-6.0,62), (1.0,1.2,14), .35)
c.label('Fare caption', 'FAHRPREIS  /  MARK', (-20,fy-.009,94), 5.2, ivory, face='-Y', lod=2)
c.label('Fare decimal', '.', (-20,fy-5.959,62), 4.3, ivory, face='-Y', lod=2)

# Four independent, glass-fronted auxiliary mechanical counters.
for i, (x, title, digits) in enumerate([(-57,'FAHRTEN','0284'),(-19,'BESETZT KM','0612'),(19,'GESAMT KM','1847'),(57,'ZUSCHLAG','0036')]):
    z = 4
    form('Counter well %d' % i, black, 2, 'box', (x,fy-1.0,z), (34,8,34), 2.5)
    form('Counter glass %d' % i, glass, 2, 'box', (x,fy-5.1,z), (30,.7,28), 1.0)
    p.frame('Counter rim %d' % i, (x,fy-6.2,z), (36,38,5), (30,32,4), 2, nickel, axis='Y', lod=2, steps=4)
    c.label('Counter digits %d' % i, digits, (x,fy-5.459,z), 5.8, ivory, face='-Y', lod=2)
    c.label('Counter title %d' % i, title, (x,fy-.009,z-24), 3.55, ivory, face='-Y', lod=2)

# Small tariff selector and a seated, reeded grip with tactile index.
selector = ctl.selector('Tariff selector', (-62,fy,-55), 15, 12,
                         (dark, nickel, steel), rubber, brass, ivory,
                         ticks=8, labels=['1','2','3','4'], unit='TARIF', lod=2, segments=64)
c.label('Selector legend', 'TARIF', (-62,fy-.009,-78), 4.5, ivory, face='-Y', lod=2)

# Dedicated clearance for the fare / hire actuation key on the right.
key = ctl.push_key('Fare release key', (61,fy,-54), (30,13,8),
                   (seal, case, nickel, ivory), 'KASSE', led=red, lod=2)
c.label('Release caption', 'DRUCK', (61,fy-.009,-69), 4.1, ivory, face='-Y', lod=1)

# Top status flag and its real pivot-bearing support; visible in the front and hero.
form('Flag pivot foot', dark, 2, 'box', (0,-3,127), (58,54,12), 4)
form('Flag pivot boss', nickel, 2, 'turn', 'X', (0,-3,134), [(-34,7),(-30,10),(30,10),(34,7)], 40)
form('Flag axle', steel, 2, 'rod', (-39,-3,134),(39,-3,134),4,32)
form('Upright status flag', red, 2, 'plate', 'Y', -10, 5,
     [(-48,143),(48,143),(48,183),(43,188),(-43,188),(-48,183)], 1.4)
p.frame('Flag edge brightwork', (0,-13.2,163), (102,47,6), (94,39,4), 1.7, nickel, axis='Y', lod=2, steps=4)
c.label('Flag inscription', 'FOR HIRE', (0,-12.5,163), 10, ivory, face='-Y', lod=2, resolution=3)
for x in (-41,41):
    p.screw('Flag plate screw %s' % x, (x,-12.5,163), 2.0, 1.2, brass, drive='slot', axis='Y', direction=-1, lod=2)

# Side wind lever, pivot stack and reachable lower swing handle on the operator's right.
form('Wind lever side boss', nickel, 2, 'turn', 'X', (96,5,45), [(0,12),(4,15),(11,15),(16,12)], 48)
form('Wind lever spindle', dark, 2, 'rod', (105,5,45),(122,5,45),5,32)
form('Wind lever arm', steel, 2, 'rod', (120,5,45),(120,5,-2),5.5,32)
form('Wind lever grip collar', brass, 2, 'turn', 'Z', (120,5,-15), [(-14,7),(-11,10),(11,10),(14,7)], 32)
form('Wind lever handgrip', rubber, 2, 'turn', 'Z', (120,5,-32), [(-19,6),(-16,9),(16,9),(19,6)], 32)
form('Side tariff access boss', dark, 2, 'turn', 'X', (96,-35,-72), [(0,8),(3,11),(8,11),(10,8)], 40)
form('Side access slotted plug', brass, 2, 'turn', 'X', (106,-35,-72), [(0,5),(1.2,6),(3,6),(4,5)], 32)

# Cast mounting yoke and dash foot, with counterbored fasteners and a cable takeoff.
form('Mount neck', dark, 2, 'box', (0,15,-133), (74,58,24), 8)
form('Mount collar', nickel, 2, 'turn', 'Z', (0,15,-153), [(-8,23),(-5,27),(4,27),(8,23)], 48)
form('Dash mounting foot', steel, 2, 'box', (0,18,-164), (166,86,15), 7)
for x in (-65,65):
    p.screw('Dash foot bolt %s' % x, (x,-25,-164), 5.3, 2.3, nickel, drive='hex', axis='Y', direction=-1, lod=2)
form('Speed cable gland', dark, 2, 'turn', 'Z', (0,35,-173), [(-6,9),(-3,12),(3,12),(7,8)], 40)
form('Speedometer cable ferrule', nickel, 2, 'turn', 'Z', (0,35,-181), [(-6,6),(-4,7),(4,7),(6,6)], 40)

# Back shell face: broad service panel with hinge knuckles, four screws, and cable plate.
rear = max(v.co.y for v in body.data.vertices)/c.MM
form('Rear service gasket', seal, 2, 'plate', 'Y', rear+1.0, 1.1,
     [(-73,-85),(73,-85),(73,87),(-73,87)], .35)
rear_cover = form('Rear service cover', dark, 2, 'plate', 'Y', rear+2.6, 2.0,
                  [(-69,-81),(69,-81),(69,83),(-69,83)], .8)
patina.auto(rear_cover, 'metal', seed=57, intensity=.62, direction='X')
for x,z in [(-59,-70),(59,-70),(-59,72),(59,72)]:
    p.screw('Service cover screw %d %d' % (x,z), (x,rear+3.8,z), 3.6, 1.8, nickel,
            drive='cross', axis='Y', direction=1, lod=2)
c.label('Rear maker plate', 'LUNA METER WORKS', (0,rear+4.0,45), 7, ivory, face='+Y', lod=2)
c.label('Rear type line', 'MODEL LM-56  /  SERIAL 0426', (0,rear+4.0,32), 4.6, ivory, face='+Y', lod=2)
c.label('Rear service line', 'CALIBRATED  /  SEALED', (0,rear+4.0,-49), 5, ivory, face='+Y', lod=2)
form('Rear cable connector', dark, 2, 'turn', 'Y', (0,rear+8,-9), [(-12,9),(-9,12),(9,12),(12,9)], 40)
form('Rear connector gland', brass, 2, 'turn', 'Y', (0,rear+20,-9), [(-5,7),(-3,9),(3,9),(5,7)], 32)

# Opposite the hinge line, two quarter-turn keepers pull the service cover
# against its gasket. The keeper plates bridge the cover lip and cast shell.
for z in (-48,48):
    form('Service keeper seat %d' % z, dark, 2, 'box', (-76,rear+4.4,z), (13,4.2,28), 2.2)
    form('Service keeper bridge %d' % z, nickel, 2, 'box', (-82,rear+7.1,z), (5.2,3.0,20), 1.5)
    form('Service keeper cam %d' % z, brass, 2, 'turn', 'Y', (-82,rear+9.0,z),
         [(-3.0,5.2),(-2.1,6.4),(2.1,6.4),(3.0,5.2)], 32)
    p.screw('Keeper lock slot %d' % z, (-82,rear+12.0,z), 1.8, 1.0, dark,
            drive='slot', axis='Y', direction=1, lod=2)

# A captured strain-relief collar and short flexible boot make the rear
# connector read as a usable cable interface rather than a decorative plug.
form('Rear cable boot', rubber, 2, 'turn', 'Y', (0,rear+23,-9),
     [(-7,7.0),(-5.8,8.8),(-4.1,8.2),(-2.7,9.1),(-1.2,8.4),(1.2,8.4),(2.7,9.1),(4.1,8.2),(5.8,8.8),(7,7.0)], 40)
form('Rear boot exit ferrule', nickel, 2, 'turn', 'Y', (0,rear+30,-9),
     [(-2.5,6.2),(-1.2,7.0),(1.2,7.0),(2.5,6.2)], 32)
c.label('Rear inspection stamp', 'INSPECTED  /  04-26', (0,rear+4.0,-30), 4.2, ivory, face='+Y', lod=2)

# Small fitted hinge barrels and leaves along one edge.
for z in (-60,0,60):
    form('Rear hinge leaf %d' % z, steel, 2, 'plate', 'Y', rear+4.1, 2.1,
         [(70,z-14),(86,z-14),(86,z+14),(70,z+14)], .7)
    form('Rear hinge pin %d' % z, nickel, 2, 'turn', 'Z', (83,rear+4.2,z), [(-16,3.8),(-13,4.8),(13,4.8),(16,3.8)], 32)

# Controlled edge screws on front plate and a maker's mark with aligned baseline.
for x in (-68,68):
    for z in (-88,88):
        p.screw('Front plate screw %d %d' % (x,z), (x,fy-1.1,z), 3.1, 1.6, nickel,
                drive='slot', axis='Y', direction=-1, lod=2)
c.label('Maker signature', 'LUNA  /  METER No. 56', (0,fy-.009,-95), 4.6, ivory, face='-Y', lod=1)

# Directional wear concentrates on handled and exposed metal while recessed glass and ink stay clear.
for obj in [body]:
    pass

