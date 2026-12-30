---
name: prop-surface-review
description: Use when critiquing a Blender game prop or investigating clipping, baked seams, wear patterns, UV shading or material realism against its master.
---

For a turned control or forged rail, [place wear and text on a real face](../../../docs/INSTRUMENT.md#place-wear-and-text-on-a-real-face). Locate the actual contact, check the nearest surface and prove the mask is visible. Inspect cap lettering along its face normal and edge-on.

# Review Prop Surfaces

For a target-only run use [the independent critic procedure](../../../portable/AUTONOMY.md). Inspect [rainfall and wear](../../../portable/RUNOFF.md), degree of protection, and whether every abrasion sample lands. Compare a hero view with the same view at each game level. Check rejected details at full resolution before directing rework.

For paired jobs inspect the geometry hash, [process and edge reports](../../../portable/FOUNDRY.md) and camera-matched clean and weathered renders. Reject repeated round chips, mirrored stains, dirt without a water or hand path and untouched contact hardware. Compare letter curves at full size, then inspect the real lower levels. An image difference alone cannot pass wear.

Read [contact placement](../../../portable/DETAIL.md#locate-use-on-actual-surfaces). Compare the contact events in the saved inspection with both sides of the product. A projection onto a single mesh may land underneath another part. Confirm the exposed substrate, roughness and visible cause for each event. Inspect every transfer at grazing and frontal angles. Compare identical triangles with normal shading off and on. Then compare the original and reduced wireframes to see what geometry changed. Reject missing parallax, closed openings, broken highlights and lost contacts.

For a critique, inspect without modifying files. For a repair, retain the original view, material settings and mesh, then change only the first stage that fails. Keep camera, resolution, light rig and colour transform fixed.

For used equipment, compare [matched contact regions](../../../portable/WEAR.md) against the clean material and a protected patch at the intended viewing size. A shader graph alone cannot show whether anyone will see the wear. Compare one unrelated product for repeated construction cues. For acceptance follow [independent grading](../../../portable/GRADE.md) on the actual images. Name the worst counterexample even when passing.

| Observation | Isolate it | Repair when requested |
| --- | --- | --- |
| A bright scratch or abrupt dirt stripe | Compare flat base colour with roughness and normal disabled | Follow actual contact direction. Vary abrasion by pressure, end it before protected areas and remove accidental isolated marks. |
| A highlight steps across a curved guard | Compare clay, wireframe and reimport under a moving strip light | Support the silhouette through its radius changes, split UVs at hard edges and inspect cage hits and tangent handedness after triangulation. |
| Brushed metal reads like stripes | Turn the product and inspect a close crop plus one mip down | Orient the fine grain along forming or turning direction. Use wider roughness variation for the satin response. Filter noise above texture resolution. |
| A cutout looks painted or a screw vanishes | Inspect the side, reverse and section. Trace through slot centres and adjacent solid strips | Align openings across the shell. Add backing, seat the hardware and preserve the negative space in the near mesh. |
| Wear reads as random dirt | Compare high-contact and sheltered patches of the same material | Separate pigment change, polish, soil and physical cuts. Put dirt in recesses and polish on handled crests. |

For every finding name the view, part, visible symptom and confirming test. Explicitly distinguish an untested cause. Check readable legends at intended size, specular width and edge continuity. Report acceptance or rejection with the worst surviving fault. [Relay examples](../../../docs/RESULTS.md) show why similarity alone can hide assembly errors.
