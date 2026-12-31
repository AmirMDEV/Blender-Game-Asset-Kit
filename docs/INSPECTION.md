# Inspect a prop

## Model headers

The three diagonal dividers separate reduced wireframe, clay mesh, camera-space surface normals and the final material. Drag a line or focus it and use the arrow keys. Double-click to reset a line. Use Fullscreen for a larger comparison. The UV tab shows the actual tangent-space texture where available.

The first wireframe uses the optimised export when one exists, otherwise LOD 1. If a draft loses too much of its silhouette, the kit tries a vertex-clustered preview for the header only. The gallery labels these separately. Each model’s `header.json` records triangles and projected silhouette overlap against the near mesh. A single view does not qualify an export.

To rebuild, run `python tools/cover_mesh.py`, then `python tools/cover.py` and `python tools/frontpage.py`. Run `python tests/check_headers.py` to check desktop and touch controls.

[Models](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/releases/tag/models-1) · [Kit and gallery](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/releases/tag/v1.9.0) · [Bake tests](relief/README.md) · [Benchmark records](BENCHMARKS.md)

On GitHub, click a spinning example or **3D**. Drag the unpainted mesh and scroll to zoom.

For textures and UVs, unzip the kit and open **Gallery.html** in a current WebGL 2 browser.

| Control | What it shows |
|---|---|
| Layers | Compare the finished Blender render, grey shape and wireframe. |
| Wireframe | See the Blender mesh. On featured exports, select a game wireframe thumbnail to inspect it in 3D. |
| Game wire | **Normals off** and **Normals on** show the same triangles. Drag **Split** to see where the normal map changes the light. These controls appear when a normal map exists. |
| 3D PBR | Rotate under studio lights. Metallic controls metal reflections, roughness sets their sharpness and a normal map makes small relief catch light. Toggle the normal map to isolate its contribution. |
| Compare | Compare near and middle or far meshes. Where **Optimised** appears, choose **Normals on** then **Optimised** to see original and reduced wireframes with triangle counts. |
| UV & maps | Click the UV, normal, metallic or roughness image. Zoom and drag for details. A legacy export without a normal map shows it as unavailable. |
| LOD 0, 1, 2 | Switch between the near, middle and far versions. The camera angle stays fixed. |
| Mesh and UV checks | Inspect the selected LOD. The art critic and technical checks give separate verdicts. |

Use the arrow keys on either split. Home and End reveal each side in full. The wireframe thumbnails show the near mesh. Choose any LOD above to inspect its live geometry.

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
