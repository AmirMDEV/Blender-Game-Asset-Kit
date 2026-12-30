from pathlib import Path
import sys

sys.path.insert(0, str(Path(sys.argv[-1]) / 'portable'))
import craft as c
import instrument as ins, profiles as p, contact


c.reset()

# Deep petrol enamel, warm nickel, and a small amount of aged brass give the
# instrument a coherent studio identity without obscuring its machined edges.
enamel = c.finish('Vesper Petrol Enamel', (.026, .105, .115), .34, .26,
                  'fine', .10, .009)
shell_enamel = c.finish('Housing Petrol Enamel', (.038, .145, .153), .31, .29,
                        'fine', .12, .008)
nickel = c.finish('Satin Nickel', (.46, .49, .48), .91, .24,
                  'brushed', .10, .004)
bright_nickel = c.finish('Bright Nickel', (.68, .70, .67), .94, .16,
                         'turned', .07, .002)
brass = c.finish('Muted Brass', (.39, .225, .072), .91, .30,
                 'turned', .08, .003)
fabric = c.finish('Charcoal Acoustic Cloth', (.012, .018, .019), .0, .82,
                  'fine', .10, .004)
badge_black = c.finish('Badge Black Enamel', (.012, .022, .022), .22, .22,
                       'fine', .07, .002)
ink = c.finish('Warm Ivory Lettering', (.76, .67, .48), .58, .28,
               'fine', .04, .001)
serial_ink = c.finish('Reverse Nickel Lettering', (.66, .68, .64), .76, .26,
                      'fine', .04, .001)

# Weighted turned foot and a stepped, single-piece pedestal.
p.loft('Foot', [
    (0, 43.5, 43.5), (0.35, 47.5, 47.5), (1.0, 49.3, 49.3),
    (2.1, 50.0, 50.0), (3.0, 50.4, 50.4), (10.8, 50.4, 50.4),
    (11.5, 50.0, 50.0), (12.1, 49.7, 49.7), (12.6, 49.4, 49.4),
    (13.2, 46.8, 46.8), (14, 43.8, 43.8)
], nickel, exponent=2, sides=96)
p.loft('Foot Bezel', [
    (2.05, 50.02, 50.02), (2.18, 50.3, 50.3), (2.42, 50.42, 50.42),
    (2.64, 50.37, 50.37), (2.76, 50.22, 50.22)
], brass, exponent=2, sides=96)
p.loft('Stem', [
    (14, 26.5, 26.5), (14.3, 28.2, 28.2), (15, 28.7, 28.7),
    (16, 28.7, 28.7), (16.6, 26.3, 26.3), (17.1, 22.4, 22.4),
    (18, 20.8, 20.8), (19, 20.8, 20.8), (31.5, 20.8, 20.8),
    (32.3, 21.3, 21.3), (33, 22.4, 22.4), (34.2, 22.4, 22.4),
    (35.0, 20.5, 20.5), (35.5, 17.6, 17.6), (36, 15.5, 15.5)
], enamel, exponent=2.5, sides=80)
p.loft('Seat Ferrule', [
    (33.9, 22.42, 22.42), (34.08, 22.62, 22.62),
    (34.42, 22.62, 22.62), (34.6, 22.40, 22.40)
], bright_nickel, exponent=2, sides=80)

# One forged yoke. Its wide bridge lands over the pedestal; its arms carry the
# two turning pivots. The local wear witnesses follow actual handling causes.
yoke = c.return_bend('Yoke', -42, 42, 123, 40, 18,
                     (8, 14), (9, 15), enamel,
                     lod=2, steps=28, sides=32, exponent=3.3)
contact.mark(yoke, 'chip', '-Y', (-42, 83), (2.8, .8, 1.4),
             'The left arm edge has tapped a hard studio desk during repositioning.')
contact.mark(yoke, 'polish', '-Y', (42, 74), (2.0, .6, 1.0),
             'The right arm is repeatedly grasped while the microphone angle is adjusted.')
contact.mark(yoke, 'scuff', '-Y', (-15, 40), (3.2, .7, .55),
             'The lower front bridge has rubbed against a sleeve during carry and placement.')
contact.mark(yoke, 'chip', '+Z', (-42, 0), (.9, 2.4, .65),
             'The left crown edge has a small glancing strike from a stored accessory.')

