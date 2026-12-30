# Relay Field production trial

**A matching silhouette hid assembly errors.** The first guided build looked close to the original and scored 97.87. Its side screws sat behind the guards and the housing blocked the fans. We withdrew the visual approval, rebuilt the interfaces and made those defects fail before painting. Both compact runs use the revised construction.

Open [the local comparison](Compare.html) after downloading the repository. Zoom and move the pointer over either view. Use **Corner** to inspect the lower-right join and **Game vents** to compare the actual GLB reimports.

| Original Field | Compact build |
| --- | --- |
| ![Old grille](trials/OriginalSide.png) | ![New fan openings](trials/FinalSide.png) |
| ![Original hero](trials/OriginalHero.png) | ![New hero](trials/ProductionHero.png) |

## Art review

- **Construction.** The original chevron grille was visually bold. The outer slots ran into the corner mouldings, the fasteners disappeared and the rotors sat in front of an uncut wall. The new panel has a continuous outside gap and two banks of slots over circular bores. Four exposed screws on each end explain how the panel comes off.
- **Handle and controls.** The original yoke ran 20.13 mm into the supporting assembly. The revised yoke rests on its throat. The new screw bosses look more prominent, especially in the side silhouette. The switch has a relief, the display has a perimeter seat and the shutters fit inside the openings. RELAY, 78% and the C1 legend remain readable in the master.
- **Materials.** The original brushed metal, matte blue shell and local C1 scratches survive. The higher grip polish is limited to the crests. Contact roughness measured 0.459 against 0.668 in the sheltered channels. The same mesh with different use settings changed only the palm, deck and one foot map.
- **Weakest angle.** The fan blades are difficult to see through the deep slots at the three-quarter angle. The compact layout trades the strong diagonal motif for a clearer connection to the two rotors. At near range the game mesh keeps the pierced cover over a dark inner surface. At middle and far distances it uses textures to suggest the openings.

## Material and game mesh revision

| Previous near mesh | Final near mesh |
| --- | --- |
| ![Flat projection](trials/OldGameSide.png) | ![Recessed grille](trials/NewGameSide.png) |
| ![Earlier guard](trials/OldGameHero.png) | ![New guard](trials/NewGameHero.png) |

The earlier near mesh projected an entire ribbed bumper onto a straight extrusion. In a close view, the lower ends met the cradle unevenly. A short pale scratch near the join made the artefact more conspicuous. The revised mesh follows the changing radius. Its strips unfold from measured triangle lengths. The near guard uses real slots and the bake suppresses bevel highlights projected from the opposite slot wall.

The old yoke sampled tooling lines more finely than its texture could resolve. The new finish uses a fine pattern that follows the curved bridge and a broader satin reflection. The main highlight is easier to follow. Parallel streaks remain visible on the inner curves. A change of art direction leaves the approved geometry unchanged.

## What the measurements mean

All artist runs used GPT-6.2 Sol at medium reasoning. The original brief was used for the independent and guided attempts. The production repeat used the shorter order and calibrated functions. The model had no finished mesh or texture set to load. The compact route explicitly supplies the product design. It measures execution of a repeat order. Inventing an unfamiliar object remains a separate task.

| Run | Target | Mean / 100 | Weakest region | Decision |
| --- | --- | ---: | ---: | --- |
| [Independent first](trials/First.json) | Original | 45.77 | 5.11 | Inverted lettering, striped metal, weak wear |
| [Independent revision](trials/Independent.json) | Original | 47.15 | 5.42 | Upright graphics, still too bright with a simplified fascia |
| [Supplied recipe control](trials/Control.json) | Original | 98.47 | 95.48 | Reproduced the original design, including its faults |
| [Guided](trials/Guided.json) | Original | 97.87 | 90.57 | Image pass withdrawn on mechanical review |
| [Revised guided](trials/Fit.json) | Corrected | 97.36 | 85.23 | Fit passed. Grip ribs missed the 87-point limit |
| [Compact](trials/Compact.json) | Corrected | **98.45** | **95.50** | Master accepted for conversion |
| [Same compact master](trials/OriginalComparison.json) | Original | 93.25 | 7.88 | Different grille layout fails literal reproduction |
| [Revised finish](trials/ChangeOfFinish.json) | Earlier metal | 97.57 | 65.56 | The only missed region was the changed metal. A second reviewer approved the finish for conversion. |
| [Revised finish](trials/FinalVsOriginal.json) | Original | 92.42 | 7.88 | Layout and material changes remain visible |
| [Revised finish](trials/Production.json) | Updated finish control | **98.51** | **97.60** | Repeatability of the revised look |

The original comparison is retained. The new grille occupies different pixels, especially in the grazing view. The grip region alone scored 99.63 against the original. Once the profile was fixed, the compact run lifted the grip region from 85.23 to 97.85 against the corrected design. The thresholds stayed at 95 overall, 93 per camera and 87 per region. See [scoring](SCORING.md) for what this test can and cannot show.

The revised target was rendered from the calibrated recipe before the compact run. A reference export initially left the grazing rig active during two close-ups. We discarded that lighting mismatch, rendered the controls and grip again under neutral light and reset the lights on every camera change. The first revised artist's geometry remained unchanged for the corrected measurement.

| Independent model | Guided model before the fit repair |
| --- | --- |
| ![Independent attempt](trials/Independent.png) | ![Guided attempt](trials/Guided.png) |

The latest control uses a separate generation with the stock wear settings. We rendered that control after the change in finish and retained the original comparisons above. Its score measures repeatability against the updated target. It cannot establish that a new finish looks better. The installed comparison references follow this latest control.

## Fit evidence

| Witness | Rejected build | Revised compact |
| --- | ---: | ---: |
| Visible side fasteners | 0 / 8 | 8 / 8 |
| Clear path through case and plates with fans removed | 0% | 100% of the sampled bore |
| Motor plate to swept blade | −0.16 mm | 0.65 mm |
| Yoke base to support | −20.13 mm | 0.00 mm |
| Guard clearance to side plate | Interference | 3.32 mm |
| Guard clearance to console lip | Interference | 1.15 mm |
| Blade tip to bore | No corresponding bore | 1.35 mm |

[Rejected mesh](trials/FitOld.json) · [Calibrated control](trials/FitNew.json) · [Production repeat](trials/FitFinal.json)

The old mesh report applies the corrected envelope to the old design. Negative guard margins flag an intrusion into the reserved space. They are not exact penetration depths. The through test samples the case, gasket and end plates. The assembled fan and cover obstruct some of those rays by design. The checks cover selected interfaces. They do not certify collision-free engineering or simulate cooling.

## Reproduction

[Historical compact settings](trials/Settings.json) · [Current settings](trials/ProductionSettings.json) · [Artist handoffs](TRIALS.md) · [Compact workflow](COMPACT.md) · [Trial measurements](MEASUREMENTS.md)

Use `python make.py art job --pressure frequent --wipe left --transfer outboard` to repeat the final order. The master began with empty Blender data. The control and compact builds had matching geometry hashes over transforms, topology, corner normals and stencil coordinates. The compact run regenerated all maps and matched every unmodified map hash. The first compact launch exposed an argument dispatch error before any scene was created. The correction is covered by a test and that retry is included in the artist's token counts.

The last artist worked against the earlier metal target. The reviewer recorded that miss and used the stage commands for delivery after inspecting the intentional change. The packaged order uses the same three choices with the revised finish control. Its settings record the current driver and reference files. A new job keeps the earlier comparison and its decision intact.
