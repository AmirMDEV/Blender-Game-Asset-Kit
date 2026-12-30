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
2. For each eligible solid X-axis diamond grip made with `c.knurl` compute relief in pixels as **depth in mm × middlePx / longest assembly dimension in mm**. If this is at most 0.5 px, its triangle count is at least 800, it survives middle distance and the drawing does not protect the part, choose `normal`. Estimate a knurl as 8 × teeth × rows triangles plus caps. The proxy keeps the full body, silhouette and cap seats. Only the relief moves into a tangent normal. Closest LOD retains real facets. Never overlay a smooth cylinder. Use `mesh` elsewhere. Other patterns require a separately tested proxy before selecting a normal bake.
3. Oil, smears and polish primarily change roughness. Use local colour and metal changes only for a material transition. Put paint, dirt and print in the appropriate channels. A texture budget also includes seams, mips, upload bytes and material count. Check the smallest intended mip.
4. The proof independently checks the meshes and records your choice. If it rejects the choice, keep that trial. After art review pass `--proposal PATH/Proposal.json` to `portable/deliver.py`. It takes the artist's choices from that proof. Inspect oblique highlights, gaps, seams, UV coverage and every changed region before accepting the GLBs.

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
