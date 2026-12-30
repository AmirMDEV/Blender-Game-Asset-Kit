# Route 38 · from drawing to game files

[Open the editable masters and GLBs](https://github.com/AmirMDEV/Blender-Game-Asset-Kit/releases/tag/v1.5.0) · [Read the assignment](route/Brief.md) · [Inspect the design data](../samples/route/Plan.json) · [See the artist's decisions](../samples/route/Choices.json)

![Fifth blind submission in the neutral studio](route/Hero.png)

The study tests whether a new GPT-6 Luna artist can produce a sheet-metal prop in one submission. Each trial received a new folder and instructions to use only that folder. There was no supplied model, screenshot or completed recipe. Artists were given a measured contour, landmarks and generic manufacturing operations. This is a constrained design test. A blind folder limits the available references without providing OS-level isolation.

The [USPS traditional mailbox drawings](https://about.usps.com/publications/engineering-standards-specifications/spusps-std-7c.pdf#page=17) informed the front opening, arched roof and signal side. The [E1100B00 product measurements](https://www.lumber-jack.com/2854722/product/gibraltar-mailboxes-e1100b00) informed the envelope and galvanized steel. The simplified 175 × 226 mm section, corner radii, hardware, paint and markings are design choices. No certification is implied.

## First submissions

| Run | Outcome | What carried forward |
|---|---|---|
| A | Build stopped at an invalid solid profile | Separate panels, rolled rims and sleeves. |
| B | Pivot requested beyond flat wall | Fit the pivot and preserve the signal tip. The unchanged script subsequently built, but [review rejected the wear](route/ReplayGrade.json). |
| C | 12,082 triangles, one assembly, three game files. [Independent rejection](route/ThirdGrade.json) for lettering and wear, both 2/4 | Increase curve resolution. Break up oxide, add streaks and weather contact hardware. |
| D | Artist locked the route above the flat wall. The fitter refused the fixed position. | Let the drawing own fixed centres. Compile an ordered list of operations. |
| E | One submitted plan, one paired proof, no artist edits after proof. 14,896 triangles and one assembly. | See the separate visual, surface and runtime evidence below. |

Each attempt had a new artist. Tools and instructions evolved between trials. These runs do not establish a general success rate, token saving or ability to generate any product class. The final setup has one blind trial. A replay is a regression check.

## What changed on the same design

| C as submitted | Same C design with the revised weather system |
|---|---|
| ![Circular wear marks before](route/Earlier.png) | ![Broken wear and runoff after](route/Surface.png) |

The left version puts similar rust islands on both corners. On the right, deposits follow the lower return, the pull shows contact, water leaves vertical tracks and the remaining paint interrupts the rust. That comparison isolates a change in tools. E below uses another design and a darker fixed exposure.

| E clean control | E worn | Rear |
|---|---|---|
| ![Fresh metal](route/Clean.png) | ![Worn metal](route/Hero.png) | ![Rear and flag](route/Reverse.png) |

[Close view](route/Detail.png) · [Front](route/Front.png) · [Unpainted assembly](route/Clay.png) · [Bare section](route/Block.png) · [Wear measurement](route/Wear.json)

The clean replay uses the same compiled recipe, seed and geometry. The 546 px comparison finds 1,111 changed pixels in the front region and 609 on the side at the specified threshold. This measures visibility. Artistic plausibility needs separate judgement. The largest projected silhouette overlap with the three earlier tools was 0.542 against a 0.91 rejection threshold. The section matched the supplied digital contour within 0.001 mm across 128 directions. This measures conformity to the drawing only.

## Conversion

The artist chose geometry for the door, shell and flag. Their depth affects outlines and highlights. Surface relief goes into the normal texture. The three parts did not require separate high-to-low detail transfer. The general [normal decision rule](../portable/DETAIL.md) still applies to smaller repeated relief. Both ink meshes remain at near distance and project onto their own receiving surfaces at the next two levels. Use the [production card](route/Production.json) to lock required transfers and protected parts.

| Blender reimport | Near | Middle | Far |
|---|---:|---:|---:|
| Mesh triangles | 14,896 | 7,450 | 4,456 |
| Game file in decimal MB | 7.31 | 6.62 | 6.40 |
| Mean density in texels/m, weighted by area | 1,178 | 1,164 | 1,163 |
| Printed area changed in atlas texels, front / side | geometry | 1,443 / 1,338 | 1,454 / 1,344 |
| Image | ![Near](route/LOD0-Hero.png) | ![Middle](route/LOD1-Hero.png) | ![Far](route/LOD2-Hero.png) |

All three levels have zero positive-area UV overlaps, collapsed UVs, hard edges missing UV splits, opposing corner normals and bad tangent bases. Surface review still flags redundant coplanar splits, narrow faces and triangles without a texel centre. The near level includes 6,067 faces smaller than a texel in area, including fine lettering and rolled edges. The atlas stays at 2048² across levels so geometry savings exceed file size savings. The physical motion of the closed door and signal has not been simulated.

## Independent review

The [reviewer](route/Grade.json) inspected 20 images. All six criteria cleared the minimum of 3/4. The review awarded 4 for identity and lettering, and 3 for function, assembly, wear and preservation in game. Rust centred on the signal face is weaker than the corrosion below its pivot. The side lettering softens at middle distance. The far mesh drops the small rivets and stop pin and facets the arch. Use the measured switch distances when judging those compromises.

## Browser performance

The [verified receipt](route/Final.json) covers five 30-second runs in headless Brave with WebGL 2 on an NVIDIA RTX 3070 Laptop GPU. Each generated 1,800 callback intervals. The test uses a single hero and 40 copies at each other setting. No interval exceeded 1.5 refresh periods. These results measure the desktop test scene at its display cadence. They do not predict an entire game or measure a phone.

| Configuration | Mean FPS | 95th percentile ms | Slowest ms |
|---|---:|---:|---:|
| Single near | 60.0 | 16.9 | 17.7 |
| Near × 40 | 60.0 | 16.8 | 17.9 |
| Middle × 40 | 60.0 | 16.9 | 17.8 |
| Far × 40 | 60.0 | 17.0 | 17.5 |
| Middle × 40 at 1266 × 585 | 60.0 | 17.0 | 17.4 |

## Earlier prop regression

![Vesper middle level reimport](route/Vesper.png)

The revised [Vesper recipe](../samples/studio/README.md) reproduced the original geometry hash. Near stayed at 24,556 triangles. Five printed markings transferred at middle and far. The middle dropped from 18,198 to 17,438 triangles. The far dropped from 11,748 to 11,008 and includes four projected screw heads. Their slots were sampled from the GLB colour and material textures. Far slots omit physical depth and parallax. No fresh timing claim is made for Vesper.

## Run the process

Install the [kit dependencies](../README.md#install). Start each job in a new directory. For an unknown artist use `python exercise.py route ../artist` and give them that folder alone. Keep the solution below out of the blind job. For a repeat of E use [the sample instructions](../samples/route/README.md). Follow [production and verification](../portable/RECEIPT.md) with `docs/route/Production.json`, `docs/route/Block.png` and `docs/studio/Hero.png`. The package includes all reviewer views and the original measurements. The private manifest and workstation file paths remain with the coordinator.
