# Spend triangles where the player can see them

At design time record the closest and middle screen spans, physical size and any feature that needs to remain open, carry contact, produce parallax or change the silhouette. Compare the same camera and light before and after conversion.

## Decide before proof

When the drawing includes `estimates`, run `python -B portable/decisions.py Drawing.json`. Use its table of projected relief, triangle cost and protected status. Screen span is measured in pixels, physical span in mm. Only parts listed in `protected` have that override. Decide yourself and explain the tradeoff. Then run `python -B portable/decisions.py Drawing.json --check artist/Choices.json` before modelling. This checks arithmetic without launching Blender or editing your decisions. Resolve discrepancies at design time. The proof independently measures the finished asset.

When the drawing has a `decide` list, **the artist must write Choices.json beside build.py before the single build**, with exactly one entry per listed part. Example syntax with fictional names:

```json
{
  "Fork": {"action":"mesh","why":"The tips separate in silhouette and must close on the workpiece."},
  "Wheel": {"action":"normal","why":"The shallow repeating relief costs thousands of triangles and projects below half a pixel at middle distance."}
}
```

1. Keep visible openings, leading edges, lettering that must stay legible, supports and moving seats in mesh. Keep a full-resolution master. Never paint a black hole over a solid grille. Preserve smooth curvature and hard bevel boundaries.
2. Evaluate **every part** for surface detail. For example, consider pressed ribs, grooves, stamped lettering, tread, shallow edge cuts, engraved plates and cast texture. Compute **relief pixels = depth in mm × middlePx / longest assembly dimension in mm**. Keep real geometry at the closest level. At middle and far, trial a normal map when relief measures at most 0.5 px, the simpler mesh saves triangles, the part survives both levels and the drawing allows it. Mark functional or visually critical features as protected. Use `mesh` if a trial fails, the map costs too much or the feature needs depth. Record the reason and update the protection list before reissuing a failed drawing.
3. Oil, smears and polish primarily change roughness. Use local colour and metal changes only for a material transition. Put paint, dirt and print in the appropriate channels. A texture budget also includes seams, mips, upload bytes and material count. Check the smallest intended mip.
4. The proof independently checks the meshes and records your choice. If it rejects the choice, keep that trial. After art review pass `--proposal PATH/Proposal.json` to `portable/deliver.py`. It takes the artist's choices from that proof. Inspect oblique highlights, gaps, seams, UV coverage and every changed region before accepting the GLBs.

## Plan a high-to-low transfer

List every candidate under `decide`. Try [automatic curved receivers](EXPORT.md#automatic-curved-receivers) for curved solids. For exact art direction use the [paired mesh route](EXPORT.md#project-a-paired-mesh). Supply the estimated cost of each mesh in its `estimates` entry. The name and kind describe the feature without selecting the algorithm.

```json
{"Plaque":{"kind":"embossing","depthMM":0.1,"triangles":8960,"proxyTriangles":14,"lastLevel":2}}
```

Use `normal` for a qualifying pair. The saved master must contain its matching receiver. The proof checks actual triangle counts and measures surface separation in both directions. A protected part uses `mesh`. A request to disable normal maps overrides the transfer at export and keeps the full geometry.

For an X-axis `c.knurl` solid the exporter can build the receiver itself. Keep the existing `kind` of `diamond`, `teeth`, `rows`, `depthMM` and `lastLevel` estimates. This automatic route requires at least 800 triangles and follows the same pixel and protection limits. For printed detail see [decals](DECALS.md).

## Locate use on actual surfaces

Use `import contact` and `contact.mark(obj,event,side,point,radii,cause)`. The unmodified one-material mesh receives a private finish if shared. Use millimetres in mesh-local axes. For `'-Y'` (front) or `'+Y'` (back) give (x,z). For `'+Z'` give (x,y), and for `'+X'` give (y,z). Radii are (x,y,z). The helper projects onto the named mesh. Check adjacent parts for occlusion. Name the physical cause, vary location, length and intensity. Keep precision and acoustic surfaces clean.

| Event | Appropriate use |
| --- | --- |
| `chip` or `brass` | Broken paint to steel or brass where edges strike other objects |
| `oil` or `polish` | Handled controls or rubbed edges. Preserve the underlying colour and metal |
| `scuff` | Abraded finish. Increase roughness in a streak |
| `dust` or `grime` | Deposited dielectric film on sheltered lips, recesses or feet |

Target a few credible marks. Check both the master and the baked atlas under side light. A projected contact proves placement on one mesh only.

For worn finishes capture the [controlled wear comparison](WEAR.md) and have a [separate reviewer](GRADE.md) inspect the same object clean, handled and reimported. Retain functional identifiers at each required distance.
