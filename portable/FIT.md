# Inspect a rigid assembly

## Drawing inspection card

For a sloped control use a vector pointing **towards** the observer. For example `"from": [-0.32,-1,0.37]` matches the standard studio Hero direction. The checker normalizes it. Use the frontal or rear axis separately for features intended to read straight on.

Use `portable/accept.py` for a numerical check against an independent drawing. It combines part envelopes, paired dimensions, front or back visibility and the optional connected-assembly requirement. [The fixture](../tests/fixture_contract.json) shows the JSON format. Keep each card outside the generator. Check the script and model version before comparing results.

```powershell
$common = @('--background','--factory-startup','--disable-autoexec','--python-exit-code','1','--python')
& $env:BLENDER_EXE @common portable/accept.py -- job/Master.blend job/Contract.json job/Acceptance.json
```

- Use `pairs` for adjacent seats and opposed contacts. Select the axis of motion. A coaxial offset test compares the centres across both remaining axes. Avoid this test when the design intentionally offsets those centres.
- Add `"no_self_crossing": ["Frame", "Grip"]` for parts which must have uninterrupted solid skins. It counts overlapping triangle pairs with no shared vertex in each named part. A narrow crease can still pass. Check inner radii under a long highlight and use a tangent bend for constant-radius turns. For each grip test the patterned material itself from the operating side. Name and test every adjoining axial interval, including the end cap.
- Use `bounds` for critical silhouettes. The supported names are xmin, xmax, ymin, ymax, zmin and zmax. Each interval is in millimetres. Choose the approved bounds independently.
- In `views`, identify a part or list of parts, the signed direction where the observer stands and a minimum visible fraction. The checker subdivides large projected triangles into equal-area samples and traces a ray through each sample. This prevents a single letter from making half a plate appear hidden numerically. In the hidden-label test, the front name measured 100% visible and both back inscriptions measured 0%. The report identifies what was in front. For visibility alone, use `portable/sight.py` with the same three arguments.
- A nonzero exit stops the job. Inspect the report and keep the proposed thresholds fixed. An invalid name requires a mapping correction. A numerical failure writes the failed measurements and exits 3. Use a fresh report path for the next check. Numerical corrections count as preflight iterations. Post-render art changes count as another proposal.

The card estimates visibility from the selected axes. It cannot judge contrast, scale legibility, watertightness or the full travel of a mechanical device. Always inspect the actual proof and exported meshes.

## Mesh inventory

For a single assembled instrument add `--single-assembly` as well as `--strict`. Exit 3 preserves the report when the groups are disconnected or a declared pair fails. A moving assembly with genuine clearances may need separate groups. Inspect every group and explain the intended free space. In either case verify that the scale faces the camera and the frame clears the controls.

Start with the assembled master. Save the intended frame and view layer, hide the studio and realise instances. Match viewport and render modifier settings. The probe reads the evaluated mesh, curve, surface and text geometry visible in both viewport and render, including visible master-only details. It never saves the blend.

Run this inventory from the kit root in PowerShell with Blender 5.3.1. Choose a fresh JSON path for each run.

```powershell
$probe = @('--background','--factory-startup','--disable-autoexec','--python-exit-code','1','--python','portable/fit_probe.py','--')
& $env:BLENDER_EXE @probe job/Master.blend job/Inventory.json
if ($LASTEXITCODE) { throw "Inventory failed" }
$inventory = Get-Content -Raw job/Inventory.json | ConvertFrom-Json
$inventory.components | Format-Table name,type,triangles,extent_mm,boundary_edges,bad_faces
$inventory.proximity.isolated
```

Read `assembly` for overall dimensions and `components` for each exact object name, world X/Y/Z limits and size in millimetres. With units disabled one Blender unit means one metre. The triangle total includes degenerate triangles. Loose points do not enlarge bounds when faces exist.

## Define a fit check

Choose tolerances for the actual design. For example, save this separate `job/Pairs.json` when a seat and a pair of bolt heads need a common centre in X and Y. Replace the selectors with names from the inventory. A final `*` matches a case-sensitive prefix. Each selector must match at least one surface and the two groups must be disjoint.

```json
{
  "pairs": [
    {
      "name": "Bolt group above seat",
      "a": "Seat",
      "b": ["Bolt.*"],
      "axis": "Z",
      "gap_mm": [-0.05, 0.12],
      "max_offset_mm": 0.2
    }
  ]
}
```

```powershell
& $env:BLENDER_EXE @probe job/Master.blend job/Fit.json --pairs job/Pairs.json --strict
if ($LASTEXITCODE -eq 3) { throw "Inspect failed pairs in job/Fit.json" }
if ($LASTEXITCODE) { throw "Probe failed" }
```

Use X, Y or Z with an optional sign. Order A then B along that direction. On +Z, the signed gap is B's lowest Z minus A's highest Z. On −Z, it is A's lowest Z minus B's highest Z. A negative value indicates overlapping projections. The perpendicular offset is the distance between the two bounding-box centres after ignoring the requested axis. A group uses its full combined bounds. Add individual tests when one outlying bolt could be hidden by a group measurement. Both tolerances are optional. An omitted tolerance records the measurement without judging it.

The report lists pair errors and `failed_pairs`. With `--strict`, a failed pair, malformed selector or unmatched name returns exit 3 after writing the report. Topology warnings and disconnected groups always need visual review. They do not trigger this exit code.

## Read the independent surface checks

- `proximity.groups` lists objects connected by a chain of surfaces within 0.12 mm. Check each separate group and every object listed in `isolated`. A label can float, a moving part can have intentional clearance, and two touching parts can float together.
- Each `witness_mm` records one qualifying vertex-to-triangle distance, triangle intersection or edge-to-edge distance. It may exceed the true minimum. A contact can include penetration. A fully buried insert can have no nearby surface. Each Blender object counts as one part, including disconnected shells inside it.
- `boundary_edges` have one incident face. Open lettering can be intentional. `bad_faces` counts faces containing a triangle of area at most 1e-10 mm² or touching an edge used by over two faces or by two faces in the same direction. `bad_face_examples` contains up to twelve zero-based evaluated face indices. Inspect original and evaluated geometry separately when modifiers change indexing.
- Bounding gaps, surface contact and clean edge counts cannot establish a working joint. Inspect sections for penetration, retention, recess depth, running clearance, travel and tool access before approving the assembly.
