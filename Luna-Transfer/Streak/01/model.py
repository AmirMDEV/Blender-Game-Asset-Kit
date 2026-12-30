import math
import craft as c
import press as p
import patina
from make_target import form


def turn(name, material, center, stations, lod=2, segments=64):
    return form(name, material, lod, 'turn', 'Y', center, stations, segments)


def box(name, material, center, size, bevel, lod=2):
    return form(name, material, lod, 'box', center, size, bevel)


def front_text(name, text, x, z, height, material, y=-32.0, lod=0):
    return c.ink(name, text, x, y, z, height, material, lod=lod, resolution=4)


def rear_text(name, text, x, z, height, material, y=30.35, lod=0):
    return c.label(name, text, (x, y, z), height, material,
                   face='+Y', lod=lod, resolution=4)


case = c.finish('Graphite polymer with field handling', (.052, .067, .074), 0.0, .38,
                'rubber', .055, .004)
panel = c.finish('Charcoal fascia enamel', (.105, .128, .137), .22, .35,
                 'brushed', .055, .002)
rubber = c.finish('Black elastomer', (.022, .028, .029), 0.0, .59,
                  'rubber', .10, .013)
alloy = c.finish('Satin worn alloy', (.38, .40, .39), .82, .29,
                 'brushed', .12, .005)
bright = c.finish('Machined pale alloy', (.59, .62, .58), .9, .23,
                  'turned', .07, .003)
dark = c.finish('Recess shadow', (.009, .014, .016), .12, .63,
                'plain', .02, 0)
lcd = c.finish('Muted mint phosphor', (.20, .43, .35), .08, .28,
               'plain', .02, 0)
ink = c.finish('Warm instrument print', (.80, .76, .64), .06, .42,
               'plain', .02, 0)
red = c.finish('Signal amber', (.58, .19, .055), .18, .34,
               'plain', .02, 0)

# Deep moulded housing with a tucked front return and a softly drawn rear.
housing = p.loft('SW7 Main Housing', [
    (-29.0, 199.0, 132.0, 7.0, 0, 0),
    (-26.0, 214.0, 145.0, 9.0, 0, 0),
    (-21.0, 216.0, 148.0, 10.0, 0, 0),
    (21.0, 209.0, 142.0, 10.0, 0, 0),
    (27.0, 198.0, 133.0, 9.0, 0, 0),
    (29.0, 190.0, 127.0, 8.0, 0, 0)], case, axis='Y', lod=2, corner_steps=5)
for v in housing.data.vertices:
    v.co.z += 73.0 * c.MM
patina.auto(housing, 'plastic', contacts=[((-88, -13, 11), 12), ((88, -13, 11), 12),
                                          ((-88, 14, 134), 8), ((20, -23, 12), 9)],
            protected=[((42, -29, 111), 32), ((-57, -28, 80), 45)],
            seed=47, intensity=.34, direction='X')

# A raised front lip and recessed control field carry the face furniture.
face = form('SW7 Front Fascia', panel, 2, 'plate', 'Y', -29.85, 1.9,
            [(-96, 13), (-101, 18), (-101, 129), (-96, 134), (96, 134),
             (101, 129), (101, 18), (96, 13)], 1.2)
box('SW7 Lower Grip Foot L', rubber, (-80, -22.8, 5.3), (44, 13, 7.0), 2.0)
box('SW7 Lower Grip Foot R', rubber, (80, -22.8, 5.3), (44, 13, 7.0), 2.0)

# Speaker cup, closed outer shoulder, and individually modeled protective bars.
spx, spz = -55.0, 82.0
speaker = turn('SW7 Speaker Membrane', dark, (spx, .4, spz),
               [(-33.05, 34.6), (-32.65, 35.5), (-31.00, 35.5)], 2, 72)
speaker_frame = p.frame('SW7 Speaker Grille', (spx, -31.70, spz),
                        (83.0, 83.0, 8.0), (71.5, 71.5, 6.0), 2.1,
                        alloy, axis='Y', lod=2, steps=5)
