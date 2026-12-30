# Manufacturing tools for rigid props

Use the functions below to build unfamiliar products without importing a finished asset. They supply operations. You choose every station, profile, material, treatment, interface and dimension. Keep dimensions in millimetres throughout the recipe. This library converts once to Blender metres. Run from the kit root with Blender 5.3.1.

## Start a recipe

Save `build.py` in the new job. Pass the kit root after the Blender separator. Work from a fresh location for each preserved proposal.

```python
from pathlib import Path
import sys
sys.path.insert(0,str(Path(sys.argv[-1])/'portable'))
import craft as c
c.reset()
# Define parameters, finishes and geometry here.
c.save(Path(__file__).with_name('Master.blend'))
```

```powershell
$B = $env:BLENDER_EXE
$common = @('--background','--factory-startup','--disable-autoexec','--python-exit-code','1','--python')
& $B @common job/build.py -- (Get-Location).Path
& $B @common portable/fit_probe.py -- job/Master.blend job/Fit.json --pairs job/Pairs.json --strict
& $B @common portable/studio.py -- job/Master.blend job/Proof --proof --samples 12 --width 1720 --detail-mm 0 0 0 30
```

Change the detail centre and width to your subject. Use a new proof folder. This produces `Master-Hero.png`, `Master-Front.png`, `Master-Reverse.png`, `Master-Detail.png` and `Master-Clay.png`. Name them as requested when delivering the job. The studio matches frame to the actual bounds and scales its softboxes to the product. Keep the master free of floor, camera and lights. For a fast preview use `--samples 4 --width 960 --views Hero Front`.

## Function reference

All shape operations return an object. Set the last visible game level using `lod=-1` for master only, `0` for near, `1` through middle and `2` for all. Origin is shared across parts. Angles are in radians. The front is negative Y, up is Z. Plan the entire stack of intervals before writing geometry.

| Operation | Inputs and intent |
| --- | --- |
| `finish(name, color, metal, rough, grain='fine', variation=.09, relief=.006)` | Linear RGB triple. Metal is 0 for paint and rubber, near 1 for exposed metal. Choose `cast`, `rubber`, `turned`, `brushed`, `fine` or `plain`. Relief is in mm. Vary the roughness of surfaces that see contact. |
| `return_bend(name,left,right,top,base,radius,end,bridge,mat,lod=2,steps=20,sides=24,exponent=3.3)` | A U-shaped forging, handle or guard with tangent quarter circles. Choose the X centres of the two uprights, their top Z, the lower land centre Z and the centreline radius. End and bridge each take (full width across the path, full depth through Y). Reserve enough straight land to support a pad. |
| `bow(name, stations, mat, lod=2, steps=5, sides=16, exponent=3.8)` | Continuous curved rail. Each station is (x, z, full width across the path, full depth through Y). Use several stations around every bend. End along the tangent of the mating part. Keep bend radius larger than half-width. Check the nearest inner corner. |
| `lathe(name, profile, center, mat, lod=2, segments=64)` | Closed turned solid along X. Give increasing (x, radius) pairs. Center is (y, z). Build the actual chamfers, relief grooves and shoulders into the profile. Match end positions exactly. |
| `knurl(name, left, right, radius, center, mat, teeth=48, rows=6, depth=.19, lod=1)` | Solid diamond grip. It replaces the whole interval. Keep `lod=2` when removal would leave a hole. Preserve coherent grooves and ferrules at its ends. |
| `ink(name, text, x, y, z, height, mat, lod=0, radius=None, angle=0, rotate=0)` | Centred type. Flat on the front at y, or wrapped on a cylindrical surface when radius is supplied. In that case (y,z) is the axis. Use the actual underlying radius. Angle zero faces the operator, positive angle travels upward. Use `rotate` for in-plane rotation. |
| `tick(name,x0,x1,radius,center,angle,width,mat,lod=0)` | Axial line on a rotating drum. Space by angle. Major divisions need longer lines. |
| `band(name,x,radius,center,start,stop,width,mat,lod=0)` | Circumferential line on a fixed sleeve. Space by x. Place either side of the longitudinal reference line. |
| `solid(name,vertices,faces,material,lod=2,smooth=True)` | Custom closed mm mesh. Use for shaped details. It recalculates outside normals and marks large dihedral angles sharp. |

## Prevent a false pass

For castings along Z use `import profiles as p` and `p.loft(name,stations,mat,exponent=2,sides=64,lod=2)`. Each section is (height, X radius, Y radius). Use strictly increasing heights. `p.grille(name,z0,z1,rx,ry,mat,count=9,thickness=2.6,lip=.38,exponent=3.3,sides=56)` makes hollow bevelled bands. Give the liner the same exponent and radii 3 mm smaller. The inside lip seats 0.2 mm into the liner.

For parts sharing a horizontal machining plane, declare `"seatPlanes": [{"below":"Foot","above":"Stem","z":14}]` in the drawing. `portable/proof.py` makes the same plane available to both lofts before mesh construction. Only explicit end sections within 0.25 mm can be set this way. Larger discrepancies fail. The independent gap checks remain unchanged. `Acceptance.json` records every changed height in `seatShifts`. Running just the model script outside the proof workflow omits these optional datums.

For calibrated instruments read [the station and marking checks](../docs/INSTRUMENT.md). Give each scale land one owner. Use the scale helper for every mark in that area. For a single assembled prop run the fit command above with `--single-assembly`. Inspect and correct any detached parts before rendering, then keep one frozen proposal. Protect the source of earlier jobs from overwrite.

- For a moving tool, write one equation from the specified reading to the moving face, graduation position and angular phase. For a screw the whole turns give translation in pitches. The fraction of the last turn gives the index. Keep visible markings on the operator side. Treat frame, measuring faces, guide and readout as separate functional zones.
- Give every interval a start and end derived from shared variables. Couple seats and caps. Define which solid supports each end before you add relief. Measure opposed faces on the actual mesh with [the fit probe](FIT.md). A value typed into a scene property is an intention.
- Finish real-world closeups with specific asymmetric signs of use. Use a scuffed patch on a projecting corner, a small change in polish on a finger path or residue against a recessed rim. A uniform noise field does not establish handling history. Keep the contact faces and measuring marks clean.
- Check every angle before submission. No clipped outline, whiteout, drifting label, unsupported assembly or ornamental rectangles across open space. Read out the mechanism from the render. [Export approved work](EXPORT.md).
