import math
import craft as c
import stock as s
import patina
from make_target import form

c.reset()

case_mat = c.finish('Deep black wrinkle enamel', (.042, .052, .058), 0, .56,
                    'cast', .045, .005)
flange_mat = c.finish('Aged charcoal flange coating', (.078, .086, .087), 0, .52,
                      'cast', .044, .004)
steel = s.material('steel', (.36, .38, .385), 'Satin machined steel')
nickel = s.material('nickel', (.53, .50, .43), 'Worn nickel brass')
dark = s.material('dark', (.033, .041, .045), 'Blued steel')
seal = s.material('seal', name='Recessed instrument seal')
blue = s.material('enamel', (.055, .205, .325), 'Horizon sky enamel')
earth = s.material('enamel', (.205, .153, .095), 'Horizon earth enamel')
white = s.material('ink', (.81, .78, .67), 'Warm luminous instrument white')
ochre = s.material('ink', (.73, .40, .12), 'Inspection ochre')
rubber = s.material('rubber', name='Vacuum coupling rubber')

# Drawn tubular instrument body: cast shoulder, cylindrical wall, rolled rear.
body = form('G-41 Cast Gyro Chassis', case_mat, 2, 'turn', 'Y', (0, 0, 0),
            [(-50, 45), (-49, 49), (-46, 53), (-42, 55.5), (-34, 56),
             (31, 56), (38, 54.5), (44, 50.5), (50, 47)], 96)
patina.exposed(body, 'cast', face='-X',
               sites=[(.26,.34,5.2),(.84,.31,4.0),(.76,.69,2.7)],
               protected=[((0,-48,0),38),((0,48,0),34)], seed=41,
               intensity=.62, direction='Y')

# A broad annular mounting plate seats over the cast shoulder. Its bore stays open.
flange = s.ring('Four-Ear Instrument Flange', (0, -19, 0), 63, 51, 7,
                flange_mat, 2, 96, '-Y')
patina.exposed(flange, 'coated', face='-Y',
               sites=[(.075,.50,4.8),(.925,.50,3.9),(.50,.075,3.2)],
               protected=[((0,-19,58),5)], seed=43, intensity=.54,
               direction='X', floor_wear=False)

# Four broad integral-style ears overlap the annulus. Open eyelets define real mounting bores.
mounts = [(0, -68), (68, 0), (0, 68), (-68, 0)]
for i, (x, z) in enumerate(mounts, 1):
    form(f'Flange Ear {i}', flange_mat, 2, 'box', (x, -19, z), (28, 7, 28), 3.0)
    s.ring(f'Mount Eyelet {i}', (x, -22.5, z), 7.2, 3.5, 7, nickel, 2, 48, '-Y')

# The front is a true open stack: black seat, colored horizon, then small raised readout parts.
front_y = s.plane(body, '-Y')
face = s.ring('Primary Attitude Dial', (0, front_y + 1.0, 0), 40.2, 35.5, 2.0,
              dark, 2, 96, '-Y')
rim = s.ring('Rolled Optical Bezel', (0, front_y + .2, 0), 49.8, 40.5, 5.0,
             nickel, 2, 96, '-Y')
patina.exposed(rim, 'metal', face='-Y',
               sites=[(.50,.085,3.4),(.095,.50,2.4),(.905,.50,1.8)],
               seed=45, intensity=.48, direction='X', floor_wear=False)
seat = s.ring('Dark Bezel Gasket', (0, front_y - 4.45, 0), 40.8, 38.1, 1.4,
              seal, 2, 96, '-Y')

def half_disc(name, top, mat, radius=35.5, y=front_y - .4):
    # Closed half-circle panel with a chord precisely on the artificial horizon.
    angles = [math.pi * i / 48 for i in range(49)] if top else [math.pi + math.pi * i / 48 for i in range(49)]
    arc = [(radius * math.cos(a), radius * math.sin(a)) for a in angles]
    boundary = arc
    form(name, mat, 2, 'plate', 'Y', y + .4, .8, boundary, .12)

half_disc('Blue Sky Horizon Drum', True, blue)
half_disc('Brown Earth Horizon Drum', False, earth)

# Horizon is slightly banked, while the fixed miniature aircraft stays level in the case.
for i, (x1, z1, x2, z2, width) in enumerate([
    (-32, 1.0, -13, -1.0, .95), (13, -1.0, 32, -3.0, .95),
    (-10, 7.5, -4.5, 7.0, .65), (4.5, 6.5, 10, 6.0, .65),
    (-10, -7.5, -4.5, -7.0, .65), (4.5, -6.5, 10, -6.0, .65),
]):
    form(f'Floating Horizon Segment {i+1}', white, 2, 'rod',
         (x1, front_y - width, z1), (x2, front_y - width, z2), width, 8)

# Fixed aircraft silhouette: wings, fuselage, tailplane and nose, all on the dial face.
for name, start, end, radius in [
    ('Aircraft Left Wing', (-12, front_y - 1.0, 0), (-1.5, front_y - 1.0, 0), 1.05),
    ('Aircraft Right Wing', (1.5, front_y - 1.0, 0), (12, front_y - 1.0, 0), 1.05),
    ('Aircraft Fuselage', (0, front_y - 1.0, -6), (0, front_y - 1.0, 7), 1.0),
    ('Aircraft Tailplane L', (-5, front_y - 1.0, -5), (-1, front_y - 1.0, -5), .8),
    ('Aircraft Tailplane R', (1, front_y - 1.0, -5), (5, front_y - 1.0, -5), .8),
]:
    form(name, white, 2, 'rod', start, end, radius, 8)
form('Aircraft Nose', white, 2, 'turn', 'Y', (0, front_y - 1.0, 7),
     [(-.5, 1.5), (.5, .2)], 16)

