# Export a rigid prop

## Choose the material maps

Export with `--normal-map on` (the default) for a tangent-space, +Y normal map on each level. A smooth material can legitimately produce a neutral normal. Every mode keeps mesh normals, base colour and the packed roughness (green) and metallic (blue) channels. Data maps use Non-Color. Red marks bake coverage and carries no ambient occlusion.

If the user requests no normal map, pass `--normal-map off`. This omits the texture and its glTF binding. The exporter keeps the full mesh for parts named by the approved proposal or `--bake-parts`, checks their triangle counts at every distance and records them in `normalGeometry`. Expect higher triangle counts. Fine shader-only bumps disappear. The source master remains unchanged.

Use `--normal-map auto` to bake normals only for an atlas with linked normal inputs or projected parts.

The same option works on `export_game.py`, `deliver.py`, `luna.py export` and `target.py build`. For `produce.py`, set `"normalMap": "off"` in the production card or pass the same override at build, review and verify.

```sh
python portable/deliver.py job/Master.blend job/NoNormals --normal-map off
python portable/luna.py export job --normal-map off
```

Choose one route and a fresh destination. The second command expects a submitted target-only job without a Delivery folder.

## Check the bake

Each level in `Game/Export.json` records `channels` and `bakeChecks`. The exporter samples pixel centres inside UV triangles. It checks finite channel values, red coverage in the packed data and the direction and length of tangent normals. On a failed bake it tries once more on a fresh image at four Cycles samples. A retry of an isolated projection also increases the cage and ray reach by 25%. A second failure stops export. Check warnings and the attempt counts before approving the result.

The exporter checks glTF texture bindings, factors, dimensions and tangents. Full delivery also decodes the embedded PNGs and samples them again using each exported mesh. See `materialCheck` in `Delivery.json`. A sampled check can miss a local seam, a subpixel face or a valid but unintended uniform finish. Inspect all three levels under grazing light. Treat partial output without a completed report as failed.

## Automatic curved receivers

Use a fresh delivery directory and list eligible **solid mesh objects** by exact name. Set the middle and far widths to the largest screen spans in pixels. The command tries progressively denser receivers on a copy, projects all material channels and checks the reimported GLBs.

```sh
python portable/deliver.py Master.blend Delivery --adaptive 320 150 --auto-curves Shell Bezel --protect-parts Socket
```

The editable master stays unchanged. Read `Delivery/Curves/Receivers.json` for each trial and `Delivery/Curves/Master.blend` for the derived master. An existing `game_proxy` takes precedence. Protection, failure to find a safe reduction and `--normal-map off` keep the source geometry. If a projection fails during baking, keep the original and inspect the report before trying again.

For a new recipe, import `curve_proxy` and call `result = curve_proxy.attach(high, middle_px=320)` before saving the Blender file. A `generated` result attaches an unlinked lower mesh. Include the part in `bakeParts` or the artist decision. Use the sealed proposal route once it has an approved decision.

Trials use Blender’s edge collapse on a temporary copy. They preserve marked seams, creases and material borders and check connectedness, winding, through-hole count and self-intersections. A trial must save triangles. The sampled surface distance in both directions must stay within half a pixel and 2.5% of the part span. Extents along 67 directions must stay within a quarter pixel. The automatic check uses the part’s own size, which is conservative for small parts. Protect mating faces and moving parts explicitly. Passing sampled checks still requires matching renders at the switch distance, including grazing light and the outlines of openings.

## Project a paired mesh

Use one detailed object and a separate low triangle **Mesh datablock** per feature. Both use the same local coordinates. Keep holes, rims, clearances and contact edges. Omit only shallow relief from the receiver. Create the receiver without linking an object into the scene.

```python
low = bpy.data.meshes.new("Plaque receiver")
low.from_pydata(vertices, [], faces)
low.update()
high["game_proxy"] = low
high["game_lod"] = 2
```

Both surfaces must be single, closed, outward-facing opaque solids. Apply modifiers, shape keys and mirroring first. Keep the source materials and UVs on `high`. The exporter packs the receiver, then Cycles projects normals, base colour, metallic, roughness and optional emission from the isolated source. Run an approved proposal or, for a standalone master, use its exact object name.

