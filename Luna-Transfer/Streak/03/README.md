# Analogue bench oscilloscope

Below / Draft004

| Role | Model and effort | Session within series | Uncached input | Output |
|---|---|---|---:|---:|
| Artist | gpt-6-luna / medium | series03 | 42983 | 8034 |
| Finishing review | gpt-6-luna / medium | prescreen03 | 6521 | 773 |
| Final critic | gpt-6-luna / medium | judge03 | 17094 | 1626 |

Each session is independent. A finishing review or preflight can change the draft. Only the final critic decides visual parity. Token totals exclude the coordinator and tools.

![Reviewed master](Review/Master-Hero.png)

[Editable master](Draft004/Master.blend) · [Near](Delivery/Game/LOD0.glb) · [Middle](Delivery/Game/LOD1.glb) · [Far](Delivery/Game/LOD2.glb) · [All views](Delivery/Review/) · [Scores and checks](Result.json)

[Build source](model.py) · [Reference observations](Plan.json) · [Issued artist guide](Guide.md) · [Original verdict](Review/Verdict.json)

The numbered drafts include working versions. Folders named Attempt are failed conversions. Only Delivery contains the scored game files. The build script is the submitted source. The kit evolved between trials, so use the archived master for exact visual comparison.

## Critic findings

The candidate reads clearly as a compact bench instrument, with a readable CRT and grouped controls, but it feels much less resolved and convincing than the reference power station. Its weakest area is assembly: three pale controls visibly hang below the front-panel edge, while the reference consistently seats its ports, guards, and fasteners into coherent housings.

The body has a cloudy, noisy mottling across broad areas that reads more like a repeated texture than material-specific wear; the close view shows the same noise on the bezel and controls, with little convincing edge polish or localized hand wear. The green screen grid is crisp in the close view, but the small knobs look flat and speckled, and the lower controls lack convincing depth and mounting.

LOD0 preserves the master silhouette, screen, and control groups at near distance, but drops the model badge and small front labels. LOD1 keeps the major hierarchy at middle distance while losing most labeling and the grille detail. LOD2 remains recognizable at far distance, but its screen grid disappears and the housing texture becomes coarse and blotchy; the silhouette survives, while material breaks and control definition weaken.

## Next rule

Measure each control from the real face with stock.plane and check its full outline in the straight-on render. Reject controls crossing the panel edge, obstructing a display, floating below the chassis or overlapping lettering. Resolve the reverse with functional details. Use the calibrated finishes to avoid flat, mottled hardware.
