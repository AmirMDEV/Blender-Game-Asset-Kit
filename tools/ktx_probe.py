"""Optional compressed GLB readback using the same studio as runtime_probe.py."""
from base64 import b64encode
from collections import Counter
import hashlib
from io import BytesIO
from pathlib import Path
import tarfile
from urllib.request import urlopen

from playwright.sync_api import sync_playwright

from runtime_probe import studio

# npm registry SHA-512 integrity for the UMD entrypoint and matching transcoder assets.
REGISTRY = "https://registry.npmjs.org/"
VERSION = "9.40.0"
DECODER = "q30dSyzlvUyQ1kjrZ2r8ElwoWBu3e4RMzv1rb7+e2UhnLH74KfvDutCEAarF61KJQYTQYN6QL7KWqs+2V2UGCQ=="
TRANSCODERS = "MvvVY2QIPzrmOvQwc0xGvyqijHAz5GvlsZSBEKHq873NFXDtgeEsZ4BMYWhkLxLA90ek3g05RZKU9Gg2J1KKIQ=="
BINS = {
    "wasmUASTCToASTC": "uastc_astc.wasm",
    "wasmUASTCToBC7": "uastc_bc7.wasm",
    "wasmUASTCToRGBA_UNORM": "uastc_rgba8_unorm_v2.wasm",
    "wasmUASTCToRGBA_SRGB": "uastc_rgba8_srgb_v2.wasm",
    "wasmUASTCToR8_UNORM": "uastc_r8_unorm.wasm",
    "wasmUASTCToRG8_UNORM": "uastc_rg8_unorm.wasm",
    "jsMSCTranscoder": "msc_basis_transcoder.js",
    "wasmMSCTranscoder": "msc_basis_transcoder.wasm",
    "wasmZSTDDecoder": "zstddec.wasm",
}


def fetch(name, integrity, files):
    url = REGISTRY + name + "/-/" + name.split("/")[-1] + "-" + VERSION + ".tgz"
    with urlopen(url, timeout=45) as response:
        raw = response.read(8_000_000)
    if b64encode(hashlib.sha512(raw).digest()).decode() != integrity:
        raise ValueError(f"Integrity mismatch for {name}")
    with tarfile.open(fileobj=BytesIO(raw), mode="r:gz") as data:
        return {file: data.extractfile("package/"+file).read() for file in files}


SETUP = """urls => {
  BABYLON.KhronosTextureContainer2.DefaultNumWorkers = 0;
  BABYLON.KhronosTextureContainer2.URLConfig = urls;
  const gl = WebGL2RenderingContext.prototype;
  const upload = gl.compressedTexImage2D;
  const uploadPart = gl.compressedTexSubImage2D;
  window.uploads = [];
  gl.compressedTexImage2D = function(target,level,format,width,height,...rest){
    if (target === this.TEXTURE_2D) window.uploads.push({level,format,width,height});
    return upload.call(this,target,level,format,width,height,...rest);
  };
  gl.compressedTexSubImage2D = function(target,level,x,y,width,height,format,...rest){
    if (target === this.TEXTURE_2D) window.uploads.push({level,format,width,height});
    return uploadPart.call(this,target,level,x,y,width,height,format,...rest);
  };
}"""


def check_loader(file, deps, browser_path, work, reports):
    host = "http://127.0.0.1"
    code = deps/"node_modules"
    decoder = fetch("babylonjs-ktx2decoder", DECODER, ["babylon.ktx2Decoder.js"])
    wasm = fetch("@babylonjs/ktx2decoder", TRANSCODERS, ["wasm/"+n for n in BINS.values()])
    assets = {
        "/": ("text/html", b'<style>body{margin:0}canvas{display:block;width:100vw;height:100vh}</style>'
              b'<canvas></canvas><script src="/engine.js"></script><script src="/loader.js"></script>'),
        "/engine.js": ("text/javascript", (code/"babylonjs/babylon.js").read_bytes()),
        "/loader.js": ("text/javascript", (code/"babylonjs-loaders/babylon.glTFFileLoader.min.js").read_bytes()),
        "/fixture.glb": ("model/gltf-binary", file.read_bytes()),
        "/studio.hdr": ("image/vnd.radiance", studio()),
        "/decoder.js": ("text/javascript", decoder["babylon.ktx2Decoder.js"]),
    }
    urls = {"jsDecoderModule": host+"/decoder.js"}
    for key, name in BINS.items():
        path = "/wasm/"+name
        assets[path] = ("text/javascript" if name.endswith(".js") else "application/wasm", wasm[path[1:]])
        urls[key] = host + path

    def serve(route):
        key = route.request.url.removeprefix(host)
        if route.request.url != host + key or key not in assets:
            return route.abort()
        mime, raw = assets[key]
        route.fulfill(content_type=mime, body=raw)

    probe = Path(__file__).with_name("runtime_probe.js").read_text(encoding="utf8")
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=str(browser_path.resolve(strict=True)),
                                     headless=True, args=["--enable-gpu"], chromium_sandbox=True)
        page = browser.new_page(viewport=dict(width=1280, height=720), service_workers="block")
        errors = []
        page.on("pageerror", lambda err: errors.append(str(err)))
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        page.route("**/*", serve)
        page.goto(host+"/")
        page.evaluate(SETUP, urls)
        page.evaluate("() => Promise.race([(" + probe + ")(), "
                      "new Promise((_, reject) => setTimeout(() => reject(Error('Import timeout')),60000))])")
        page.screenshot(path=str(work/"ktx.png"))
        details = page.evaluate("""() => {
          const gl=document.querySelector('canvas').getContext('webgl2');
          return {engine:BABYLON.Engine.Version, uploads:window.uploads,
            renderer:BABYLON.Engine.LastCreatedEngine.getGlInfo().renderer,
            compressedFormats:Array.from(gl.getParameter(gl.COMPRESSED_TEXTURE_FORMATS)),
            error:gl.getError(),lost:gl.isContextLost()};
        }""")
        details.update(browser=browser_path.name, version=browser.version)
        browser.close()
    if errors or details["error"] or details["lost"] or details["engine"] != VERSION:
        raise RuntimeError(f"KTX2 browser check failed {errors[:2]}, GL error {details['error']}")
    native = {0x8E8C: ("BC7", "linear"), 0x8E8D: ("BC7", "sRGB"),
              0x93B0: ("ASTC 4x4", "linear"), 0x93D0: ("ASTC 4x4", "sRGB")}
    wanted = Counter((n, m["width"], m["height"], r["transfer"])
                     for r in reports for n, m in enumerate(r["mipLevels"]))
    seen = Counter()
    for item in details["uploads"]:
        if item["format"] not in native:
            raise RuntimeError(f"Unexpected texture target {item['format']}. Check platform support.")
        item["codec"], item["transfer"] = native[item["format"]]
        seen[item["level"], item["width"], item["height"], item["transfer"]] += 1
    if wanted - seen:
        raise RuntimeError(f"Missing {sum((wanted-seen).values())} expected compressed GPU mip uploads. "
                           f"Formats {details['compressedFormats']}. Use the PNG GLB fallback.")
    details.update(verified=True, uploadCount=len(details["uploads"]),
                   scope="Headless desktop WebGL2 import and compressed uploads only")
    return details
