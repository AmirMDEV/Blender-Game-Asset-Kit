# Automatic curved surfaces

[Models and test files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/releases/tag/models-4) · [Blender guide](../../portable/EXPORT.md#automatic-curved-receivers) · [Wireframes](../../README.md)

Keep the high-detail master. The kit builds a simpler mesh, called a receiver, to carry the baked surface detail. Compare under the same light before accepting it.

## In Blender

Name the parts the artist has cleared for reduction. Supply the largest screen widths for the middle and far levels.

```sh
python portable/deliver.py Master.blend Delivery --adaptive 320 150 --auto-curves Shell Bezel --protect-parts Socket
```

The kit tries progressively denser copies. It checks seams, creases, material borders, holes, self-intersections, the outer extent and the gap to the original. The first acceptable copy supplies the middle and far meshes. A manual receiver takes priority. With `--normal-map off`, listed parts keep their original geometry.

**Fluted ring test** · 8,192 → 4,096 triangles · 551,564 → 389,948 bytes. With normals disabled all three levels kept 8,192 triangles. All five final camera checks passed.

![Original, baked and flattened normal control at three angles](flute/target.webp)

The first 1,310-triangle receiver failed the [angled view](flute/first-target.json). Its silhouette overlap was 0.99387 against the 0.995 minimum. Tightening the preflight limit from 0.4 to 0.25 px selected 4,096 triangles. The angled view then scored 0.99822 at the 180 px target. The extent check only samples directions. Reimport and review the actual rendered outline.

[Accepted close-ups](flute/macro.webp) · [First attempt](flute/first-target.webp) · [Mesh and bake checks](flute/checks.json) · [Repeat the test](../../tests/blender_curve_compare.py)

## On game meshes

Use the original single-mesh GLB and its face groups. Replace widths and group IDs with the actual values for the asset. Without `--only-groups`, all unprotected groups are eligible. Omit `--curved-only` to include shallow planar details and ring sweeps.

```sh
python tools/screen_delivery.py Delivery/Game --spans 1024 420 190
python tools/qualify_relief.py Delivery/Game/LOD0.glb Review --screen-px 1024 --curved-only --only-groups 0
```

The fitter keeps each rim vertex in place, including the edges of holes. It adds points where the bend needs support and checks deviation at vertices and crossing edges. Folded projections, ambiguous boundaries and patches over half a pixel of displacement stay in the original mesh. For closed or overlapping shapes, use the Blender route.

The first accepted batch ends a run. The default checks up to two batches of four patches with isolated retries. Change `--surface-batches` to expand the search. Unselected areas keep their geometry. Inspect `Decision.json` and the matched renders, including the flat-normal control.

**Bowed grille test** · all three slots remained open. Each version kept the same 530 boundary vertices. The ring and grille are synthetic regression tests.

| Maximum width | Original | Reduced | Maximum gap | Matched views |
|---|---:|---:|---:|---|
| 1,024 px | 8,190 | 3,380 | 0.384 px | [5/5](arch1024/comparison.webp) |
| 420 px | 8,190 | 2,640 | 0.278 px | [5/5](arch420/comparison.webp) |
| 190 px | 8,190 | 2,160 | 0.484 px | [5/5](arch190/comparison.webp) |

Gaps are rounded up. To reproduce, run `python tests/test_surface_relief.py Arch.glb --curved` then qualify Arch.glb at each width in a fresh directory.

## Existing props

Only selected parts changed on these near meshes. The original artist credits remain in the gallery. The kit made these later conversions. Whole-asset savings reflect the small area changed.

### Sol 12

**Mechanical parking meter** · 48,712 → 48,624 triangles. The Bakelite handle kept its curve across four patches in group 0. [11 views](sol-12/comparison.webp) · [Geometry](sol-12/bake.json) · [UVs](sol-12/after-uv.json) · [Optional KTX2 upload](sol-12/gpu.json)

### Sol 08

**Artificial horizon indicator** · 30,232 → 29,936 triangles. The first trial had two patches where flattening the new normals looked as good or better. The retry kept those patches in geometry. Groups 25 and 95 were tested. [7 views](sol-08/comparison.webp) · [Trials](sol-08/decision.json) · [UVs](sol-08/after-uv.json)

### Luna 02

**Twin-lens camera** · 40,652 → 40,618 triangles. Two trials failed UV padding. The third lacked a visible benefit on one patch. The final attempt kept only the successful patch in group 109. Groups 109, 182 and 2 were tested. [5 views](luna-02/comparison.webp) · [Trials](luna-02/decision.json) · [UVs](luna-02/after-uv.json)

All three props still have warnings for thin triangles, subpixel UV faces and duplicate vertex splits. The desktop comparisons measure appearance. Frame rate remains unmeasured.
