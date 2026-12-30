# Guided mode for a smaller agent

Carry out one stage at a time. Stop at the first failed check, record what failed, fix its cause and rerun. Do not raise a budget or lower a threshold to get a pass. Use the same Blender and reference folder for all attempts. The benchmark in PROMPT.md is a reproduction exercise on a known design family. For an unfamiliar prop use the new-prop guide.

## What you own

Write a new Python recipe in your working directory. Use only NumPy and standard math. Read the reference PNGs as visual evidence. Never sample them to paint the asset. Do not open a finished example recipe during a blind trial. The kit supplies the family construction tools, interfaces, artwork, material graph, ray casting, packing and measurement. The artist supplies the profiles and use pattern that the factory calls. Nothing is loaded from a saved model. Treat recipes as executable code. Never run an untrusted recipe.

## Read the product

The object is a maintained portable power station, 363 × 222 × 327 mm. A soft-touch grip sits on a formed aluminium bridge between flared bearing shoes. An orange seal crosses the housing, with a stepped control surround below. An inner lip carries sockets and a display behind clear polycarbonate. Corner wraps terminate into a ribbed rubber bumper. On the right an angled grille surrounds an open fan path. The C1 socket and the first outlet have seen more use. Sheltered dirt sits near the bottom right, with a clear interval across the front. The empty scene, controlled light, print direction and density are production constraints. Do not change them to disguise an issue.

## Implement seven functions

All coordinates are in millimetres. X is left to right, Y is depth and Z is up. The driver passes the geometric helpers. No Blender import is needed inside the recipe. Use the exact argument order. Every profile is an unclosed NumPy array of counterclockwise XY pairs. Do not repeat the first point. The same function must return compatible point order and count across a loft. The bundled `rect(cx, cy, width, height, radius, n)` samples four corners. The bundled `fillet(vertices, n, fraction)` handles winding, straight runs and corner cuts.

### Form

1. `seat(x,t,n,rect)`. Centre each section at depth zero. Begin with a 68 × 112 flange of radius 26. Over one unit of t, taper to 49 × 66 with radius 18. Offset 4 mm outward from the centreline by the top. Interpolate continuously and allow t a little above one. Preserve the x sign. The two feet stay mirrored.
2. `hand(x,d,rect)`. Return a grip section in depth and height, centred at (0,307). Start with 47.5 × 36.15, corner radius 10.6 and 14 steps. Expand both sides by d. Vary width and height with the same shallow swell. Target 1.3 mm of added size at centre, near zero around 40 mm, about 1 mm at the stops. Use a smooth cosine across the 160 mm span and a steep even-power flare near the stops. On the underside alone, vary height up to 2.3 mm with roughly 26 mm pitch, fading at the ends and over 12 mm toward the centre height. Keep the crown smooth. Preserve the fixed centre and spacing of the 29 grip ribs. Do not create extra geometry objects.
3. `face_outline(n,fillet)`. Describe the front in X and Z. Start on the left at height 172 with half-width 155. Taper to half-width 137 at height 192. Mirror across to the right, then descend at 155 to height 125. Narrow to 148 at 109, continue to 61 and finish at 130 at height 38. Return along the mirrored left side. These are the twelve design landmarks before rounding. Use about 0.41 rounding fraction. Include the sloped step above the sockets.
4. `grille(y,h,n,fillet)`. The revised module clears the guards. Keep the vertical sides at ±61 with eight landmarks. The lower run goes from −47 to +48. Start the right wall 13 mm above the lower edge and finish it 14 mm below the top. The top run returns from +47 to −48. End the left wall 13 mm below the top and start it 14 mm above the base. Centre the height h at y. Round by about 0.39. Use these landmarks for both levels of detail. Never expand the grille into the bumpers to match an older render.

### Contact

For a dimensional check, sample the grip at X = 0, 40, 60 and 80 mm before adding rib height. The added cross-section size should be approximately 1.32, 0.01, −0.69 and 1.11 mm respectively. A squared cosine makes the shoulder too full. Centre the first scallop near −1 mm, with a 26 mm period. The bearing shoe changes dimensions linearly with section height parameter t. Check the landmarks on a clay render before adding wear.

