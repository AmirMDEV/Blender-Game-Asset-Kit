"""Build a separate, mipmapped KHR_texture_basisu GLB from a standalone PBR GLB.

Python 3.11+, NumPy, Pillow. Pass --deps to validate the GLB with the pinned npm
validator, and --browser to exercise Babylon's actual texture loader. See
references/texture_variants.md for formats, downloads and interpretation.
"""
import argparse
import hashlib
import io
import json
import math
import os
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
from urllib.request import urlopen

import numpy as np
from PIL import Image


EXT = "KHR_texture_basisu"
KTX_VERSION = "4.4.2"
BASE_URL = "https://github.com/KhronosGroup/KTX-Software/releases/download/v4.4.2/"
PIN = "1f323b0fec19794f5e6c0425a61d4b1da396872a10be862d105f4f4b2d2957fe"
BINARIES = {
    "ktx.exe": "9718ed380605db33e18a74621978434cedaf119fa4fe25e142a30cabe02c34ef",
    "ktx.dll": "6a5bfec1731cbb41e36a54bba56c67b58a78e05acef809fed20190588178d873",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def run(*cmd, cwd=None, timeout=600):
    process = subprocess.run([str(arg) for arg in cmd], cwd=cwd, timeout=timeout,
                             capture_output=True, text=True, encoding="utf-8", errors="replace",
                             creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    if process.returncode:
        raise RuntimeError(f"{Path(cmd[0]).name} failed ({process.returncode}) "
                           f"{process.stdout[-900:]} {process.stderr[-900:]}")
    return process.stdout


def tool(path, work):
    if path:
        ktx = path.resolve(strict=True)
    else:
        require(os.name == "nt", "Pass --ktx pointing to Khronos ktx 4.4.2")
        seven = Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "7-Zip/7z.exe"
        require(seven.is_file(), "Need local 7-Zip or --ktx")
        # Verify the exact official release before extracting. Never run the installer.
        with urlopen(BASE_URL + "KTX-Software-4.4.2-Windows-x64.exe", timeout=60) as response:
            data = response.read(8_000_000)
        require(digest(data) == PIN, "KTX installer hash mismatch")
        package = work / "release.exe"
        package.write_bytes(data)
        run(seven, "x", package, "-o" + str(work / "tools"), "bin/ktx.exe", "bin/ktx.dll", "-y")
        ktx = work / "tools/bin/ktx.exe"
        for name, expected in BINARIES.items():
            require(digest((ktx.parent / name).read_bytes()) == expected, "KTX binary hash mismatch")
    require(run(ktx, "--version").strip().split()[-1].lstrip("v") == KTX_VERSION, "Expected KTX 4.4.2")
    return ktx


def parse_glb(raw):
    magic, version, size, n, label = struct.unpack_from("<4sIII4s", raw)
    require((magic, version, size, label) == (b"glTF", 2, len(raw), b"JSON"), "Invalid GLB header")
    doc = json.loads(raw[20:20+n])
    length, label = struct.unpack_from("<I4s", raw, 20+n)
    require(label == b"BIN\0" and len(doc["buffers"]) == 1 and len(raw) == 28+n+length
            and "uri" not in doc["buffers"][0], "Need exactly one embedded buffer")
    binary = raw[28+n:]
    require(0 <= len(binary) - doc["buffers"][0]["byteLength"] <= 3, "Buffer length mismatch")
    views, ends = [], []
    for view in doc["bufferViews"]:
        start, count = view.get("byteOffset", 0), view["byteLength"]
        require(view["buffer"] == 0 and 0 <= start < start+count <= doc["buffers"][0]["byteLength"]
                and "extensions" not in view, "Invalid or compressed buffer view")
        views.append(binary[start:start+count])
        ends.append((start, start+count))
    ends.sort()
    require(all(a[1] <= b[0] for a, b in zip(ends, ends[1:])), "Overlapping buffer views")
    return doc, views


def rebuild(doc, views):
    # Keep bufferView indices stable. Do not append compressed images to old PNG bytes.
    binary = bytearray()
    for view, data in zip(doc["bufferViews"], views, strict=True):
        binary.extend(b"\0" * (-len(binary) % 4))
        view.update(byteOffset=len(binary), byteLength=len(data))
        binary.extend(data)
    doc["buffers"][0]["byteLength"] = len(binary)
    binary.extend(b"\0" * (-len(binary) % 4))
    text = json.dumps(doc, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()
    text += b" " * (-len(text) % 4)
    return (struct.pack("<4sIII4s", b"glTF", 2, len(text)+len(binary)+28, len(text), b"JSON") +
            text + struct.pack("<I4s", len(binary), b"BIN\0") + binary)


def roles(doc):
    require(doc.get("images") and doc.get("textures"), "No textures")
    require(set(doc.get("extensionsUsed", [])) <= {
        "KHR_materials_emissive_strength", "KHR_texture_transform", "KHR_mesh_quantization"
    }, "Use the uncompressed standard metallic-roughness export")
    usages = [set() for _ in doc["images"]]
    for mat in doc["materials"]:
        for group in [mat, mat.get("pbrMetallicRoughness", {})]:
            for field, role in (("baseColorTexture", "base"), ("emissiveTexture", "emissive"),
                                ("normalTexture", "normal"), ("occlusionTexture", "occlusion"),
                                ("metallicRoughnessTexture", "metallicRoughness")):
                if field in group:
                    source = doc["textures"][group[field]["index"]]["source"]
                    usages[source].add(role)
    for usage in usages:
        require(usage and (usage <= {"base", "emissive"} or usage == {"normal"}
                           or usage <= {"occlusion", "metallicRoughness"}),
                "Unused texture or mixed colour and data usage")
    return usages


def chain(raw, dimensions, colour, target):
    # Read KTX2 header, data format descriptor, and every level index entry.
    require(raw[:12] == b"\xabKTX 20\xbb\r\n\x1a\n", "Not a KTX2")
    fmt, _, w, h, depth, layers, faces, count, scheme, dfd = struct.unpack_from("<10I", raw, 12)
    require((w, h) == dimensions and depth == layers == 0 and faces == 1, "Expected 2D, non-array")
    require(count == max(w, h).bit_length(), "Incomplete mip pyramid")
    expected = {"uastc": 0, "astc": 157 + int(colour), "bc7": 145 + int(colour)}
    require(fmt == expected[target] and scheme == (2 if target == "uastc" else 0),
            "Incorrect VkFormat or supercompression")
    require(raw[dfd+14] == (2 if colour else 1), "Unexpected transfer function")
    if target == "uastc":
        require(raw[dfd+12] == 166, "Expected UASTC LDR")
    dfd_size, kv, kv_size, sgd, sgd_size = struct.unpack_from("<IIIQQ", raw, 52)
    header_end = 80+24*count
    require(header_end <= dfd < dfd+dfd_size <= len(raw), "Invalid format descriptor")
    first_byte = max(header_end, dfd+dfd_size, kv+kv_size, sgd+sgd_size)
    previous = len(raw)
    levels = []
    for i in range(count):
        start, size, unpacked = struct.unpack_from("<QQQ", raw, 80+24*i)
        blocks = ((w+3)//4)*((h+3)//4)*16
        require(first_byte <= start < start+size <= previous and unpacked == blocks, "Invalid mip range")
        previous = start
        if target != "uastc":
            require(size == blocks, "Incorrect native texture size")
        levels.append({"width": w, "height": h, "payloadBytes": size, "blockBytes": blocks})
        w, h = max(1, w//2), max(1, h//2)
    return levels


def compare(src, decoded, normal):
    # Work in rows to keep peak memory bounded for hero textures.
    count = src.shape[0]*src.shape[1]
    channels = 3 if np.all(src[:, :, 3] == 255) and np.all(decoded[:, :, 3] == 255) else 4
    absolute, square = np.zeros(channels), np.zeros(channels)
    angles = []
    for y in range(0, src.shape[0], 128):
        a, b = [arr[y:y+128, :, :channels].astype(np.float32) for arr in (src, decoded)]
        diff = np.abs(a-b)
        absolute += diff.sum((0, 1), dtype=np.float64)
        square += np.square(diff).sum((0, 1), dtype=np.float64)
        if normal:
            def unit(arr):
                v = arr[:, :, :3] / 127.5 - 1
                return v / np.maximum(np.linalg.norm(v, axis=2, keepdims=True), 1e-8)
            cosine = (unit(a)*unit(b)).sum(2)
            angles.append(np.degrees(np.arccos(np.clip(cosine, -1, 1))).ravel())
    mse = square.mean()/count
    result = dict(channels="RGBA"[:channels], meanAbsoluteError8bit=(absolute/count).round(4).tolist(),
                  exact=bool(mse == 0), psnrDb=None if not mse else round(10*math.log10(255**2/mse), 3))
    if angles:
        a = np.concatenate(angles)
        result["normalAngularErrorDegrees"] = dict(mean=round(float(a.mean()), 4),
                                                  p95=round(float(np.percentile(a, 95)), 4),
                                                  maximum=round(float(a.max()), 4))
    return result


def convert(ktx, data, usage, folder):
    folder.mkdir()
    colour = bool(usage & {"base", "emissive"})
    normal = "normal" in usage
    with Image.open(io.BytesIO(data)) as img:
        require(img.format == "PNG" and img.mode in ("RGB", "RGBA") and data[24] == 8,
                "Use original 8-bit RGB or RGBA PNG")
        size = img.size
        require(min(size) >= 4 and max(size) <= 8192 and all(x % 4 == 0 for x in size),
                "KTX glTF dimensions must be multiples of four. Maximum supported edge 8192.")
        source = np.asarray(img.convert("RGBA"))
    if normal:
        require(np.all(source[:, :, 3] == 255), "Cannot normalise normals with packed alpha")
    png, encoded = folder/"source.png", folder/"image.ktx2"
    png.write_bytes(data)
    flags = ["--format", "R8G8B8A8_SRGB" if colour else "R8G8B8A8_UNORM",
             "--assign-tf", "srgb" if colour else "linear",
             "--assign-primaries", "bt709" if colour else "none", "--generate-mipmap",
             "--mipmap-filter", "box", "--mipmap-wrap", "clamp",
             "--encode", "uastc", "--uastc-quality", "2", "--threads", "4", "--zstd", "15"]
    if normal:
        flags.append("--normalize")
    run(ktx, "create", *flags, png, encoded)
    blob = encoded.read_bytes()
    levels = chain(blob, size, colour, "uastc")
    native = {}
    for target in ("astc", "bc7"):
        out = folder / (target + ".ktx2")
        run(ktx, "transcode", "--target", target, encoded, out)
        run(ktx, "validate", "--warnings-as-errors", out)
        mips = chain(out.read_bytes(), size, colour, target)
        native[target] = sum(level["payloadBytes"] for level in mips)
    unpacked = folder/"mips"
    run(ktx, "extract", "--transcode", "rgba8", "--level", "all", "--raw", encoded, unpacked)
    for i, level in enumerate(levels):
        image = (unpacked/f"output_level{i}.raw").read_bytes()
        require(len(image) == 4*level["width"]*level["height"], "Decoded mip size mismatch")
        level.update(decodedBytes=len(image), decodedSHA256=digest(image))
        if i == 0:
            quality = compare(source, np.frombuffer(image, dtype=np.uint8).reshape(source.shape), normal)
    return blob, dict(roles=sorted(usage), transfer="sRGB" if colour else "linear",
                      sourceBytes=len(data), ktx2Bytes=len(blob), ktx2SHA256=digest(blob),
                      mipLevels=levels, astc4x4Bytes=native["astc"], bc7Bytes=native["bc7"],
                      rgba8MipBytes=sum(m["decodedBytes"] for m in levels), quality=quality)


def gltf_check(file, deps):
    js = """const fs=require('fs'),v=require('gltf-validator');
v.validateBytes(new Uint8Array(fs.readFileSync(process.argv[1]))).then(r=>console.log(JSON.stringify(r.issues)))
.catch(e=>{console.error(e);process.exit(1)})"""
    result = json.loads(run("node", "-e", js, file.resolve(), cwd=deps))
    require(result["numErrors"] == 0 and not result["truncated"], f"GLB validator failed: {result}")
    return result


def build(args, work):
    source = args.file.read_bytes()
    doc, views = parse_glb(source)
    usages = roles(doc)
    imageviews = [im["bufferView"] for im in doc["images"]]
    require(len(set(imageviews)) == len(imageviews), "Shared image buffer views")
    require(not any(a.get("bufferView") in imageviews for a in doc["accessors"]), "Image aliases geometry")
    ktx = tool(args.ktx, work)
    reports = []
    for index, (im, usage, view) in enumerate(zip(doc["images"], usages, imageviews, strict=True)):
        require(im["mimeType"] == "image/png", "Need embedded PNG images")
        views[view], info = convert(ktx, views[view], usage, work/str(index))
        reports.append(dict(index=index, name=im.get("name"), **info))
        im["mimeType"] = "image/ktx2"
    for tex in doc["textures"]:
        tex.setdefault("extensions", {})[EXT] = {"source": tex.pop("source")}
    for key in ("extensionsUsed", "extensionsRequired"):
        doc.setdefault(key, []).append(EXT)
    name = args.file.stem + ".ktx2.glb"
    candidate = work/name
    candidate.write_bytes(rebuild(doc, views))
    result = candidate.read_bytes()
    newdoc, actual = parse_glb(result)
    require(newdoc == doc and actual == views, "GLB reassembly error")
    for item, view in zip(reports, imageviews, strict=True):
        stored = work / "readback.ktx2"
        stored.write_bytes(actual[view])
        verify = json.loads(run(ktx, "validate", "--warnings-as-errors", "--gltf-basisu",
                                "--format", "mini-json", stored))
        require(verify["valid"] and digest(actual[view]) == item["ktx2SHA256"], "Embedded KTX2 failed validation")
        item["validated"] = True
    totals = {k:sum(item[k] for item in reports) for k in ("rgba8MipBytes","astc4x4Bytes","bc7Bytes")}
    metrics = dict(input=args.file.name, inputSHA256=digest(source), output=name, outputSHA256=digest(result),
                   inputBytes=len(source), outputBytes=len(result), deltaBytes=len(result)-len(source),
                   codec="UASTC LDR quality 2, Zstd 15, full box-filtered mip chain", ktx=KTX_VERSION,
                   textures=reports, totals=totals, nativeScope="Block payloads after actual offline transcodes. No driver overhead.",
                   qualityScope="Top mip from UASTC decoded to RGBA8 vs source PNG. Errors use stored 8-bit channel values.",
                   gltfValidator=gltf_check(candidate, args.deps) if args.deps else None)
    if args.browser:
        from ktx_probe import check_loader
        metrics["browser"] = check_loader(candidate, args.deps, args.browser, work, reports)
    require(args.file.read_bytes() == source, "Source changed while building")
    args.out.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(candidate, args.out/name)
    require(digest((args.out/name).read_bytes()) == metrics["outputSHA256"], "Output mismatch")
    if args.browser:
        shutil.copyfile(work/"ktx.png", args.out/"ktx.png")
    (args.out/"metrics.json").write_text(json.dumps(metrics, indent=2, allow_nan=False), encoding="utf-8")
    compact = {k:v for k,v in metrics.items() if k not in ("textures", "gltfValidator", "browser")}
    if "browser" in metrics:
        compact["uploads"] = metrics["browser"]["uploadCount"]
    if args.deps:
        compact["validatorWarnings"] = metrics["gltfValidator"]["numWarnings"]
    print(json.dumps(compact))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("out", type=Path, help="new folder")
    parser.add_argument("--deps", type=Path, help="folder containing node_modules for validator and optional loader")
    parser.add_argument("--ktx", type=Path, help="trusted local ktx 4.4.2 executable")
    parser.add_argument("--browser", type=Path, help="exercise pinned Babylon.js KTX2 loading in headless Brave")
    args = parser.parse_args()
    if args.out.exists() or (args.browser and not args.deps):
        parser.error("Choose a fresh output directory. --browser requires --deps.")
    with tempfile.TemporaryDirectory(prefix="relay-ktx-") as tmp:
        build(args, Path(tmp))


if __name__ == "__main__":
    main()
