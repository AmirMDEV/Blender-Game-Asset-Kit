# Independent visual review

## Reviewer

Open every PNG. Start with Hero at normal viewing size before zooming. Inspect the candidate from both sides, then compare the previous version (Baseline) and a different product (Unrelated). Check Clean if supplied. Judge how the parts work and how their shapes and finishes tell the product's story. A shared camera or light says nothing about a shared design.

Fill in `card.json` with your own reviewer ID. Keep the pack ID and all rows. Use integers. Each observation needs at least 25 characters, the view names below and a specific visible feature, location and consequence. Record the strongest counterexample you find. Write any release-stopping defect in `blocker`, otherwise leave it empty. If evidence is insufficient, score 0 and explain what's missing.

| Score | Meaning |
| --- | --- |
| 0 | Cannot verify this property, or it is absent. |
| 1 | The failure dominates the normal view or makes the product impossible to operate. |
| 2 | A specific visible problem needs another pass. Name the part and correction. |
| 3 | Holds up under comparison. Minor imperfections do not undermine the stated test. |
| 4 | Convincing even at close range. Cite the fine detail that supports the higher score. |

| Row | Cite these views by name | What to inspect |
| --- | --- | --- |
| identity | Hero, Baseline, Unrelated | Mentally remove branding and paint. Compare silhouette, section changes, trim, fasteners and material hierarchy. Would the other product's housing or controls look interchangeable? A copied design with a new accent colour fails. |
| function | Front | Trace a real action from grip to moving part to working face. Check travel, clearance, scale direction and access. Decorative machinery with no plausible operating path fails. |
| assembly | Reverse, Clay | Follow joints around the back. Look for floating fittings, intersections, sealed openings and seams that vanish under paint. Check how each part would be attached. |
| legibility | Detail | Read the actual markings and track spacing around curves. Inspect cut edges, knurl, brushing direction, seams and material boundaries. Contrast alone cannot rescue illegible graduations or stretched detail. |
| wear | Hero, plus Clean when present | Locate handling polish, edge abrasion or trapped residue at normal size. Compare a high-contact area with a protected area. Confirm that the marks follow use and survive outside the close-up. Uniform noise, arbitrary chips and marks visible only at extreme zoom fail. |
| game, when present | LOD0, LOD1, LOD2 | Compare each level's Hero, Front and Reverse against the corresponding Master in the same series. Check silhouette, highlights, seams, scale marks and wear. Report where detail first breaks down. At reduced size reject missing functional shapes, broken shading or lost material identity. |

Any blocker or row below 3 fails the review. No averaging. Save the completed card even when the result fails.

## Coordinator

Use fresh studio PNGs, a prior attempt at this product and a genuinely different product. For a wear study include a locked-camera render of the same model with wear disabled. Keep the original files in place. Use a new pack directory each time.

```sh
python -B portable/grade.py prepare ../trial-01 --proof ../Proof --baseline ../prior.png --unrelated ../other.png --maker artist-01 --clean ../clean.png --game ../Review
python -B portable/grade.py check ../trial-01 --require-game
```

Proof requires `Master-{Hero,Front,Reverse,Detail,Clay}.png`. The optional game directory requires the three studio views Hero, Front and Reverse for Master and each of LOD0, LOD1 and LOD2. Omit `--clean` when unavailable. Omit both `--game` and `--require-game` for master-only review.

Give a separate reviewer only the pack's `Review/` folder. Withhold the maker's identity, prior grades and build notes. Return the completed card to its original location. Keep `manifest.json` private because it records local paths and the maker's ID. Recheck after any source change. A new render needs a fresh pack and review.

The checker verifies file hashes, declared IDs, required evidence fields and scores. It cannot authenticate the reviewer, prove that they opened the images, detect baked-in identity clues, verify that a PNG came from a particular mesh or judge aesthetics. Keep geometry, export and performance checks separate.
