# Ten prop names, ten independent artists

[Open the playbook](../portable/AUTONOMY.md) · [Open the recorded results](targets/Results.json) · [Download the private production files](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/releases/tag/v1.6.0)

![Ten final Blender masters](targets/Lineup.png)

Each GPT-6 Luna artist received a target name and the general kit. No controller-supplied photo, model, chosen product, target dimensions, design or material palette. The artist researched its object and recorded evidence, estimates, construction, handling and bake choices. The design files in [the sample directory](../samples/targets) include the source URLs and observations. Some sources exposed descriptions without usable photos. The software checks the records and independent domains. It cannot verify that a visual claim follows from those sources.

The test used native GPT-6 Luna agents for research, original designs, design corrections and independent art critique. A controller managed the job folders, ran the deterministic tools, diagnosed defects and revised the playbook between waves. A standalone CLI attempt returned no usable design before the native run. Model calls are handled by the agent host. No model service is bundled.

## Decisions

Only one of ten is credited with an unchanged first-build pass, the bicycle pump. The gauge also passed its first visual review, but its artist updated the declared span during the pilot build. That case is excluded from first-pass credit. Eight of ten cleared the recorded gates after repairs and reviews. The count includes tool failures, even where the same design worked after a compiler repair. Four jobs received revised designs. The controller applied additional compiler and finish passes. A pass means the review minimum was met. Shipping still needs art direction.

| Design and sources | Final scores¹ | Decision | What changed |
|---|---|---|---|
| [01 Fire hose nozzle](../samples/targets/Job01.json) | 4 / 3 / 3 / 4 | Pass | Opened the coupling through the seal and retained dark liners. |
| [02 Bench vise](../samples/targets/Job02.json) | 4 / 3 / 3 / 3 | Pass | Protected the handle ends and added jaw wear. The revision targets a compact 235 mm variant. It does not match the original 394 mm example. |
| [03 Signal lantern](../samples/targets/Job03.json) | 2 / 2 / 2 / 2 | Rework | Improved the guard and soot deposits. The opaque lens and apparent gap at the hoop remain. The final numeric target is 419 mm. The artist's prose still says 441 mm. |
| [04 Hand plane](../samples/targets/Job04.json) | 4 / 3 / 3 / 4 | Pass | Uncrossed a cap profile and limited bevels. The cutting throat needs closer inspection. |
| [05 Fire extinguisher](../samples/targets/Job05.json) | 4 / 3 / 3 / 4 | Pass | Fixed the pinched squeeze lever. The blank tank still lacks believable service markings. |
| [06 Kitchen scale](../samples/targets/Job06.json) | 3 / 2 / 2 / 2 | Rework | Connected the bowl by extending the spindle. The graduations still need usable numerals and the back lacks mechanism detail. |
| [07 Claw hammer](../samples/targets/Job07.json) | 4 / 3 / 3 / 3 | Pass | Added axial tip handling and rubber abrasion. The claw profile remains blunt. |
| [08 Pressure gauge](../samples/targets/Job08.json) | 4 / 3 / 3 / 4 | Pass | The declared span changed from 106 to 139 mm during the pilot. The final build includes patterned marks. The central label is still small. |
| [09 Enamel kettle](../samples/targets/Job09.json) | 4 / 3 / 3 / 3 | Pass | Closed the vessel floor with separate inner and outer surfaces. The foot rim drops out at distance. |
| [10 Bicycle pump](../samples/targets/Job10.json) | 4 / 3 / 3 / 3 | Pass | The far pressure indicator needs stronger contrast. |

¹ Identity, construction, wear, game. Scores are subjective. See [each inspection and resulting rule](targets/Results.json). Rules were consolidated into the ledger after review. The ten jobs ran in overlapping waves. Earlier changes reached later artists, while some changes only reached the final kit.

## Measured runtime

