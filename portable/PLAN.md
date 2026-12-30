# Specify an assembly in data

For sheet assemblies write a single JSON object. Use millimetres and linear colours. Write your separate decisions as in [detail](DETAIL.md). Choose the parts and proportions from the assignment. No mesh, example solution or previous recipe is needed.

* `length` is the shell length, `seed` an integer. `trim` and `shadow` name bright hardware and dark seating materials.
* `materials` maps each material name to `[[r,g,b],metallic,roughness,grain]`. Choose fine, plain, brushed, turned or rubber for grain. Use distinct coating materials on different parts.
* `parts` is a list of objects. Every object has strings `op`, `name` (unique mesh name) and `mat` (material name), plus exactly the extra fields below. Consult [sheet](SHEET.md) for dimensions. At least one sleeve is needed. A cover is needed for front lettering or fittings. The compiler orders operations and fits their centres using the drawing.
* `weather` maps each worn sleeve, cover or lever mesh name to an object with `sites` and optional `dust` and `strokes`. Sites and dust are arrays of `[[x,y,z],[rx,ry,rz]]`. Strokes are arrays of `[[x,y,z],[x,y,z],radius]`. Use the actual exterior face. The front surface is at X = −length/2 − depth. Select a different pattern for each material.

| op | Additional required fields |
|---|---|
| sleeve | gauge |
| cover | depth, rim (material name) |
| print_face | text, u, z, size |
| print_side | text, x, z, size |
| feet | span, width |
| hinge | y, length, z |
| clip | width, drop |
| pull | z, span, projection |
| lever | x, z, rise, reach, height, direction, arm |

Generate the recipe once with `python -B portable/plan.py artist/Plan.json Drawing.json` before proof. The compiler refuses to overwrite an existing file. It writes the data into the recipe so the clean replay uses identical instructions. A drawing may set `lockedCentres` to true when its dimensions are fixed. Fitting, clearance and measured drawing checks happen in Blender. Read the resulting seat changes in Acceptance.json.
