---
name: prop-build
description: Use when building a new realistic rigid game prop from references in Blender with the Blender Game Asset Kit, including the first master and handoff for review.
---

Evaluate detail by projected size, cost and visible contribution. Plan normals for shallow relief, base colour for print, roughness for polish and metallic for substrate changes. Preserve functional gaps, contact, moving clearances and the outline. Try [automatic receivers](../../../portable/EXPORT.md#automatic-curved-receivers) on eligible curved solids. Preserve hand-made receivers. Record bake and protection decisions before submission. Honour normal-map opt-out.

# Build a Game Prop

For the [Sol Light route](../../../portable/STREAK.md), run separate GPT-6.2 Sol sessions at low effort for research and construction, finishing, optional preflight and independent final review. Keep the last role blind to the build. Follow the same rubric and preserve every rejection. Leave a frozen Luna run untouched. Never pool the two streaks. Record the actual model and effort for each role, then regenerate the contact sheets and role records with `portable/lineup.py`.

For a Luna-exclusive benchmark, use [the ordered production protocol](../../../portable/STREAK.md). An artist gets only a target and generic kit. Tell the Luna studio reviewer and independent final Luna critic the actual target name. Relay supplies the craft standard only. Never reject a subject for being a different type of product. Keep all results including rejections in declared order and add a reviewed lesson after every one.

If given a target alone, own the entire [target-only workflow](../../../portable/AUTONOMY.md). Start a fresh Luna artist with just the issued folder. It must find references itself. Run through export, use an independent Luna critic, record one reviewed improvement per job, and recheck corrections in new folders. Avoid providing a prepared drawing, answer, examples or source links on this route.

For constant-section sheet assemblies, use the [data plan](../../../portable/PLAN.md). Write the design and treatment decisions, then compile the recipe. The drawing determines which centres may move. Preserve the original plan and issued input list. Inspect all reported movements against function and access.

For reference-derived sections start with [form and manufacture](../../../portable/FORM.md). Use the supplied measurements, a different product's silhouettes, local contacts, a stable seed and a paired proof. Capture the reference deviations, coverage and clean control. Keep mark geometry for close inspection. Use the distance-specific transfer at delivery.

Before modelling, compare the unpainted silhouette against the last unrelated prop. Describe how forces travel through the assembly and the gesture that operates it. A repeated frame, knob and badge require evidence in the reference. Respect locked drawings and report conflicts.

For angled controls, add camera directions such as `"from": [-0.32,-1,0.37]` to the inspection card. Include a protected region and at least two different wear mechanisms. Capture [matched clean and worn views](../../../portable/WEAR.md). A separate reviewer receives the [visual review pack](../../../portable/GRADE.md). Preserve scores for rejected work.

Read [detail decisions and contact wear](../../../portable/DETAIL.md) before authoring. For any drawing with `decide` entries the artist writes `Choices.json` beside the recipe before building. Decide from the projected footprint, cost and function. The reviewer checks those decisions separately.

For an exact one-run test use `python portable/proof.py RECIPE.py CARD.json NEW_FOLDER --detail-mm X Y Z WIDTH` from the kit root. Use trusted local recipes only. Save `Master.blend` next to `__file__`. The last argument is the kit root. Inspect the first output before any edits. Keep failures. Count a second invocation as a retry. Require named sight checks on each exposed working surface, even a knurl inside a larger assembly. Inspect inside bends for compressed highlights.

If the brief includes a drawing or inspection card, keep its tolerances fixed and run [the inspection card](../../../portable/FIT.md#drawing-inspection-card) before rendering. Require visibility witnesses for the operator-facing marks and controls. Use the given names. A hidden control or inscription can pass a distance check. For a new design, record the intended surface and direction alongside each label.

For a measuring tool or graduated control, first read [calibrated instruments](../../../docs/INSTRUMENT.md) and apply the station schedule and sight-line checks. If a dimensioned drawing accompanies the brief, use it. Run a straight-on camera check for exposed moving parts, indexing and plate attachment.

**For precision tools or manufactured hardware, use [the manufacturing functions and matched studio](../../../portable/CRAFT.md) first.** Supply your own design, sections and finishes. The library handles smooth variable-section rails, lathed profiles, engraved scales, knurling, wrapped text, physical grain and metre conversion. Use the studio for the complete submission, including clay and detail. It controls light energy, exposure and framing at the measured size.

Use a layout with named faces and intervals. Declare a pair test for each specified gap and a seat test for each mechanical chain. Run the fit probe on the actual mesh before the final render. Identify and fix unsupported clusters, including loose markings. A stated measurement needs a mesh witness. A machine pass still needs a visual check. Look for a forged silhouette, smooth bends, axial alignment, a clear opening and a mechanically readable setting. Support the identification panel on solid material. Keep lettering inside the face margins.

Work from the kit root, three levels above this folder. Read [the new prop guide](../../../docs/NEW-PROP.md) and the user's brief. When you own a fresh job use `python playbook.py new FOLDER --name "Prop name"`. Preserve an existing work folder. Work in metres with explicit millimetre conversions. Keep a repeatable construction script.

1. Pick a measurable reference and a second view or diagram. Record source, known dimension, uncertain details, nearest camera and target size. Draw a section through the mechanism. Define each interface once. Derive both mating parts, markings and expected measurements from those parameters.
2. Build the hardest continuous form first. Sweep real sections along curves or loft changing profiles. Add shoulders, lips, relief cuts, recessed seats, parting lines and radiused edges at plausible scale. Reserve simple cylinders for actually turned parts. Give flat panels stable normals and curved surfaces continuous highlights.
3. Confirm the product can work. Measure clearance at the tightest position, support at mounting points and whether openings lead somewhere. Look from both sides. Distinguish seating from visible intersection. Check textureless silhouettes and a raking highlight. Retain the approved mesh before painting.
4. Use [surface review](../prop-surface-review/SKILL.md) for materials. Every label needs a purpose, physical support and correct reading direction. Aim for crisp lettering in the hero camera. Keep small features visible at the intended distance. Record what disappears by distance.
5. Save the editable packed master, construction source, measurements, hero, opposite side and close-up. Open the actual images before submitting. Report exactly which checks ran. Follow [delivery](../prop-delivery/SKILL.md) once approved. Preserve the first submission for a one-run trial.
