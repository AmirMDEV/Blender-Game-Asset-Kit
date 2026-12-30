# Automatic surface treatment

The secondary finish scale targets roughly four pixels across each grain cluster in the 900-pixel draft. The fine relief remains in millimetres. A large or narrow shape can project differently. Inspect the actual 1,280-pixel review and baked game versions. Wear varies with part name and seed, so keep both stable during material comparisons. For adjacent keys, vary the travel and pressure as well as the noise pattern. A display needs a seated rim and a separate optical response. Inspect reflections at an angle.

For a repeated hand motion, call `patina.track(grip, 'rubber', face='-Y', start=(.16,.63), end=(.72,.58), radius=4, seed=19)`. Choose the object the hand actually touches. Coordinates are normalized fractions in unsigned local axis order across the chosen face. The radius is in millimetres. Four samples locate the path on the mesh. A missed sample raises an error. A narrow hole between samples or a separate overlying part can still interfere. Use separate strokes on disconnected pieces. One call replaces the previous treatment on that object. A track omits floor dirt. Use `protected` to exclude a recess.

The draft reports path counts, convex edge clusters and pieces that only received point contacts. These numbers diagnose placement. Inspect the actual hero image and a close view to decide whether the hand travel, support edges and original machining are visible after baking.

Use `patina.exposed(obj, 'coated', face='-Y', sites=[(.22,.05,9),(.96,.4,7)], seed=5)` to place marks on the actual front skin of a shell. Each site gives two fractions of the minimum to maximum local bounds, then radius in millimetres. Use X and Z for Y faces, Y and Z for X faces, X and Y for Z faces. A ray through a hole misses. The helper considers only the selected mesh. Check if other components cover those sites. `auto` and `exposed` replace a previous patina pass on that mesh. Look for `missedContacts` in Evidence.json.

Use `floor_wear=False` on elevated or protected parts. Set it to `True` on a support where the lower edge actually receives dirt and scuffs. By default only substantial coated, cast and rubber parts qualify.

Run one finish pass after geometry and the base `craft.finish(...)` material are ready. Coordinates and radii are object-local millimetres. The pass keeps the mesh and its single Principled material intact for `export_game.py` baking.

```python
import patina

report = patina.auto(part, 'coated',
    contacts=[((24, -8, 3), 5)],       # real handling or support patch
    protected=[((10, 0, 0), 2.5)],    # label, seat or clean interface
    seed=12, intensity=.72, direction='X', floor_wear=None)
print(report['clusters'])
```

`auto(obj, process='coated', *, contacts=None, protected=(), seed=7, intensity=.72, direction='X', floor_wear=None)` returns a placement report and stores it in `obj['patina_report']`. Processes are `coated` (painted metal, chipped coating reveals metal), `metal` (directional grain and polished scratches), `rubber` (dielectric moulded surface), `plastic` (pigmented polymer) and `cast` (granular cast substrate). The material's original base colour and metal fraction remain the substrate. Use `direction='X'`, `'Y'` or `'Z'` for brushing and scratch direction.

If `contacts` is omitted, four small sites are inferred near the lower bounding corners. For a credible result, replace those with actual hand paths, rests or impacts and protect functional faces. The pass adds convex edge chips, broken fine scores, subtle polish, and localized fractured grime. It uses no geometry or image textures; shallow relief and multi-scale finish variation bake through the normal, base and metal/roughness channels. Keep intensity between `0` and `1.5`; use `.45` for restrained handling, `.7` for visible ordinary wear and higher values only for heavy use. `seed` makes edge selection repeatable.

The default searches actual boundary vertices near the lower corners. For a control or handle specify the real grip edges. Keep one worn contact clearly visible in the hero view. Set `PROP_CLEAN=1` to disable wear and retain the manufacturing texture. Use `foundry.finish` for manufacturing and fine edge wear alone.
