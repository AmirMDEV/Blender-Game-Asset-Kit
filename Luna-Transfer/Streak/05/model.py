import math
import bpy
import craft as c
import stock as s
import press as p
import controls as ctl
import patina
from make_target import form

c.reset()

# Long-lived instrument surfaces: dark petrol cast shell, replaceable elastomer,
# warm safety enamel and restrained nickel hardware.
shell = c.finish('Deep petrol enamel over cast alloy', (.047, .132, .142), .0, .34,
                 'cast', .048, .006)
bumper = c.finish('Oil-resistant charcoal elastomer', (.025, .032, .034), 0, .53,
                  'rubber', .052, .005)
panel = c.finish('Instrument face enamel', (.083, .176, .177), 0, .32,
                 'fine', .032, .002)
yellow = c.finish('Safety ochre enamel', (.76, .39, .075), 0, .33,
                  'fine', .028, .0015)
dark = s.material('dark', name='Blackened terminal alloy')
nickel = s.material('nickel', name='Socket nickel')
steel = s.material('steel', name='Fastener stainless')
rubber = s.material('seal', name='Socket seals')
lcd = c.finish('Smoked LCD glass', (.011, .036, .037), .22, .19,
               'plain', 0, 0)
digits = c.finish('LCD phosphor segments', (.56, .83, .69), 0, .39,
                  'plain', 0, 0)
white = c.finish('Warm ivory marking ink', (.83, .82, .70), 0, .52,
                 'plain', 0, 0)
orange = c.finish('Selector witness ochre', (.96, .48, .11), .12, .27,
                  'plain', 0, 0)

# A thick overmould carries the impact corners and real recessed grip scallops.
guard = p.frame('Continuous impact bumper', (0, -20, 0),
                (94, 188, 13), (78, 160, 9), 12, bumper,
                axis='Y', lod=2, steps=5)
rear_guard = p.frame('Rear impact bumper', (0, 20, 0),
                     (94, 188, 13), (78, 160, 9), 12, bumper,
                     axis='Y', lod=2, steps=5)
body = p.loft('Drawn instrument shell', [
    (-88, 68, 35, 9), (-84, 77, 39, 10), (-75, 79, 40, 10),
    (75, 79, 40, 10), (84, 77, 39, 10), (88, 68, 35, 9)],
    shell, axis='Z', lod=2, corner_steps=4)
front = p.frame('Raised face perimeter', (0, -20.1, 0),
                (76, 168, 8), (70, 162, 6), 1.8, panel, axis='Y', lod=2)

# Front map. All values are measured from the actual case face at Y=-20.
face_y = s.plane(body, '-Y')
panel_y = face_y - .15
c.label('LUNA instrument identity', 'LUNA  /  ARC-6', (0, face_y - .009, 76), 3.1, white, '-Y', 1)
c.label('Safety category', 'CAT III 1000 V   |   CAT IV 600 V',
        (0, face_y - .009, 73.3), 1.55, yellow, '-Y', 0)

# Layered opening: dark floor is behind a true open frame, with four sided seats.
screen_floor = p.frame('LCD well backing seat', (0, face_y - 1.0, 53),
                       (55, 34, 4), (50, 29, 3), .8, dark, axis='Y', lod=2)
screen = p.frame('LCD bezel and recessed window', (0, face_y - 2.0, 53),
                 (58, 37, 4.2), (51, 29.5, 3.2), 2.0, nickel, axis='Y', lod=2)
# Backing and segmented numeric readout sit within the bezel aperture.
lcd_face = face_y - .82
form('LCD smoked glass insert', lcd, 2, 'plate', 'Y',
     lcd_face, 1.0,
     [(-24.8,39), (24.8,39), (24.8,67), (-24.8,67)], .8)
c.label('LCD active reading', '248.6', (0, lcd_face - .55, 54), 9.0, digits, '-Y', 2)
c.label('LCD unit', 'V~   HOLD', (0, lcd_face - .55, 45), 2.0, digits, '-Y', 1)
c.label('Meter range legend', 'TRMS    6000 COUNT',
        (0, face_y - .009, 30), 1.75, white, '-Y', 0)

# Small tactile keys have their own clear envelopes beside the selector.
ctl.push_key('Range key', (-27, panel_y, 18), (10, 8, 5),
             (bumper, shell, nickel, white), 'RANGE', led=None, lod=2)
ctl.push_key('Hold key', (27, panel_y, 18), (10, 8, 5),
             (bumper, shell, nickel, white), 'HOLD', led=None, lod=2)
ctl.selector('Function selector wheel', (0, panel_y, 2), 17, 10,
             (nickel, bumper, dark), rubber, orange, white,
             ticks=12, labels=['V', 'mV', 'Ω', 'F', 'Hz', 'A'],
             unit='FUNCTION', lod=2, segments=64)
