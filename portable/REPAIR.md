# Repair the game copy before atlas generation

Call `repair.apply(objects)` in background Blender on the evaluated game
objects after adaptive ring reduction, world transforms and bake coordinates,
before joining parts and making UVs. Use one object per physical part.
Repair replaces an object's mesh only on a measured improvement. Keep the
master separate. Refresh any cached face counts after the call.

```python
import repair

report = repair.apply([ob for ob, *_ in parts])
parts = [(ob, name, lod, len(ob.data.polygons)) for ob, name, lod, _ in parts]
```

Each part gets an independent candidate. The pass removes zero-area faces
and stitches exactly coincident, oppositely directed boundary edges within
a coplanar surface. Both endpoints must agree on bake coordinates, part
identity and shading. Close contacts and isolated point contacts stay apart.
Flat patches with constant corner normals can lose internal edges and
vertices. Blender's Beauty triangulation chooses new diagonals there.
Shape keys, vertex groups, existing UV maps and unknown named attributes
protect the entire part. Material boundaries, smoothing changes, sharp
edges, marked seams and normal gradients constrain local edits.

The report contains `changed`, aggregate `before` and `after` measurements,
and a `parts` list with each object's name, status and measurements.
Area uses squared input units. `zeroArea` counts triangles below 5e-21 square
units, matching the atlas tolerance. `belowQuality` counts triangles below
0.1 using the [surface audit](../tools/surface_audit.py) ratio of four times
the square root of three times area to the sum of squared edge lengths.
An equilateral triangle scores 1. Each part records its `minQuality`.

A changed outline, lost marked edge, extra non-manifold edge, invalid or
empty surface, remaining degenerate triangle, excessive normal drift or
relative area change above 0.000001 rejects the candidate. Triangle and
poor-triangle counts cannot increase. The minimum quality cannot regress
beyond rounding tolerance. Rejected parts retain the original mesh.
Check the report for unresolved defects before accepting a delivery.
This pass leaves holes, intersections and intentional open sheets to the
artist. Run the exported surface audit and review shading at the switch sizes.

Run the regression from the project root.

```sh
blender -b -t 2 --factory-startup --disable-autoexec --python-exit-code 1 -P tests/check_repair.py
```
