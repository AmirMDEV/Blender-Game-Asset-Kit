# Morrow No. 7 · one-build assignment

Design an original, photorealistic 0–25 mm outside micrometer with a 0.01 mm reading. Start with empty Blender data. Do not import geometry, textures, brand marks or projected photographs. This instrument has had several years of careful use. Use [the metric reference](https://www.itm.com/pdfs/cache/www.itm.com/103-137/datasheet/103-137-datasheet.pdf) for general proportion. The estimated section below and Drawing.json define this test. Work only in the artist package. You own the exact profiles, material tuning and contact decisions.

Read `.agents/skills/prop-build/SKILL.md`, `portable/CRAFT.md`, `docs/INSTRUMENT.md` and `Drawing.json`. Use one local `artist/build.py` as described in the craft guide. Use `c.reset()` and import `instrument as ins`. Save `Master.blend` beside the recipe copy using `__file__`. Do not change the kit or drawing.

## Establish the mechanism

All dimensions in mm. X runs from left to right, +Z is up, the operator is on −Y. All turned solids share y=0, z=32. Give each axial interval to one solid. Exact names matter. Use 40–64 segments where suitable. Add plausible turned transitions, bevels, recesses, seats and contrasting surface processes. No shaft crossing through grips, decorative discs over the cap or unsupported parts.

| X | Part | Function |
| --- | --- | --- |
| −17…−3 | Left bearing | Enamel, radius about 7.5 |
| −3…0 | Anvil | Single bright reduced seat with lapped contact face of radius 3.175 |
| 0…12 | Air | Full 12 mm clearance between opposing faces |
| 12…27 | Spindle | Continuous polished shaft, diameter 6.35 |
| 27…29, 29…31, 31…43 | Guide, Lock, Bearing | Concentric guide, distinct exposed lock ring, enamel support |
| 43…57, 57…64 | Sleeve, Rim | Turned satin lands of radii 5.75 and 7.4 under the graduations |
| 64…66, 66…88, 88…90 | Neck, Grip, Ferrule | Gripped barrel, outside radius about 8.5 |
| 90…92, 92…102, 102…104 | Ratchet seat, Ratchet, Cap | Smaller grip of radius 5 to 6 and flat end face |

Apply `ins.scale('Index',(0,32),5.75,7.4,45,12,.5,50,7,ink)` once. It owns every scale mark. Check the arithmetic and reading. Use `c.knurl` for the entire Grip and Ratchet. Give the main grip about 42–48 teeth, 16–20 rows and the smaller grip 28–32 teeth, 8–10 rows. Depth about .10–.13. On the +X cap use `ins.end_ink` for a single `Monogram` at x=104.009. Keep all structural parts at lod 2, secondary fasteners at 1 and small labels at 0.

## Shape and finish

Use a continuous `Frame` made by `c.return_bend`. Upright centres x=−10 and 35, top z=32, bridge centre z=0. Choose bend radius 11–12. Use full end width 9.5–10, depth 10 and a 15 by 11 bridge. Use 32 sides and exponent near 3.3. Preserve smooth highlights, an open throat and real bearing seats.

Give the frame its own deep oxblood enamel. Use gunmetal grips, dark scale ink, limited brass details, and a dark green-black plate with warm ivory print. Vary finish at the scale of a small tool. Place four to six broken rubs, streaks or chips on actual edges with `ins.rail_wear`. Use `lower-front` and `left-front` plus smaller asymmetric traces. Vary the radii from .35 to 3 mm and strength from .7 to .95. Leave measuring faces clean.

Centre a bevelled `Plate` on the bridge near x=12, z=0, size 24 × 9, spanning Y −5.85 to −5.25. Seat two rivets on its face. Give `Maker` and `Specification` separate horizontal lines 0.009 mm in front. Include MORROW, No. 7, range and precision. Keep the lower line large enough to read. Use `ins.rear_badge` for `Reverse pad` and `Reverse print` with a brief upright legend. Allow about 21 × 7, inner Y 5.25, outer Y 5.85 and type height 2.

## Submit once

Run exactly once from the package root. The supervisor handles conversion and timing separately.

```powershell
python -B portable/proof.py artist/build.py Drawing.json Issued --detail-mm 55 0 32 36
```

Keep the first result, including a failed invocation. Open the five proof views on success. Record the measured gap, caveats and your decisions in `Evidence.md`. Leave approval to the supervisor.