for i in range(13):
    dz = -29.0 + i * 4.85
    half = math.sqrt(max(1.0, 34.5 * 34.5 - dz * dz))
    box('SW7 Speaker Grille Bar %02d' % (i + 1), alloy,
        (spx, -32.82, spz + dz), (2 * half, 1.15, 1.35), .48, lod=2)
# Outer ring rub band with real thin concentric geometry.
turn('SW7 Speaker Inner Seat', panel, (spx, .4, spz),
     [(-32.95, 35.8), (-32.55, 36.2), (-31.4, 36.2)], 1, 72)

# Display well: bezel over a dark inset and a legible, designed status screen.
dx, dz = 43.0, 113.0
box('SW7 LCD Glass Backing', dark, (dx, -30.88, dz), (66.0, .55, 29.0), 2.5)
display_bezel = p.frame('SW7 Display Bezel', (dx, -31.70, dz),
                        (72.0, 35.0, 3.2), (65.0, 28.0, 2.1), 1.9,
                        bright, axis='Y', lod=2, steps=5)
box('SW7 LCD Phosphor Field', lcd, (dx, -31.33, dz), (61.6, .30, 24.7), 1.8)
front_text('SW7 Display Frequency', '9.415', 34, 114.4, 12, dark, -31.491, 0)
front_text('SW7 Display Mode', 'SW  USB     04:27', 44, 106.8, 3.15, dark, -31.491, 0)
front_text('SW7 Display Meter', 'SIG  |||||    BAT  |||', 44, 122.1, 3.0, dark, -31.491, 0)

# Operator controls: a tactile stepped tuning wheel, volume and gain knobs,
# shoulder seats and real recessed screws rather than floating discs.
def knob(label, x, z, r, front, steps=0):
    profile = [(front, r * .77), (front + .75, r), (front + 1.8, r)]
    if steps:
        for k in range(steps):
            yy = front + 1.8 + k * 1.15
            profile.extend([(yy + .28, r), (yy + .56, r * .91),
                            (yy + .84, r * .91), (yy + 1.10, r)])
        profile.append((front + 1.8 + steps * 1.15 + 1.3, r * .82))
    else:
        profile.extend([(front + 3.4, r), (front + 4.2, r * .86)])
    profile.append((-29.0, r * .82))
    ob = turn(label, alloy, (x, 0, z), profile, 2, 56)
    return ob

knob('SW7 Main Tuning Wheel', 37.0, 70.0, 15.7, -39.8, 4)
knob('SW7 Volume Control', 10.0, 43.0, 9.4, -37.0, 2)
knob('SW7 RF Gain Control', 77.0, 52.0, 8.0, -36.6, 2)
for label, x, z, r in [('TUNE', 37, 70, 3.5), ('VOL', 10, 43, 2.4), ('GAIN', 77, 52, 2.2)]:
    turn('SW7 %s Hub' % label, bright, (x, 0, z),
         [(-40.1 if label == 'TUNE' else (-37.3 if label == 'VOL' else -36.9), r),
          (-39.7 if label == 'TUNE' else (-36.9 if label == 'VOL' else -36.5), r)], 1, 32)
    front_text('SW7 %s Hub Index' % label, 'I', x, z, 2.5, dark,
               -40.14 if label == 'TUNE' else -37.34, 0)

# Five guarded push controls have a dark seat, a shoulder and a broad thumb face.
button_specs = [(-1, 88, 'BAND'), (20, 88, 'MODE'), (41, 88, 'STEP'),
                (62, 88, 'LIGHT'), (83, 88, 'MEM')]