c.label('Selector guide', 'OFF   V/AC   V/DC   OHM   A',
        (0, face_y - .009, -21), 2.0, white, '-Y', 1)

# Four safely spaced hollow terminal wells, individual seals and bright contacts.
jack_x = [-30, -10, 10, 30]
jack_labels = ['10 A', 'mA', 'COM', 'VΩ']
for i, x in enumerate(jack_x):
    z = -57
    s.ring('Terminal %d returned socket rim' % (i + 1),
           (x, face_y - .03, z), 7.0, 4.2, 3.0, nickel, lod=2, segments=40)
    s.ring('Terminal %d elastomer seal' % (i + 1),
           (x, face_y - 3.02, z), 4.35, 3.4, 1.5, rubber, lod=2, segments=32)
    form('Terminal %d deep bore floor' % (i + 1), dark, 2, 'turn', 'Y',
         (x, face_y - 1.45, z), [(0, 3.15), (.5, 3.15)], 32)
    form('Terminal %d recessed contact' % (i + 1), nickel, 2, 'turn', 'Y',
         (x, face_y - 2.12, z), [(0, 1.75), (.55, 1.75)], 32)
    c.label('Terminal %d marking' % (i + 1), jack_labels[i],
            (x, face_y - .009, -68), 2.35 if i == 0 else 2.7,
            yellow if i == 0 else white, '-Y', 1)

# Short side reliefs are moulded as stepped ribs, with lower handle wear.
for side in (-1, 1):
    for z in (-47, -35, -23, -11, 1, 13, 25, 37, 49):
        stations = [(side * 39.0, 7.2, 3.8, 1.5, 0, z),
                    (side * 41.0, 7.2, 3.8, 1.5, 0, z),
                    (side * 43.5, 5.2, 2.6, 1.1, 0, z)]
        if side < 0:
            stations.reverse()
        p.moulding(('Left' if side < 0 else 'Right') + ' grip flute %02d' % (z + 48),
                   stations, bumper, axis='X', lod=1, corner_steps=3)

# Rear service face, battery lid, captive screws and folding kickstand.
rear_y = s.plane(body, '+Y')
p.frame('Rear battery door reveal', (0, rear_y + .1, 3),
        (45, 57, 5), (39, 51, 3), 1.4, dark, axis='Y', lod=2)
door = p.frame('Replaceable battery cover', (0, rear_y + 1.05, 3),
               (41, 53, 4), (38, 50, 3), 1.5, shell, axis='Y', lod=2)
form('Battery door solid panel', panel, 2, 'plate', 'Y',
     rear_y + 1.05, 1.5,
     [(-19, -19), (19, -19), (20.5, -17.5), (20.5, 29.5),
      (19, 31), (-19, 31), (-20.5, 29.5), (-20.5, -17.5)], .9)
c.label('Battery service instruction', '9 V  /  OPEN', (0, rear_y + 1.82, 3), 3.0,
        white, '+Y', 1)
for x in (-18, 18):
    for z in (-17, 22):
        p.screw('Rear captive service screw', (x, rear_y + 1.5, z), 2.5, 1.3,
                steel, drive='cross', axis='Y', direction=1, lod=2, recess=.4)

# Stand is a real hinged pair of braces with a crossbar and stopped foot.
p.loft('Tilt stand hinge barrel', [(-24, 6, 6, 2, rear_y + 2, 39),
                                   (24, 6, 6, 2, rear_y + 2, 39)], steel,
       axis='X', lod=2, corner_steps=2)
for x in (-18, 18):
    form('Kickstand leg', steel, 2, 'rod',
         (x, rear_y + 3.0, 39), (x, rear_y + 28, -76), 2.5, 16)
p.loft('Kickstand heel', [(-20, 7, 5, 2, rear_y + 28, -76),
                          (20, 7, 5, 2, rear_y + 28, -76)], bumper,
       axis='X', lod=2, corner_steps=2)

# Selective, physical manufacturing wear: grip contact zones and supported lower corners.
patina.auto(guard, 'rubber', contacts=[((-43, -25, 18), 9), ((43, -25, 18), 9),
                                       ((-36, -24, -83), 8), ((36, -24, -83), 8)],
            protected=[((0, -10, 53), 26)], seed=23, intensity=.62, direction='Z')
patina.auto(rear_guard, 'rubber', contacts=[((-43, 24, 18), 9), ((43, 24, 18), 9),
                                            ((-36, 24, -83), 8), ((36, 24, -83), 8)],
            protected=[((0, 20, 3), 22)], seed=24, intensity=.48, direction='Z')
patina.auto(body, 'coated', contacts=[((-31, -16, 42), 6), ((30, -15, -52), 5),
                                      ((-29, 12, -68), 6)],
            protected=[((0, -20, 53), 29), ((0, 20, 3), 22)],
            seed=41, intensity=.52, direction='Z')
