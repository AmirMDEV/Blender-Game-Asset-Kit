"""Inspect evaluated prop geometry in millimetres. Run from background Blender."""
import argparse
from functools import cached_property
import hashlib
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils.bvhtree import BVHTree
import numpy as np


CONTACT = .12
EPS = 1e-5  # mm, allowance for float32 geometry near a threshold


def values(items, field, width=1, dtype=np.int32):
    result = np.empty(len(items) * width, dtype=dtype)
    items.foreach_get(field, result)
    return result.reshape(-1, width) if width > 1 else result


def measurements(low, high):
    return dict(min_mm=low.tolist(), max_mm=high.tolist(), extent_mm=(high - low).tolist())


class Part:
    def __init__(self, ob, mesh, world, scale):
        self.name = ob.name
        transform = np.asarray(world, dtype=float)
        xyz = values(mesh.vertices, 'co', 3, np.float32).astype(float)
        self.points = (xyz @ transform[:3, :3].T + transform[:3, 3]) * scale
        if not np.isfinite(self.points).all():
            raise ValueError(f"{ob.name}: non-finite vertex coordinates")
        tris = values(mesh.loop_triangles, 'vertices', 3)
        corners = self.points[tris]
        area = np.linalg.norm(np.cross(corners[:, 1] - corners[:, 0],
                                       corners[:, 2] - corners[:, 0]), axis=1) / 2
        bad = area <= 1e-10
        parents = values(mesh.loop_triangles, 'polygon_index')
        self.tris = tris[~bad]
        self.used = self.points[np.unique(self.tris)]
        # Loose points must not enlarge the measured shell.
        surface = self.points[np.unique(tris)] if len(tris) else self.points
        self.low, self.high = surface.min(axis=0), surface.max(axis=0)
        edges = values(mesh.edges, 'vertices', 2)
        ids = values(mesh.loops, 'edge_index')
        counts = np.bincount(ids, minlength=len(edges))
        forward = values(mesh.loops, 'vertex_index') == edges[ids, 0]
        directions = np.bincount(ids, weights=forward.astype(float), minlength=len(edges))
        winding = (counts == 2) & (directions != 1)
        owners = np.repeat(np.arange(len(mesh.polygons)), values(mesh.polygons, 'loop_total'))
        boundary = np.unique(owners[counts[ids] == 1])
        damaged = np.union1d(owners[(counts[ids] > 2) | winding[ids]], parents[bad])
        self.report = dict(
            name=self.name, type=ob.type, vertices=len(xyz), faces=len(mesh.polygons),
            triangles=len(tris), boundary_edges=int((counts == 1).sum()),
            boundary_faces=len(boundary), bad_faces=len(damaged), bad_face_examples=damaged[:12].tolist(),
            loose_edges=int((counts == 0).sum()), overused_edges=int((counts > 2).sum()),
            inconsistent_winding_edges=int(winding.sum()),
            degenerate_triangles=int(bad.sum()), faces_with_degenerate_triangles=int(len(np.unique(parents[bad]))),
            **measurements(self.low, self.high))

    @cached_property
    def tree(self):
        return BVHTree.FromPolygons(self.points.tolist(), self.tris.tolist(), all_triangles=True)

    @cached_property
    def segments(self):
        # Shared edges and tessellation diagonals only need checking once.
        edges = np.concatenate([self.tris[:, [i, (i + 1) % 3]] for i in range(3)])
        return self.points[np.unique(np.sort(edges, axis=1), axis=0)]


def inventory():
    scene = bpy.context.scene
    scale = 1000 * (scene.unit_settings.scale_length if scene.unit_settings.system != 'NONE' else 1)
    graph = bpy.context.evaluated_depsgraph_get()
    parts, warnings = {}, []
    for ob in sorted(scene.objects, key=lambda item: item.name):
        if not ob.visible_get() or ob.hide_render:
            continue
        if ob.is_instancer:
            warnings.append(f"{ob.name}: realise instances to check all copies")
        if ob.type not in {'MESH', 'FONT', 'CURVE', 'SURFACE'}:
            continue
        if ob.name in parts:
            raise ValueError(f"Duplicate object name: {ob.name}")
        evaluated = ob.evaluated_get(graph)
        mesh = evaluated.to_mesh()
        try:
            if mesh is None or not mesh.vertices:
                warnings.append(f"{ob.name}: empty geometry")
                continue
            part = Part(ob, mesh, evaluated.matrix_world, scale)
            if not len(part.tris):
                warnings.append(f"{ob.name}: no measurable surface")
            parts[ob.name] = part
        finally:
            evaluated.to_mesh_clear()
    if not parts:
        raise ValueError("No visible evaluated geometry")
    return parts, scale, warnings


def nearby(segments, low, high):
    return segments[((segments.max(axis=1) >= low - CONTACT - EPS) &
                     (segments.min(axis=1) <= high + CONTACT + EPS)).all(axis=1)]


