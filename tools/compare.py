"""Compare four registered Field renders offline. See docs/SCORING.md."""

import argparse
import base64
import hashlib
import io
import json
from pathlib import Path
import statistics

import cv2
import numpy as np
from PIL import Image


SIZE = (960, 768)
THRESHOLDS = {"mean": 95, "view": 93, "region": 87}

# Fixed pixel boxes in the comparison frame. The right and bottom edges are exclusive.
BOXES = {
    "Hero": ((132, 67, 826, 732), {
        "Handle": (249, 68, 732, 269),
        "Lid and seam": (141, 245, 807, 403),
        "Front panel": (161, 345, 652, 653),
        "Right side": (657, 353, 814, 637),
        "Lower guard": (468, 657, 675, 712),
    }),
    "Handle": ((146, 137, 874, 706), {
        "Grip ribs": (359, 223, 551, 304),
        "Left hinge": (202, 226, 348, 349),
        "Brushed yoke": (682, 354, 778, 497),
        "Right mounting": (622, 501, 831, 640),
        "Charge pad": (410, 430, 547, 507),
        "Deck wear": (226, 427, 344, 494),
    }),
    "Controls": ((34, 51, 960, 693), {
        "Nameplate": (319, 68, 658, 127),
        "Power key": (130, 205, 221, 314),
        "Display": (242, 190, 656, 335),
        "Lamp": (683, 215, 865, 303),
        "DC socket": (131, 388, 239, 511),
        "USB ports": (262, 386, 456, 534),
        "C1 scratches": (278, 406, 335, 437),
        "AC outlets": (484, 391, 873, 567),
        "Foot wear": (707, 642, 856, 672),
    }),
    "Grazing": ((170, 71, 817, 737), {
        "Yoke highlight": (549, 108, 682, 275),
        "Deck grooves": (324, 231, 572, 309),
        "Corner cap": (513, 355, 628, 431),
        "Vent slots": (620, 400, 785, 536),
        "Side inputs": (619, 552, 778, 644),
        "Foot ribs": (513, 660, 624, 714),
    }),
}


def read_frame(path):
    data = path.read_bytes()
    with Image.open(io.BytesIO(data), formats=["PNG"]) as image:
        w, h = image.size
        if w < SIZE[0] or w * SIZE[1] != h * SIZE[0]:
            raise ValueError(f"{path} is {w}x{h}. Expected 5:4 and at least 960x768.")
        # PNG IHDR records bit depth at byte 24. Pillow can silently convert RGB16.
        if image.mode not in ("RGB", "RGBA") or image.is_animated or data[24] != 8:
            raise ValueError(f"{path} must be a single 8-bit RGB or RGBA PNG.")
        if "transparency" in image.info or (
            image.mode == "RGBA" and image.getchannel("A").getextrema()[0] != 255
        ):
            raise ValueError(f"{path} must be fully opaque.")
        frame = cv2.resize(np.asarray(image.convert("RGB")), SIZE, interpolation=cv2.INTER_AREA)
    return frame, {"size": [w, h], "sha256": hashlib.sha256(data).hexdigest()}


def measure(a, b, box, limit):
    x0, y0, x1, y1 = box
    left, right = (frame[y0:y1, x0:x1] for frame in (a, b))
    x, y = (cv2.cvtColor(c.astype(np.float32), cv2.COLOR_RGB2GRAY).astype(np.float64)
            for c in (left, right))

    def smooth(channel):
        return cv2.GaussianBlur(channel, (11, 11), 1.5)

    mx, my = smooth(x), smooth(y)
    variance = smooth(x*x + y*y) - mx*mx - my*my
    covariance = smooth(x*y) - mx*my
    luminance = (2*mx*my + 6.5025) / (mx*mx + my*my + 6.5025)
    structure = (2*covariance + 58.5225) / (variance + 58.5225)
    ssim = round(float(np.clip((luminance * structure).mean(), -1, 1)), 6)
    mae = round(float(cv2.absdiff(left, right).mean()), 6)
    score = round(75 * max(0, ssim) + 25 * max(0, 1 - mae / 32), 4)
    return {"crop": list(box), "ssim": ssim, "rgb_mae": mae,
            "score": score, "passed": score >= limit}