for x, z, label in button_specs:
    box('SW7 %s Switch Well' % label, dark, (x, -31.15, z), (14.0, 1.05, 11.0), 2.3)
    box('SW7 %s Switch Bezel' % label, bright, (x, -32.0, z), (11.5, 1.5, 8.4), 1.9)
    box('SW7 %s Switch Cap' % label, panel, (x, -32.95, z), (8.7, 1.45, 5.8), 1.5)
    front_text('SW7 %s Label' % label, label, x, z, 2.25, ink, -33.684, 0)

# Purposeful face hierarchy and useful operating labels.
front_text('SW7 Brand', 'LUNA', -9, 131.5, 5.5, ink, -30.809, 0)
front_text('SW7 Speaker Legend', 'WORLD BAND  /  DUAL CONVERSION', -55, 33.5, 3.4, ink, -30.809, 0)
front_text('SW7 Tuning Legend', 'FINE TUNE', 37, 47.5, 3.1, ink, -30.809, 0)
front_text('SW7 Volume Legend', 'VOL', 10, 28.3, 2.7, ink, -30.809, 0)
front_text('SW7 Gain Legend', 'RF GAIN', 77, 38.0, 2.7, ink, -30.809, 0)
front_text('SW7 Band Legend', 'MW  /  SW  /  FM', 43, 17.6, 3.4, lcd, -30.809, 0)
for i, (x, mark) in enumerate([(-80, 'MW'), (-67, 'SW'), (-54, 'FM')]):
    front_text('SW7 Band Key %s' % mark, mark, x, 128, 3.0, ink, -30.809, 0)

# A continuous, broad carry bail gives the receiver a proper field grip.
form('SW7 Carry Handle', rubber, 2, 'bow', 8.5,
     [(-73, 145, 14, 13), (-70, 157, 13, 12), (-56, 168, 12, 11),
      (-33, 173, 12, 11), (0, 174, 12, 11), (34, 173, 12, 11),
      (57, 167, 12, 11), (70, 155, 13, 12), (73, 145, 14, 13)], 3.2)

# Set-in side grips, edge guard ribs and working I/O on the right cheek.
for side in (-1, 1):
    for i in range(5):
        z = 39 + i * 12
        x = side * 107.0
        box('SW7 Side Grip %s %d' % ('L' if side < 0 else 'R', i + 1), rubber,
            (x, 4.0, z), (2.8, 29.0, 5.0), 2.0)

def side_socket(name, x, y, z, radius, mat):
    # Turned shell and recessed dark well on the +X cheek.
    form(name + ' Ring', alloy, 2, 'turn', 'X', (0, y, z),
         [(x - 1.0, radius * .72), (x + .25, radius), (x + 1.1, radius * .88)], 40)
    form(name + ' Well', dark, 2, 'turn', 'X', (0, y, z),
         [(x + .8, radius * .56), (x + 1.15, radius * .56), (x + 1.5, radius * .34)], 36)

side_socket('SW7 Earphone Port', 106.4, -10, 42, 4.6, alloy)
side_socket('SW7 Charge Port', 106.4, 3, 42, 3.6, alloy)
side_socket('SW7 Antenna Jack', 106.4, 16, 42, 3.8, alloy)

# Telescoping aerial and three overlapping drawn tubes, all seated in a real collar.
form('SW7 Antenna Socket', alloy, 2, 'turn', 'Z', (83, 5, 141.5),
     [(0, 8.5), (3.5, 9.2), (7, 8.8), (8, 6.2), (11.0, 5.8)], 56)
form('SW7 Antenna Swivel', panel, 2, 'turn', 'Z', (83, 5, 150.7),
     [(0, 5.4), (2.0, 6.4), (5.0, 6.4), (7, 4.0)], 48)
