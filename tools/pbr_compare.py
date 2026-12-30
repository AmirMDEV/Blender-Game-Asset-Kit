"""Compare complete Relay 03 or Morrow GLBs in the offline Babylon.js studio.

python tools/pbr_compare.py --model relay-03 --original source.glb --optimized LOD0.glb \
    --flat Flat.glb --browser BRAVE_EXE --deps FOLDER_WITH_NODE_MODULES --out NEW_FOLDER

Flat.glb is an optional control with only the new normal-map texels neutralised.
For a renderer self-check, pass the original twice, omit --flat and add --calibrate.
"""

import argparse
import base64
import hashlib
import io
import json
from pathlib import Path
import struct

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

from runtime_probe import asset_data, studio


SIZE = 1024
# Fixed screening thresholds. Close-ups expose sub-pixel phase and parallax changes.
LIMITS = {"whole": {"min_ssim": .98, "min_iou": .995, "max_rgb_mae": 4},
          "macro": {"min_ssim": .90, "min_iou": .97, "max_rgb_mae": 10}}
MODELS = {"relay-03": "Relay 03", "morrow": "Morrow No. 7", "auto": "Relief bake"}


def automatic_views(path, patches=None, screen=1024):
    """Freeze views from the untouched source before evaluating any candidate."""
    from relief import opportunities, read_mesh
    if patches is None:
        surfaces, rings, _ = opportunities(path,screen)
        # Standalone diagnostic views use the first trial. During qualification
        # the caller passes the exact selected batch, including partial retries.
        patches = rings + surfaces[:4]
    _, _, m, attr, _ = read_mesh(path)
    v = attr(m["attributes"]["POSITION"])
    tri = attr(m["indices"]).reshape(-1,3)
    center = (v.max(0)+v.min(0))/2
    span = float(np.linalg.norm(np.ptp(v,axis=0)))
    def camera(name, eye, at, width, kind="whole", grazing=False):
        return dict(name=name, center=at.tolist(), eye=list(eye), width=width, height=SIZE,
                    distance=max(1.,span*2), kind=kind, intensity=4.6 if grazing else 3.1,
                    key=[-.98,-.16,-.14] if grazing else [.74,-1,-.91])
    rows=[camera(name,eye,center,span*1.08) for name,eye in
          [("Front",[0,0,1]),("Three-quarter",[.62,.35,1]),("Rear",[0,0,-1])]]
    for i,patch in enumerate(patches):
        if patch.get("kind") in ("surface","curved"):
            region = v[tri[patch["indices"]]]
            at = (region.max((0,1))+region.min((0,1)))/2
            width = max(float(np.linalg.norm(np.ptp(region, axis=(0,1))))*1.4, span*.08)
            normal, tangent = patch["normal"], patch["tangent"]
            # Both cameras and lights follow the original surface in world space.
            for title, angle in (("face", .18), ("grazing", 1.35)):
                eye = normal + tangent*angle + .11*np.cross(normal,tangent)
                row = camera(f"Surface {i+1} {title}", eye.tolist(), at, width, "macro", True)
                row.update(key=(.9*tangent-.32*normal).tolist(), patch=i)
                rows.append(row)
            continue
        grip=patch["grid"].reshape(-1,3)
        at=(grip.max(0)+grip.min(0))/2
        width=float(np.linalg.norm(np.ptp(grip,axis=0)))*1.06
        eye=[.12,.21,1.] if patch["axis"]!=2 else [1.,.24,.1]
        rows.append(dict(camera(f"Sweep {i+1}",eye,at,width,"macro",True), patch=i))
    if len(rows)==3:
        raise ValueError("No qualifying relief on the source")
    return rows


def views(model):
    """Fixed glTF Y-up metres. No per-variant registration or auto-framing."""
    relay = model == "relay-03"
    center = [0, .162, .0026] if relay else [.0435, .0165, 0]
    width, height = (.414, 896) if relay else (.135, 444)

    def view(name, eye, width, height, target=center, grazing=False):
        return dict(name=name, center=target, eye=eye, width=width, height=height,
                    kind="whole" if target is center else "macro",
                    key=[-.98, -.16, -.14] if grazing else [.74, -1, -.91],
                    intensity=4.6 if grazing else 3.1)

    whole = [view("Front", [0, 0, 1], width, height),
             view("Three-quarter", [.62, .35, 1], .50 if relay else .127, 952 if relay else 600),
             view("Rear", [0, 0, -1], width, height)]
    if relay:
        return whole + [view("Grip", [0, .23, 1], .182, 250, [0, .308, 0]),
                        view("Grip in grazing light", [.51, .25, 1], .083, 524, [0, .308, 0], True)]
    return whole + [view("Barrel", [0, .23, 1], .029, 726, [.077, .032, 0]),
                    view("Ratchet in grazing light", [.36, .25, 1], .019, 784, [.097, .032, 0], True)]


