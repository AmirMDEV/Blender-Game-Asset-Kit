# Bake tests

[Automatic curved retopology](curved.md) covers curved solids, bowed panels and three more game props.

[Get both models and full-size maps](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/releases/tag/models-2) · [Viewer controls](../INSPECTION.md) · [Token check](#token-check)

Both examples already had game textures. We moved more of the raised detail into those textures. The comparison starts with the original **near game mesh**, not the much denser Blender source.

| Near mesh | Triangles before → after | GLB bytes before → after | File saving | Views passed |
|---|---:|---:|---:|---:|
| Relay 03 | 10,912 → 8,416 | 3,146,560 → 2,872,404 | 8.71% | 9/9 |
| Morrow | 27,392 → 25,856 | 8,114,464 → 6,366,304 | 21.54% | 10/10 |

Each comparison shows the original, the smaller mesh with baked detail, then the same smaller mesh with just its new grip normals flattened. The third image isolates what the bake adds.

## Relay 03

**22.9% fewer triangles.** The handle keeps its outline. A normal map carries the ribs. The old UVs reused colour patches. Repacking removed overlapping pairs and reduced hard edges missing a UV cut from 152 to zero. The extra cuts raised exported vertex count from 10,028 to 11,686.

| UV | Normal | Metallic | Roughness |
|:---:|:---:|:---:|:---:|
| ![Handle UVs](../inspect/relay-03/3-uv.webp) | ![Handle normal](../inspect/relay-03/3-normal.webp) | ![Metallic](../inspect/relay-03/3-metallic.webp) | ![Roughness](../inspect/relay-03/3-roughness.webp) |

![Relay 03 comparison with the handle in grazing light](relay-03/comparison.webp)

Two native-size attempts missed the visual limit. The accepted version uses four 2,048-pixel maps. Its **uncompressed texture budget increased**. With mipmaps, the RGBA8 estimate rises from 37.33 to 85.33 MiB. BC7 in the KTX2 version takes 21.33 MiB. Use the compressed version on supported devices and measure the whole scene.

[Before UVs](relay-03/before-uv.json) · [After UVs](relay-03/after-uv.json) · [Decisions](relay-03/decision.json) · [Bake](relay-03/bake.json) · [Visual scores](relay-03/trial-3.json) · [GPU upload](relay-03/gpu.json)

## Morrow

**5.6% fewer triangles.** Baking the whole diamond pattern softened the peaks in close-up. The second attempt missed an automatically framed view. Keeping more of the raised ends and baking narrower middle bands raised close-up similarity on the barrel from 0.813 to 0.952. The new UV strips fit into unused space.

| UV | Normal | Metallic | Roughness |
|:---:|:---:|:---:|:---:|
| ![Micrometer UVs](../inspect/morrow/3-uv.webp) | ![Baked diamonds](../inspect/morrow/3-normal.webp) | ![Metallic](../inspect/morrow/3-metallic.webp) | ![Roughness](../inspect/morrow/3-roughness.webp) |

![Morrow comparison with barrel and ratchet details](morrow/comparison.webp)

The three textures stay at 2,048 pixels. The RGBA8 estimate with mipmaps is 64 MiB. BC7 takes 16 MiB.

[Before UVs](morrow/before-uv.json) · [After UVs](morrow/after-uv.json) · [Decisions](morrow/decision.json) · [Bake](morrow/bake.json) · [First attempt](morrow/trial-1.json) · [Visual scores](morrow/trial-3.json) · [GPU upload](morrow/gpu.json)

## How we tested

- Same camera and light per pair in Babylon.js and Brave. Three whole views and two close-ups per model, plus automatically framed checks for [Relay](relay-03/automatic.json) and [Morrow](morrow/automatic.json). Both original-to-original calibration runs scored 1.0.
- SSIM measures structural similarity. Higher is closer. Minimum 0.98 whole and 0.90 close. Silhouette overlap must reach 99.5% whole and 97% close. Mean absolute RGB error per channel must stay within 4 and 10 out of 255 respectively.
- The smaller meshes with normals beat the flattened controls on all ten views. The threshold is a screening rule. It cannot establish pixel identity or frame rate.
- Each selected GLB had zero validator errors, UV overlaps, collapsed UV faces and hard edges missing a UV cut. Both still have thin triangles, subpixel islands and some shading breaks on flat faces. Check the warning lists before shipping.
- The visual tests use PNG-backed GLBs. The optional KTX2 files are larger downloads than those GLBs. We separately verified their compressed uploads on desktop. Mobile performance remains unmeasured.

## Luna 05

**[Get the multimeter, test models and maps](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/releases/tag/models-3)** · [Wireframes](../../README.md#luna)

The automatic pass found shallow relief on the **multimeter’s selector bezel**. The bezel went from 190 to 62 triangles. The whole near mesh went from 19,840 to 19,712, saving 128 triangles and 80,796 bytes. All five views passed. The original artist and critic were **GPT-6 Luna · medium**. The kit made this later conversion.

| Original · 19,840 | Baked · 19,712 · normal off | Baked · 19,712 · normal on |
|:---:|:---:|:---:|
| ![Original wire](../inspect/luna-05/0-wire-on.webp) | ![Reduced wire without normal](../inspect/luna-05/3-wire-off.webp) | ![Reduced wire with normal](../inspect/luna-05/3-wire-on.webp) |

[Matched renders](luna-05/comparison.webp) · [Decision](luna-05/decision.json) · [UV checks](luna-05/after-uv.json) · [Scores](luna-05/trial-1.json) · [GPU upload](luna-05/gpu.json)

Thin triangles, small UV islands and vertex splits remain flagged. Optional KTX2 uses about 16 MiB of BC7 texture data on the tested desktop versus 64 MiB for RGBA8 with mips. It adds 58,756 download bytes. The validator flags the KTX2 format six times. The desktop loader verified the compressed upload.

### What the kit kept

| Example | Result | Evidence |
|---|---|---|
| Stamped test grille | 8,190 → 2,128 triangles. The chevrons and score line moved into normals. Three slots stayed open. All five views passed. Thin triangles need review. | [Render](grille/comparison.webp) · [Scores](grille/trial-1.json) · [UVs](grille/after-uv.json) |
| Embossed test plate | A custom Blender receiver kept the two finishes and reduced the middle and far meshes from 8,960 to 14 triangles. Switching normals off kept 8,960 at every distance. | [On](plate/on.png) · [Off](plate/off.png) · [Nine exports](plate/checks.json) |
| Studio microphone | Kept the original middle mesh. The replacement atlas passed the two close-ups but failed all three whole views. | [Render](studio-1/comparison.webp) · [Decision](studio-1/decision.json) · [Scores](studio-1/trial-1.json) |

The grille and plate are synthetic tests. Their savings describe those fixtures only. Recreate them with [the grille generator](../../tests/test_surface_relief.py) and [Blender fixture](../../tests/relief_fixture.py).

## Try another prop

Use [the exporter](../../portable/EXPORT.md) first. `--normal-map off` keeps named grips as geometry and omits the normal texture. Metallic and roughness stay. [Same-source on/off test](normal-policy.json).

Review every surface. Use roughness for polishing, metallic for exposed metal, colour for printed ink and normals for shallow shape. Keep holes, moving clearances and contact surfaces physical. Try [automatic receivers](curved.md) before building a manual mesh.

Run from the kit root after [setup](../../GUIDE.md#install). Use the actual maximum screen widths for near, middle and far. Test each flagged level in a fresh folder.

```sh
python tools/screen_delivery.py job/Delivery/Game --spans 1024 320 150
python tools/qualify_relief.py job/Delivery/Game/LOD0.glb job/Relief --screen-px 1024
```

The automatic pass needs one opaque, indexed PBR mesh with UV0 and tangents. It scans every face for planar detail, curved surfaces and repeated rings. The planar and curved paths limit geometric deviation to half a screen pixel. Pass `--protect-groups 3 7` for extra exclusions. The tool also reads the adjacent export’s protections and normal-map opt-out.

Candidates run in batches of up to four surface patches, ordered by triangle savings. Rejected batches can retry with only the patches that passed their close-ups. The first accepted batch ends the run. Everything else stays in geometry. Read `Decision.json` for the selection and warnings. The screen estimate alone cannot approve a bake.

Check matched whole and grazing renders, actual UVs, decoded normals, file size and triangle counts. Compare each changed part to the same candidate with its new normal detail flattened. A passing candidate still needs visual review and LOD checks. Keep sealed originals separate.

Use `--allow-larger-maps` only with extra texture budget. Use `--model relay-03` or `--model morrow` to repeat the fixed example cameras. For other assets the camera comes from their bounds. Keep the original part-label file beside the GLB when available.

## Token check

**66,345 → 6,606 input tokens** across 63 UV reports for the same 21 three-level deliveries. That saves 59,739 tokens (90.04%) when reading the first check. The helper preserves 13 fields including every error and warning code. Open the full report to diagnose a flagged face.

Both inputs use compact JSON, encoded separately per delivery with `o200k_base`. This measures the report text alone. It excludes images, reasoning, generated output, follow-up checks and tool runtime. It does not estimate a whole-job bill.

```sh
python portable/audit_brief.py job/Delivery
python tools/token_audit.py
```

The second command needs `tiktoken`. [Full inputs](UV-reports.json) · [Measured totals per job](Tokens.json) · [Separate Sol repeat-build record](../MEASUREMENTS.md)