form('SW7 Antenna Mast', bright, 2, 'rod', (83, 5, 155), (90, 5, 211), 2.55, 32)
form('SW7 Antenna Upper Stage', bright, 2, 'rod', (90, 5, 210), (98, 5, 235), 1.85, 28)
form('SW7 Antenna Tip Stage', bright, 2, 'rod', (98, 5, 234), (104, 5, 252), 1.2, 24)
for name, center, radius, height in [
        ('SW7 Antenna Base Ferrule', (83, 5, 155.5), 4.7, 2.4),
        ('SW7 Antenna Stage Ferrule', (90, 5, 210.5), 2.9, 1.5),
        ('SW7 Antenna Tip Ferrule', (98, 5, 234.5), 2.1, 1.2)]:
    form(name, alloy, 2, 'turn', 'Z', center,
         [(0, radius * .87), (height * .22, radius), (height * .78, radius),
          (height, radius * .82)], 32)

# Back has a seated battery lid, useful directional relief, service data and feet.
form('SW7 Rear Battery Gasket', rubber, 2, 'plate', 'Y', 29.20, 1.3,
     [(-67, 7), (-63, 3), (63, 3), (67, 7),
      (67, 106), (63, 110), (-63, 110), (-67, 106)], .8)
back = form('SW7 Rear Battery Cover', panel, 2, 'plate', 'Y', 29.5, 1.6,
            [(-61, 12), (-57, 8), (57, 8), (61, 12),
             (61, 101), (57, 105), (-57, 105), (-61, 101)], 1.2)
box('SW7 Battery Hatch Grip', rubber, (0, 30.7, 17), (31, 2.0, 6), 2.0)
for x in (-53, 53):
    for z in (16, 97):
        p.screw('SW7 Rear Hatch Screw %s %s' % (x, z), (x, 30.25, z), 2.1, 1.4,
                bright, drive='cross', lod=2, recess=.45, axis='Y', direction=1)
rear_rail = form('SW7 Rear Stand Rail', panel, 2, 'plate', 'Y', 30.2, 1.8,
                 [(-75, 25), (-70, 20), (70, 20), (75, 25),
                  (75, 30), (70, 35), (-70, 35), (-75, 30)], 1.0)
for x in (-62, 62):
    box('SW7 Rear Stand Hinge %s' % x, alloy, (x, 31.25, 30), (18, 5.0, 10), 2.3)
    form('SW7 Rear Stand Pin %s' % x, bright, 2, 'turn', 'X', (x, 31.7, 30),
         [(-9, 2.2), (-7, 3.1), (7, 3.1), (9, 2.2)], 32)
rear_text('SW7 Rear Service Text', 'LUNA SW-7  /  6V DC  /  LI-ION', 0, 117, 4.0,
          ink, 29.00, 0)
rear_text('SW7 Rear Battery Text', 'RELEASE  /  SLIDE DOWN', 0, 10, 3.6,
          ink, 30.30, 0)
for i in range(8):
    box('SW7 Rear Cover Rib %02d' % (i + 1), rubber,
        (-47 + i * 13.4, 30.35, 52), (7.0, 1.0, 2.4), 1.0)

# A molded carry strap is attached at both sides by touching lug hardware.
for side in (-1, 1):
    x = side * 102.5
    form('SW7 Strap Lug %s' % ('L' if side < 0 else 'R'), alloy, 2,
         'turn', 'X', (0, 19, 128), [(x - 2.5, 5.2), (x, 6.0), (x + 2.5, 5.2)], 36)
    # Compact rubber loop runs along the rear edge, supported by both lugs.
    form('SW7 Strap Bridge %s' % ('L' if side < 0 else 'R'), rubber, 2, 'rod',
         (x, 19, 128), (x, 31, 122), 2.7, 20)

# Controlled brightening and local edge wear on the accessible metal surrounds.
patina.auto(speaker_frame, 'metal', contacts=[((spx, -32, 43), 4), ((spx, -32, 121), 4)],
            protected=[((spx, -32, spz), 30)], seed=35, intensity=.34, direction='Y')
patina.auto(display_bezel, 'metal', contacts=[((dx - 34, -32, dz - 16), 3),
                                               ((dx + 34, -32, dz + 16), 3)],
            protected=[((dx, -32, dz), 24)], seed=43, intensity=.22, direction='X')
