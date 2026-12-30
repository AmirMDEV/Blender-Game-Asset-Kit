"""Read-only single-mesh static prop gate. One exact Blender object and one packed GLB per LOD."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import sys

VALIDATE = """
const fs = require("node:fs"), v = require("gltf-validator");
const data = fs.readFileSync(process.argv[1]);
v.validateBytes(new Uint8Array(data), {maxIssues:100}).then(r=>console.log(JSON.stringify(r)))
 .catch(e=>{console.error(e);process.exit(1)});
"""

def run(cmd, cwd=None):
    p = subprocess.run(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                       encoding='utf-8', errors='replace', timeout=180,
                       creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    if p.returncode:
        raise RuntimeError((p.stdout+p.stderr)[-1200:])
    return json.loads(p.stdout)

def bytes_rgba(w,h):
    total=0
    while True:
        total+=w*h*4
        if w==h==1:
            return total
        w,h=max(1,w//2),max(1,h//2)

def measure(doc, validation, byte_count):
    if validation["issues"]["numErrors"] or validation["issues"]["truncated"]:
        raise ValueError(f"Khronos validation incomplete or failed: {validation['issues']['messages'][:3]}")
    info=validation["info"]
    if (len(doc["meshes"])!=1 or len(doc["nodes"])!=1 or doc["nodes"][0].get("mesh")!=0
            or doc.get("extensionsRequired") or doc.get("extensionsUsed")
            or info["animationCount"] or info["hasSkins"] or info["hasMorphTargets"]
            or any("uri" in r for r in doc["buffers"]+doc.get("images",[]))):
        raise ValueError("Use this preset only for a plain, self-contained single-node static GLB")
    primitives=doc["meshes"][0]["primitives"]
    if any(p.get("mode",4)!=4 or "NORMAL" not in p["attributes"] or
           "TEXCOORD_0" not in p["attributes"] or "material" not in p for p in primitives):
        raise ValueError("Expected triangles, normals, a UV set and an assigned material")
    if any(m.get('alphaMode','OPAQUE')!='OPAQUE' or m.get('doubleSided') for m in doc['materials']):
        raise ValueError("The reference profile expects opaque, single-sided materials")
    images=[r["image"] for r in info.get("resources",[]) if "image" in r]
    if not images or len(images)!=len(doc.get("images",[])):
        raise ValueError("Missing or unsupported texture resources")
    return dict(triangles=info['totalTriangleCount'], vertices=info['totalVertexCount'],
                primitives=len(primitives), materials=info['materialCount'], sizeBytes=byte_count,
                edge=max(max(i['width'],i['height']) for i in images),
                mipBytesRGBA8=sum(bytes_rgba(i['width'],i['height']) for i in images))

def check(values, limits):
    if set(limits)!=set(values) or any(type(v)!=int or v<=0 for v in limits.values()):
        raise ValueError("All seven positive integer limits are required")
    return [f"{k} {v} exceeds {limits[k]}" for k,v in values.items() if v>limits[k]]
