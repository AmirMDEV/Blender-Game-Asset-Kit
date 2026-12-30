"""Original Morrow No. 7 micrometer, authored from the supplied section."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(sys.argv[-1]) / 'portable'))
import craft as c
import instrument as ins

c.reset()

# Restrained oxblood enamel, pale satin steel, and warm, aged brass accents.
enamel = c.finish('Oxblood vitreous enamel', (.105, .018, .024), 0.0, .27,
                  'fine', .035, .003)
steel = c.finish('Satin tool steel', (.34, .39, .40), .88, .28,
                 'brushed', .055, .002)
bright = c.finish('Lapped alloy steel', (.59, .62, .60), .94, .19,
                  'turned', .035, .001)
darksteel = c.finish('Blackened steel', (.055, .068, .071), .78, .31,
                     'fine', .05, .002)
brass = c.finish('Aged instrument brass', (.46, .28, .095), .82, .30,
                 'brushed', .05, .002)
ink = c.finish('Warm ivory engraving', (.73, .63, .40), .18, .34,
               'plain')
blackink = c.finish('Scale engraving', (.025, .031, .030), .12, .42,
                    'plain')
plate_mat = c.finish('Deep green-black badge', (.022, .045, .040), .36, .24,
                     'fine', .025, .001)

# One continuous forged bow, with generous tangent returns and a broad badge land.
c.return_bend('Frame', -10, 35, 32, -1, 11.5, (10, 10), (15, 11), enamel,
              lod=2, steps=24, sides=32, exponent=3.25)

# Left bearing and the carbide anvil seat; the contact plane is x = 0.
c.lathe('Left bearing', [(-17, 5.0), (-16.7, 6.3), (-15.8, 7.25),
         (-14.9, 7.5), (-6.0, 7.5), (-4.6, 7.25), (-3.5, 6.8), (-3, 6.1)],
        (0, 32), enamel, 2, 72)
c.lathe('Anvil', [(-3, 3.175), (-2.82, 3.42), (-.22, 3.42),
                  (-.07, 3.29), (0, 3.175)], (0, 32), bright, 2, 64)

# One uninterrupted 6.35 mm spindle, set to the drawing's 12 mm opening.
c.lathe('Spindle', [(12, 3.175), (12.18, 3.175), (25.8, 3.175),
                    (26.55, 3.175), (26.9, 3.08), (27, 2.94)],
        (0, 32), bright, 2, 64)
c.lathe('Guide', [(27, 4.9), (27.2, 5.25), (28.8, 5.25), (29, 5.0)],
        (0, 32), enamel, 2, 64)
c.lathe('Lock', [(29, 5.1), (29.16, 5.55), (29.48, 5.55),
                 (29.7, 5.0), (30.3, 5.0), (30.52, 5.55),
                 (30.84, 5.55), (31, 5.1)], (0, 32), darksteel, 2, 64)
c.lathe('Bearing', [(31, 5.0), (31.25, 6.0), (32, 6.65), (33, 7.0),
                    (41.8, 7.0), (42.6, 6.7), (43, 5.75)],
        (0, 32), enamel, 2, 72)

# Constant-radius engraved lands; ins.scale owns all calibrations.
c.lathe('Sleeve', [(43, 5.75), (43.2, 5.75), (56.8, 5.75), (57, 5.75)],
        (0, 32), steel, 2, 64)
c.lathe('Rim', [(57, 7.1), (57.18, 7.4), (63.82, 7.4), (64, 7.1)],
        (0, 32), steel, 2, 72)
ins.scale('Index', (0, 32), 5.75, 7.4, 45, 12, .5, 50, 7, blackink)

# Separate turned intervals and full-occupancy knurls: no hidden backing shaft.
c.lathe('Neck', [(64, 6.6), (64.25, 6.9), (65.75, 6.9), (66, 7.3)],
        (0, 32), bright, 2, 64)
c.knurl('Grip', 66, 88, 8.5, (0, 32), darksteel,
        teeth=46, rows=18, depth=.12, lod=2)
c.lathe('Ferrule', [(88, 7.55), (88.18, 8.35), (88.4, 8.5),
                    (89.65, 8.5), (89.85, 8.25), (90, 7.65)],
        (0, 32), brass, 2, 64)
c.lathe('Ratchet seat', [(90, 6.9), (90.2, 7.2), (91.8, 7.2), (92, 6.7)],
        (0, 32), bright, 2, 64)
c.knurl('Ratchet', 92, 102, 5.75, (0, 32), darksteel,
        teeth=30, rows=9, depth=.11, lod=2)
c.lathe('Cap', [(102, 5.7), (102.2, 5.75), (103.6, 5.75),
                (103.82, 5.55), (104, 5.15)], (0, 32), brass, 2, 64)
c.lathe('Cap medallion', [(103.98, 2.8), (104.04, 2.8)],
        (0, 32), darksteel, 1, 48)
c.ink('Ratchet end mark', 'M', 104.055, 0, 32, 1.55, ink, 1)

# Supported two-line maker badge. Front is negative Y; back print faces +Y.
ins.plaque('Plate', 12, 0, 24, 9, -5.85, -5.25, 1.35, plate_mat, 2)
c.ink('Maker', 'MORROW', 12, -5.861, 1.62, 2.7, ink, 0)
c.ink('Specification', 'No. 7   0–25 mm   0.01 mm',
      12, -5.861, -1.82, 1.52, ink, 0)
ins.rivet('Badge rivet left', 1.65, -5.885, 0, .52, brass, 1)
ins.rivet('Badge rivet right', 22.35, -5.885, 0, .52, brass, 1)
# A rear casting pad nests into the same bridge, with lettering on its outside face.
ins.plaque('Rear pad', 12, 0, 21, 7.4, 5.25, 5.72, 1.1, darksteel, 2)
ins.rear_ink('Reverse print', 'MORROW  •  No. 7', 12, 5.731, 0, 1.85, ink, 0)

# Small contact history on exposed enamel, away from all measuring surfaces.
ins.wear(enamel, (-10, -5.0, -7.65), (2.4, .52, .38),
         strength=.48, exposed=(.31, .24, .12), rough=.36, metal=.78)
ins.wear(enamel, (-13.8, -4.7, 25.3), (1.2, .42, 1.7),
         strength=.38, exposed=(.30, .22, .11), rough=.38, metal=.78)
ins.wear(enamel, (38.8, -5.0, 26.2), (1.5, .5, .75),
         strength=.42, exposed=(.32, .24, .12), rough=.37, metal=.78)

c.save(Path(__file__).with_name('Master.blend'))