5. `pressure(spot,body,fleck)`. Return a NumPy field clipped to 0–1. Use the provided `spot(u,v,rx,ry,tilt=0)` for soft elliptical pressure. Map coordinates are x along the grip and a local projected height near 253. Combine one broad central patch, radii about 47 and 32, with a smaller off-centre patch around x = −22. Use the supplied zero-mean body and fleck variations with modest weights. No random seeding or uniform wash. Aim for mean crest roughness 0.44–0.49 against sheltered valleys around 0.67.
6. `charging_pad(box)`. Return a signed distance via `box(u,v,half_width,half_height,radius,angle)`. A 65 × 110 phone footprint sits a couple of millimetres off centre. Tilt by about seven degrees using a slope near 0.12. Round its corners to roughly 7 mm. The cleaned area is negative inside. The artist controls the wipe position while the kit protects the print.
7. `drag_marks()`. Return a list of (u0,z0,u1,z1,width) strokes in the local right toe projection. Put a 14–22 mm transfer centred near (49,24), lifting by about 2 mm from left to right. Break it with two to five finer companion marks between 18 and 34 mm above the floor. Vary lengths and start points. Keep the widest mark close to 1.2 mm. The opposite corner must remain quieter.

## Inspect the assembly

Review `Design/Fit.json` and the orthographic Side view first. Trace both fan paths through the case. On each end check both rotors, the slot cutouts, the uninterrupted trim reveal and four exposed screw heads. Inspect the guard returns from the front and rear, switch seat, outlet shutters, glazing support, shoulder bolts and grip ends at full size. Look for a second silhouette through the first, disappearing fasteners or material stripes. Read `docs/NEW-PROP.md` for repair order. Reject visible penetration even if every numeric test passes.

At runtime compare all three `Review/LOD*/Side.png` views. The master has open channels. The near mesh has pierced covers with recessed opaque backing. The two distant meshes use baked slots. After `game` run `python inspect_delivery.py build/trial`. The near GLB must have four banks of nine measured recesses and eight solid lands per bank. Inspect the front-right toe at a grazing angle for a vertical stripe, a thin highlight or dust crossing the end of a rib. The toe needs a wider profile near the floor.

## Check the work

Use an absolute path or a path relative to the checkout. These examples use `my_recipe.py` and `build/trial`. Use the same paths on each stage. The kit reads the trusted recipe for geometry and material generation.

1. Run `python kit.py doctor` then `python kit.py clay build/trial --recipe my_recipe.py`. Inspect both clay PNGs. Check the arch, fastener seating, shoe taper, vent cuts and stepped surround. Correct the recipe in a new build directory if needed.
2. Run `python kit.py master build/trial --recipe my_recipe.py`. Inspect Hero, Controls, Handle and Grazing. Read RELAY, the 78% state and C1 upright. Inspect the power symbol and rear text. The aluminium needs fine directional grain without dark stripes. The grip needs sheltered channels and pressure-polished crests. Keep the slate colour muted. Check the lower right against the opposite corner. Confirm the maps in Master/Probes.json. Use `python kit.py lights build/trial` for an extra reflection check.
3. Run `python tools/compare.py reference build/trial/Master build/trial/Comparison`. Inspect the report and provide the render paths to a separate reviewer. Look at the raw stills too. If a threshold fails, keep the evidence. Do not proceed as approved until the problem has been understood and accepted or fixed. Never invent an independent reviewer.
4. Once another reviewer has actually accepted the master, record their name and specific finding with `python kit.py approve build/trial --author Artist --reviewer Reviewer --finding "Actual observations and any remaining limitations from the review"`. Use the real names or agent identities and the actual finding. The check records a decision, not an authenticated signature.
5. Run `python kit.py game build/trial`. Inspect the reimported views, QA/Surface.html and Inspect.html. The model must tolerate viewing and rotation at game distance. Review/Metrics.json checks 12 combinations. Preserve the first failure. If the master is right but a game view fails, examine material filtering, unresolved high-frequency normal detail and UV borders before changing the silhouette.
6. Use `python kit.py compress build/trial` for KTX2 and `python kit.py profile build/trial` after all other rendering is idle. Run `python kit.py verify build/trial --release`. Report average, slow frames and scope. The narrow viewport is desktop evidence only. Never launch a phone test for this exercise.

An interrupted command can be run again on its original project with the same source. Successful stages are read back and checked. Partial outputs from a stage marked pending move into Recovery. If the recipe or generator changes, use another output directory. A missing target, failed review or missing evidence is a real limitation. Always describe it.