```sh
python portable/deliver.py Plate.blend Delivery --bake-parts Plaque --adaptive 180 90 --require-parts Plaque
```

The check rejects changed through-hole counts and sampled separation above 2.5% of the part span. Adaptive export and drawing proof also enforce a half-pixel limit. Distances sample vertices, edge midpoints and triangle centres in both directions. A sample can miss a local defect. Compare the saved renders under side light and verify every protected interface.

Inspect `normalTransfers` in `Game/Export.json` for the actual triangle counts, cage reach and per-channel `projectionChecks`. In `NormalCheck.json`, inspect the exported carrier's texels. A flat or failed transfer requires fresh geometry or a revised receiver. Run `python tests/test_relief_proxy.py` with `BLENDER_EXE` set for an embossed, two-material [example](../tests/relief_fixture.py).

## Screen every mesh

Screen all levels of the approved game export. Replace the widths with the largest projected pixel spans at these distances. For each level marked `Test bake`, compare the original to a candidate in a fresh folder. This example tests the near level.

```sh
python tools/screen_delivery.py job/Delivery/Game --spans 1024 320 150
python tools/qualify_relief.py job/Delivery/Game/LOD0.glb job/Relief --screen-px 1024
```

Keep `Export.json` and the face group files with the original meshes. The screen respects protected groups and the normal-map opt-out. The transfer pass recognises closed sweeps, flat rims and curved patches. It preserves the projected rim edges, including holes. Use `--curved-only` to isolate curved regions and `--only-groups 0 2` to focus on particular face groups. It tries two batches of four ranked patches by default. Increase `--surface-batches` to search further. Read `Decision.json`. Check colour, roughness, metallic, normal response and the unchanged outline under side light before accepting any result.

## Complete delivery

For measured distance switches, run `python portable/deliver.py job/Master.blend job/Delivery --adaptive 420 190 --require-parts Logo Key --protect-parts Socket --profile` with the actual spans and object names. See [adaptive geometry](ADAPTIVE.md). Required parts must survive the distance tags. Protection keeps a part's section unchanged if present. Do both for a fit-critical socket. Use `--aspect 1` for square proof and delivery frames. All commands use fresh output folders.

Supply `--game job/Delivery/Review` during [review preparation](GRADE.md) and require `--require-game` at verification. Verify the GLB and source hashes in `Delivery.json` independently.

New drawings follow [the treatment rules](DETAIL.md). Run `python portable/deliver.py Issued/Master.blend Delivery --proposal Issued/Proposal.json --ratios .68 .4 --profile`. An adjacent decision receipt is also detected automatically. Changing the master, recipe, drawing, choices or inspection invalidates that receipt. A legacy master without a decision receipt can request explicit, named transfers with `--bake-parts Grip Ratchet`.

With normal maps enabled, Cycles projects each approved diamond grip from one matching high mesh to a smooth proxy. The close version retains the original geometry. The other two versions use projected tangent normals. The cap stays flat. This trades an additional atlas for fewer vertices. Measure actual texture bytes and residency, particularly if two distances may appear together. Run `python tests/check_bake.py Delivery/Game` and inspect the gloss at grazing angles. A unique triangle count, a nonempty file or a picture of the normal map alone cannot establish a good transfer.