# Axle shoulders and caps use turned profiles with real reliefs and lands.
c.lathe('Left Spindle', [
    (-38.2, 4.2), (-37.9, 5.1), (-37.5, 5.5), (-36.9, 5.5),
    (-36.5, 4.9), (-36.2, 4.75), (-30.2, 4.75), (-29.7, 5.1),
    (-29.2, 5.6), (-28.8, 5.6)
], (0, 123), bright_nickel)
c.lathe('Right Spindle', [
    (28.8, 5.6), (29.2, 5.6), (29.7, 5.1), (30.2, 4.75),
    (36.2, 4.75), (36.5, 4.9), (36.9, 5.5), (37.5, 5.5),
    (37.9, 5.1), (38.2, 4.2)
], (0, 123), bright_nickel)
c.lathe('Left Outboard Collar', [
    (-49.4, 4.2), (-49.1, 6.4), (-48.5, 7.1), (-47.7, 7.1),
    (-47.3, 6.4), (-46.1, 6.4), (-46, 5.7)
], (0, 123), nickel)
c.lathe('Left End Cap', [
    (-52, 3.0), (-51.8, 5.2), (-51.4, 6.1), (-50.8, 6.2),
    (-50.5, 5.8), (-50.3, 5.3), (-49.4, 5.3)
], (0, 123), brass)
ins.end_ink('Cap Mark', 'V', -52.013, 0, 123, 3.2,
            ink, lod=0, side=-1)
c.lathe('Right Outboard Collar', [
    (42.2, 5.7), (42.4, 6.3), (43.5, 6.3), (43.9, 7.0),
    (44.8, 7.0), (45.4, 6.3), (46, 6.3)
], (0, 123), nickel)
c.knurl('Tension', 46, 57, 11.5, (0, 123), brass,
        teeth=40, rows=8, depth=.18, lod=2)
c.lathe('Cap', [
    (57, 8.8), (57.25, 9.9), (57.55, 10.2), (57.8, 9.6),
    (58.25, 9.6), (58.5, 8.2), (59.6, 8.2), (60, 7.1)
], (0, 123), bright_nickel)

# The housing heel rolls out of the lower waist, then keeps its constant formed
# panel section through the identifying badge and both supported pivot seats.
p.loft('Shell', [
    (74, 21.5, 18.8), (74.5, 23.4, 20.2), (75.5, 25.6, 21.9),
    (77.0, 27.2, 23.3), (79, 28.2, 24.2), (81, 28.9, 24.9),
    (83, 29, 25), (91, 29, 25), (128.5, 29, 25),
    (130, 29, 25), (131, 28.8, 24.8), (132, 28.0, 24.0),
    (133, 27.0, 23.0), (134, 26, 22)
], shell_enamel, exponent=3.3, sides=96)
p.loft('Lower Formed Bead', [
    (80.5, 28.88, 24.88), (80.8, 29.12, 25.12),
    (81.15, 29.22, 25.22), (81.5, 29.12, 25.12), (81.8, 28.98, 24.98)
], brass, exponent=3.3, sides=96)
p.loft('Liner', [
    (134, 26, 22), (134.3, 26, 22), (135, 26, 22),
    (179, 26, 22), (179.8, 26, 22), (180, 26, 22)
], fabric, exponent=3.3, sides=80)
p.grille('Blade', 135, 179, 29, 25, nickel,
         count=9, thickness=2.6, lip=.4, exponent=3.3, sides=72)
p.loft('Crown', [
    (180, 26, 22), (180.35, 27.2, 23.2), (181, 28.4, 24.4),
    (182, 29.0, 25), (183, 29.2, 25.2), (183.7, 29.0, 25.0),
    (184.1, 28.5, 24.5), (184.8, 27.1, 23.1), (185.8, 24.0, 20.0),
    (187.0, 18.0, 15.0), (187.8, 9.2, 7.7), (188, 1.0, .85)
], shell_enamel, exponent=3.3, sides=96)
p.loft('Crown Rolled Edge', [
    (183.25, 29.18, 25.18), (183.45, 29.35, 25.35),
    (183.7, 29.35, 25.35), (183.95, 29.08, 25.08)
], bright_nickel, exponent=3.3, sides=96)

# Front maker plate: a brass carrier, dark enamel inset, restrained twin rivets,
# and two raised lines sized to remain readable at the supplied close-up.
ins.plaque('Badge', 0, 106, 34, 19, -26, -23.8, 2, brass)
ins.plaque('Badge Inset', 0, 106, 30.8, 15.8, -26.12, -25.78, 1.4, badge_black)
ins.rivet('Badge Rivet L', -14.5, -26.14, 106, 1.25, bright_nickel)
ins.rivet('Badge Rivet R', 14.5, -26.14, 106, 1.25, bright_nickel)
c.ink('Maker', 'VESPER', 0, -26.129, 109.2, 5.0, ink, lod=0)
c.ink('Model', '9 / RIBBON', 0, -26.129, 102.7, 2.65, ink, lod=0)

# Reverse serial plaque sits on the formed rear wall and reads upright from +Y.
ins.rear_badge('Back', 'Serial', 'V9  0158', 0, 105, 29, 12,
               23.8, 26, 1.5, 3.5, nickel, serial_ink)

c.save(Path(__file__).with_name('Master.blend'))