# Bank scale follows the inner edge of the true open dial; long marks every 30 degrees.
for i in range(13):
    a = math.radians(180 - i * 15)
    major = i % 2 == 0
    r0, r1 = (34.0, 31.2) if major else (34.0, 32.2)
    x0, z0 = r0 * math.cos(a), r0 * math.sin(a)
    x1, z1 = r1 * math.cos(a), r1 * math.sin(a)
    offset = .42 if major else .29
    form(f'Bank Graduation {i:02d}', white, 2 if major else 1, 'rod',
         (x0, front_y - 1.0 - offset, z0),
         (x1, front_y - 1.0 - offset, z1), offset, 8)

# Compact operator values sit inside the blue field, clear of the aircraft and horizon.
for text, x, z in [('60',-23,16),('30',-12,26),('0',0,29),
                   ('30',12,26),('60',23,16)]:
    c.label(f'Bank value {text} {x}', text, (x,front_y-1.12,z), 2.8,
            white, '-Y', 2)

# Chassis rim legends remain on the flat dark instrument face, clear of the moving horizon.
s.marked('Primary Readout Legend', 'G-41', face, 0, -27.8, 3.4, white,
         essential=True)

# Six small dial screws clamp the bezel return to the casting.
for i in range(6):
    a = math.radians(i * 60)
    x, z = 45.2 * math.cos(a), 45.2 * math.sin(a)
    form(f'Bezel Clamp {i+1}', nickel, 2, 'turn', 'Y', (x, front_y - 4.85, z),
         [(-.35, 1.55), (.3, 1.55), (.5, 1.15)], 24)
    form(f'Clamp Slot {i+1}', dark, 1, 'box', (x, front_y - 5.4, z), (1.5, .32, .32), .08)

# A lower vacuum fitting is physically seated into the cast body, with a threaded shoulder.
coupling = form('Vacuum Supply Boss', steel, 2, 'turn', 'Z', (0, 17, -53),
                [(0, 9.5), (-3, 10.5), (-9, 10.5), (-12, 8.0)], 48)
form('Vacuum Hex Union', nickel, 2, 'turn', 'Z', (0, 17, -62),
     [(0, 8.0), (-5, 8.0), (-5.8, 6.2)], 6)
form('Vacuum Nipple', steel, 2, 'tube', 'Z', (0, 17, -67.5),
     [(0, 5.8), (-7, 5.8), (-7, 4.1), (0, 4.1)], 32)
form('Vacuum Line Ferrule', rubber, 1, 'turn', 'Z', (0, 17, -73),
     [(0, 6.2), (-3.5, 6.2)], 32)

# Rear access cover and its repeatable fasteners make the back a serviced assembly.
rear_enamel = c.finish('Service cover charcoal enamel', (.052,.063,.065), 0, .43,
                       'cast', .032, .003)
rear_y = s.plane(body, '+Y')
cover = form('Rear Service Cover', rear_enamel, 2, 'turn', 'Y', (0, rear_y + .25, 0),
             [(0, 43), (1.2, 43)], 80)
patina.exposed(cover, 'coated', face='+Y',
               sites=[(.14,.19,2.4),(.86,.20,2.1),(.20,.82,1.6)],
               protected=[((0,rear_y+.25,0),30)], seed=47,
               intensity=.40, direction='X', floor_wear=False)
form('Rear Cover Reveal', dark, 1, 'tube', 'Y', (0, rear_y + .35, 0),
     [(-.7, 44), (.2, 44), (.2, 42.8), (-.7, 42.8)], 80)
for i, (x, z) in enumerate([(-32,-31),(32,-31),(32,31),(-32,31)], 1):
    form(f'Rear Cover Screw {i}', nickel, 2, 'turn', 'Y',
         (x, rear_y + 1.4, z), [(0, 2.3), (1.3, 2.3), (1.6, 1.8)], 24)
    form(f'Rear Screw Slot {i}', dark, 1, 'box', (x, rear_y + 3.06, z),
         (1.8, .25, .34), .06)

# Rear face label and tactile service features are aligned on the cover plane.
back_face = s.plane(cover, '+Y')
s.marked('Rear Instrument Identity', 'G-41  VACUUM GYRO', cover, 0, 9, 3.1, white, '+Y')
s.marked('Rear Serial and Inspection', 'SER 41-083  /  INSP  VII-45', cover, 0, -1, 2.2, white, '+Y')
s.marked('Rear Supply Legend', 'SUPPLY  4.5 IN HG', cover, 0, -12, 2.1, ochre, '+Y')
for i, (x,z) in enumerate([(-10,28),(0,28),(10,28)], 1):
    form(f'Rear Vent Slot {i}', dark, 1, 'box', (x, back_face + .2, z), (5, .25, 1.0), .35)
form('Rear Service Plug', nickel, 2, 'turn', 'Y', (0, rear_y + 2.0, -30),
     [(0, 4.3), (2.0, 4.3), (2.5, 3.2)], 32)
form('Rear Plug Drive', dark, 1, 'box', (0, rear_y + 4.61, -30), (2.5, .3, .45), .06)

# Four side-wall casting ribs and two restrained service witness marks.
for i, z in enumerate([-22, -11, 0, 11, 22]):
    outer_x = math.sqrt(55.4 ** 2 - z ** 2)
    form(f'Chassis Cooling Rib {i+1}', case_mat, 1, 'box', (outer_x + .25, 9, z),
         (1.2, 15, 2.4), .8)
form('Inspection Witness Line A', ochre, 0, 'rod', (-15, -21.9, 63), (-8, -21.9, 63), .34, 6)
form('Inspection Witness Line B', white, 0, 'rod', (-15, -21.9, 65), (-10, -21.9, 65), .25, 6)