def evaluate(reference, candidate, allow_identical=False):
    missing = [folder / f"{name}.png" for folder in (reference, candidate)
               for name in BOXES if not (folder / f"{name}.png").is_file()]
    if missing:
        raise ValueError("Missing files\n" + "\n".join(map(str, missing)))
    views, frames, identical = {}, {}, []
    for name, (crop, regions) in BOXES.items():
        a, source = read_frame(reference / f"{name}.png")
        b, target = read_frame(candidate / f"{name}.png")
        frames[name] = (a, b)
        local = {part: measure(a, b, box, THRESHOLDS["region"]) for part, box in regions.items()}
        view = measure(a, b, crop, THRESHOLDS["view"])
        view.update(reference=source, candidate=target, regions=local,
                    byte_identical=source["sha256"] == target["sha256"],
                    pixel_identical=np.array_equal(a, b))
        if view["pixel_identical"] or view["byte_identical"]:
            identical.append(name)
        view["passed"] = view["passed"] and all(item["passed"] for item in local.values())
        views[name] = view
    scores = [v["score"] for v in views.values()]
    mean = round(statistics.fmean(scores), 6)
    similar = mean >= THRESHOLDS["mean"] and all(v["passed"] for v in views.values())
    return {
        "schema_version": 1, "comparison_size": list(SIZE), "thresholds": THRESHOLDS,
        "mean_score": mean, "min_view_score": min(scores),
        "min_region_score": min(r["score"] for v in views.values() for r in v["regions"].values()),
        "similarity_pass": similar, "identical_views": identical, "allow_identical": allow_identical,
        "passed": similar and (allow_identical or not identical), "views": views,
    }, frames


STYLE = """
* { box-sizing: border-box }
:root { color-scheme: dark; background: #111; color: #f1f1f1; font: 1rem/1.45 system-ui;
        font-variant-numeric: tabular-nums }
body { max-width: 126rem; margin: auto; padding: clamp(.8rem, 2vw, 2.5rem) }
header, .bar { display: flex; gap: .5rem 2rem; align-items: center; flex-wrap: wrap;
               justify-content: space-between }
h1, h2, p, figure { margin: 0 }
h1 { font-size: clamp(1.35rem, 2.2vw, 2.1rem); letter-spacing: -.025em }
h2 { font-size: 1.25rem; font-weight: 600 }
h2 span, p, figcaption, th { color: #ccc; font-weight: 400 }
p { margin-top: .35rem }
section { margin-top: 1.4rem; padding-top: .75rem; border-top: 1px solid #464646 }
label:not([hidden]) { display: flex; align-items: center; gap: .6rem; max-width: 100% }
select { min-width: 0; min-height: 2.75rem; font: inherit; color: inherit; background: #252525;
         padding: .4rem .65rem; border: 1px solid #777; border-radius: .3rem }
summary, select { cursor: pointer }
summary { padding: .75rem 0 }
:focus-visible { outline: 2px solid currentColor; outline-offset: 2px }
.pair { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: clamp(.6rem, 1vw, 1rem);
        margin: .7rem auto 0; max-width: min(121rem, 165vh) }
figure { min-width: 0 }
figcaption { margin-bottom: .4rem; overflow-wrap: anywhere }
.pane { width: 100%; aspect-ratio: 5 / 4; overflow: auto }
img { display: block; width: 100%; height: auto }
table { border-collapse: collapse; width: 100%; text-align: right }
th, td { border-top: 1px solid #393939; padding: .45rem .3rem }
th:first-child { text-align: left }
td:last-child { font-weight: 600 }
@media(max-width: 34rem) {
  table { font-size: .875rem }
  th, td { padding-inline: .2rem }
  figcaption span { display: block }
}
"""


# Use the same normalised centre in both panes, including after window resizing.
SCRIPT = """
for (const section of document.querySelectorAll('section')) {
  const panes = [...section.querySelectorAll('.pane')];
  const zoom = section.querySelector('select');
  let cx = .5, cy = .5;
  function align(pane) {
    pane.scrollLeft = cx * pane.scrollWidth - pane.clientWidth / 2;
    pane.scrollTop = cy * pane.scrollHeight - pane.clientHeight / 2;
  }
  function update() {
    const box = zoom.value.split(',').map(Number);
    let scale = box[0];
    if (box.length === 4) {
      const [l, t, r, b] = box;
      cx = (l + r) / 1920;
      cy = (t + b) / 1536;
      scale = Math.max(1, Math.min(10, 920 / (r-l), 736 / (b-t)));
    } else if (scale === 1) {
      cx = cy = .5;
    }
    for (const pane of panes) {
      pane.firstElementChild.style.width = scale * 100 + '%';
      pane.tabIndex = scale === 1 ? -1 : 0;
      align(pane);
    }
  }
  panes.forEach((pane, i) => {
    pane.addEventListener('scroll', () => {
      cx = (pane.scrollLeft + pane.clientWidth / 2) / pane.scrollWidth;
      cy = (pane.scrollTop + pane.clientHeight / 2) / pane.scrollHeight;
      align(panes[1-i]);
    });
  });
  new ResizeObserver(() => panes.forEach(align)).observe(panes[0]);
  zoom.addEventListener('change', update);
  zoom.parentElement.hidden = false;
  update();
}
"""