def edge_contact(a, b):
    """Closest interior points of skew edges. Endpoint cases use vertex-to-face queries."""
    if not len(a) or not len(b):
        return None
    if len(a) < len(b):
        a, b = b, a
    if len(a) * len(b) > 4096:
        centres = a.mean(axis=1)
        axis = np.ptp(centres, axis=0).argmax()
        mid = len(a) // 2
        order = centres[:, axis].argpartition(mid)
        for chunk in (a[order[:mid]], a[order[mid:]]):
            other = nearby(b, chunk.min(axis=(0, 1)), chunk.max(axis=(0, 1)))
            result = edge_contact(chunk, other)
            if result is not None:
                return result
        return None
    p, q = a[:, None, 0], b[None, :, 0]
    u, v = a[:, None, 1] - p, b[None, :, 1] - q
    w = p - q
    dot = lambda x, y: np.sum(x * y, axis=-1)
    aa, ab, bb, aw, bw = dot(u, u), dot(u, v), dot(v, v), dot(u, w), dot(v, w)
    det = aa * bb - ab * ab
    det = np.where(det > 1e-14 * aa * bb, det, np.nan)
    s, t = (ab * bw - bb * aw) / det, (aa * bw - ab * aw) / det
    inside = (s >= 0) & (s <= 1) & (t >= 0) & (t <= 1)
    if inside.any():
        delta = w + s[..., None] * u - t[..., None] * v
        distance = np.linalg.norm(delta[inside], axis=1).min()
        if distance <= CONTACT + EPS:
            return float(distance)
    return None


def witness(a, b):
    if not len(a.tris) or not len(b.tris):
        return None
    separation = np.maximum(np.maximum(a.low - b.high, b.low - a.high), 0)
    if np.linalg.norm(separation) > CONTACT + EPS:
        return None
    if len(a.used) > len(b.used):
        a, b = b, a
    for src, target in ((a, b), (b, a)):
        mask = ((src.used >= target.low - CONTACT - EPS) &
                (src.used <= target.high + CONTACT + EPS)).all(axis=1)
        for point in src.used[mask]:
            distance = target.tree.find_nearest(point, CONTACT + EPS)[3]
            if distance is not None:
                return "vertex_to_face", float(distance)
    if a.tree.overlap(b.tree):
        return "intersection", 0.
    distance = edge_contact(nearby(a.segments, b.low, b.high),
                            nearby(b.segments, a.low, a.high))
    if distance is not None:
        return "edge_to_edge", distance
    return None


def contacts(parts):
    links = {name: set() for name in parts}
    evidence = []
    # Sweep along the assembly's widest axis to skip distant pairs.
    low, high = bounds(parts, parts)
    axis = (high - low).argmax()
    active = []
    for b in sorted(parts.values(), key=lambda part: part.low[axis]):
        active = [a for a in active if a.high[axis] + CONTACT + EPS >= b.low[axis]]
        for a in active:
            hit = witness(a, b)
            if hit:
                links[a.name].add(b.name)
                links[b.name].add(a.name)
                evidence.append(dict(a=a.name, b=b.name, method=hit[0], witness_mm=hit[1]))
        active.append(b)
    groups = []
    unseen = set(links)
    while unseen:
        root = min(unseen)
        stack, component = [root], {root}
        while stack:
            neighbours = links[stack.pop()] - component
            component.update(neighbours)
            stack.extend(neighbours)
        unseen -= component
        groups.append(sorted(component))
    groups.sort(key=lambda group: (-len(group), group))
    isolated = [name for name in links if not links[name]] if len(parts) > 1 else []
    return dict(threshold_mm=CONTACT, groups=groups, isolated=isolated, witnesses=evidence)


def select_group(parts, selectors):
    if isinstance(selectors, str):
        selectors = [selectors]
    if not isinstance(selectors, list) or not selectors:
        raise ValueError("Expected an object name or list of names")
    names = set()
    for pattern in selectors:
        if not isinstance(pattern, str) or not pattern or '*' in pattern[:-1]:
            raise ValueError(f"Invalid selector {pattern!r}")
        if pattern.endswith('*'):
            matches = {name for name in parts if name.startswith(pattern[:-1])}
        else:
            matches = {pattern} & parts.keys()
        if not matches:
            raise ValueError(f"No visible part matches {pattern!r}")
        names.update(matches)
    if any(not len(parts[name].tris) for name in names):
        raise ValueError("Each selected part must have at least one measurable face")
    return sorted(names)


def bounds(parts, names):
    return (np.min([parts[name].low for name in names], axis=0),
            np.max([parts[name].high for name in names], axis=0))


