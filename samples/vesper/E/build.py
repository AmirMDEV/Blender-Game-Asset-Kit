from pathlib import Path
import sys

sys.path.insert(0, str(Path(sys.argv[-1]) / 'portable'))
import craft as c
import instrument as ins, profiles as p, contact

c.reset()

# Linear colour values; deep oxblood enamel carries the body while nickel
# and small warm brass details separate the machined interfaces.
enamel = c.finish('Oxblood vitreous enamel', (.19, .027, .038), .28, .24,
                  'fine', .13, .012)
nickel = c.finish('Satin nickel', (.42, .48, .52), .91, .27,
                  'turned', .10, .004)
bright = c.finish('Polished nickel edges', (.66, .71, .74), .94, .17,
                  'turned', .07, .002)
brass = c.finish('Aged brass', (.43, .24, .075), .88, .29,
                 'turned', .11, .003)
fabric = c.finish('Charcoal acoustic cloth', (.018, .022, .023), 0, .82,
                  'fine', .08, .018)
ink = c.finish('Warm ivory lettering', (.78, .66, .43), .56, .32,
               'plain')

# Turned weighted foot and one continuous stepped pedestal.
foot = p.loft('Foot', [
    (0, 43.0, 43.0), (0.7, 47.5, 47.5), (1.8, 49.4, 49.4),
    (3.2, 50.0, 50.0), (7.8, 50.0, 50.0), (9.0, 49.6, 49.6),
    (10.0, 47.8, 47.8), (11.3, 42.0, 42.0), (12.8, 29.0, 29.0),
    (13.5, 21.0, 21.0), (14.0, 18.0, 18.0)],
    nickel, exponent=2.2, sides=96, lod=2)
stem = p.loft('Stem', [
    (14, 17.8, 17.8), (15, 17.2, 17.2), (16, 15.2, 15.2),
    (17, 14.6, 14.6), (18, 14.6, 14.6), (19, 12.1, 12.1),
    (20, 11.5, 11.5), (28.5, 11.5, 11.5), (29.5, 12.1, 12.1),
    (31, 12.1, 12.1), (32, 10.8, 10.8), (33, 10.8, 10.8),
    (34, 13.5, 13.5), (35.4, 13.5, 13.5), (36, 12.8, 12.8)],
    nickel, exponent=2.15, sides=72, lod=2)

# One forged U yoke: the specified bridge lands directly on the stem seat.
yoke = c.return_bend('Yoke', -42, 42, 123, 40, 18, (8, 14), (9, 15),
                     enamel, lod=2, steps=28, sides=32, exponent=3.3)
contact.mark(yoke, 'chip', '-Y', (-42, 83), (2.8, 5.5, 1.7),
             'A left arm edge has been knocked against a studio desk during repeated repositioning.')
contact.mark(yoke, 'polish', '-Y', (42, 74), (2.1, 6.5, 1.5),
             'The right arm is repeatedly grasped while the pivot tension is adjusted.')
contact.mark(yoke, 'scuff', '-Y', (-15, 40), (5.0, 1.8, 1.4),
             'The bridge underside has rubbed the pedestal seat under small broadcast-stand vibrations.')

# Axles and dressed end hardware meet the exact drawing stations.
center = (0, 123)
c.lathe('Left spindle', [(-38.2, 4.8), (-37.8, 5.8), (-36.8, 6.0),
                         (-29.2, 6.0), (-28.8, 5.5)], center, nickel, lod=2)
c.lathe('Right spindle', [(28.8, 5.5), (29.2, 6.0), (36.8, 6.0),
                          (37.8, 5.8), (38.2, 4.8)], center, nickel, lod=2)
c.lathe('Left collar', [(-49, 6.2), (-48.8, 7.0), (-48.2, 7.3),
                        (-46.3, 7.3), (-45.85, 6.7)], center, bright, lod=2)
c.lathe('Right collar', [(45.5, 6.7), (45.72, 7.2), (45.9, 7.2),
                         (46, 6.8)], center, bright, lod=2)
c.lathe('Left cap', [(-52, 5.3), (-51.8, 7.1), (-51.1, 8.0),
                     (-50.2, 8.0), (-49.4, 7.2), (-49, 6.2)], center, nickel, lod=2)
c.knurl('Tension', 46, 57, 11.5, center, nickel,
        teeth=40, rows=8, depth=.18, lod=2)
c.lathe('Cap', [(57, 8.0), (57.25, 9.1), (57.8, 9.4),
                (59.1, 9.4), (59.7, 8.8), (60, 7.9)], center, bright, lod=2)

# Lower formed housing, with a softly drawn heel and planar axle support lands.
shell = p.loft('Shell', [
    (74, 15.0, 13.5), (75, 19.0, 17.0), (77, 23.5, 20.5),
    (80, 26.4, 22.6), (84, 28.1, 24.0), (88, 28.8, 24.7),
    (91, 29.0, 25.0), (104, 29.0, 25.0), (122, 29.0, 25.0),
    (130, 29.0, 25.0), (132, 28.7, 24.7), (134, 27.0, 23.0)],
    enamel, exponent=3.3, sides=96, lod=2)

# Recessed cloth bed and nine separate formed grille bands leave actual openings.
liner = p.loft('Liner', [(134, 26.0, 22.0), (135, 26.0, 22.0),
                         (178.8, 26.0, 22.0), (180, 25.8, 21.8)],
                fabric, exponent=3.3, sides=72, lod=2)
p.grille('Blade', 135, 179, 29, 25, bright,
         count=9, thickness=2.6, lip=.4, exponent=3.3, sides=72)
crown = p.loft('Crown', [
    (180, 26.0, 22.0), (180.8, 27.6, 23.6), (182, 29.0, 25.0),
    (184, 29.5, 25.5), (185.5, 29.2, 25.2), (187, 27.5, 23.5),
    (188, 23.0, 19.0)], enamel, exponent=3.3, sides=96, lod=2)

# A restrained warm reveal at the formed lower seam.
p.loft('Heel ferrule', [(74.2, 15.3, 13.8), (74.45, 16.7, 15.0),
                        (75.0, 18.5, 16.5), (75.3, 19.0, 17.0)],
       brass, exponent=2.7, sides=72, lod=2)
contact.mark(foot, 'polish', '-Y', (0, 8), (13, 2.8, 1.2),
             'The projecting foot rim catches repeated cloth wiping during desk setup.')

# Front maker plate is supported by the housing; paired seated rivets secure it.
ins.plaque('Badge', 0, 106, 34, 19, -26, -23.8, 2, brass)
ins.rivet('Badge rivet left', -13.2, -26.1, 106, .85, bright, lod=1)
ins.rivet('Badge rivet right', 13.2, -26.1, 106, .85, bright, lod=1)
c.ink('Maker', 'VESPER', 0, -26.009, 109.0, 5.2, ink, lod=0)
c.ink('Model', '9 / RIBBON', 0, -26.009, 102.7, 2.75, ink, lod=0)
ins.rear_badge('Back', 'Serial', 'V9  0158', 0, 105, 29, 12,
               23.8, 26, 1.5, 3.5, nickel, ink)

c.save(Path(__file__).with_name('Master.blend'))