def figure(name, side, pixels, size):
    buffer = io.BytesIO()
    Image.fromarray(pixels).save(buffer, format="PNG", compress_level=2)
    data = base64.b64encode(buffer.getvalue()).decode("ascii")
    return f"""<figure>
      <figcaption>{side} <span>· {size[0]} × {size[1]}</span></figcaption>
      <div class="pane" role="region" aria-label="{name} {side}">
        <img alt="{name} {side} render" src="data:image/png;base64,{data}">
      </div></figure>"""


def view_html(name, view, pair):
    options = ['<option value="1">Fit</option>', '<option value="2">2×</option>',
               '<option value="4">4×</option>']
    rows = []
    for part, metric in [("Foreground", view), *view["regions"].items()]:
        coords = ",".join(map(str, metric["crop"]))
        options.append(f'<option value="{coords}">{part}</option>')
        limit = THRESHOLDS["view" if part == "Foreground" else "region"]
        status = "Below" if metric["score"] < limit else "Met"
        rows.append(f"""<tr><th scope="row">{part}</th><td>{metric['ssim']:.4f}</td>
            <td>{metric['rgb_mae']:.2f}</td><td>{metric['score']:.2f}</td>
            <td>{status}</td></tr>""")
    images = "".join(figure(name, side.title(), pixels, view[side]["size"])
                     for side, pixels in zip(("reference", "candidate"), pair))
    failed = sum(not r["passed"] for r in view["regions"].values())
    summary = "Score details" + (f" · {failed} below the part minimum" if failed else "")
    verdict = "Met" if view["passed"] else "Below threshold"
    return f"""<section>
      <div class="bar"><h2>{name} <span>· {view['score']:.2f} · {verdict}</span></h2>
        <label hidden>Zoom <select aria-label="{name} zoom">{''.join(options)}</select></label></div>
      <div class="pair">{images}</div>
      <details><summary>{summary}</summary>
      <table aria-label="{name} comparison">
        <thead><tr><th>Area</th><th>SSIM</th><th>RGB MAE</th><th>Score</th><th>Limit</th></tr></thead>
        <tbody>{''.join(rows)}</tbody></table></details>
    </section>"""


def render_html(report, frames):
    verdict = "Passed" if report["passed"] else "Failed"
    message = ""
    if report["identical_views"]:
        policy = "Allowed for calibration" if report["allow_identical"] else "Rejected"
        message = f"<p><strong>{policy} · identical pixels in {', '.join(report['identical_views'])}.</strong></p>"
    sections = "".join(view_html(name, view, frames[name]) for name, view in report["views"].items())
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'; script-src 'unsafe-inline'">
<title>Relay 04.2 Field · Render comparison</title><style>{STYLE}</style></head>
<body><main>
  <header><h1>Relay 04.2 Field</h1><strong>{verdict} · Mean {report['mean_score']:.2f} / 100</strong></header>
  {message}
  <p>Minimum scores · Mean {THRESHOLDS['mean']} · Each view {THRESHOLDS['view']} · Each part {THRESHOLDS['region']}</p>
  <p>Image similarity alone cannot establish independent work or artistic quality.</p>
  {sections}
  <p>All comparisons use 960 × 768 pixels. Higher SSIM means closer structure. Lower RGB MAE means closer colour.</p>
</main><script>{SCRIPT}</script></body></html>"""


def main(args=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("output", type=Path, help="New directory for index.html and report.json")
    parser.add_argument("--allow-identical", action="store_true",
                        help="Allow matching pixels for calibration only")
    opts = parser.parse_args(args)
    try:
        if opts.output.exists():
            raise ValueError(f"Output already exists. Choose a new directory. {opts.output}")
        report, frames = evaluate(opts.reference, opts.candidate, opts.allow_identical)
        html = render_html(report, frames)
        opts.output.mkdir(parents=True)
        (opts.output / "index.html").write_text(html, encoding="utf-8")
        with (opts.output / "report.json").open("x", encoding="utf-8") as file:
            json.dump(report, file, indent=2, allow_nan=False)
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError, cv2.error) as error:
        parser.error(str(error))
    print(json.dumps({k: v for k, v in report.items() if k != "views"}))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
