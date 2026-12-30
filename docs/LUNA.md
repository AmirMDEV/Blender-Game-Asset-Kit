# A micrometer from an empty scene

**GPT-6 Luna · medium · Blender 5.3.1.** For this test I chose a mechanical outside micrometer. A 12 mm gap, engraved scale, tangent bends and two different grips make a wrong assembly easy to spot. The product, Morrow No. 7, is fictional. Its proportions take cues from a [metric micrometer catalogue](https://www.itm.com/pdfs/cache/www.itm.com/103-137/datasheet/103-137-datasheet.pdf). The station dimensions are design estimates. This is a static game prop.

[Open the comparison locally](Luna.html) for paired zoom, or compare the [first proposal](luna/First.png) and [final proposal](luna/Final.png) here.

![Final artist's first build](luna/Final.png)

**The final artist used one build and one studio proof.** The [recipe](../samples/morrow/issue.py) produced a 27,392-triangle master from an empty scene. The supervisor made no geometry, shader or visual edits to that proposal. The [inspection](luna/IssueCheck.json) found one connected group, 13 passing fit checks and 21 passing visibility checks. The weakest visible fraction was 91.94%. Four specified parts passed the triangle crossing test. The gap measured 12.00000 mm. The [proof receipt](luna/IssueProof.json) binds that master to five views and the fixed card.

Compare the [operator side](luna/Front.png), [reverse](luna/Reverse.png), [graduations](luna/Detail.png) and [unpainted shape](luna/Clay.png). The contact faces line up. The engraved sleeve and diamond pattern catch different highlights. The upper joints remain distinct, and small chips now appear on the upright and bridge. The rear badge and cap initial sit on their intended faces. At hero size the moving scale has lower contrast than the printed ID, and handling marks remain less varied than [Relay Field](RESULTS.md). The joint silhouettes and metal response are credible for this object. Equal material richness across unrelated subjects is still unproven.

## What counted as one run

Each assignment went to a fresh Luna session. The supervisor supplied a brief, checked the outputs and changed the kit between assignments. Earlier artists could fix construction errors and inspect previews. Their final submission is distinct from the first scene they built. The last drawing required **one build invocation, no retries, no external correction and one five-view proof**. The artist wrote the script. The shared kit supplied manufacturing operations, measurements, lighting and rendering. No completed model or product recipe was an input to the artist. The study used file access instructions, without an isolation sandbox.

One correct build from a drawing demonstrates execution against a specification. Designing an arbitrary object from a short prompt remains a separate test. The drawing and the operations encode decisions learned from earlier failures.

| Assignment | What the reviewer saw | What changed next |
| --- | --- | --- |
| 1 · [Brief](luna/Brief.md) | The observed opening started at 9 mm. The final proposal corrected the distance but left multiple detached groups. | Build an assembly contact graph. Use shared studio lights and manufacturing tools. |
| 2 · [Tools](luna/Tools.png) | The opening measured 12 mm and the assembly connected. The bow covered the scale. | Define [a dimensioned section](luna/Section.md) with reserved intervals. |
| 3 · [Section](luna/Section.png) | The first proof improved the mechanism but inverted the reverse legend. | Wrap scale generation and rear printing in reusable functions. |
| 4 · [Detail](luna/Fourth.png) | Extra marks crossed the graduations. Rear text was hidden. | Give each scale one owner and trace visibility from the operator side and reverse. |
| 5 · [Control](luna/Fifth.png) | The lock was completely obscured despite the correct fit. | Use a [separate inspection card](luna/Contract.json) and named control surfaces. |
| 6 · [Card](luna/Sixth.png) | A missing bearing took two preflight revisions. The first full proof passed the original card but a cylinder hid the ratchet texture. [All 4,224 verification rays](luna/CardRecheck.json) hit the housing. | Split the whole shaft into consecutive solids. Test the patterned part. Give inside bends a controlled radius. |
| 7 · [Drawing](luna/Drawing.json) | One build and five views. A correct scale, smoother bend and both knurls. Wear looked too clean and a tiny mark stood edge-on at the end. | Add end-face lettering and a surface projection check for wear. |
| 8 · [Mounting checks](luna/Surface.md) | The new projection check stopped the first build before rendering. The first wear centre missed the surface by 1.147 mm. | Select a position along a real mesh edge, with the same 0.5 mm tolerance. |
| 9 · [Edge locations](luna/SurfaceC.md) | The artist appended punctuation to the command. The supervisor replayed the unchanged script. Its cylindrical reverse pad [hid the flat lettering](luna/RearCheck.json). | Present the command on its own line and make backing and reverse legend in one operation. |
| 10 · [Rear plate](luna/SurfaceD.md) | One build and five proof images. The visible cap, scales, rear legend and contact marks passed review. | Keep the actual submission intact and test distance variants separately. |

The original card called the housing “Ratchet”. The later [recheck](luna/Recheck.json) asks separately about the patterned insert. That recheck is retrospective. Likewise a compressed highlight in trial 6 looked wrong but no non-neighbour frame triangles crossed. The continuous bend fixes the silhouette.

The inputs to the last artist were the brief, section, inspection, finishing, Surface C, Surface D and [Issue B card](luna/IssueB.json), plus the kit's general tools. The [consolidated assignment](luna/Assignment.md) packages those directions for reuse. The condensed wording has not been independently benchmarked.

### Agent usage

The [recorded session counters](luna/tokens.json) show 23,017 generated tokens and 82,172 uncached input tokens on the initial brief. The final artist used 6,691 generated and 31,008 uncached input tokens. That is 70.9% less generated text in these two sessions. The later artist had a tighter drawing and more tools. This comparison excludes supervisor work, kit development and prior attempts. It measures neither total project savings nor a repeatable cost ratio. The counters follow the rows above in order under `first`, `repeat`, `section`, `final`, `proof`, `card`, `drawing`, `surface`, `rail` and `artist`. One additional session, `issue`, did no authoring and is excluded from the trial count.

## Final game transfer

The [near GLB](luna/Near.png) preserves the two knurls, badge text and visible surface traces. Its sleeve looks rougher than the [studio master](luna/Studio.png). The [middle](luna/Middle.png) and [far](luna/Far.png) versions lose the reading, while both retain the expensive grip silhouette. The first far export reverted to 19,900 triangles after the aggressive collapse shifted a part boundary. That exceeded the middle level by 488 triangles. The corrected exporter reapplies the part tags to the already simplified middle mesh. This preserves the reading surfaces and all structural intervals.

| Level | Triangles | GPU vertices | GLB bytes |
| --- | ---: | ---: | ---: |
| Near | 27,392 | 55,195 | 8,114,464 |
| Middle | 19,412 | 39,819 | 7,328,536 |
| Far | 18,848 | 39,041 | 7,287,808 |

Each 2048 atlas has an area-weighted median density of 10,367 texels per metre. The central 90% of the surface area falls between 10,141 and 10,397 texels per metre. The three levels show zero overlapping UV triangle pairs and no hard edges missing a UV split. Review flags remain for thin triangles, faces without a texel centre, flat-surface vertex splits and near-level normal changes. These assets remain demonstration builds.

The [measured delivery](luna/IssueDelivery.json) records no glTF validator errors or warnings and no blocking surface errors. **The 60 FPS target was missed in all five runs.** Each ran for at least 30 seconds after warm-up using Brave WebGL2 on a laptop RTX 3070. The 95th percentile frame interval was 18.1 ms in all five. Similar timing from one near prop to forty far props suggests checking host frame pacing before attributing this to geometry. No hardware phone test was requested.

| Scene | Mean FPS |
| --- | ---: |
| One near, 1280 × 720 | 57.05 |
| Forty near | 56.92 |
| Forty middle | 57.00 |
| Forty far | 56.89 |
| Forty middle, 1266 × 585 desktop viewport | 57.00 |

The [private attachment](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/releases/tag/v1.2.0) holds both editable masters and six game files. Inside `Morrow-No7.zip`, use `Final` for trial 10 and `Drawing` for trial 7.

## Trial 7 review

[The artist's recipe](../samples/morrow/build.py) and [inspection record](luna/Acceptance.json) correspond to [the seventh submission](luna/Proposal.json). One assembly group, 13 pair tests, 20 sight checks and four self-crossing checks passed. The face gap measured 12.00000 mm. At 0.5 mm pitch this is 24 whole turns with zero residual. Fifty divisions per turn make one division 0.01 mm. Check [the seventh scale](luna/SeventhDetail.png).

| Criterion | Against the Relay 04.2 Field standard |
| --- | --- |
| Shape and assembly | Continuous forged section, open throat and genuine machined controls. The interfaces at the bearings still read as separate manufactured parts. |
| Materials and lettering | Satin grain, bright lapped faces and blackened knurls separate in the close-up. Both ID plates read. The cap mark is incorrectly oriented. |
| Wear | Below Relay's standard. The first wear location lies outside the forging. The large enamel areas read closer to a new product. |
| Game transfer | The [near GLB](luna/SeventhNear.png) retains the reading. [Middle](luna/SeventhMiddle.png) and [far](luna/SeventhFar.png) remove the scale and plate type while retaining both grips. Consider these inspection versions. |

## Measured game delivery for trial 7

[Delivery record](luna/Delivery.json) · [Model usage](luna/tokens.json)

| Level | Triangles | GPU vertices | Median texels/m | 40 instances, mean FPS |
| --- | ---: | ---: | ---: | ---: |
| Near | 29,068 | 56,278 | 9,946 | 56.97 |
| Middle | 22,220 | 41,397 | 9,946 | 57.00 |
| Far | 21,420 | 40,279 | 9,946 | 56.75 |

The one-object run and narrow desktop window each measured 56.92 FPS. Each capture ran for at least 30 seconds after warm-up in Brave, WebGL2 on a laptop RTX 3070. All five missed 60 FPS. Similar timing at vastly different loads leaves the cause unresolved. These figures establish no mobile device or game engine result.

All three GLBs had zero glTF validation errors or warnings, positive-area UV overlaps and missing hard-edge UV cuts. The UV review still flags narrow faces with no texel centre, thin triangles and face splits on flat surfaces. The near mesh also has flat-surface normal breaks. Requested simplification fell back to the tagged geometry after UV distortion in the middle level and a part boundary movement over 1% in the far level. The triangle budget remains high for distant props.

## Repeat the study

For a new artist on this same task, run `python exercise.py morrow ../morrow-artist` and give them only the generated folder. Its `Brief.md`, `Drawing.json` and skills are sufficient to start. Run `python playbook.py check` inside that folder. The `Inputs.json` manifest records precisely what was handed over.

1. Install the [kit dependencies](../README.md). Set `BLENDER_EXE` to the Blender executable. Use Blender in background mode. No live MCP session is required.
2. Create a handoff with `python exercise.py unfamiliar ../artist-kit`. Give the artist only that directory, the brief, section, [inspection instructions](luna/Inspection.md), [finishing notes](luna/Finishing.md) and independent drawing. Keep this report, examples and completed renders outside the handoff. For an unfamiliar product, replace all product-specific dimensions and legibility targets before the artist starts.
3. The artist writes a single trusted Python recipe and calls `portable/proof.py` once. Keep the named folder even on failure. Open all five outputs. Ask a separate reviewer to check proportions, mechanics, joints, material response and visible use.
4. To replay the example directly in a **full checkout**, use the commands below with fresh output paths. The replay is an implementation test. It gives the script to the runner, so it cannot establish independent authorship.

```powershell
python portable/proof.py samples/morrow/issue.py docs/luna/IssueB.json ../proposal --detail-mm 55 0 32 36
# Once the master has been reviewed
python portable/deliver.py ../proposal/Master.blend ../delivery --size 2048 --ratios .68 .4 --samples 8 --width 1440 --profile
```

Review the [fit limits](../portable/FIT.md) and [export caveats](../portable/EXPORT.md). The recordings use hashes of the original local files. Images in this page have identical decoded pixels with metadata removed. Private attachments strip local paths from the editable copy, include both digests and rerun the card on the cleaned file. Blender sessions can produce different file hashes on a rebuild.
