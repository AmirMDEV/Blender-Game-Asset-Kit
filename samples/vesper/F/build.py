from pathlib import Path
import sys

sys.path.insert(0, str(Path(sys.argv[-1]) / 'portable'))
import craft as c
import instrument as ins, profiles as p, contact

c.reset()

enamel = c.finish('Petrol enamel', (0.038, 0.105, 0.078), .32, .235,
                  'fine', variation=.095, relief=.004)
nickel = c.finish('Satin nickel', (.42, .46, .47), .91, .29,
                  'brushed', variation=.07, relief=.0025)
brass = c.finish('Aged champagne brass', (.48, .255, .075), .88, .3,
                 'turned', variation=.07, relief=.002)
cloth = c.finish('Charcoal acoustic cloth', (.012, .018, .017), .04, .78,
                 'rubber', variation=.12, relief=.003)
ink = c.finish('Warm ivory engraving', (.72, .58, .34), .48, .32, 'plain')
black = c.finish('Deep badge enamel', (.018, .033, .03), .22, .28,
                 'fine', variation=.055, relief=.0015)

p.loft('Foot', [
    (0, 43.8, 43.8), (.45, 47.1, 47.1), (1.2, 49.1, 49.1),
    (2.2, 50.0, 50.0), (4.5, 50.8, 50.8), (7.0, 51.2, 51.2),
    (9.4, 50.8, 50.8), (11.1, 49.9, 49.9), (11.7, 49.1, 49.1),
    (12.0, 48.9, 48.9), (12.15, 48.85, 48.85),
    (12.35, 48.9, 48.9), (12.8, 49.3, 49.3), (13.25, 49.6, 49.6),
    (13.65, 49.5, 49.5), (14, 48.7, 48.7)
], enamel, exponent=2.4, sides=96, lod=2)

p.loft('Stem', [
    (14, 17.8, 17.8), (14.35, 18.8, 18.8), (15.0, 19.0, 19.0),
    (16.0, 18.7, 18.7), (17.4, 17.6, 17.6), (18.0, 16.2, 16.2),
    (18.5, 15.8, 15.8), (19.0, 15.8, 15.8), (19.35, 14.7, 14.7),
    (20.0, 13.7, 13.7), (27.5, 12.0, 12.0), (28.0, 12.0, 12.0),
    (28.5, 13.2, 13.2), (29, 14.7, 14.7), (33.8, 15.0, 15.0),
    (34.25, 16.2, 16.2), (35.7, 16.2, 16.2), (36, 15.6, 15.6)
], nickel, exponent=2.2, sides=80, lod=2)

yoke = c.return_bend('Yoke', -42, 42, 123, 40, 18,
                      (8, 14), (9, 15), enamel,
                      lod=2, steps=28, sides=32, exponent=3.3)
contact.mark(yoke, 'polish', '-Y', (-42, 83), (4.2, 5.0, 1.2),
             'Repeated thumb and palm contact burnishes the left yoke upright.')
contact.mark(yoke, 'chip', '-Y', (42, 74), (2.3, 3.0, 1.0),
             'A small hard knock chips the exposed right upright enamel.')
contact.mark(yoke, 'scuff', '-Y', (-15, 40), (5.2, 2.2, 1.1),
             'The low bridge catches a hard tabletop during repositioning.')

p.loft('Shell', [
    (74, 12.0, 10.0), (75, 16.5, 13.5), (77, 20.7, 17.4),
    (80, 24.5, 21.0), (84, 27.0, 23.2), (88, 28.6, 24.5),
    (91, 29.0, 25.0), (97, 29.0, 25.0), (106, 29.0, 25.0),
    (116, 29.0, 25.0), (126, 29.0, 25.0), (130, 29.0, 25.0),
    (132.5, 28.7, 24.7), (134, 27.4, 23.4)
], enamel, exponent=3.3, sides=96, lod=2)

p.loft('Liner', [
    (134, 24.8, 20.8), (134.4, 25.6, 21.6), (135, 26.0, 22.0),
    (142, 26.0, 22.0), (156, 26.0, 22.0), (171, 26.0, 22.0),
    (178.5, 26.0, 22.0), (180, 25.7, 21.7)
], cloth, exponent=3.3, sides=96, lod=2)
p.grille('Blade', 135, 179, 29, 25, nickel, count=9,
         thickness=2.6, lip=.4, exponent=3.3, sides=72)

p.loft('Crown', [
    (180, 25.7, 21.7), (180.35, 26.7, 22.7), (180.8, 28.0, 24.0),
    (181.35, 28.8, 24.8), (182.0, 29.0, 25.0), (182.5, 28.8, 24.8),
    (183.0, 28.0, 24.0), (183.4, 27.6, 23.6), (184.3, 27.1, 23.1),
    (185.5, 25.2, 21.2), (186.5, 22.1, 18.1), (187.25, 17.8, 13.8),
    (187.8, 11.5, 7.5), (188, 5.0, 3.5)
], nickel, exponent=3.3, sides=96, lod=2)

c.lathe('Left cap', [(-52, 3.4), (-51.8, 4.8), (-51.3, 5.6),
                    (-50.8, 5.8), (-50.25, 5.6), (-50.0, 5.0),
                    (-49.25, 5.0), (-49, 4.7)], (0, 123), brass, lod=2)
c.lathe('Left collar', [(-49, 4.9), (-48.8, 5.7), (-48.4, 6.1),
                        (-47.6, 6.1), (-47.35, 5.3), (-47.15, 5.3),
                        (-46.9, 6.0), (-46.1, 6.0), (-45.85, 5.5)],
        (0, 123), nickel, lod=2)
c.lathe('Left spindle', [(-38.2, 5.4), (-37.9, 5.9), (-37.45, 6.0),
                         (-29.55, 6.0), (-29.1, 5.9), (-28.8, 5.3)],
        (0, 123), nickel, lod=2)
c.lathe('Right spindle', [(28.8, 5.3), (29.1, 5.9), (29.55, 6.0),
                          (37.45, 6.0), (37.9, 5.9), (38.2, 5.4)],
        (0, 123), nickel, lod=2)
c.lathe('Right collar', [(45.5, 5.2), (45.62, 6.0), (45.78, 6.3),
                         (45.94, 6.0), (46, 5.8)], (0, 123), brass, lod=2)
c.knurl('Tension', 46, 57, 11.5, (0, 123), brass,
        teeth=40, rows=8, depth=.18, lod=2)
c.lathe('Cap', [(57, 7.3), (57.2, 8.7), (57.55, 9.2),
                (58.6, 9.2), (58.85, 8.8), (59.1, 8.8),
                (59.4, 7.7), (59.8, 5.1), (60, 3.8)],
        (0, 123), nickel, lod=2)

ins.plaque('Badge', 0, 106, 34, 19, -26, -23.8, 2, black, lod=2)
ins.rivet('Badge rivet L', -14.3, -26.012, 106, 1.05, brass, lod=1)
ins.rivet('Badge rivet R', 14.3, -26.012, 106, 1.05, brass, lod=1)
c.ink('Maker', 'VESPER', 0, -26.009, 110.6, 3.45, ink, lod=0)
c.ink('Model', 'MODEL 9', 0, -26.009, 105.9, 2.35, ink, lod=0)
c.ink('Ribbon legend', 'RIBBON', 0, -26.009, 102.3, 2.35, ink, lod=0)
ins.rear_badge('Back', 'Serial', 'V9  0158', 0, 105, 29, 12,
               23.8, 26, 1.5, 3.5, nickel, ink)

c.save(Path(__file__).with_name('Master.blend'))