All 30 GLBs cleared file validation and the required geometry and UV checks. Every level still has review flags for thin faces or triangles without a texel centre. Some also have redundant coplanar splits. Explicit topology cleanup changed one final design. Separate prevention rules caught malformed profiles and unsafe bevels before export. Do not treat the count of passing files as proof of perfect topology.

The [mixed benchmark](targets/Browser.json) loaded all ten distinct props with four visible copies of each. Brave 159 ran Babylon.js 9.40 on WebGL 2 at 1280 × 720 with an RTX 3070 Laptop GPU. Three 30-second runs measured callback intervals after warmup. The comparison excludes level transitions, shadows, gameplay, physics, loading and physical phones. The imported props rotate in a fixed grid, scaled to similar screen footprints. All 40 meshes stayed active throughout each run. The 60 Hz limit hides headroom.

| Level | Visible triangles | Combined GLB bytes | Mean FPS | p95 ms | Worst ms |
|---|---:|---:|---:|---:|---:|
| Near | 268,080 | 15,814,256 | 60.00 | 16.9 | 18.2 |
| Middle | 185,328 | 6,992,536 | 60.00 | 16.8 | 17.8 |
| Far | 113,544 | 3,783,136 | 60.00 | 16.9 | 17.5 |

![Mixed browser scene](targets/Browser.png)

At target spans 640, 304 and 142 px the default atlases are 1024, 512 and 256 square. The scale and kettle kept 512 square at distance. Some pilot runs used explicitly selected sizes, including the gauge. A new run uses the current density rule. Recompressing the embedded PNG streams saved 4,332,480 bytes across 30 files before comparison to each export's original encoding. It preserves inflated image data. None of these figures measures GPU texture compression.

## Token measurements

The ten original artist turns used 4,532,230 input tokens, of which 4,264,136 were cached, and 78,725 output tokens. Counting uncached input plus output gives 346,819. This is a workload measure. Provider prices and controller usage are excluded. [Native usage records](targets/Usage.json) show cumulative counters per assistant lane, including later corrections where available. The four values in each results row are input, cached input, output and uncached input plus output. Research counts are tool invocations containing a web call. Source records total 23 across ten submissions.

The individual nozzle critic used 3,744 uncached input plus output tokens. The first five-prop sheet used 6,524 total, or 1,305 per item. Reusing the critic for a second sheet added 5,636, or 1,127 per item. The jobs and review difficulty differ. No global saving percentage or optimal batch size follows from this test. Use small sheets for triage and individual evidence for disputed, occluded or borderline details. A later closer review rejected the lantern and the scale, and the kit preserves those results.

## Scope

The kit handles rigid, opaque game props made of a finite set of manufacturing operations. The engine measures how much simulated rain arrives, drains, pools and evaporates. It traces water on the uppermost exposed surface and approximates runoff down walls. Hand contacts polish surfaces and displace dirt. The signal lens is an opaque proxy. Two objects touching does not establish convincing support or internal clearance. Inspect every fitted movement.

The topology stage can weld safe duplicate points, remove degeneracy, simplify flat regions and improve triangular splits. It preserves protected attributes and checks the result before accepting it. The forming tools also prevent collapsed bevels, crossing outlines and unsafe bend radii. UV charts cannot reconnect across a split normal. Surface warnings on sub-texel triangles, narrow faces or redundant splits still merit inspection. The per-level reports retain these warnings.

## What counts

Record a failed proof before repairs. A first submission that later passes with new code is a compiler replay. A second design from the artist is an artist revision. The tools and instructions changed between waves, so this benchmark measures development progress. It does not estimate a stable kit's future pass rate. A score below 3 out of 4 on any criterion blocks visual acceptance. A technical pass does not guarantee AAA quality.

Reviewers see the master, its reverse and three reimported meshes under the same lighting. Separate the reverse view from a level change. At compact size a critic incorrectly described the nozzle as reversing orientation. Reopen the original view for disputed claims. The final report includes scores and visual concerns, even for accepted work.
