"""Offline Babylon.js asset probe. Both profiles use the host GPU and desktop Brave."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import struct

from playwright.sync_api import sync_playwright

from web_smoke import summary


def studio():
    """Original analytic softboxes and horizon, stored as a flat Radiance RGBE panorama."""
    w, h = 256, 128
    pixels = bytearray(f"#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n-Y {h} +X {w}\n".encode())
    for row in range(h):
        v = (row + .5) / h
        for col in range(w):
            u = (col + .5) / w
            room = .07 + .21 * max(0, 1 - abs(v - .45) * 3.5)
            key = 3.8 if .08 < u < .29 and .18 < v < .44 else 0
            rim = 5 if .64 < u < .69 and .1 < v < .49 else 0
            fill = 1.8 if .79 < u < .89 and .27 < v < .49 else 0
            roof = 1.35 if .09 < v < .19 else 0
            rgb = (room + key + .85*rim + fill + roof,
                   room + .97*key + .95*rim + fill + roof,
                   room + .94*key + rim + fill + roof)
            exponent = math.frexp(max(rgb))[1]
            pixels.extend(int(c * 2**(8 - exponent)) for c in rgb)
            pixels.append(exponent + 128)
    return bytes(pixels)


def asset_data(file):
    raw = file.read_bytes()
    if len(raw) < 20 or raw[:8] != b"glTF\x02\0\0\0" or raw[16:20] != b"JSON":
        raise ValueError("Expected a binary glTF 2.0 file")
    size = struct.unpack_from("<I", raw, 12)[0]
    doc = json.loads(raw[20:20+size])
    if not doc.get("textures") or not doc.get("materials") or not doc.get("images"):
        raise ValueError("Expected a textured prop")
    if any("uri" in x for x in doc.get("buffers", []) + doc.get("images", [])):
        raise ValueError("Embed all resources inside the GLB")
    if len(doc["meshes"]) != 1 or doc.get("skins") or doc.get("animations"):
        raise ValueError("The probe expects one textured rigid mesh")
    return raw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--browser", type=Path, required=True)
    parser.add_argument("--deps", type=Path, required=True, help="folder containing pinned node_modules")
    parser.add_argument("--out", type=Path, required=True, help="new output directory")
    parser.add_argument("--profile", choices=("desktop", "mobile-viewport"), default="desktop")
    parser.add_argument("--count", type=int, default=40)
    parser.add_argument("--seconds", type=int, default=30)
    args = parser.parse_args()
    if not 1 <= args.count <= 512 or not 2 <= args.seconds <= 300:
        parser.error("count 1..512, seconds 2..300")
    w, h, dpr = (1280, 720, 1) if args.profile == "desktop" else (844, 390, 1.5)
    code = args.deps / "node_modules"
    data = asset_data(args.file)
    html = ('<style>body{margin:0}canvas{display:block;width:100vw;height:100vh}</style>'
            '<canvas></canvas><script src="/engine.js"></script><script src="/loader.js"></script>')
    host = "http://127.0.0.1"
    assets = {"/": ("text/html", html.encode()),
              "/engine.js": ("text/javascript", (code/"babylonjs/babylon.js").read_bytes()),
              "/loader.js": ("text/javascript", (code/"babylonjs-loaders/babylon.glTFFileLoader.min.js").read_bytes()),
              "/fixture.glb": ("model/gltf-binary", data),
              "/studio.hdr": ("image/vnd.radiance", studio())}

    def serve(route):
        url = route.request.url
        key = url.removeprefix(host)
        if key not in assets or url != host + key:
            return route.abort()
        mime, body = assets[key]
        route.fulfill(content_type=mime, body=body)

    probe = Path(__file__).with_suffix(".js").read_text(encoding="utf-8")
    args.out.mkdir(parents=True, exist_ok=False)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=str(args.browser.resolve(strict=True)),
                                     headless=True, args=["--enable-gpu"], chromium_sandbox=True)
        page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=dpr,
                                service_workers="block")
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        page.route("**/*", serve)
        page.goto(host + "/")
        # Bound shader compilation and malformed imports before measurements begin.
        page.evaluate("() => Promise.race([(" + probe + ")(), "
                      "new Promise((_, reject) => setTimeout(() => reject(Error('Import timeout')), 60000))])")
        page.screenshot(path=str(args.out/"hero.png"))
        report = page.evaluate("""settings => Promise.race([window.runProbe(settings),
            new Promise((_, reject) => setTimeout(() => reject(Error('Probe timeout')),
                settings.seconds * 3000 + 60000))])""",
                               {"count": args.count, "seconds": args.seconds})
        page.screenshot(path=str(args.out/"instances.png"))
        report.update(browser=args.browser.name, version=browser.version, file=args.file.name,
                      environmentSha256=hashlib.sha256(assets["/studio.hdr"][1]).hexdigest(),
                      measuredSeconds=sum(report["frame_ms"])/1000, requestedSeconds=args.seconds,
                      bytes=len(data), sha256=hashlib.sha256(data).hexdigest(), profile=args.profile,
                      viewport_css=[w, h], dpr=dpr,
                      scope="Headless desktop browser callback pacing. Both profiles use the host GPU.")
        browser.close()
    if errors:
        raise RuntimeError(errors[:3])
    if report["resolution"] != [int(w*dpr), int(h*dpr)]:
        raise RuntimeError("Unexpected drawing buffer size")
    if report["measuredSeconds"] < args.seconds - .001:
        raise RuntimeError("Capture ended early")
    report["summary"] = summary(report["frame_ms"])
    for key in ("cpu_submit_ms", "gpu_ms"):
        if report[key]:
            report[key + "_stats"] = {k: v for k, v in summary(report[key]).items()
                                      if k not in ("mean_fps", "over_1_5_periods")}
    (args.out/"capture.json").write_text(json.dumps(report, indent=2, allow_nan=False), encoding="utf-8")
    print(json.dumps({k:v for k,v in report.items() if not k.endswith("_ms")}))


if __name__ == "__main__":
    main()