def validate_control(optimized, flat):
    """Compare every GLB view and descriptor except layout offsets and normal bytes."""
    def unpack(raw):
        end = 20 + struct.unpack_from("<I", raw, 12)[0]
        doc = json.loads(raw[20:end])
        normal = doc["materials"][0]["normalTexture"]["index"]
        index = doc["images"][doc["textures"][normal]["source"]]["bufferView"]
        doc["buffers"][0].pop("byteLength")
        for i, view in enumerate(doc["bufferViews"]):
            start = end + 8 + view.pop("byteOffset", 0)
            data = raw[start:start + view.pop("byteLength")]
            if i == index:
                image = Image.open(io.BytesIO(data)).convert("RGB")
            else:
                view["sha256"] = hashlib.sha256(data).hexdigest()
        return doc, image

    a, normal = unpack(optimized)
    b, neutral = unpack(flat)
    if a != b or normal.size != neutral.size:
        raise ValueError("Control must match optimized GLB except for normal texels")
    x, y = np.asarray(normal), np.asarray(neutral)
    changed = np.any(x != y, axis=2)
    if not changed.any() or np.max(np.abs(y[changed].astype(int) - [128, 128, 255])) > 1:
        raise ValueError("Control must neutralise only the changed normal texels")
    return {"normal_size": normal.size, "neutralised_texels": int(changed.sum())}


def render(args, files, cameras):
    deps = args.deps / "node_modules"
    html = (b'<canvas></canvas><script src="/engine.js"></script>'
            b'<script src="/loader.js"></script>')
    assets = {"/": ("text/html", html),
              "/engine.js": ("text/javascript", (deps/"babylonjs/babylon.js").read_bytes()),
              "/loader.js": ("text/javascript", (deps/"babylonjs-loaders/babylon.glTFFileLoader.min.js").read_bytes()),
              "/studio.hdr": ("image/vnd.radiance", studio())}
    for name, data in files.items():
        assets[f"/{name}.glb"] = ("model/gltf-binary", data)
    host = "http://127.0.0.1"

    def serve(route):
        path = route.request.url.removeprefix(host)
        if path not in assets or route.request.url != host + path:
            return route.abort()
        mime, body = assets[path]
        return route.fulfill(content_type=mime, body=body)

    script = Path(__file__).with_suffix(".js").read_text(encoding="utf-8")
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=str(args.browser.resolve(strict=True)),
                                     headless=True, args=["--enable-gpu"], chromium_sandbox=True)
        page = browser.new_page(service_workers="block")
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        page.route("**/*", serve)
        page.goto(host + "/")
        report = page.evaluate("params => Promise.race([(" + script + ")(params),"
                               "new Promise((_,reject)=>setTimeout(()=>reject(Error('Render timeout')),90000))])",
                               dict(views=cameras, assets=list(files), size=SIZE))
        report.update(browser=args.browser.name, version=browser.version,
                      studio_sha256=hashlib.sha256(assets["/studio.hdr"][1]).hexdigest())
        browser.close()
    if errors:
        raise RuntimeError(errors[:3])
    frames = {}
    for name, captures in report.pop("frames").items():
        frames[name] = []
        for capture, camera in zip(captures, cameras, strict=True):
            image = Image.open(io.BytesIO(base64.b64decode(capture)))
            if image.size != (SIZE, SIZE) or image.mode != "RGBA":
                raise ValueError("Expected RGBA capture at fixed resolution")
            top = (SIZE - camera["height"]) // 2
            frame = np.asarray(image.crop((0, top, SIZE, SIZE - top)))
            alpha = frame[..., 3] >= 128
            if alpha.mean() < .05 or (camera["kind"] == "whole" and
                                      (alpha[[0, -1]].any() or alpha[:, [0, -1]].any())):
                raise ValueError(f"Empty or clipped view {name}/{camera['name']}")
            frames[name].append(frame)
    return frames, report


def measure(a, b):
    """Gaussian luminance SSIM with *only* shared foreground samples in each window."""
    left, right = (img[..., 3] >= 128 for img in (a, b))
    mask = left & right
    if not mask.any():
        raise ValueError("No common foreground")

    def blur(x):
        return cv2.GaussianBlur(x, (11, 11), 1.5)[mask]

    weight = blur(mask.astype(np.float64))
    x, y = (cv2.cvtColor(img, cv2.COLOR_RGBA2GRAY).astype(np.float64) * mask for img in (a, b))
    mx, my = blur(x) / weight, blur(y) / weight
    covariance = blur(x*y) / weight - mx*my
    variance = blur(x*x + y*y) / weight - mx*mx - my*my
    luminance = (2*mx*my + 6.5025) / (mx*mx + my*my + 6.5025)
    contrast = (2*covariance + 58.5225) / (variance + 58.5225)
    error = cv2.absdiff(a, b)[mask, :3]
    return {"ssim": round(float(np.clip((luminance * contrast).mean(), -1, 1)), 7),
            "silhouette_iou": round(float(mask.sum() / (left | right).sum()), 7),
            "rgb_mae": round(float(error.mean()), 6),
            "pixels_over_8_pct": round(float((error.max(axis=1) > 8).mean() * 100), 5),
            "foreground_pixels": int(mask.sum())}


