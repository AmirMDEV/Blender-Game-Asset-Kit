# Build a different prop

Start with a rigid manufactured object. The Relay driver encodes one product. Use this playbook with the neutral utilities for a new design. Keep one revision per directory with an input brief, source scripts, renders, measurements and a decision.

## Record a build contract

| Decision | Required evidence |
| --- | --- |
| Scale and function | Labelled reference views, at least one known dimension, pivot, front and up. Mark every estimate. Record source and permission for any shared image. |
| Manufacturing | A section through each opening and contact. List the parts that meet, their thicknesses, stops, gaskets, fasteners and clearance in mm. |
| Use | Name the person handling it, repeated action, direction, material affected and a sheltered control patch. |
| Viewing conditions | Closest camera distance, target screen width, colour management, neutral and raking light, target runtime and scene load. |
| Limits | Per-level triangles, split vertices, materials, texture edge, GPU memory, transfer bytes, visible copies, mean FPS and tail frame times. Set limits before judging a candidate. |

## Work in order

1. **Build construction lines.** Draw front, side and top profiles in real units. Give every component a functional name. Use one set of dimensions for matching holes, gasket seats and inserts. Decide which parts come off, in which direction, and whether a driver can reach the fasteners.
2. **Approve a clay model.** Inspect paired orthographic views and a grazing perspective. Cut true openings in every intervening plate. For a fan, trace a straight sample through the bore with the rotor removed, then check blade radius and axial travel. For a control, check the opening, seat and travel separately. Inspect cross-sections where guards, seals and rims meet. Intentional buried attachments must end before a visible surface. Look for slivers, duplicate skins, black seams that change with distance, unsupported covers and edges disappearing into neighbours. Reject a failed fit before painting. See `tools/fit.py` for specific examples that need new coordinates for each design.
3. **Lock the shape.** Save a packed editable high master. Hash positions, indices, transforms, split normals and stencil coordinates. Reject a material revision that moves them. Keep a separate version when a change to the design is intentional.
4. **Author the finish.** Set base colour in the correct colour space. Route roughness, metalness and normals through data inputs. Choose millimetre scales for grain and machining. Place deposits in sheltered transitions and polish on contact crests. Give scratches direction, a start and a stop. Compare a used area with its sheltered neighbour. Avoid printing light, highlights or shadows into the colour map. Check artwork orientation and tiny legends before baking.
5. **Review before reducing.** Keep the scene free of cameras and lights. On a copy of `tools/studio.py` fit the cameras and lights to the new prop, then freeze them across revisions. Use `blender --background --factory-startup --disable-autoexec --python-exit-code 7 --python tools/studio.py -- source.blend stills 32 1700 Hero Controls Handle Front Side Rear Grazing` for Relay-scale framing. Open the original renders. Name the weakest feature and its cause. Require separate visual approval. The pixel boxes in `tools/compare.py` apply to Relay. Re-register the framing and regions before scoring a new product.
6. **Build each game mesh.** Keep the silhouette, through gaps and large shadow steps at the intended distance. Remove invisible interiors and repeated material slots. Lock triangulation before normal transfer. Split UVs at every hard normal break. Use unique islands, common physical density within each texture sheet and padding adequate for the smallest retained mip. Use MikkTSpace for bake and export. Measure the delivered GLB after importing it into an empty scene.
7. **Measure the result.** Compare source and game renders at the promised sizes. Include every view likely to hide a defect in the hero shot. Inspect under movement. Retain worst examples along with the numbers. Record model, effort, kit revision and outside help. Separate an art pass from a runtime pass.

## Reusable checks

For a closed, identity-transform, single-mesh GLB with embedded textures, run from the kit root. Adjust density and padding to the approved contract. The example assumes 1,024 colour texels per metre. A narrow desktop viewport still runs on the desktop GPU.

```powershell
python tools/surface_audit.py item.glb --out audit.json --require-closed --px-per-m 1024 --density-tolerance 0.05 --gutter-px 8 --border-px 4 --strict
python tools/runtime_probe.py item.glb --browser $env:RELAY_BROWSER --deps . --out single --seconds 30 --count 1
python tools/runtime_probe.py item.glb --browser $env:RELAY_BROWSER --deps . --out crowd --seconds 30 --count 40
```

If a check fails, repair the first broken step. Fix misalignment in the camera or dimensions, missing contact in the seat profile, overlapping UVs in the unwrap, and normal seams in the triangulation or tangent basis. If the master passes and the game prop fails, inspect the cage, nearest hits, mip bleed and simplification. If timing fails, report the exact run and isolate the cause before changing art.

## Turn the product into a guided exercise

Extract repeated construction and measurement into tested functions. Give the next artist the intent, reference views, dimensions, units, permitted tolerances, function signatures and rejection examples. Withhold the finished source and generated asset. Have a fresh session use only those inputs. Preserve its first output, then change a single category of guidance per revision. A successful repeat establishes evidence for that product family only.
