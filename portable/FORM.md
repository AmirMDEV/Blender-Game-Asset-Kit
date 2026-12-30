# From references to a manufactured prop

For constant-section sheet enclosures, use [the fitted forming operations](SHEET.md) before raw rings. Use separate solid covers and hollow returns so closed edge sections never become the front skin. The upper and side controls need a real seat. Use the measured flat spans.

1. Select a measured reference plus a second view or technical drawing. Record their URLs and observations, identify estimates and keep conflicting dimensions separate. Pick a function, section and industrial construction before choosing colour. Respect a locked drawing. Reusing a previous silhouette requires an explicit design reason.
2. Where a drawing supplies `reference`, run `python portable/form.py Drawing.json Plan.json`. The plan converts normalized boundary points and elliptical arcs to millimetres. Use the actual contour, dimensions and interface stations. Record how the working parts meet. Compare projected area, not just bounding box dimensions.
3. From a Blender proof recipe, import the portable helpers as shown below. Use the same outline for related seats and lips. Author process wear after finalizing the geometry. Check the side that will actually be visible.

```python
import sys, os
from pathlib import Path
sys.path.insert(0,str(Path(sys.argv[-1])/'portable'))
import craft as c, form, foundry, aging, instrument
c.reset()
job=Path(__file__).parent
profile=form.section(job/'Contract.json')
used=os.getenv('PROP_CLEAN')!='1'
# Example section along X, assuming a corner radius above 3 mm.
paint=c.finish('Enamel',(.32,.34,.115),0,.39,'cast')
part=form.press('Example',profile,[(0,.95),(.3,.25),(.95,0),(49,0),(50,1)],paint)
wear=foundry.finish(part,'coated',seed=44,contacts=[((.95,*profile[0]),12)])
if used:
    aging.contact(part.active_material, [((.95,*profile[0]),(3,6,3))])
# Finish your assembly and use c.save(job/'Master.blend') once.
```

`form.press(name, profile, stations, material, axis='X', lod=2, closed=False)` lofts a convex counterclockwise path in the perpendicular plane. X stations use (Y,Z) points, Y uses (X,Z), Z uses (X,Y). Stations are pairs of position and inward offset. Zero follows the drawing, negative expands it. Solid sections require increasing stations. With `closed=True`, supply a simple loop of axial and offset pairs such as `[(0,-1), (3,-1), (3,.5), (0,.5)]` to create a hollow perimeter band. Omit the repeated endpoint. An inward offset must stay smaller than the tightest corner radius. Use several nested profiles for a stamped reveal. Hide construction intersections inside the crimp. Thin unsupported overlays are visible defects.

Use `c.ink(name,text,x,y,z,height,material,lod=2)` for −Y on an existing flat surface. `instrument.end_ink(name,text,x,y,z,height,material,lod=2,side=-1)` prints on −X. Place their centres 0.009 mm outside their flat host, well inside the planar region. `decals.bind(mark,host)` is an optional explicit host selection. For a +X bolt, `c.lathe(name,[(x0,r0),(x1,r1)],(y,z),mat,segments=24)` turns a section around X. All craft vertices use local mm before conversion to metres. Type and tiny fittings need a real seat.

`foundry.finish(obj,'coated',seed=34,contacts=[((x,y,z),20)],protected=[((x,y,z),5)])` uses the nearest convex edges in a local millimetre sphere. Use multiple contacts. Call once on each required mesh. The returned dictionary's `clusters` shows actual marks. A small rolled edge can produce subpixel chips. Add larger impact fields with `aging.contact(obj.active_material, [((x,y,z),(rx,ry,rz)), ...])` or directional scores with `aging.abrasion(obj.active_material, [(start,end,radius), ...])`. For dirt alone set `primer=None,core=None` on contact. Use `if used:` for all extra weathering and a dedicated finish for each target. Always call foundry on both versions. It handles the clean switch. See [processes](FOUNDRY.md) and [wear evidence](WEAR.md).

## Card format and checks

`reference` contains `sources` (two distinct objects with url and fact), `sizeMM` and `originMM` (two numbers each), `outline`, `part`, `axis` and a positive `toleranceMM`. The outline moves counterclockwise. Each item is either `{"point":[u,v]}` or `{"arc":[cx,cy,rx,ry,startDegrees,endDegrees,steps]}`. Include each endpoint once and span 0 to 1 in both coordinates. Perpendicular support is checked in 128 directions. The convex envelope cannot prove wall thickness or internal cavities.

For a different product use `blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P portable/identity.py -- other.blend signature.json`. Under `silhouettes.exclude` map each unrelated product name to a signature. Set `silhouettes.maxIoU` in advance. The checker compares the union of projected triangles in three 48-square masks after uniform scaling, axis changes and mirroring. Similarity at or above this limit stops the proof. This catches near copies. It cannot detect every shared design cue or establish originality.

Set a drawing's `finishes` to a mapping of mesh names to processes and `minMarkedParts` to a contact minimum. Use `--paired` on proof. It builds the same trusted recipe twice in separate folders, verifies the same evaluated points and topology, then renders the clean and worn views. Only a reviewer can confirm the wear is useful. `--front XNEG` gives an angled side view and a straight −X door view. Pass the same setting at delivery. Use `--adaptive MID FAR --decals auto` at delivery for distance-specific atlases. Retain the original role of each surface through the final frame.
