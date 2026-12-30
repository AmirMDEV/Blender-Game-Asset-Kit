"""Read-only metric inspection of a single embedded, indexed Blender GLB primitive."""
import argparse
from collections import defaultdict
import hashlib
import io
import json
import math
from pathlib import Path
import struct
import sys

import numpy as np
from PIL import Image
import shapely as sh


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def load(path):
    raw = path.read_bytes()
    magic, version, size, n, label = struct.unpack_from("<4sIII4s", raw)
    check((magic, version, size, label) == (b"glTF", 2, len(raw), b"JSON"), "Expected GLB 2.0")
    doc = json.loads(raw[20:20+n])
    length, kind = struct.unpack_from("<I4s", raw, 20+n)
    check(kind == b"BIN\0" and len(raw) == 28+n+length and len(doc["buffers"]) == 1,
          "One embedded buffer required")
    check(len(doc["meshes"]) == len(doc["nodes"]) == len(doc["meshes"][0]["primitives"]) == 1,
          "Expected a single primitive on one mesh and node")
    node = doc["nodes"][0]
    check(node["mesh"] == 0 and not set(node) & {"matrix", "translation", "rotation", "scale", "skin"},
          "Export at identity with metre coordinates")
    p = doc["meshes"][0]["primitives"][0]
    check(p.get("mode", 4) == 4 and not p.get("targets"), "Expected static triangles")
    buf = memoryview(raw)[28+n:]

    def view(i):
        v = doc["bufferViews"][i]
        start = v.get("byteOffset", 0)
        check(v["buffer"] == 0 and not v.get("extensions"), "Expected plain uncompressed buffer views")
        return buf[start:start+v["byteLength"]], v.get("byteStride")

    def attr(i, columns):
        a = doc["accessors"][i]
        check(not a.get("sparse") and not a.get("normalized"), "Sparse or normalised accessor")
        check(a["type"] == ("SCALAR" if columns == 1 else f"VEC{columns}"), "Accessor dimension mismatch")
        if columns > 1:
            check(a["componentType"] == 5126, "Float32 attributes required")
        dtype = np.dtype({5121:"u1", 5123:"<u2", 5125:"<u4", 5126:"<f4"}[a["componentType"]])
        block, step = view(a["bufferView"])
        values = np.ndarray((a["count"], columns), dtype, block, a.get("byteOffset", 0),
                            (step or dtype.itemsize*columns, dtype.itemsize))
        check(np.isfinite(values).all(), "Non-finite attribute")
        return values.astype(np.float64 if columns > 1 else np.int64)

    a = p["attributes"]
    pos, uv, normal = attr(a["POSITION"], 3), attr(a["TEXCOORD_0"], 2), attr(a["NORMAL"], 3)
    tangent = attr(a["TANGENT"], 4) if "TANGENT" in a else None
    triangles = attr(p["indices"], 1).reshape(-1, 3)
    check(len(uv) == len(pos) == len(normal) and (tangent is None or len(tangent) == len(pos))
          and triangles.min() >= 0 and triangles.max() < len(pos), "Invalid geometry indices")
    mat = doc["materials"][p["material"]]
    dims = {}
    for group in [mat, mat["pbrMetallicRoughness"]]:
        for key in ("baseColorTexture", "metallicRoughnessTexture", "occlusionTexture",
                    "normalTexture", "emissiveTexture"):
            if key not in group:
                continue
            texture = group[key]
            check(texture.get("texCoord", 0) == 0 and not texture.get("extensions"), "Use untransformed UV0")
            source = doc["textures"][texture["index"]]["source"]
            with Image.open(io.BytesIO(view(doc["images"][source]["bufferView"])[0])) as image:
                dims[key] = list(image.size)
    check("baseColorTexture" in dims, "Embedded base colour required")
    return pos, uv, normal, tangent, triangles, dims, hashlib.sha256(raw).hexdigest()


def norm(x):
    return np.linalg.norm(x, axis=-1)


def unit(x):
    return x / np.maximum(norm(x)[..., None], 1e-30)


def dot(x, y):
    return (x*y).sum(-1)


def cross(a, b):
    return a[..., 0]*b[..., 1]-a[..., 1]*b[..., 0]


