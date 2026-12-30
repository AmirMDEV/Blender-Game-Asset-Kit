# Choose curved detail by screen size

Use the largest intended pixel span at each switch. For a prop that enters
LOD1 at 420 pixels and LOD2 at 190 pixels, run in a disposable Blender process.

```sh
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python portable/export_game.py -- Master.blend Game --size 2048 --adaptive 420 190
```

* Keep the near mesh and source file intact. The adaptive mode replaces
  ratio-based decimation at both distant levels. Omit it for the legacy route.
* At delivery use `python portable/deliver.py Master.blend Delivery --adaptive 420 190 --require-parts Emblem Button`. Substitute real part names. Missing names or early distance cutoffs stop delivery. A part may simplify and still be present. For critical fits also protect it.
* Add `--protect-parts "Socket rim" "Dial"` for critical interfaces. Use exact
  visible object names. Protection prevents reshaping. Existing `game_lod`
  visibility tags still apply. Use tag 2 for parts needed at every distance.
* Use `--bake-parts "Plaque"` for an approved [paired mesh](EXPORT.md#project-a-paired-mesh)
  or an automatic knurl. Paired relief may span up to half a pixel at the
  chosen distance. The carrier stays outside the ring reducer. Each
  level gets its own UV layout and textures, increasing bake time and storage.

The reducer recognises ordered, closed grids of convex cross sections with
two caps or a wrapped annulus. It keeps every section, every blade and its
opening, each sharp transition and the source corner normals. It skips meshes
with existing UVs, unsupported named attributes, mixed materials or unmatched
topology. Only columns around the section can disappear.

For every candidate chord, measure the farthest original point on **every**
section in transformed world space. Multiply by target pixels divided by the
longest axis of the near assembly's bounding box. Split at the worst point
until all those distances are at most 0.4 pixels. This orthographic estimate
covers ring edges. It does not measure perspective, specular changes, fit
between independently simplified parts, tagged omissions or normal carriers.

Read `Export.json` → `adaptive` for per-part counts and `maxChordPx`.
Run `python tests/test_adaptive.py` with NumPy and, after export, check each
level using `tools/surface_audit.py` with the matching `.groups.json`,
`--require-closed --strict`. For transfers run `python tests/check_bake.py Game`.
Inspect actual switch-size renders for gaps, labels, shading and highlight
jumps. Protect both sides of a fitted joint if it moves. Measure frame time
separately in the target scene.
