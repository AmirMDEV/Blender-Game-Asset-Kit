# Relay 04.2 Field render comparison

Use this check to answer one question. How closely do four registered renders reproduce the Field reference at 960 pixels wide?

From the kit root, run the comparator with Python 3.11 or later, NumPy, OpenCV and Pillow.

```text
python tools/compare.py reference renders review-01
python -B -m unittest discover -s tests -p test_compare.py -v
```

Both input folders must contain `Hero.png`, `Handle.png`, `Controls.png` and `Grazing.png`. The scorer reads only these names. Supply single, opaque, 8-bit RGB or RGBA PNGs with a 5∶4 aspect ratio and at least 960 × 768 pixels. Render with the same cameras, framing, lighting and colour management. The scorer makes no automatic alignment or exposure corrections.

Choose a new output folder for every run. Open `index.html` locally. It embeds the comparison frames and works offline. **Zoom** offers Fit, 2×, 4× and named regions. Scroll either enlarged frame to move both. Expand **Score details** to inspect each region. Zoom enlarges the measured pixels. Use the original files to inspect finer detail.

| Exit | Meaning |
| --- | --- |
| 0 | All limits met and the duplicate check passed or was explicitly waived |
| 1 | A score missed a limit or at least one view matched exactly. Both reports are available. |
| 2 | Invalid inputs, existing output folder or processing error. Discard incomplete output. |

Run `python tools/compare.py reference reference calibration --allow-identical` to verify a perfect match. The flag allows identical frames for calibration and leaves all score limits in force. Keep calibration runs separate from independent tests.

## Fixed method

1. Resize both images to 960 × 768 by area averaging. Compare each camera inside the fixed foreground rectangle in `tools/compare.py`. Apply the same measurements separately to 26 fixed local rectangles. The boxes include some background around curved silhouettes.
2. Measure structural similarity (SSIM) on grayscale luma from RGB using weights 0.299, 0.587 and 0.114. Compute means, variances and covariance with an 11 × 11 Gaussian window, standard deviation 1.5 pixels and reflected borders. Use the standard 8-bit SSIM constants 6.5025 and 58.5225. Average the window scores over the crop.
3. Measure RGB mean absolute error (MAE) over every pixel and channel in the crop, in 8-bit values. Round SSIM and MAE to six decimal places.
4. Calculate each score out of 100 and round to four decimals. The mean weights the four foreground scores equally. Local scores act as separate limits, so overlapping regions never add extra weight to the mean.

```text
score = 75 × max(0, SSIM) + 25 × max(0, 1 − RGB_MAE / 32)
```

The **mean must reach 95**, **each view 93** and **every local region 87**. The larger structural weight penalises displaced silhouettes, ribs, vents and text. The colour term costs roughly 0.78 points per code value up to an average error of 32. A lower local limit allows variation in small textured patches. The per-view and local limits prevent a good average from hiding an isolated defect.

| Camera | Foreground [left, top, right, bottom) | Local checks |
| --- | --- | --- |
| Hero | 132, 67, 826, 732 | Handle, lid and seam, front panel, side, guard |
| Handle | 146, 137, 874, 706 | Grip, hinge, yoke, mounting, charge pad, deck wear |
| Controls | 34, 51, 960, 693 | Plate, key, display, lamp, DC, USB, C1 scratches, AC, foot wear |
| Grazing | 170, 71, 817, 737 | Highlight, grooves, corner, vent, inputs, foot ribs |

## Calibration evidence and limits

The limits were set before scoring candidates. These controlled perturbations used only the four 1700 × 1360 Field images. Changes apply at comparison size unless stated otherwise. The table shows the mean and both minima rounded to two places.

| Perturbation | Mean | Lowest view | Lowest part | Similarity |
| --- | ---: | ---: | ---: | --- |
| Resize through 1150 × 920 by area averaging | 98.83 | 98.62 | 97.48 | Pass |
| Add Gaussian noise shared by RGB channels, σ = 2, seed 4 | 96.13 | 95.90 | 95.51 | Pass |
| Add 4 to all channels with clipping | 96.74 | 96.67 | 96.33 | Pass |
| Add 8 to all channels with clipping | 93.25 | 93.02 | 91.89 | Fail |
| Roll horizontally by one comparison pixel | 88.76 | 88.07 | 58.65 | Fail |
| Gaussian blur, 11 × 11, σ = 1.5 | 87.07 | 85.21 | 66.11 | Fail |

This is a strict reproduction test. The resampling and noise cases approximate small differences in rendering. They do not measure how a particular sample count affects a scene. One pixel of misregistration can fail the test even when a model looks convincing.

Blurring only the C1 rectangle with that same filter left Controls at 99.91 while its local score fell to 69.64. Blurring only the deck wear left Handle at 99.76 and the local score at 87.58, which still passed. No earlier clean build was used. Discrimination between that build and Field remains unverified. Inspect contact wear, markings, brushed metal and grip polish by eye, including the original full-resolution frames.

## Machine report

`report.json` contains the unabridged results. Standard output carries the same JSON without `views`.

- `schema_version` is 1. `comparison_size` is [width, height]. `thresholds` holds `mean`, `view` and `region`.
- `mean_score`, `min_view_score` and `min_region_score` summarise the scores. `similarity_pass` combines all three limits. `passed` also applies the duplicate rule.
- `identical_views` lists cameras whose PNG bytes or resized RGB pixels matched. `allow_identical` records the flag. A match can also arise from a deterministic rerender. Differences alone cannot prove independent work.
- `views` is keyed by camera name. Each entry includes `reference` and `candidate` with original `size` and file `sha256`, plus `byte_identical`, `pixel_identical` and a `regions` mapping keyed by part name.
- Views and regions both report `crop`, `ssim`, `rgb_mae`, `score` and `passed`. Crop coordinates start at the top left and exclude the right and bottom edges. A view passes when its foreground and all its parts meet their limits. The HTML rounds displayed values. Use JSON for boundary decisions.

The score cannot verify source provenance, mesh quality, materials under unseen lighting, game performance or artistic approval. Keep the source, build record and technical checks alongside the comparison.
