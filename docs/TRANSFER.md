# Vesper 9 · a blind transfer study

**The artist chose what to bake before building.** Six fresh GPT-6 Luna medium sessions received a desktop microphone assignment. They could use the supplied manufacturing tools, with no completed prop, texture set or previous solution in their folders. The supervisor specified the physical layout and screen spans. The artists wrote their own scripts, profiles, finish choices and reasons. This measures execution from a detailed drawing. It does not measure unaided design from a noun.

[Open the local viewer](Transfer.html) · [Read the decision rules](../portable/DETAIL.md) · [Inspect the drawing](study/Brief.md) · [See the browser controls](PACING.md)

![Vesper 9, first render from session E](study/E.png)

## What changed across the six sessions

The first group had the treatment guide and a single proof command. The second added an estimate table, a check on the artist's decision record before Blender, an explicit pivot schedule, two more alignment checks and handling for redundant zero-radius cap closures. No numerical tolerances were relaxed. One proof invocation meant one build, one inspection and one set of five views if the build passed. No artist got a supervisor correction during their attempt.

| Session | Middle-distance grip choice | First submission |
| --- | --- | --- |
| [A](study/A.png) | Normal | Passed. The brass grip and dark plaque separate well against the blue-green enamel. |
| B | Mesh | Failed. A left cap floated across a 1.8 mm gap. The grip was incorrectly treated as protected. |
| C | Normal | Failed before inspection. A cap profile included redundant zero-radius endpoints. |
| D | Normal | Failed. The foot-to-stem and liner-to-crown joins each overlapped by 0.2 mm. |
| [E](study/E.png) | Normal | Passed. The red finish, nickel ribs and rolled edge read clearly. Small pale letters lose contrast on the brass plate. |
| [F](study/F.png) | Normal | Passed. Strong silhouette and grille rhythm. The lettering is small and handling marks are subtle. |

[First group evidence](study/First.json) · [Second group evidence](study/Second.json) · [Session usage](study/Usage.json)

The revised group reached **3/3 correct final treatment plans** and **2/3 first builds**, compared with **2/3 plans** and **1/3 builds** before the changes. E revised its plan during the written preflight, before starting Blender. The recording counts the choices submitted to the build. These are small groups on one product. The number of completed renders also differs, so the token counters do not establish a cost saving. The copies and prompts restricted what was supplied. They were not operating system sandboxes.

### Repair kept outside the score

After D failed, the production book added `seatPlanes`. The same artist script and choices were replayed unchanged against the revised drawing. The builder set the first section of the stem to z=14 and the first section of the crown to z=180 before generating the surfaces. Both shifted +0.2 mm. Corrections beyond 0.25 mm stop construction. The original fit limits remained in force. The [new inspection](study/SeatReplay.json) and [replay render](study/D.png) are separate from D's failed submission. The shipping version includes that fix. It has not undergone another independent blind cohort.

## Geometry, normals and material channels

