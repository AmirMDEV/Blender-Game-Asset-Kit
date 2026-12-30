# Repeat orders, delivery quality and frame pacing

**The revised master passed art review and all 12 reimport comparisons. The desktop release check failed.** The five final cases missed the 60 FPS mean. Keep the build for review and testing.

## What changed for the artist

| GPT-6.2 Sol medium assignment | Uncached input | Generated | Image score | Target |
| --- | ---: | ---: | ---: | --- |
| Independent, including revision | 107,708 | 27,769 | 47.15 | Original |
| Guided, seven functions | 27,894 | 3,269 | 97.87 | Original, assembly faults inherited |
| Guided with revised fit | 32,676 | 2,997 | 97.36 | Revised, grip missed |
| Calibrated repeat | 2,866 | 700 | 98.45 | Revised |
| Production repeat with satin metal | 2,819 | 629 | 98.51 | New finish |

The final repeat used **97.73% fewer generated tokens** and **97.38% less uncached input** than the independent trial. [Worker token counts](trials/Tokens.json) use the last cumulative usage record from each isolated artist thread. Uncached input is total input minus cached input. The calls field counts usage records. This excludes the controller, reviews, tooling development and kit preparation. Each assignment ran once. These counts do not estimate a price or a time saving.

The product design moved into a tested recipe. Sol ran the short order and delivery commands. Scripts created fresh geometry and textures, measured clearances and checked each output. The reviewer evaluated the images independently. This is evidence for repeating a known prop. An unfamiliar product still needs modelling and art direction. The final master scored **92.42 against the original**. The two layouts differ most around the functional vents. [See the comparisons and decisions](RESULTS.md).

## Exported surfaces

| Mesh | Triangles | GLB bytes | KTX2 GLB bytes | Density in px/m | Thin faces | No texel centre |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Near | 10,048 | 11,581,332 | 13,041,172 | 2363.75–2364.30 | 572 | 13 |
| Middle | 3,676 | 2,302,328 | 2,576,436 | 648.97–649.04 | 176 | 22 |
| Distant | 2,008 | 734,280 | 765,300 | 337.99–338.02 | 136 | 58 |

Each mesh has one material and one primitive. All three passed the density test with zero detected positive-area UV overlaps, hard edges missing UV splits or tangent sign errors. Thin triangles and triangles containing no texel centre remain review items, particularly at small sizes. All three KTX2 variants uploaded successfully. Their full mip chains make the files larger here. Use the regular GLBs for the smaller downloads.

Rays against the actual near mesh measured **5.98 mm** behind all 36 slot centres. The 32 intervening strips remained solid. The near model terminates in a dark backing. The middle and distant models bake the vent appearance. In 12 Hero and Grazing checks at two widths per mesh, the minimum structural similarity was 0.83164. Additional side images measured 0.93137, 0.90321 and 0.88129 at 960, 420 and 190 pixels. [Delivery evidence and GLB hashes](trials/Delivery.json).

## Browser checks

Each case used 30 seconds of visible instances in headless Brave with WebGL 2 on an RTX 3070 Laptop GPU. All timing runs used the regular GLBs. The last case used a narrow desktop viewport. It provides no phone or full game measurement.

| Scene | Independent FPS | Earlier compact FPS | Production FPS | Frame p95 ms | Frame p99 ms | GPU p95 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| One near | 59.83 | 60.00 | 56.87 | 18.1 | 18.5 | 5.477 |
| 40 near | 60.00 | 60.00 | 56.81 | 18.2 | 18.5 | 6.033 |
| 40 middle | 60.00 | 58.92 | 56.83 | 18.2 | 18.6 | 7.485 |
| 40 distant | 60.00 | 56.80 | 56.78 | 18.2 | 18.5 | 7.313 |
| 40 middle, narrow | 60.00 | 56.75 | 56.85 | 18.2 | 18.5 | 7.342 |

Percentiles describe the production repeat. A p95 of 18.2 ms means 95% of measured intervals were at most 18.2 ms. GPU timers cover scene drawing. Frame intervals also include scheduling. [All runs](trials/Timing.json).

Run `python check_pacing.py` to measure the browser's animation clock with no scene. The same [empty Brave page](trials/Pacing.json) averaged 56.79 FPS. [Edge with an empty page](trials/EdgePacing.json) averaged 56.95 FPS. [Edge with 40 near instances](trials/EdgeNear.json) averaged 57.04 FPS. These results are consistent with a browser or host scheduling limit. They do not establish a specific cause. No clock correction was applied. `python kit.py verify BUILD --release` still requires all five means to reach 60.