def test_pair(parts, spec):
    if not isinstance(spec, dict):
        raise ValueError("Expected a pair object")
    extra = set(spec) - {'a', 'b', 'axis', 'name', 'gap_mm', 'max_offset_mm'}
    if extra:
        raise ValueError(f"Unknown pair fields: {sorted(extra)}")
    a, b = select_group(parts, spec.get('a')), select_group(parts, spec.get('b'))
    if set(a) & set(b):
        raise ValueError("Groups must be disjoint")
    axis = str(spec.get('axis')).upper()
    if axis not in {'X', 'Y', 'Z', '+X', '+Y', '+Z', '-X', '-Y', '-Z'}:
        raise ValueError("Expected signed world axis X, Y or Z")
    i = 'XYZ'.index(axis[-1])
    alo, ahi = bounds(parts, a)
    blo, bhi = bounds(parts, b)
    gap = float(alo[i] - bhi[i] if axis.startswith('-') else blo[i] - ahi[i])
    delta = (blo + bhi - alo - ahi) / 2
    delta[i] = 0
    offset = float(np.linalg.norm(delta))
    errors = []
    if 'gap_mm' in spec:
        limits = spec['gap_mm']
        if (not isinstance(limits, list) or len(limits) != 2 or
                not all(type(x) in {int, float} and math.isfinite(x) for x in limits)
                or limits[0] > limits[1]):
            raise ValueError("gap_mm must be [minimum, maximum]")
        if not limits[0] - EPS <= gap <= limits[1] + EPS:
            errors.append("gap_mm outside range")
    if 'max_offset_mm' in spec:
        maximum = spec['max_offset_mm']
        if type(maximum) not in {int, float} or not math.isfinite(maximum) or maximum < 0:
            raise ValueError("max_offset_mm must be a non-negative distance")
        if offset > maximum + EPS:
            errors.append("perpendicular centre offset exceeds max_offset_mm")
    return dict(spec=spec, a=a, b=b, gap_mm=gap, offset_mm=offset,
                transverse_delta_xyz_mm=delta.tolist(), errors=errors)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('master', type=Path)
    cli.add_argument('report', type=Path)
    cli.add_argument('--pairs', type=Path)
    cli.add_argument('--strict', action='store_true')
    cli.add_argument('--single-assembly', action='store_true',
                     help='Require one connected proximity group for a seated product')
    args = cli.parse_args(sys.argv[sys.argv.index('--') + 1:])
    master = args.master.resolve(strict=True)
    report = args.report.resolve()
    if master.suffix.lower() != '.blend' or report.suffix.lower() != '.json' or report.exists():
        cli.error("Use a master .blend and a fresh .json output path")
    tests = []
    if args.pairs:
        config = json.loads(args.pairs.read_text(encoding='utf-8-sig'))
        if (not isinstance(config, dict) or set(config) != {'pairs'} or
                not isinstance(config['pairs'], list) or not config['pairs']):
            cli.error("Expected a JSON object with a nonempty pairs array")
        tests = config['pairs']
    bpy.ops.wm.open_mainfile(filepath=str(master), load_ui=False, use_scripts=False)
    if bpy.context.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    parts, scale, warnings = inventory()
    measured = []
    for spec in tests:
        try:
            measured.append(test_pair(parts, spec))
        except ValueError as exc:
            measured.append(dict(spec=spec, errors=[str(exc)]))
    proximity = contacts(parts)
    if len(proximity['groups']) > 1:
        warnings.append("Disconnected surface groups. Check isolated and floating parts or intended clearances.")
    failures = sum(bool(pair['errors']) for pair in measured)
    components = [part.report for part in parts.values()]
    for part in components:
        if part['bad_faces'] or part['boundary_edges'] or part['loose_edges']:
            warnings.append(f"{part['name']}: {part['boundary_edges']} boundary edges, "
                            f"{part['loose_edges']} loose edges, {part['bad_faces']} bad faces")
    triangles = sum(part['triangles'] for part in components)
    result = dict(source=master.name, source_sha256=hashlib.sha256(master.read_bytes()).hexdigest(),
                  frame=bpy.context.scene.frame_current, blender=bpy.app.version_string,
                  mm_per_unit=scale, triangles=triangles, components=components,
                  assembly=measurements(*bounds(parts, parts)), proximity=proximity,
                  pairs=measured, failed_pairs=failures, warnings=warnings,
                  scope="World-axis projected bounds measure gaps and offsets. Surface proximity includes intersections. Neither proves fit.")
    report.parent.mkdir(parents=True, exist_ok=True)
    with report.open('x', encoding='utf-8') as stream:
        json.dump(result, stream, indent=2, ensure_ascii=False, allow_nan=False)
        stream.write('\n')
    print(json.dumps(dict(components=len(parts), triangles=triangles, failed_pairs=failures,
                          groups=len(proximity['groups']), isolated=proximity['isolated'])))
    if (args.strict and failures) or (args.single_assembly and len(proximity['groups']) != 1):
        sys.exit(3)


if __name__ == '__main__':
    main()
