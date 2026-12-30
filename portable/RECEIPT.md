# Verify a paired delivery

## Production card

From the coordinator checkout use the Python environment and dependencies in the kit README. Issue an exercise into a new folder. After the artist's single paired proof, run the following commands in order. Choose a new destination for each attempt. BASE and OTHER are PNGs of the baseline and an unrelated prop.

```sh
python -B portable/produce.py build ARTIST/Issued OUTPUT POLICY.json --profile
python -B portable/produce.py review ARTIST/Issued OUTPUT POLICY.json --baseline BASE.png --other OTHER.png --maker ARTIST_ID
# An independent reviewer opens every PNG in OUTPUT/Pack/Review and fills card.json.
python -B portable/produce.py verify ARTIST/Issued OUTPUT POLICY.json --profile
```

Set the policy before the build. Match front direction, aspect and exposure across proofs. Supply maximum triangles, atlas size, switch spans, required and protected names, mandatory transfers, and normalized wear regions in the camera frame. Check `Wear.json` even on failure. The earlier proof verifies the drawing. The production commands also check the issued input list and recompile an artist plan when present. The conversion stage runs the real exporter and reimports. Its output is a candidate until the independent review and receipt pass. A value below 3 on any criterion or any blocker rejects the job.

Keep the original evidence directory intact. `Final.json` is a compact record. Repeating verification on identical input compares it to the original receipt. Clean up any personal paths in copies intended for distribution. To package those copies run `python portable/bundle.py ASSETS.zip --from-folder CURATED` and verify with `python portable/bundle.py ASSETS.zip`. Files are sorted with fixed timestamps. This guarantees repeatable packaging of identical bytes with the same compression library. Blender saves and render noise can differ across machines.

## Standalone verifier

Run from the kit root in the kit Python environment. Use the issued job from [paired proof](FORM.md), the output folder from [delivery](EXPORT.md) and the parent of the anonymous [review folder](GRADE.md). Keep the original files in place. The private review manifest refers to them by absolute path.

```sh
python -B portable/receipt.py Issued Delivery Blind Receipt.json --require-profile
```

Use a new output filename. A successful check writes a deterministic JSON receipt and exits 0. A rejected submission exits nonzero without issuing a receipt. Keep the receipt with the exact evidence set. Rerun into a new file and compare the two receipts after a handoff.

## Evidence needed

1. Run proof with `--paired` and a drawing that requires artist choices. The check compares issued sources and inspection hashes, recomputes the detail decisions, checks both masters against their inspections, and requires matching geometry and an unworn control. Earlier paired proofs without `cleanInspection` get their first clean inspection hash at receipt time.
2. Run delivery with `--require-parts` listing every part that must survive at every distance. Use the current exporter and delivery script. Older reports without game image, validator and UV hashes cannot pass. Each GLB must match its level, face groups and audit. A transferred print can stand in for a named part only when the exporter records the mark leaving geometry, a retained host and a successful transfer at that distance.
3. Prepare the review with `--proof Issued/Proof --clean Issued/Clean/Proof/Master-Hero.png --game Delivery/Review` and the required comparison images. Give the reviewer only `Blind/Review`. The receipt calls the rubric checker with game review required. It matches each submission image to the original path and bytes and recomputes the metadata-stripped image hash, including both comparison copies.
4. Use delivery's `--profile` and the receipt's `--require-profile` to require 60 mean frames per second across all five desktop browser loads. The checker verifies capture duration, active props, GLB identity and frame summaries even when profiling is optional. Without the flag, unmeasured timing stays `unmeasured` and a measured miss is a warning. The mobile viewport still uses the desktop GPU.

## Reading the result

`passed` covers mechanical checks, the accepted scorecard and any requested timing gate. Inspect `hasWarnings` separately. Counts point to inspection warnings, export warnings, skipped prints, validator warnings, surface review flags and missed timing. Read the corresponding source reports for specifics. The receipt omits local paths, reviewer names and free text.

This check compares records and files. It does not rerun Blender, independently identify the reviewer, establish the origin of the comparison images or prove a print is legible. A reviewer still needs to judge the renders. The hashes detect stale or mixed evidence and do not authenticate an issuer.

Run `python -B -m unittest tests.test_receipt -v` for repeatability, tamper and capture checks.
