# Bake printed marks into distant game meshes

Run from the kit root with a fresh output directory and an approved master.

```sh
python portable/deliver.py work/Master.blend work/Delivery --decals auto --size 2048 --adaptive 420 190 --require-parts Brand
```

The [export-only route](EXPORT.md#export-only) also accepts `--decals auto`. Without this option, ordinary distance tags apply. The master stays untouched and LOD0 keeps its print geometry.

## Author a print

Flat `craft.ink` text carries the `game_ink` tag automatically. For a thin logo, bind the finished mesh to an object or exact object name before saving.

```python
import decals
decals.bind(logo, housing)
```

The hint restricts eligible support. It cannot force a transfer through a nearer part or across an unsupported edge. Use a single opaque, non-emissive Principled material. Set `game_lod` to 2 for a print that must remain visible when a transfer fails. Wrapped lettering, raised badges and untagged geometry keep their usual distance treatment. With adaptive export, `--protect-parts` keeps a named print as geometry through its tagged levels.

## Check the transfer

For each distant level the exporter clips the actual front triangles against nearby receiver faces in world space. This preserves letter openings and follows gently sloping surfaces. It samples the freshly baked ink at 4 × 4 points per destination texel, then blends base colour, roughness and metallic into the receiver's UV islands. Normals stay with the receiver. The source print islands remain in the atlas, so triangle savings do not imply smaller textures.

The print must be planar and at most 0.1 mm thick, with complete support within 0.5 mm. A missing host, ambiguous support, conflicting pixels, fewer than eight projected texels or fewer than eight visibly changed texels prevent removal. A failed texture readback stops export. Skipped marks follow their existing distance tags. Successful transfers can retain print detail even beyond a mark's geometry tag.

Read `decalTransfers` and `decalSkipped` in `Game/Export.json`. Each success identifies the mark, host, level, part indices, maximum gap in millimetres, changed texels and source triangles removed. The triangle count includes prints that would otherwise disappear by tag. Compare actual level totals for net savings. The level's `parts` list tracks geometry. Inspect lettering, UV seams and mip levels from the intended viewing distance. Texel counts alone cannot establish readability.

Run `python -B tests/check_decals.py` with the kit Python environment and Blender configured. The regression reads embedded GLB textures, checks both sides of the receiver and verifies fallback geometry with shared and rebuilt atlases.

## Keep a shallow fastener visible at far distance

Opt in head by head. The axis points outwards in world space. Use one of `+X`, `-X`, `+Y`, `-Y`, `+Z` or `-Z`.

```python
decals.fastener(dome, 'Bell', '+Y', slot_angle=.51)
```

With `--decals auto`, the head stays three-dimensional through LOD1. At LOD2 the footprint follows the actual seating polygon. The exporter takes the median baked colour, roughness and metallic values at the outer cap's triangle centres. A supplied angle adds a dark rounded slot, measured in radians from the first remaining world axis toward the second. For a Y axis that means X toward Z. Omit the angle for an unbroken metal face.

Use a closed stack of concentric regular circular rings, each with at least 12 vertices and the same vertex count. The cap radius must be at least 60% of the seat radius. Maximum height is the smaller of 1 mm or 40% of seat radius. The entire seat must meet the named surviving mesh within a 0.5 mm gap or 0.05 mm insertion. The receiver normal must be within about 21.6 degrees of the specified axis. Unsupported or undersampled heads retain geometry at LOD2. With the option off, the original distance tags apply.

The far image approximates the slot with a fixed width of 16% of head diameter. It omits dome relief, normal detail, recess, well and parallax. Tag separate drive and well geometry to end before LOD2. A transfer with `kind` set to `fastener` reports the maximum absolute seating distance as `maxGapMm`, separately from `heightMm`.

Run `python -B tests/check_decal_fasteners.py` to build the Vesper Studio process sample and check its four far screw heads. Pass an existing game export folder to inspect the embedded GLB pixels without rebuilding.