def stats(values, weights=None):
    if not len(values):
        return {}
    keys = ("min", "p05", "p50", "p95", "p99", "max")
    qs = np.array([0, .05, .5, .95, .99, 1])
    if weights is None:
        results = np.quantile(values, qs)
    else:
        order = np.argsort(values)
        cdf = weights[order].cumsum()
        results = values[order][cdf.searchsorted(qs*cdf[-1])]
    out = dict(zip(keys, map(float, results)))
    out["mean"] = float(np.average(values, weights=weights))
    return {k:round(v, 7) for k,v in out.items()}


class Groups:
    def __init__(self, n):
        self.parent = list(range(n))

    def root(self, i):
        while self.parent[i] != i:
            self.parent[i] = self.parent[self.parent[i]]
            i = self.parent[i]
        return i

    def link(self, i, j):
        a,b = self.root(i), self.root(j)
        if a != b:
            self.parent[max(a,b)] = min(a,b)

    def labels(self):
        return np.array([self.root(i) for i in range(len(self.parent))])


def connectivity(pos, uv, normals, tri, faces, labels, cfg):
    # Recover paired edges without welding vertices that only meet at one point.
    # Explicit source labels override any inferred connectivity.
    vertex_ids = np.unique(pos, axis=0, return_inverse=True)[1].reshape(-1)
    edges = np.stack((tri, np.roll(tri, -1, axis=1)), axis=2).reshape(-1, 2)
    groups, islands = Groups(len(tri)), Groups(len(tri))
    by_segment = defaultdict(list)
    for ei, (a,b) in enumerate(vertex_ids[edges].tolist()):
        by_segment[(labels[ei//3], min(a,b), max(a,b))].append(ei)
    pairs, open_edges, crowded = [], [], []

    def pair(i,j):
        pairs.append((i,j))
        groups.link(i//3, j//3)

    for indices in by_segment.values():
        if len(indices) == 1:
            open_edges.extend(indices)
        elif len(indices) == 2:
            pair(*indices)
        else:
            crowded.append(indices)

    unresolved = []
    for cluster in crowded:
        remaining = list(cluster)
        for key in (lambda e:tuple(sorted(edges[e])), lambda e:groups.root(e//3)):
            sub = defaultdict(list)
            for ei in remaining:
                sub[key(ei)].append(ei)
            remaining = []
            for members in sub.values():
                if len(members) == 2:
                    pair(*members)
                else:
                    remaining.extend(members)
        if remaining:
            unresolved.append(remaining)
    components = groups.labels()
    island_edges = open_edges + [e for cluster in unresolved for e in cluster]
    index = np.asarray(pairs, dtype=int).reshape(-1,2)
    left = edges[index[:,0]]
    right = edges[index[:,1]]
    same = vertex_ids[left[:,0]] == vertex_ids[right[:,0]]
    right[~same] = right[~same, ::-1]
    split = (left != right).any(axis=1)
    seam = (uv[left] != uv[right]).any(axis=(1,2))
    breaks = (dot(unit(normals[left]), unit(normals[right])) < math.cos(math.radians(cfg.normal_break_deg))).any(1)
    flat = dot(faces[index[:,0]//3], faces[index[:,1]//3]) > math.cos(math.radians(.1))
    for a,b in index[~seam]:
        islands.link(int(a//3), int(b//3))
    island_edges.extend(index[seam].ravel().tolist())
    border = np.asarray(island_edges, dtype=int)
    open_roots = np.unique(components[np.asarray(open_edges,dtype=int)//3])
    closed = np.setdiff1d(np.unique(components), np.union1d(open_roots,
        components[np.asarray([i//3 for row in unresolved for i in row],dtype=int)]))
    corners = pos[tri] - pos[tri[components, 0]][:,None,:]
    signed = dot(corners[:,0], np.cross(corners[:,1],corners[:,2]))/6
    volumes = np.bincount(components,weights=signed)[closed]
    topo = dict(reconstructedComponents=len(np.unique(components)), matchedEdges=len(pairs),
                closedComponents=len(closed),negativeVolumeComponents=int((volumes<0).sum()),
                zeroVolumeComponents=int((volumes==0).sum()),
                negativeVolumeFirstFaces=closed[volumes<0][:8].tolist(),
                sourceGroupLabels=cfg.face_groups is not None, coincidentEdgeClusters=len(crowded),
                ambiguousOrNonmanifoldClusters=len(unresolved),
                unmatchedBoundaryEdges=len(open_edges), openComponents=len(open_roots),
                openComponentFirstFaces=open_roots[:12].tolist(), sameDirectionEdges=int(same.sum()),
                splitIndexEdges=int(split.sum()), normalBreaks=int(breaks.sum()),
                uvSeams=int(seam.sum()), smoothUVSeams=int((~breaks & seam).sum()),
                hardWithoutUVSplit=int((breaks & ~seam).sum()),
                coplanarNormalBreaks=int((breaks & flat).sum()),
                coplanarIndexSplitsWithoutUVOrNormalBreak=int((flat & split & ~breaks & ~seam).sum()),
                hardWithoutUVFacePairs=(index[breaks & ~seam][:8]//3).tolist(),
                intentionalOpenDeclared=cfg.allow_open)
    return topo, islands.labels(), edges[border], border//3, index[~seam]//3


def overlap(uvt, valid, island):
    ids = np.flatnonzero(valid)
    polys = sh.polygons(uvt[valid])
    tree = sh.STRtree(polys)
    area, count, samples, across = 0., 0, [], set()
    affected = set()
    for i in range(0,len(ids),256):
        a,b = tree.query(polys[i:i+256])
        a += i
        select = a < b
        a,b = a[select], b[select]
        # A two-dimensional interior intersection excludes points and shared edges.
        take = sh.relate_pattern(polys[a], polys[b], "2********")
        a,b = a[take], b[take]
        areas = sh.area(sh.intersection(polys[a], polys[b]))
        take = areas > 0
        area += float(areas[take].sum())
        for f,g in zip(ids[a[take]].tolist(), ids[b[take]].tolist()):
            affected.update((f,g))
            count += 1
            if len(samples) < 8:
                samples.append([f,g])
            if island[f] != island[g]:
                across.add(tuple(sorted((int(island[f]), int(island[g])))))
    return dict(positiveAreaPairs=count, affectedFaces=len(affected), pairSumPx2=round(area,10),
                examplePairs=samples), across


def gutters(coords, border, owner, across, threshold):
    bad = set(across) if threshold>0 else set()
    if not len(border):
        return (0. if across else None), len(bad)
    minimum = 0. if across else math.inf
    if len(np.unique(owner)) > 1:
        # Use one boundary geometry per UV island; stop once the exact nearest gap is known.
        order = np.argsort(owner)
        roots, indices = np.unique(owner[order],return_inverse=True)
        lines = sh.multilinestrings(sh.linestrings(coords[border[order]]), indices=indices)
        tree = sh.STRtree(lines)
        radius = max(1., threshold)
        while True:
            left,right = tree.query(lines, predicate="dwithin", distance=radius)
            take = left < right
            if take.any():
                a,b = left[take],right[take]
                d = sh.distance(lines[a],lines[b])
                minimum = min(minimum, float(d.min()))
                for i,j in zip(a[d<threshold], b[d<threshold]):
                    bad.add((int(roots[i]),int(roots[j])))
                break
            radius *= 2
    return (round(minimum, 6) if math.isfinite(minimum) else None), len(bad)


def raster(tri, owners, width, height, threshold):
    """Pixel centres with half-open scanline spans. Check nearest occupied texels up to a bounded radius."""
    pixels = np.full((height,width),-1,dtype=np.int32)
    empty = 0
    for t,owner in zip(tri,owners):
        t = t[t[:,1].argsort()]
        a,b,c = t.tolist()
        lo,mid,hi = [max(0,min(height,math.ceil(pt[1]-.5))) for pt in (a,b,c)]
        found = False
        for start,stop,first,last in ((lo,mid,a,b),(mid,hi,b,c)):
            if stop <= start:
                continue
            y = np.arange(start,stop)+.5
            x0 = a[0] + (y-a[1])*(c[0]-a[0])/(c[1]-a[1])
            x1 = first[0] + (y-first[1])*(last[0]-first[0])/(last[1]-first[1])
            left = np.maximum(0,np.ceil(np.minimum(x0,x1)-.5).astype(int))
            right = np.minimum(width,np.ceil(np.maximum(x0,x1)-.5).astype(int))
            for row,x,end in zip(range(start,stop),left,right):
                if x < end:
                    pixels[row,x:end] = owner
                    found = True
        empty += int(not found)
    covered = int((pixels>=0).sum())
    radius = min(16,max(1,math.ceil(threshold)))
    gap = None
    # Chebyshev separation of occupied texel centres minus one is the empty texel gap.
    # Two occupied texel centres of different labels must span a boundary.
    h,w = pixels.shape
    # Detect mixed owners in any (r+1)-square by separable min/max filtering.
    # Ignore empty texels in the minimum. A binary search finds the first collision.
    def spread(values,span,axis,op):
        step=1
        if axis:
            values=values.T
        while step<span:
            stride=min(step,span-step)
            values=op(values[:-stride],values[stride:])
            step+=stride
        return values.T if axis else values
    def touches(n):
        lo=spread(np.where(pixels<0,len(tri),pixels),n+1,0,np.minimum)
        hi=spread(pixels,n+1,0,np.maximum)
        return bool((spread(lo,n+1,1,np.minimum)<spread(hi,n+1,1,np.maximum)).any())
    limit=min(radius,h-1,w-1)
    if limit and touches(limit):
        lo,hi=1,limit
        while lo<hi:
            middle=(lo+hi)//2
            if touches(middle):
                hi=middle
            else:
                lo=middle+1
        gap=lo-1
    border = None
    if covered:
        xx,yy = (pixels>=0).any(axis=0),(pixels>=0).any(axis=1)
        border = int(min(xx.argmax(),xx[::-1].argmax(),yy.argmax(),yy[::-1].argmax()))
    return dict(coveragePercent=round(covered*100/(w*h),4), trianglesWithoutSample=empty,
                closestEmptyTexelGap=gap, searchRadius=min(radius,h-1,w-1), emptyBorderTexels=border)

def audit(path, cfg, fixture=None):
    pos, uv, normals, tan, tri, maps, sha = load(path) if fixture is None else fixture
    width,height = maps["baseColorTexture"]
    check(max(width,height)<=8192,"Maximum audit edge 8192 px")
    xy = uv*np.array([width,height])
    xyz, tex = pos[tri], xy[tri]
    p,q = xyz[:,1]-xyz[:,0], xyz[:,2]-xyz[:,0]
    u,v = tex[:,1]-tex[:,0], tex[:,2]-tex[:,0]
    cp = np.cross(p,q)
    face = unit(cp)
    area = norm(cp)*.5
    det = cross(u,v)
    valid = (area>0) & (det!=0)
    labels = [0]*len(tri)
    if cfg.face_groups is not None:
        groups = json.loads(cfg.face_groups.read_text(encoding="utf-8-sig"))
        check(groups["sha256"]==sha and len(groups["groups"])==len(tri),"Stale face groups")
        labels = groups["groups"]
    topology, island, border, edge_faces, joined = connectivity(pos,uv,normals,tri,face,labels,cfg)
    weights = area[valid]
    density = np.sqrt(np.abs(det[valid])/(2*weights))
    # Jacobian in a metric, orthogonal triangle-local tangent plane.
    length = norm(p[valid])
    dx = u[valid]/length[:,None]
    dy = (v[valid]-dx*dot(unit(p[valid]),q[valid])[:,None])*(length/(2*weights))[:,None]
    singular = np.linalg.svd(np.stack((dx,dy),axis=2),compute_uv=False)
    stretch = singular[:,0]**2/density**2
    quality = 4*math.sqrt(3)*area/np.maximum(dot(p,p)+dot(q,q)+dot(q-p,q-p),1e-30)
    def weighted_fraction(mask):
        return round(100*float(weights[mask].sum())/float(weights.sum()),5) if len(weights) else None
    def worst(values, reverse=False):
        ids = np.flatnonzero(valid)
        order = np.argsort(values)
        return ids[order[::-1] if reverse else order][:5].tolist()
    dens = dict(pxPerMetre=stats(density), areaWeighted=stats(density,weights),
                lowestFaces=worst(density),highestFaces=worst(density,True))
    if cfg.px_per_m:
        delta = density/cfg.px_per_m-1
        excess = abs(delta)>cfg.density_tolerance
        dens.update(targetPxPerMetre=cfg.px_per_m, areaWeightedDeviationPct=stats(delta*100, weights),
                    outsideTolerance=int(excess.sum()), outsideToleranceAreaPct=weighted_fraction(excess))
    anis = dict(ratio=stats(stretch),areaWeighted=stats(stretch,weights),
                overLimit=int((stretch>cfg.max_stretch).sum()),
                overLimitAreaPct=weighted_fraction(stretch>cfg.max_stretch),
                worstFaces=worst(stretch, True))
    nbad = np.abs(norm(normals)-1)>cfg.vector_tolerance
    facing = dot(normals[tri],face[:,None,:])
    nstats = dict(nonUnit=int(nbad.sum()), opposingCorners=int((facing < -1e-5).sum()),
                  perpendicularCorners=int((np.abs(facing)<=1e-5).sum()),
                  opposingFaceExamples=np.flatnonzero((facing < -1e-5).any(1))[:8].tolist())
    tangent = {"present":tan is not None}
    if tan is not None:
        t,sign = tan[:,:3],tan[:,3]
        n = unit(normals)
        b = np.cross(n,t)*sign[:,None]
        bad_len = np.abs(norm(t)-1)>cfg.vector_tolerance
        bad_sign = np.abs(np.abs(sign)-1)>cfg.vector_tolerance
        bad_dot = np.abs(dot(n,t))>cfg.vector_tolerance
        bad_basis = (np.abs(norm(b)-1)>cfg.vector_tolerance) | bad_sign | bad_dot | bad_len | nbad
        # Blender's +Y tangent-space convention uses +U and -V on top-origin glTF UVs.
        expected = -np.sign(det)[:,None]
        wrong = (np.sign(sign[tri]) != expected) & valid[:,None]
        du = unit((p*v[:,1,None]-q*u[:,1,None])*np.sign(det)[:,None])
        minus_dv = unit((p*v[:,0,None]-q*u[:,0,None])*np.sign(det)[:,None])
        against_u = (dot(t[tri],du[:,None,:])<=0) & valid[:,None]
        against_v = (dot(b[tri],minus_dv[:,None,:])<=0) & valid[:,None]
        degenerate = norm(np.cross(normals,t)) <= cfg.vector_tolerance
        tangent.update(nonUnit=int(bad_len.sum()),invalidSign=int(bad_sign.sum()),
                       positiveHandedVertices=int((sign>0).sum()),negativeHandedVertices=int((sign<0).sum()),
                       nonOrthogonal=int(bad_dot.sum()),badBasis=int(bad_basis.sum()),
                       degenerateAtNormal=int(degenerate.sum()),
                       tangentOpposesU=int(against_u.sum()),bitangentOpposesMinusV=int(against_v.sum()),
                       signMismatchCorners=int(wrong.sum()), signMismatchFaces=int(wrong.any(1).sum()),
                       signMismatchExamples=np.flatnonzero(wrong.any(1))[:8].tolist())
    hits, across = overlap(tex,det!=0,island)
    gap,count = gutters(xy,border,island[edge_faces],across,cfg.gutter_px)
    clearance = float(np.minimum(tex, [width,height]-tex).min())
    changes = int((det[joined[:,0]]*det[joined[:,1]]<0).sum())
    positive,negative = set(island[det>0]),set(island[det<0])
    charts = dict(islands=len(np.unique(island)),positiveSignedFaces=int((det>0).sum()),
                  mirroredIslands=len(positive-negative),mixedOrientationIslands=len(positive & negative),
                  negativeSignedFaces=int((det<0).sum()),signChangesInsideIsland=changes,
                  outOfBoundsFaces=int(((tex<0)|(tex>[width,height])).any(axis=(1,2)).sum()),
                  overlap=hits, minGutterPx=gap, islandPairsBelowGutter=count,
                  minBorderPx=round(clearance,6), raster=raster(tex,island,width,height,cfg.gutter_px))
    shape = dict(count=len(tri), zeroArea=int((area==0).sum()), collapsedUV=int((det==0).sum()),
                 subTexelArea=int((np.abs(det)<2).sum()), quality=stats(quality),
                 belowQuality=int((quality<cfg.min_quality).sum()),
                 belowQualityAreaPct=weighted_fraction(quality[valid]<cfg.min_quality),
                 worstFaces=quality.argsort()[:5].tolist(), areaM2=round(float(area.sum()),8))
    errors, review = [], []
    for key,value in {"degenerateGeometry":shape["zeroArea"],"collapsedUV":shape["collapsedUV"],
                      "nonUnitNormals":nstats["nonUnit"],"badTBN":tangent.get("badBasis"),
                      "missingNormalMapTangents":tan is None and "normalTexture" in maps,
                      "uvOverlap":hits["positiveAreaPairs"],"foldedUV":changes,
                      "outOfTile":charts["outOfBoundsFaces"],
                      "openShell":cfg.require_closed and topology["unmatchedBoundaryEdges"],
                      "nonManifold":cfg.require_closed and topology["ambiguousOrNonmanifoldClusters"],
                      "invertedShell":topology["negativeVolumeComponents"],
                      "zeroVolume":topology["zeroVolumeComponents"],
                      "winding":topology["sameDirectionEdges"],
                      "opposingNormals":nstats["opposingCorners"],
                      "handedness":tangent.get("signMismatchFaces"),
                      "normalBreakWithoutUVSeam":topology["hardWithoutUVSplit"],
                      "gutter":count and cfg.gutter_px>0, "border":clearance<cfg.border_px,
                      "anisotropy":anis["overLimit"], "density":dens.get("outsideTolerance")}.items():
        if value:
            errors.append(key)
    for key,value in {"openEdges":topology["unmatchedBoundaryEdges"] and not (cfg.allow_open or cfg.require_closed),
                      "ambiguousAdjacency":topology["ambiguousOrNonmanifoldClusters"] and not cfg.require_closed,
                      "perpendicularNormals":nstats["perpendicularCorners"],
                      "tangentAlignment":tangent.get("tangentOpposesU") or tangent.get("bitangentOpposesMinusV"),
                      "coplanarNormalBreak":topology["coplanarNormalBreaks"],
                      "coplanarIndexSplit":topology["coplanarIndexSplitsWithoutUVOrNormalBreak"],
                      "rasterGutter":charts["raster"]["closestEmptyTexelGap"] is not None and
                          charts["raster"]["closestEmptyTexelGap"]<cfg.gutter_px,
                      "noTexelCentre":charts["raster"]["trianglesWithoutSample"],
                      "poorTriangles":shape["belowQuality"]}.items():
        if value:
            review.append(key)
    limits = {k:v for k,v in vars(cfg).items() if k not in ("glb","out","face_groups","strict","include_faces")}
    result = dict(file=path.name,sha256=sha,thresholds=limits,textureSizes=maps,vertices=len(pos),
                triangles=shape,density=dens,stretch=anis,uv=charts,topology=topology,normals=nstats,
                tangent=tangent,errors=errors,review=review,verdict="FAIL" if errors else "REVIEW" if review else "PASS")
    if getattr(cfg, "include_faces", False):
        def with_nulls(values):
            array = np.full(len(valid),None,dtype=object)
            array[valid] = values.round(8)
            return array.tolist()
        result["faces"] = dict(areaM2=area.tolist(),islandFirstFace=island.tolist(),
                               signedUvAreaPx2=(det/2).tolist(), quality=quality.round(7).tolist(),
                               pxPerMetre=with_nulls(density),stretch=with_nulls(stretch))
        if cfg.px_per_m:
            result["faces"]["relativeDensityError"] = with_nulls(delta)
    return result


def self_test():
    """Check metric boundaries using a synthetic split-index square in memory."""
    cfg=argparse.Namespace(include_faces=True,px_per_m=16.,density_tolerance=.001,gutter_px=4.,border_px=2.,normal_break_deg=1.,vector_tolerance=.001,min_quality=.1,max_stretch=1.005,allow_open=True,require_closed=False,face_groups=None)
    tri=np.array([[0,1,2],[3,4,5]])
    pos=np.array([[0.,0.,0.],[1.,0.,0.],[0.,1.,0.],[1.,0.,0.],[1.,1.,0.],[0.,1.,0.]])
    n=np.tile(np.array([0.,0.,1.]),(6,1))
    tan=np.tile(np.array([1.,0.,0.,1.]),(6,1))
    uv=np.stack((pos[:,0]*16+2,18-pos[:,1]*16),axis=1)
    def run():
        return audit(Path("test.glb"),cfg,(pos,uv/64.,n,tan,tri,{"baseColorTexture":[64,64],"normalTexture":[64,64]},"test"))
    r=run()

    check(not r["errors"] and r["density"]["areaWeighted"]["mean"]==16, "Density mean")
    check(r["uv"]["overlap"]["positiveAreaPairs"]==0 and r["topology"]["openComponents"]==1, "Shared edge")
    check(r["topology"]["coplanarIndexSplitsWithoutUVOrNormalBreak"]==1, "Redundant index split")
    cfg.require_closed=True;cfg.allow_open=False
    check("openShell" in run()["errors"], "Closed-only profile")
    cfg.require_closed=False;cfg.allow_open=True
    n[3:]=[0,.6,.8]
    check(run()["topology"]["hardWithoutUVSplit"]==1, "Normal break")
    n[3:]=[0.,0.,1.]
    uv[3:,0]+=6
    r=run()

    check(r["uv"]["islands"]==2 and r["topology"]["smoothUVSeams"]==1, "Smooth seam")
    check(r["uv"]["minGutterPx"]==4.242641 and not r["errors"], "Euclidean gutter")
    check(r["uv"]["raster"]["closestEmptyTexelGap"] ==3, "Raster gap")
    uv[3:,0]-=2
    check("gutter" in run()["errors"], "Gutter violation")
    tan[0,:3]=[0.,0.,1.]
    check(run()["tangent"]["degenerateAtNormal"]==1 and "badTBN" in run()["errors"], "Degenerate TBN")
    tan[0,:3]=[1.,0.,0.]
    tan[0,3]=-1
    check("handedness" in run()["errors"], "Handedness")
    tan[0,3]=1
    uv[3:]=uv[:3]
    check(run()["uv"]["overlap"]["positiveAreaPairs"]==1, "Positive overlap")
    cfg.px_per_m=16.015
    check("density" not in run()["errors"], "Within density tolerance")
    cfg.px_per_m=16.02
    check("density" in run()["errors"], "Outside density tolerance")
    uv[:,0]=uv[:,0]*1.5
    check(abs(run()["stretch"]["ratio"]["min"]-1.5)<1e-6, "Anisotropy")
    print("synthetic checks passed")
    return 0


def main():
    if sys.argv[1:]==["--self-test"]:
        return self_test()
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("glb",type=Path)
    p.add_argument("--out",required=True,type=Path)
    p.add_argument("--px-per-m",type=float)
    p.add_argument("--density-tolerance",type=float,default=.25)
    p.add_argument("--gutter-px",type=float,default=4)
    p.add_argument("--border-px",type=float,default=2)
    p.add_argument("--normal-break-deg",type=float,default=1)
    p.add_argument("--vector-tolerance",type=float,default=.001)
    p.add_argument("--min-quality",type=float,default=.1)
    p.add_argument("--max-stretch",type=float,default=2.)
    shells = p.add_mutually_exclusive_group()
    shells.add_argument("--allow-open",action="store_true")
    shells.add_argument("--require-closed",action="store_true")
    p.add_argument("--face-groups",type=Path)
    p.add_argument("--include-faces",action="store_true",help="Add indexed per-triangle arrays")
    p.add_argument("--strict",action="store_true",help="Return 3 for blocking failures after writing report")
    args=p.parse_args()
    if args.out.exists():
        p.error("Report must be a new file")
    for v in vars(args).values():
        if isinstance(v,float) and not (math.isfinite(v) and v>=0):
            p.error("Limits must be finite and nonnegative")
    if args.px_per_m == 0 or args.normal_break_deg>180 or args.min_quality>1 or args.max_stretch<1:
        p.error("Bad target or threshold")
    result=audit(args.glb,args)
    payload=json.dumps(result,allow_nan=False,separators=(",",":"))
    args.out.parent.mkdir(parents=True,exist_ok=True)
    with args.out.open("x",encoding="utf-8") as stream:
        stream.write(payload+"\n")
    print(result["file"],result["verdict"],result["errors"],result["review"])
    return 3 if args.strict and result["errors"] else 0


if __name__=="__main__":
    raise SystemExit(main())
