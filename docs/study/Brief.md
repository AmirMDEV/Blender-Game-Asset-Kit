# Vesper 9 · studio ribbon microphone

Make a premium photorealistic vintage tabletop broadcast microphone, as an editable static game asset. Original industrial design in richly coloured enamel, satin nickel, restrained brass, charcoal acoustic fabric. Several years of broadcast use. Sharp little highlights on formed edges, broad reflections, credible transitions, fasteners and a clear maker identity. Avoid stacking featureless cylinders. No downloads or reference models. Use only the supplied kit. Fixed dimensions are art direction, remaining profiles and surface decisions are yours.

Read `.agents/skills/prop-build/SKILL.md`, `portable/CRAFT.md`, `portable/DETAIL.md` and Drawing.json. Follow the playbook for **all** required decisions before building. Write `artist/build.py` and your decision record beside it. Use the recipe header in CRAFT, with `import instrument as ins, profiles as p, contact`. Save Master.blend beside `__file__`. Millimetres. Front is −Y. Screen spans 960, 420 and 190 pixels, height about 188 mm.

## Drawing from the desk up

First read the detail guide and run `python -B portable/decisions.py Drawing.json`. This table estimates design costs without making the decision for you. Apply the book, then validate your own record with `python -B portable/decisions.py Drawing.json --check artist/Choices.json` before running Blender. Check every name against the drawing. Never estimate screen size in millimetres.

The following exact mounting stations govern the pivot paragraph below. Use increasing x with strictly positive radii. Every lathe automatically includes two closed end faces. Keep the small deliberate seating overlaps at the centre of the yoke. Use separate made-to-fit solids, no stacked overlays.

| Part name | X interval on the y=0, z=123 axis |
| --- | --- |
| Left cap | −52 to −49 |
| Left collar | −49 to −45.85 |
| Left spindle | −38.2 to −28.8 |
| Right spindle | 28.8 to 38.2 |
| Right collar | 45.5 to 46 |
| Tension | 46 to 57 |
| Cap | 57 to 60 |

Use a continuous profile to form lips and grooves. Keep the bridge clear of unwanted ornaments. Use three or more distinct contact event names, including one mark outside the shadow of the yoke pivots. Only add details with a supporting contact.

Use `p.loft(name,stations,mat,exponent=2,sides=64,lod=2)` with rows (z,x radius,y radius) strictly ascending and centred on the Z axis. Use formed shoulders, rolled beads and small bevels where appropriate.

* `Foot` is a low turned weighted base from z=0 to 14, radius 48–52. `Stem` is a stepped pedestal z=14…36, ending in a small mounting seat under the bracket. Keep each part a continuous solid.
* `Yoke` uses c.return_bend with centres −42 and 42, top 123, base 40, bend radius 18, end width/depth (8,14), bridge (9,15), sides 24. The bottom of the bridge seats into the stem. Enamel on the yoke. Include a minimum of three different types of actual contact marks using contact.mark. Reliable front points for the yoke are (−42,83), (42,74), (−15,40) from −Y. Vary location and size, add a foot edge or crown trace. Explain each physical cause.
* Use `c.lathe` around (0,123) for the pivot spindle sections. Left spindle x=−38.2…−28.8 and right x=28.8…38.2, radius about 6. Give the yoke ends visible outboard collars at −46 and 46. Left end has a dressed cap. Right adjustment `Tension` uses one `c.knurl` grip x=46…57 radius 11.5 teeth 40 rows 8 depth .18 lod=2. No cylinder above or inside it. `Cap` x=57…60 stepped and turned. Each meets an adjoining solid.
* `Shell` is the lower formed microphone housing from z=74 to 134. Give it a softened rounded heel. Use exponent 3.3 and constant radii 29,25 from at least z=91 to z=130. Support both axles. `Liner` dark acoustic fabric at z=134…180 constant radii 26,22 exponent 3.3. Use `p.grille('Blade',135,179,29,25,metal,count=9,thickness=2.6,lip=.4,exponent=3.3,sides=56)` for the nine open wraparound grille bands. `Crown` z=180 to around 188, exponent 3.3 smooth overhanging rolled top. Use unique edge profiles, accent bands or hardware where they suit this design. Keep acoustic openings clear.
* `ins.plaque('Badge',0,106,34,19,-26,-23.8,2,material)` on the front. Add two correctly seated rivets. Use `c.ink` at y=−26.009 for `Maker` VESPER and `Model` 9 / RIBBON on separate lines with strong hierarchy. Use `ins.rear_badge('Back','Serial','V9  0158',0,105,29,12,23.8,26,1.5,3.5,mat,ink)` for reverse identification. Keep type just inside all borders. Functional parts at lod 2. Markings lod 0, tiny fasteners lod 1.

Run this once from the artist kit root. Preserve any failure, no corrections after launch. Inspect the views on success. No export or self-approval.

```powershell
python -B portable/proof.py artist/build.py Drawing.json Issued --detail-mm 43 0 123 54
```