From the kit root use the Python environment in the [installation guide](../README.md#install). Set `BLENDER_EXE` and `RELAY_BROWSER` or use the documented defaults.

```sh
python portable/deliver.py job/Master.blend job/Delivery --ratios 0.7 0.4 --profile
```

This command creates the GLBs, renders a matched Hero, Front and Reverse for every mesh, runs Khronos validation and surface checks, then measures the five desktop loads. Without `--profile` it skips timing. The output directory must be fresh. Read `Delivery.json` and the images in `Review`. Exit 3 records failed mesh or timing checks. An unmeasured desktop result cannot establish a runtime pass.

The atlas partitions evaluated triangles along shading discontinuities and projects small patches onto local planes. The optional simplifier rejects high UV distortion or excessive bounds drift. It can leave more geometry than expected. Check every actual count. The generic UV audit reports a measured density distribution. For a specific target, rerun the [surface audit](../docs/NEW-PROP.md#reusable-checks) using the project's agreed density and tolerance. A structurally valid file can still miss the artistic target.

## Export only

Each GLB has a `.groups.json` sidecar. Its labels match the source parts by the position and UV of every exported triangle and include the GLB hash. Pass it to `tools/surface_audit.py` with `--face-groups`. This keeps the two sides of a coincident assembly joint distinct when their edge coordinates are identical. It cannot exempt a UV overlap or a missing normal split. The full delivery command supplies these labels automatically.

Use a packed, visually approved master. Save the current scene and frame with the prop visible in the active view layer. Keep the master and every previous export. Run from the kit root with Blender 5.3.1 and its bundled Cycles, NumPy and glTF support.

```powershell
& $env:BLENDER_EXE --background --factory-startup --disable-autoexec --python-exit-code 1 --python portable/export_game.py -- "job/Master.blend" "job/Game" --size 2048
if ($LASTEXITCODE) { throw "Prop export failed" }
```

Use a fresh output directory. The script opens the source in memory and never saves it. It writes `LOD0.glb`, `LOD1.glb`, `LOD2.glb` and `Export.json`. The report lists retained objects, actual triangle and split vertex counts, metre bounds in glTF coordinates, file sizes, hashes, channels and warnings.

## Prepare the source

- Place the pivot at the world origin. Model at physical scale. Scene unit scale applies when a unit system is enabled. With units disabled one Blender unit means one metre.
- The exporter evaluates viewport modifiers, curves, text and surfaces at the saved frame. Keep both viewport and render visibility enabled for game parts. Realise instances and match viewport and render subdivision levels. Hide studio geometry or set its integer custom property `game_lod` to `-1`.
- Set `game_lod` on each object. It marks the last level that keeps the object. For example `screw["game_lod"] = 1` keeps the screw at near and middle distance. Use `0` for near-only fine details and `2` or no property for the silhouette. At least one surface must survive all levels.
- Use an opaque Principled BSDF connected directly to Material Output. Paint or procedurally drive Base Color, Metallic, Roughness, Normal and optional Emission. Supply labels as geometry or mix them into the paint. Use authored UVs, explicit top-level Object or Generated coordinates and standard texture nodes. Keep two UV slots free for the source UV copy and game atlas. Reserve `GameAtlas`, `GameLocal`, `GameGenerated`, `GameSourceUV` and `GamePartID`.
- Object Info, object-dependent node groups, distorted texture space from deformation and view-dependent shaders can change after merging. Coating, transparency, transmission, anisotropy, displacement and HDR detail do not transfer faithfully. Make changes to the master in a new revision.

## Judge the result

The exporter joins the parts, packs projected UV islands, freezes triangulation and bakes 8-bit PNGs on the evaluated surfaces. It transfers colour and emission in sRGB, roughness in green, metallic in blue and tangent normals as data. No light or ambient occlusion pass is added. Approved paired meshes and automatic diamond grips use high-to-low projection. Distance tags alone leave no baked imprint.

Use `--size 512` for quick trials, then inspect the 2048 or 4096 version. A projected mesh uses its own distant layout. Adaptive levels each have their own atlas. Optional `--ratios 0.7 0.4` attempts further reductions on the interiors of unlocked parts with at least 128 faces. The exporter discards a reduction if a part boundary shifts more than 1% of the corresponding axis span, allowing one micrometre for rounding. Check the measured result. The requested ratios cannot guarantee triangle counts or preserve fits.

If a level would match or exceed the preceding triangle count, the exporter reuses the preceding mesh and drops parts tagged for nearer views. `Game/Export.json` records `inherited` for that level. A tie still needs review. A higher count stops delivery. This fallback protects shape and UV integrity but expensive silhouette parts may still need authored proxies.

Reimport each GLB in a clean scene. Check the scale, pivot, winding, hardware seats, fine text, paint masks, gaps and transitions under grazing light. Automated UV packing can crowd thin parts or introduce seams. Inspect the smallest intended mip and profile the actual target before approving delivery.
