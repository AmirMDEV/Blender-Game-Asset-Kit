# From reference to a playable prop

For a Luna-only production run at the power-station standard, follow [the consecutive trial protocol](portable/STREAK.md). Preserve the requested subject. Relay is the quality reference only. Never transfer its silhouette, controls, colour scheme or surface motifs to an unrelated object. Route artist, studio and final critic work to separate Luna contexts. The controller may change and verify the shared manufacturing tools.

**Given only a prop name, start [target-only production](portable/AUTONOMY.md).** The artist finds the references, chooses the design, records its decisions and triggers local production. Use a fresh Luna critic to inspect actual game files. Preserve rejected work and add one checked rule before the next assignment.

Start in the repository root. Pick the job before opening the detailed guides. Any agent can read the linked skills as Markdown. Codex can discover the same files in `.agents/skills` in this checkout. The kit runs locally without an AI service or Blender MCP.

| Job | First action | Finish line |
| --- | --- | --- |
| Make an unfamiliar rigid prop | [Prop build](.agents/skills/prop-build/SKILL.md) · `python playbook.py new work/tool --name "Workshop tool"` | A measured design, editable master, game versions and an honest decision |
| Reproduce Relay | [Relay order](.agents/skills/relay-order/SKILL.md) · [installation](README.md#install) | Generated master, actual review, measured exports |
| Investigate a seam, material or fit defect | [Surface review](.agents/skills/prop-surface-review/SKILL.md) | Counterexample and corrected views under identical conditions |
| Judge a game export | [Delivery check](.agents/skills/prop-delivery/SKILL.md) | Measured shape, UVs, shading, file size and timing for the actual files |

## One assignment, one record

For a sheet-metal housing start with the [assembly plan](portable/PLAN.md). The coordinator supplies measured section limits and identifies fixed centres. The artist chooses parts, pigment, local wear and treatment decisions. Compile the data once. Retain the original input hashes and every failed first submission. A replay with revised tools counts separately.

Use the [production card and receipt](portable/RECEIPT.md) to keep setup, required parts, switch distances, print transfers, comparisons and timing consistent. Never score your own submission. Reject uniform wear stamps, unreadable type, implausible joints and visible bake damage even if every mechanical test passes.

Evaluate the entire asset for [surface transfers](portable/EXPORT.md#screen-every-mesh). Keep the editable geometry. Preserve silhouettes, holes, parallax, contact and motion. Try [automatic curved receivers](portable/EXPORT.md#automatic-curved-receivers) on eligible solids. Inspect every changed part, including its outline at the largest intended width. Compare wireframes under the same light and camera. Record what stayed in geometry and why.

For a measured section use [form and manufacture](portable/FORM.md) to compile references into the actual boundary, compare three projected silhouettes to unrelated products and apply [process-specific finishes](portable/FOUNDRY.md). Use `portable/proof.py` with `--paired` for one submission with a clean replay. Use `portable/deliver.py` with `--adaptive MID FAR --decals auto` for distance-specific print transfer.

Before reusing a recipe, compare the last unrelated product with this brief. Sketch the load path, operating gesture, openings and characteristic section in grey. Keep features supported by the new references. If the same frame, knob and plaque could switch products unchanged, redesign those interfaces first. A fixed drawing can force repetition. Record that constraint and preserve the drawing in benchmark runs.

For handled equipment issue clean and worn renders from the same camera. Record the contact, damaged layer, exposed material and a nearby sheltered control. [Measure local changes](portable/WEAR.md) at viewing size. Let a separate reviewer judge both the master and reimport with the [independent scorecard](portable/GRADE.md). Send only the review subfolder. Any blocker or score below three reopens that stage. Preserve the failed pack and repeat with fresh files.

For eligible rigid parts, choose [adaptive geometry](portable/ADAPTIVE.md) from the largest screen span at each switch. Name every identity or functional feature that must survive with `--require-parts`. Add `--protect-parts` for exact geometry. Confirm the visual result at both transitions. For a speculative export made during review, withhold acceptance until the separate review passes.

Before writing the mesh, follow [the detail decision guide](portable/DETAIL.md). The artist chooses where to retain geometry, transfer normals and use material channels. Include named comparison cases in the drawing under `decide`, a `middlePx` target, and `protected` for parts whose function requires exact geometry. Save `Choices.json` before the build. Keep the decision record with the proof, then supply `--proposal PATH/Proposal.json` at delivery. Inspect contact-driven wear and transferred highlights on the reimport.

For new hard-surface products, start with [manufacturing operations and the standard studio](portable/CRAFT.md). Read [instrument layout](docs/INSTRUMENT.md) for graduated controls. Use [mesh measurements](portable/FIT.md) for actual gaps and attachment, then [generic game delivery](portable/EXPORT.md) after the master passes. Each tool works independently. The Relay driver remains specific to that design.

Use a new directory per attempt. `Brief.md` holds the reference, measurements and acceptance criteria. Preserve the first full render, the exact source and the exported files. For a repeat order, preserve `Settings.json` and the build receipts. Keep the production scripts separate from any benchmark answer.

1. **Agree the object.** Identify the purpose, closest camera, target engine, units and screen size. Record where each fact came from. For unknowns, write the estimate next to the feature it affects. Set performance and image criteria before judging the result.
2. **Prove it works visually.** Block the silhouette in orthographic views. Construct the load path, stops, seams, openings and fastener seats. Cut a section through the most doubtful joint. Test clearances on the evaluated mesh. Review the silhouette, a grazing angle and the least flattering side. Freeze the shape before surface work.
3. **Explain each surface.** Pick a manufacturing process, finish and handling action per visible material. Compare exposed and protected areas side by side. Check a clean version, then introduce wear in stages. Keep roughness, colour and bump independently inspectable.
4. **Review the master.** Use [the defect checklist](.agents/skills/prop-surface-review/SKILL.md). Record one observed strength, the worst remaining defect, reviewer and decision. Respect the requested scope. For a game delivery with an art gate, obtain genuine independent approval before conversion. A rejected first attempt stays in the record.
5. **Deliver and check.** Reopen every export in an empty scene. Match the cameras and compare the model at each intended display size. Inspect the UV and tangent reports and test actual frame pacing. Report art, export and performance outcomes separately. A timing failure stays visible even if a host control shows the same problem.

## First-run test

Use `python exercise.py vesper ../artist` for the microphone study. Give a fresh artist only that folder and ask them to follow the brief and local playbook. Withhold all example meshes, recipes, other agents' files and treatment choices. Give each artist an independent copy. Run `python portable/score.py ../artist-A ../artist-B ../artist-C --out study.json` from the full kit after submission. Keep identical input hashes within a batch. A failed first proof stays in the denominator. Compare acceptance, visual quality and profiling independently.

For a strict first build issue one trusted recipe and run `python portable/proof.py artist/build.py Drawing.json proposal --detail-mm 0 0 0 30`. Set the last four values to the centre and width of a critical close-up in millimetres. The recipe receives the kit root as its last argument and must save `Master.blend` beside its own copy. The command reserves a new destination, runs the build, opens the saved file for inspection, and only then renders five views. A failed command counts as an attempt. Preserve its output. A passed command still requires art review.

Create an answer-free working copy with `python exercise.py unfamiliar ../artist-kit`. It keeps the shared operations and omits product recipes, completed designs, product renders and the Luna trial folder. Give the artist a separate brief, section and inspection card. Keep answer files and rejected products out of that directory. The working copy limits the supplied files. It provides no sandbox.

Prepare the inspection card before starting the artist. A reviewer should write the named dimensions, part visibility and tolerated gaps independently of the build script. [Run the card](portable/FIT.md#drawing-inspection-card) on the saved file before committing to a final proof. Fix any failing construction before rendering. Preserve every numerical report. Record the number of construction passes and full proof sets independently.

Use a fresh session, a clean destination and one fixed brief. Supply the skills and references, withhold completed assets and product-specific generators. Record the model and settings. Self-checks during construction are allowed. Once the first complete proposal is submitted, freeze it before any external feedback. Record revisions separately. A supervisor may inspect, measure and relay a real approval. Supplying a fix, changing thresholds or replacing the model ends the unassisted attempt.

For different products, compare craft against [the Relay example](docs/RESULTS.md) at similar screen sizes. Score silhouette and function, plausible joints, material response, typography and wear, and export fidelity. Describe evidence for each. Pixel scores apply only to a matched design and camera. A single success demonstrates that case. Keep the failed cases too.

## Keep agent context short

For a new product with a trusted single-file recipe the artist can run the whole proof sequence in one command. Write the recipe to accept the kit root as its last argument and save `Master.blend` beside itself. Supply a new destination and the desired detail centre and width in millimetres.

```sh
python portable/proof.py build.py Contract.json work/proposal --detail-mm 55 0 32 36
```

The runner uses argument lists so paths with spaces stay intact. It copies the inputs, runs the generator from an empty scene, checks the evaluated drawing, renders one five-view set and stores its hashes in `Proposal.json`. A physical failure stops before the studio run. Supply the reviewer with the actual images. Keep the failed check and use another directory for a corrected build.

Use `python playbook.py check` to check the local skill set. For an existing Relay project run `python playbook.py status PATH_TO_BUILD` to locate the next step without reading all logs. The status command checks saved file hashes. Run `python kit.py verify PATH_TO_BUILD --release` for the final decision. For artist comparisons preserve the first output, total generated tokens, uncached input, tool version and outside help. See [the recorded trials](docs/MEASUREMENTS.md).

## Restore

Clone the private repository or extract its source ZIP. Run `python playbook.py check` with stock Python, then use [the dependency list](README.md#install) for the tools you need. The version tags preserve earlier workflows. Release attachments hold the large example files separately. Compare each downloaded archive against the release checksums before opening it. Keep projects outside the checkout or under the ignored `work/` directory.
