# From reference to a playable prop

Start in the repository root. Pick the job before opening the detailed guides. Any agent can read the linked skills as Markdown. Codex can discover the same files in `.agents/skills` in this checkout. The kit runs locally without an AI service or Blender MCP.

| Job | First action | Finish line |
| --- | --- | --- |
| Make an unfamiliar rigid prop | [Prop build](.agents/skills/prop-build/SKILL.md) · `python playbook.py new work/tool --name "Workshop tool"` | A measured design, editable master, game versions and an honest decision |
| Reproduce Relay | [Relay order](.agents/skills/relay-order/SKILL.md) · [installation](README.md#install) | Generated master, actual review, measured exports |
| Investigate a seam, material or fit defect | [Surface review](.agents/skills/prop-surface-review/SKILL.md) | Counterexample and corrected views under identical conditions |
| Judge a game export | [Delivery check](.agents/skills/prop-delivery/SKILL.md) | Measured shape, UVs, shading, file size and timing for the actual files |

## One assignment, one record

Use a new directory per attempt. `Brief.md` holds the reference, measurements and acceptance criteria. Preserve the first full render, the exact source and the exported files. For a repeat order, preserve `Settings.json` and the build receipts. Keep the production scripts separate from any benchmark answer.

1. **Agree the object.** Identify the purpose, closest camera, target engine, units and screen size. Record where each fact came from. For unknowns, write the estimate next to the feature it affects. Set performance and image criteria before judging the result.
2. **Prove it works visually.** Block the silhouette in orthographic views. Construct the load path, stops, seams, openings and fastener seats. Cut a section through the most doubtful joint. Test clearances on the evaluated mesh. Review the silhouette, a grazing angle and the least flattering side. Freeze the shape before surface work.
3. **Explain each surface.** Pick a manufacturing process, finish and handling action per visible material. Compare exposed and protected areas side by side. Check a clean version, then introduce wear in stages. Keep roughness, colour and bump independently inspectable.
4. **Review the master.** Use [the defect checklist](.agents/skills/prop-surface-review/SKILL.md). Record one observed strength, the worst remaining defect, reviewer and decision. Respect the requested scope. For a game delivery with an art gate, obtain genuine independent approval before conversion. A rejected first attempt stays in the record.
5. **Deliver and check.** Reopen every export in an empty scene. Match the cameras and compare the model at each intended display size. Inspect the UV and tangent reports and test actual frame pacing. Report art, export and performance outcomes separately. A timing failure stays visible even if a host control shows the same problem.

## First-run test

Use a fresh session, a clean destination and one fixed brief. Supply the skills and references, withhold completed assets and product-specific generators. Record the model and settings. Self-checks during construction are allowed. Once the first complete proposal is submitted, freeze it before any external feedback. Record revisions separately. A supervisor may inspect, measure and relay a real approval. Supplying a fix, changing thresholds or replacing the model ends the unassisted attempt.

For different products, compare craft against [the Relay example](docs/RESULTS.md) at similar screen sizes. Score silhouette and function, plausible joints, material response, typography and wear, and export fidelity. Describe evidence for each. Pixel scores apply only to a matched design and camera. A single success demonstrates that case. Keep the failed cases too.

## Keep agent context short

Use `python playbook.py check` to check the local skill set. For an existing Relay project run `python playbook.py status PATH_TO_BUILD` to locate the next step without reading all logs. The status command checks saved file hashes. Run `python kit.py verify PATH_TO_BUILD --release` for the final decision. For artist comparisons preserve the first output, total generated tokens, uncached input, tool version and outside help. See [the recorded trials](docs/MEASUREMENTS.md).

## Restore

Clone the private repository or extract its source ZIP. Run `python playbook.py check` with stock Python, then use [the dependency list](README.md#install) for the tools you need. The version tags preserve earlier workflows. Release attachments hold the large example files separately. Compare each downloaded archive against the release checksums before opening it. Keep projects outside the checkout or under the ignored `work/` directory.
