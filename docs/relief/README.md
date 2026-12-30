# Bake tests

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

## Try another prop

Use [the exporter](../../portable/EXPORT.md) first. `--normal-map off` keeps named grips as geometry and omits the normal texture. Metallic and roughness stay. [Same-source on/off test](normal-policy.json).

For a dense ribbed or knurled grip, try this additional pass from the kit root. Use an unused output directory. The browser and dependency paths come from [setup](../../GUIDE.md#install).

```sh
python tools/qualify_relief.py job/Delivery/Game/LOD0.glb job/Relief
```

The tool recognises shallow ridges on closed, regularly spaced ring sections. It keeps the rims, rejects unsuitable geometry and checks the full and partial bake against an unchanged source. It places new UV strips in free space or rebuilds an unsafe atlas. It checks decoded normals, the GLB, UVs and actual browser renders. If no candidate passes, keep the source. A passing candidate still needs art review and LOD checks. Never overwrite a sealed benchmark.

Use `--allow-larger-maps` only with extra texture budget. Use `--model relay-03` or `--model morrow` to repeat the fixed example cameras. For other assets the camera comes from their bounds. Keep the original part-label file beside the GLB when available.

## Token check

**66,345 → 6,606 input tokens** across 63 UV reports for the same 21 three-level deliveries. That saves 59,739 tokens (90.04%) when reading the first check. The helper preserves 13 fields including every error and warning code. Open the full report to diagnose a flagged face.

Both inputs use compact JSON, encoded separately per delivery with `o200k_base`. This measures the report text alone. It excludes images, reasoning, generated output, follow-up checks and tool runtime. It does not estimate a whole-job bill.

```sh
python portable/audit_brief.py job/Delivery
python tools/token_audit.py
```

The second command needs `tiktoken`. [Full inputs](UV-reports.json) · [Measured totals per job](Tokens.json) · [Separate Sol repeat-build record](../MEASUREMENTS.md)