def compare(frames, cameras):
    results = []
    for i, camera in enumerate(cameras):
        original, optimized = frames["original"][i], frames["optimized"][i]
        metrics = measure(original, optimized)
        limits = LIMITS[camera["kind"]]
        passed = (metrics["ssim"] >= limits["min_ssim"] and
                  metrics["silhouette_iou"] >= limits["min_iou"] and
                  metrics["rgb_mae"] <= limits["max_rgb_mae"])
        row = dict(camera=camera, original_vs_optimized=metrics, passed=passed)
        if "flat" in frames:
            row.update(original_vs_flat=measure(original, frames["flat"][i]),
                       optimized_vs_flat=measure(optimized, frames["flat"][i]))
        results.append(row)
    return results


def sheet(model, frames, rows, calibration):
    width, gap = 512, 10
    height = 76 + sum(row["camera"]["height"] // 2 + 36 for row in rows)
    result = Image.new("RGB", ((width+gap)*len(frames) + gap, height), "#121921")
    draw = ImageDraw.Draw(result)
    title = MODELS[model] + ("   /   Calibration" if calibration else "   /   PBR comparison")
    draw.text((gap, 8), title, "#f2f5fa", font=ImageFont.load_default(24))
    headings = ["Original", "Repeat" if calibration else "Optimized", "Optimized without new normals"]
    label = ImageFont.load_default(17)
    for j, name in enumerate(frames):
        draw.text((gap + j*(width+gap), 46), headings[j], "#a7c9ea", font=label)
    y = 68
    for i, row in enumerate(rows):
        m = row["original_vs_optimized"]
        line = f"{row['camera']['name']}     /     SSIM {m['ssim']:.4f}      IoU {m['silhouette_iou']:.4f}"
        draw.text((gap, y+6), line, "#d9e2ec", font=label)
        y += 36
        for j, photos in enumerate(frames.values()):
            photo = Image.fromarray(photos[i])
            tile = Image.new("RGB", photo.size, "#424c58")
            tile.paste(photo, mask=photo.getchannel("A"))
            result.paste(tile.resize((width, photo.height // 2), Image.Resampling.LANCZOS),
                         (gap + j*(width+gap), y))
        y += photo.height // 2
    return result


def main(argv=None, patches=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True, choices=MODELS)
    for flag in ("original", "optimized", "browser", "deps", "out", "flat"):
        parser.add_argument("--" + flag, type=Path, required=flag != "flat")
    parser.add_argument("--calibrate", action="store_true")
    parser.add_argument("--calibrate-from", type=Path,
                        help="Repeat a saved comparison's cameras on its unchanged original")
    parser.add_argument("--screen-px", type=int, default=1024)
    args = parser.parse_args(argv)
    if args.out.exists():
        parser.error("Output directory already exists")
    files = {"original": asset_data(args.original), "optimized": asset_data(args.optimized)}
    if args.calibrate != (files["original"] == files["optimized"]) or (args.calibrate and args.flat):
        parser.error("Use --calibrate only for identical inputs without --flat")
    if args.calibrate_from:
        earlier=json.loads(args.calibrate_from.read_bytes())
        if not args.calibrate or earlier['sha256']['original']!=hashlib.sha256(files['original']).hexdigest():
            parser.error('Calibration needs the same source and --calibrate')
        cameras=[v['camera'] for v in earlier['views']]
        if not cameras or earlier['width']!=SIZE:
            parser.error('Expected a complete comparison at the current resolution')
    else:
        cameras = automatic_views(args.original, patches, args.screen_px) if args.model=="auto" else views(args.model)
    control = None
    if args.flat:
        files["flat"] = asset_data(args.flat)
        control = validate_control(files["optimized"], files["flat"])
    frames, report = render(args, files, cameras)
    rows = compare(frames, cameras)
    passed = all(row["passed"] for row in rows)
    if args.calibrate:
        passed = all(np.array_equal(a, b) for a, b in zip(frames["original"], frames["optimized"]))
    report.update(model=args.model, calibration=args.calibrate, control=control,
                  sha256={name: hashlib.sha256(data).hexdigest() for name, data in files.items()},
                  width=SIZE, limits=LIMITS, views=rows, passed=passed,
                  measurement="SSIM and RGB errors use shared foreground at alpha >= 128. "
                              "IoU uses silhouette union. Only original vs optimized is scored.")
    contact = sheet(args.model, frames, rows, args.calibrate)
    args.out.mkdir(parents=True)
    contact.save(args.out / "comparison.webp", lossless=True, method=3)
    (args.out / "comparison.json").write_text(json.dumps(report, indent=2, allow_nan=False), encoding="utf-8")
    print(json.dumps({k:v for k,v in report.items() if k not in ("views", "sha256")}))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
