from pathlib import Path
import sys
sys.path.insert(0, str(Path(sys.argv[-1]) / 'portable'))
import craft as c
import instrument as ins

c.reset()

# A compact, hand-finished Morrow No. 7 with a deep oxblood forged bow.
enamel = c.finish('Oxblood vitreous enamel', (.105, .012, .021), 0, .235,
                  'fine', .10, .010)
steel = c.finish('Forged frame steel', (.105, .115, .13), .78, .31,
                 'cast', .09, .018)
turned = c.finish('Satin turned steel', (.34, .37, .39), .88, .24,
                  'turned', .075, .004)
bright = c.finish('Lapped contact steel', (.56, .59, .60), .96, .16,
                  'brushed', .045, .002)
darksteel = c.finish('Blackened grip steel', (.045, .052, .055), .82, .34,
                     'turned', .08, .012)
brass = c.finish('Aged instrument brass', (.42, .24, .075), .88, .26,
                 'turned', .07, .004)
plate_mat = c.finish('Green black badge enamel', (.018, .043, .036), .12,
                     .26, 'fine', .06, .004)
ivory = c.finish('Warm ivory engraving', (.79, .67, .43), .48, .28, 'plain')
ink = c.finish('Scale engraving', (.026, .032, .034), .12, .33, 'plain')

frame = c.return_bend('Frame', -10, 35, 32, 0, 11, (10, 10), (15, 11),
                      enamel, lod=2, steps=20, sides=32, exponent=3.3)
# Discrete, asymmetric contact marks on genuine rail edges; contact faces stay pristine.
ins.rail_wear(frame, 'lower-front', .34, (2.2, .42, .32), strength=.86,
              exposed=(.24, .22, .19), rough=.34, metal=.78, frequency=4.1)
ins.rail_wear(frame, 'lower-front', .70, (.72, .24, .20), strength=.91,
              exposed=(.31, .29, .26), rough=.31, metal=.84, frequency=4.8)
ins.rail_wear(frame, 'left-front', .43, (1.5, .20, .34), strength=.79,
              exposed=(.23, .22, .20), rough=.38, metal=.76, frequency=3.7)
ins.rail_wear(frame, 'right-back', .62, (.85, .23, .25), strength=.82,
              exposed=(.28, .26, .23), rough=.35, metal=.8, frequency=4.4)
ins.rail_wear(frame, 'bottom', .27, (.55, .35, .22), strength=.74,
              exposed=(.25, .23, .21), rough=.39, metal=.76, frequency=4.6)

# Forged bearing shell and the lapped, coaxial measuring contacts.
c.lathe('Left bearing', [(-17, 6.7), (-16.7, 7.35), (-15.7, 7.5),
                         (-4.2, 7.5), (-3.45, 7.2), (-3, 6.5)],
        (0, 32), enamel, lod=2, segments=64)
c.lathe('Anvil', [(-3, 4.1), (-2.8, 3.7), (-1.0, 3.7),
                  (-.24, 3.35), (-.06, 3.175), (0, 3.175)],
        (0, 32), bright, lod=2, segments=64)
c.lathe('Spindle', [(12, 3.175), (12.08, 3.175), (26.92, 3.175), (27, 3.175)],
        (0, 32), bright, lod=2, segments=64)

# Three fitted bearing pieces, with a visibly separate lock ring.
c.lathe('Guide', [(27, 3.45), (27.16, 4.05), (28.84, 4.05), (29, 3.65)],
        (0, 32), steel, lod=2, segments=64)
c.lathe('Lock', [(29, 3.75), (29.16, 4.65), (29.38, 4.9),
                 (30.62, 4.9), (30.84, 4.65), (31, 3.75)],
        (0, 32), brass, lod=2, segments=64)
c.lathe('Bearing', [(31, 4.1), (31.25, 5.45), (32, 5.8),
                    (41.9, 5.8), (42.75, 5.55), (43, 5.75)],
        (0, 32), enamel, lod=2, segments=64)

c.lathe('Sleeve', [(43, 5.75), (43.12, 5.75), (56.88, 5.75), (57, 5.75)],
        (0, 32), turned, lod=2, segments=64)
c.lathe('Rim', [(57, 7.05), (57.18, 7.4), (63.82, 7.4), (64, 7.05)],
        (0, 32), turned, lod=2, segments=64)
ins.scale('Index', (0, 32), 5.75, 7.4, 45, 12, .5, 50, 7, ink)

# Every interval is its own closed turned solid. The two grips are the whole part.
c.lathe('Neck', [(64, 6.2), (64.18, 6.45), (65.82, 6.45), (66, 6.15)],
        (0, 32), brass, lod=2, segments=64)
c.knurl('Grip', 66, 88, 8.45, (0, 32), darksteel, teeth=48, rows=18,
        depth=.12, lod=2)
c.lathe('Ferrule', [(88, 7.4), (88.16, 7.75), (89.84, 7.75), (90, 7.25)],
        (0, 32), brass, lod=2, segments=64)
c.lathe('Ratchet seat', [(90, 5.65), (90.16, 5.95), (91.84, 5.95), (92, 5.55)],
        (0, 32), turned, lod=2, segments=64)
c.knurl('Ratchet', 92, 102, 5.7, (0, 32), darksteel, teeth=32, rows=9,
        depth=.11, lod=2)
c.lathe('Cap', [(102, 5.4), (102.18, 5.7), (103.72, 5.7), (104, 5.25)],
        (0, 32), brass, lod=2, segments=64)
ins.end_ink('Monogram', 'M', 104.009, 0, 32, 3.1, plate_mat, lod=0, side=1)

# Front and rear legends have physical seated enamel support.
ins.plaque('Plate', 12, 0, 24, 9, -5.85, -5.25, 1.2, plate_mat, lod=2)
ins.rivet('Badge rivet left', 2.4, -5.87, 0, .52, brass, lod=1)
ins.rivet('Badge rivet right', 21.6, -5.87, 0, .52, brass, lod=1)
c.ink('Maker', 'MORROW', 12, -5.859, 1.65, 2.85, ivory, lod=0)
c.ink('Specification', 'No. 7  |  0-25 mm  |  0.01 mm', 12, -5.859, -2.0,
      1.58, ivory, lod=0)
ins.rear_badge('Reverse pad', 'Reverse print', 'MORROW  •  No. 7',
               12, 0, 21, 7, 5.25, 5.85, 1.0, 2.0, plate_mat, ivory)

c.save(Path(__file__).with_name('Master.blend'))
