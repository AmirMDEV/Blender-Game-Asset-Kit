# Vesper 9D · independent art review

| Previous microphone | Previous instrument |
| --- | --- |
| ![Red Vesper 9 in its yoke](study/E.png) | ![Red Morrow micrometer](luna/Final.png) |

The red Vesper reused Morrow's painted U-frame, bright knurled adjuster and paired-rivet plaque. Its hinge pins meet the tips of the narrow arms. Equally spaced horizontal blades obscure a flat backing. The mic lacks a visible connection or operator control. A few small material marks barely register on the whole object. The test rewarded consistency with a drawing that already prescribed the repeated shape. The original [Luna trial](TRANSFER.md) remains intact.

## A different way to operate the mic

| Clean | Used |
| --- | --- |
| ![Same mic before use](studio/Clean.png) | ![Handled microphone with worn paint](studio/Hero.png) |

This original design borrows desk operation and a press-to-talk control from the [Shure 444 guide](https://pubs.shure.com/view/guide/444/en-US.pdf#page=1). It uses an inclined casting, a short wired patch lead, a captured tilt joint and a vertical cage over recessed weave. The dimensions, badge and surfaces are original design choices. The static mesh cannot establish electrical operation or full mechanical travel.

| Front | Rear |
| --- | --- |
| ![Operator side](studio/Front.png) | ![Fasteners and lead](studio/Reverse.png) |
| ![Shell, screen and type](studio/Detail.png) | ![Unpainted form](studio/Clay.png) |

The shared shader applies flake boundaries, primer, exposed alloy and roughness independently of the underlying grain. In a matched 420-pixel-wide frame, 259 pixels changed around the crown, 43 on the cage, 180 at the chin, 139 on the key and 395 on the front edge. Each change reached 24 levels in at least one 8-bit colour channel. These hand-selected crops show visibility. A [separate reviewer](studio/Review.json) evaluated plausibility.

The reviewer scored identity, assembly and legibility 4/4 and function, wear and game transfer 3/4. No blockers. Two similar oval marks on the crown compete with more natural edge abrasion. From a low angle the key hides part of the lamp surround. The cable assumes a nearby desk socket. This is an iterative art-directed example. It does not establish a fresh one-pass Luna result.

## Distance switches

| Near | 420 px | 190 px |
| --- | --- | --- |
| ![Full mesh](studio/LOD0-Hero.png) | ![Mid mesh](studio/LOD1-Hero.png) | ![Far mesh](studio/LOD2-Hero.png) |
| 24,556 triangles | 18,198 triangles | 11,748 triangles |
| 2,525 px/m | 2,560 px/m | 2,632 px/m |

These are matched reimports shown at equal scale. The stated distances use projected pixel spans. The first export dropped the TALK label by mid and left a blank emblem at far. The revised version requires eight named parts. TALK, CH. 07 and LIVE read at mid. The wing survives at far. The rear 9D and screw slots disappear at mid. The rear screw heads disappear at far and the switch legend is too small to read reliably.

On the original red Vesper, adaptive geometry also reduced the middle and far counts from 23,652 and 23,100 to 11,896 and 9,000. Its near mesh retained 30,004 triangles. Its knurl used a separate normal transfer. Positions, normals, UVs and indices matched the old near level. The rebake changed 11 tangent components by about 0.0001 or less and one channel value by 2/255.

The revised design uses a separate 2048² atlas set for each level. Its disposable Blender exports had zero Khronos errors or warnings, zero positive-area UV overlaps and zero hard edges without UV splits. Listed densities are area-weighted medians. Review flags remain for thin triangles, triangles with no texel centre and coplanar index splits. The largest measured chord error was 0.399 px on supported rings. Tagged detail omissions and specular changes need visual review.

## Desktop timing

Five 30-second runs in headless Brave on one desktop GPU each averaged 60.0 FPS. The 99th-percentile GPU time in the narrow viewport was just over the 16.67 ms budget. A physical phone and native game engines were outside this run. Each GLB uses one primitive and carries its own textures. Test actual residency before keeping all three loaded together.

| Visible props | Level | CSS viewport | Callback p99 | GPU p99 |
| --- | --- | --- | --- | --- |
| 1 | 0 | 1280 × 720 | 17.1 ms | 3.58 ms |
| 40 | 0 | 1280 × 720 | 17.0 ms | 8.27 ms |
| 40 | 1 | 1280 × 720 | 17.0 ms | 6.79 ms |
| 40 | 2 | 1280 × 720 | 17.0 ms | 6.19 ms |
| 40 | 1 | 844 × 390 at 1.5 DPR | 16.9 ms | 16.88 ms |

[Measurements](studio/Results.json) · [Rebuild instructions](../samples/studio/README.md) · [Surface controls](../portable/WEAR.md) · [Geometry rules](../portable/ADAPTIVE.md) · [Review rubric](../portable/GRADE.md)