For E, a 0.18 mm peak-to-valley grip projects to roughly **0.402 pixels** at a 420 px span on a 188 mm body. The 2,716-triangle grip exceeds the 800-triangle threshold. The [artist's choices](../samples/vesper/E/Choices.json) select tangent relief at middle and far distances, retaining full geometry nearby. The other three choices keep the grille edge, load-bearing yoke and crown in geometry. The supervisor passed the proof into delivery without naming a grip.

The [material library](../portable/contact.py) projects each event onto an actual mesh face. It can deposit grime or dust, reveal steel or brass, polish an edge, change roughness from handling or add an abrasion. The grip, precision surfaces and acoustic liner should stay clear of arbitrary dirt. All three revised artists used chips, polishing and scuffs. They did not exercise all seven presets visually. Inspect E's [reverse](study/Reverse.png), [detail](study/Detail.png) and [clay](study/Clay.png). The wear is restrained. Uniform cloudiness in some finishes and fractional metal values on paint still warrant art review.

### Measured Morrow comparison

| Same saved master | Old triangles | New triangles | Reduction |
| --- | ---: | ---: | ---: |
| Near | 27,392 | 27,392 | 0% |
| Middle | 19,412 | 10,260 | 47.1% |
| Far | 18,848 | 9,696 | 48.6% |

| Geometric relief | Tangent normal |
| --- | --- |
| ![Original grip](study/source.png) | ![Reimported baked grip](study/baked.png) |

Identical camera, six samples and 48 mm detail field. The normal bake retains the changing highlight pattern. Magnification reveals softer facets and the loss of physical sawtooth edges, so the closest mesh stays intact. [Prior delivery](luna/IssueDelivery.json) · [New delivery](study/MorrowDelivery.json) · [GLB sampling](study/MorrowNormals.json). The projected grips use 188 triangles each. Across both grips and both distance levels all 10,752 wall samples contained non-flat, valid normals.

## Measured game delivery

Session E was the first successful revised build and the runtime test case. Its [delivery](study/EDelivery.json) and [GLB samples](study/ENormals.json) cover three different meshes. The near version uses 30,004 triangles, middle 23,652 and far 23,100. The middle and far tension grips use 188 triangles each. Three game variants from each of A, E and F passed glTF and surface error checks. No positive-area UV overlaps or missing hard-edge UV splits were detected. Thin triangles, split vertices on flat regions and faces without a texel centre still need review. A pass does not guarantee ideal smoothing or mip quality.

| Vesper E · desktop Brave WebGL2 | Mean FPS | Frame p95, ms | GPU p95, ms |
| --- | ---: | ---: | ---: |
| One near | 60.00 | 16.8 | 1.862 |
| Forty near | 60.00 | 16.8 | 5.914 |
| Forty middle | 60.00 | 16.8 | 5.749 |
| Forty far | 60.00 | 16.8 | 7.039 |
| Forty middle in a narrow viewport | 60.00 | 16.8 | 4.667 |

Each run recorded 1,800 intervals in 30 seconds after warm-up. The first four used 1280 × 720 and the last used 1266 × 585 on the same laptop RTX 3070. The slowest recorded interval was 18.7 ms. A separate render overlapped part of the one-near capture. These are desktop scene averages. The far case cost more GPU time than middle despite its lighter mesh. The [browser controls](PACING.md) do not support attributing a 57-to-60 FPS improvement to a normal map. No phone or native game engine was measured. [Capture summaries](study/Timing.json) retain hashes and timing percentiles.

## Run it again

Create one new folder per artist with `python exercise.py vesper ../artist`. Supply only that folder. Ask for one proof following its local playbook and brief. The preflight computes costs from the drawing and checks the submitted choices. The independent inspection reads the saved geometry. The proof records hashes for the master's inputs and views. Use `portable/score.py` to compare first submissions. Missing or differing input records invalidate a matched cohort.

To rebuild the included E recipe from a full checkout, use the [install instructions](../README.md#install) and fresh output folders. This is a replay with the solution supplied.

```powershell
python -B portable/proof.py samples/vesper/E/build.py docs/study/Drawing.json ../E --detail-mm 43 0 123 54
# After art review
python -B portable/deliver.py ../E/Master.blend ../Game-E --proposal ../E/Proposal.json --size 2048 --ratios .68 .4 --samples 8 --width 1440 --profile
python -B tests/check_bake.py ../Game-E/Game
```

For the original submissions use [initial inputs](study/InitialDrawing.json) for A and [the second drawing](study/RevisedDrawing.json) for E and F. Use the [current drawing](study/Drawing.json) for a new assignment. The [private backup](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/releases/tag/v1.3.0) contains A, E and F, the separate replay and updated Morrow game files. The editable archive copies remove local paths and have independent inspection receipts. Screenshots omit metadata while preserving decoded pixels.
