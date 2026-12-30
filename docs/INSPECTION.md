# Inspect a prop

[Models](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/releases/tag/models-1) · [Kit and gallery](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/releases/tag/v1.7.0) · [Benchmark records](BENCHMARKS.md)

On GitHub, click a spinning example or **Rotate in 3D**. Drag the unpainted mesh and scroll to zoom.

For textures and UVs, unzip the kit and open **Gallery.html** in a current WebGL 2 browser.

| Control | What it shows |
|---|---|
| Layers | Compare the finished Blender render, grey shape and wireframe. |
| 3D | Drag to rotate. Use Spin, Edges or Reset. Arrow keys rotate, + and − zoom, Home resets. |
| UV | See the flattened triangles that tell the game where to put the texture. Zoom and drag to inspect. |
| LOD 0, 1, 2 | Switch between the near, middle and far versions. The camera angle stays fixed. |
| Mesh and UV checks | Inspect the selected LOD. The art critic and technical checks give separate verdicts. |

## Reading the checks

| Check | What to look for |
|---|---|
| Texel density | Texture pixels per metre. Compare the area-weighted median and middle 90% against the target, where one exists. Uneven density can make one part blurry. |
| UV overlap and collapse | Overlap can reuse paint unintentionally. A collapsed face has no usable texture area. |
| Island gaps | Gaps between UV pieces help stop colour leaks when textures shrink. Check the smallest gap against the aim. |
| Hard edges | A hard change in shading usually needs a cut in the UVs for a clean normal bake. |
| Stretch and thin triangles | Check for distorted lettering, wasted pixels and shading problems. |
| Triangle count | More distant versions should usually use fewer triangles. The original numbers stay visible even when a reduction failed. |

## What the numbers cover

- **Game mesh** uses the exported triangles. The viewer uses compressed coordinates, smaller colour maps and preview lighting. The linked GLB is the original game export.
- **Preview only** uses a reduced copy of a Blender draft and a new automatic UV layout. Its colours come from material swatches. These previews have no signed-off game textures or texel-density target.
- **REVIEW** means inspect the warnings. **FAIL** means a technical check failed. The gallery only attaches a saved audit when the game file's SHA-256 matches. A missing report leaves the checks open.
- **Astra xhigh** means extra-high effort. **Sol Light** means low effort. **Unverified** means the original record did not identify the reviewer. See [full credits](BENCHMARKS.md).

The 46 featured files include 42 exported sets. Relay 04.1 and Luna studies 07–09 use preview LODs. The working drafts bring the total to 245 entries. The model packs contain the featured Blender files and actual exports only.

The gallery is for inspection. Measure frame rate in your game on the intended hardware.
