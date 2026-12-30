---
name: prop-delivery
description: Use when converting an approved Blender prop for games or checking its exported GLBs, texel density, shading and browser frame budget.
---

# Verify Prop Delivery

For [target-only production](../../../portable/AUTONOMY.md), check the actual per-level atlas dimensions, material transfer and [topology repair](../../../portable/REPAIR.md) reports. Keep master geometry and skipped changes inspectable. A performance result applies only to the actual measured scene.

When a production card is supplied, use the [three production commands](../../../portable/RECEIPT.md) from the coordinator checkout. For registered [decals and fasteners](../../../portable/DECALS.md), verify actual print transfers and inspect slots and ink in the reimported levels. Preserve unsupported geometry and report skipped details. Record mean frame rates separately from frame pacing.

Choose the maximum projected spans at each switch. For supported rigid sweeps use [adaptive delivery](../../../portable/ADAPTIVE.md) with `--adaptive 420 190` when those are the measured targets. Use `--require-parts` for identity marks and functional parts and `--protect-parts` for exact fits. Compare each switch at its intended size. Send actual reimports for [independent grading](../../../portable/GRADE.md) and run `python portable/grade.py check PACK --require-game` before approval.

Read [the artist’s treatment decisions](../../../portable/DETAIL.md). Use the frozen proposal, including `Choices.json`, for a new assignment. Delivery automatically reads an adjacent `Proposal.json` with a decision. Never direct the artist to a particular bake in the assignment prompt. Compare the actual GLB normals, surface checks, silhouette, visible highlights and triangle counts. Keep the closest view unchanged.

For unfamiliar rigid props with opaque Principled materials use [the generic export guide](../../../portable/EXPORT.md). Run `python portable/deliver.py job/Master.blend job/Delivery --ratios .70 .40 --profile` after review. Read `Delivery.json` and inspect `Review/`. Exit 3 preserves a failed export or timing check. The profile flag times the desktop browser. Omit it for visual diagnostics.

From the kit root identify the actual master, delivery files, scale, screen sizes and target runtime. For review only, preserve all inputs. Follow [the generic audit commands](../../../docs/NEW-PROP.md#reusable-checks) for supported rigid meshes. For Relay use `python inspect_delivery.py BUILD` and `python kit.py verify BUILD --release` after delivery.

1. Protect outlines, openings, moving parts and fit surfaces. Evaluate every other region for a [bake](../../../portable/EXPORT.md#screen-every-mesh). Try `--auto-curves` with the approved solid names and adaptive switch widths. Inspect `Curves/Receivers.json` and the reimported silhouette at each switch. If the shape fails, keep the original or supply a custom receiver. When normals are off, keep the relief geometry. Lock triangulation, match tangent frames and cut UVs at hard edges. Check scale, pivot, texel density, overlap, mip padding, seams and thin faces.
2. Reimport every GLB into an empty scene. Compare identical hero, grazing and side cameras against the master at intended sizes. Check clipping, missing print, seams, black normals, through holes and distinct LODs. Validate embedded textures and report triangle, primitive, material and byte counts. A lower triangle count alone cannot prove performance.
3. Profile the actual browser and file under the intended load. Record visible instances, viewport, mean FPS, p95 and worst frame time. Preserve every failed run. Run `python check_pacing.py` for an empty-page control if the host seems limited. Keep the target unchanged. Label a narrow desktop viewport as desktop.
4. Return separate outcomes for visual acceptance, surface checks, export integrity, and measured runtime. Attach the worst view and list untested platforms. [The measurement example](../../../docs/MEASUREMENTS.md) shows a real release block.
