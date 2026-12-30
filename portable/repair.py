"""Conservative repair of evaluated, pre-atlas Blender game parts."""
from collections import defaultdict

import bmesh
import bpy
import numpy as np


def _array(items, field, width, dtype=np.float32):
    data = np.empty(len(items)*width, dtype=dtype)
    items.foreach_get(field, data)
    return data.reshape(-1, width)


def _measure(mesh):
    mesh.calc_loop_triangles()
    xyz = _array(mesh.vertices, 'co', 3).astype(float)
    indices = _array(mesh.loop_triangles, 'vertices', 3, np.int32)
    a, b, c = xyz[indices].transpose(1, 0, 2)
    area = np.linalg.norm(np.cross(b-a, c-a), axis=1)*.5
    lengths = ((b-a)**2 + (c-b)**2 + (a-c)**2).sum(axis=1)
    quality = 4*np.sqrt(3)*area/np.maximum(lengths, 1e-30)
    if not np.isfinite(area).all():
        raise ValueError("Non-finite game geometry")
    return dict(vertices=len(xyz), faces=len(mesh.polygons), triangles=len(area),
                zeroArea=int((area < 5e-21).sum()), belowQuality=int((quality < .1).sum()),
                area=float(area.sum()), minQuality=float(quality.min(initial=1.)))


def _locked(edge):
    return edge.seam or not edge.smooth


def _weld(bm, normals):
    # Pair only opposite sides of the exact same open edge. A point contact
    # or a nearby parallel panel is insufficient evidence for a stitch.
    pairs = defaultdict(list)
    for edge in bm.edges:
        if edge.is_boundary:
            loop = edge.link_loops[0]
            key = tuple(sorted(tuple(v.co) for v in edge.verts))
            pairs[key].append(loop)
    ids = bm.verts.layers.int.get('GamePartID')
    vectors = [bm.verts.layers.float_vector.get(k) for k in ('GameLocal','GameGenerated')]
    target = {}
    for loops in pairs.values():
        if len(loops) != 2:
            continue
        a, b = loops
        if (a.face.material_index != b.face.material_index or a.face.smooth != b.face.smooth
                or (a.face.normal-b.face.normal).length > 1e-6):
            continue
        match = [(a, b.link_loop_next), (a.link_loop_next, b)]
        if any(tuple(x.vert.co) != tuple(y.vert.co) or (x[normals]-y[normals]).length > 1e-6
               or (ids and x.vert[ids] != y.vert[ids])
               or any(layer and tuple(x.vert[layer]) != tuple(y.vert[layer]) for layer in vectors)
               or any(_locked(e) for v in (x.vert, y.vert) for e in v.link_edges)
               for x, y in match):
            continue
        for x, y in match:
            u, v = x.vert, y.vert
            while u in target:
                u = target[u]
            while v in target:
                v = target[v]
            if u.index > v.index:
                u, v = v, u
            if u != v:
                target[v] = u
    if target:
        for v in target:
            while target[v] in target:
                target[v] = target[target[v]]
        bmesh.ops.weld_verts(bm, targetmap=target)
    return len(target)


def _flat(edge, normals):
    if not edge.is_contiguous or _locked(edge):
        return False
    a, b = edge.link_faces
    if (a.material_index != b.material_index or a.smooth != b.smooth
            or (a.normal-b.normal).length > 1e-6):
        return False
    # A gradient across the patch depends on the chosen diagonal.
    base = a.loops[0][normals]
    # Blender quantises custom normals in each corner's own basis.
    return all((loop[normals]-base).length <= 1e-4 and
               abs((loop.vert.co-edge.verts[0].co).dot(a.normal)) <= 1e-8
               for face in (a,b) for loop in face.loops)


def _outline(bm):
    # Cancel opposing half-edges on each surface. Marked edges must stay
    # even when they are internal. Count multiplicities for stacked sheets.
    balance = defaultdict(int)
    for face in bm.faces:
        for loop in face.loops:
            p = tuple(loop.vert.co)
            q = tuple(loop.link_loop_next.vert.co)
            edge = loop.edge
            key = (min(p,q), max(p,q), face.material_index, face.smooth, edge.seam, edge.smooth)
            balance[key] += 1 if p < q or _locked(edge) else -1
            if balance[key] == 0:
                del balance[key]
    return balance


def _repair(mesh):
    bm = bmesh.new()
    try:
        bm.from_mesh(mesh)
        normals = bm.loops.layers.float_vector.new('_repair_normal')
        source_normals = _array(mesh.corner_normals, 'vector', 3).tolist()
        for face, poly in zip(bm.faces, mesh.polygons):
            for loop, i in zip(face.loops, poly.loop_indices):
                loop[normals] = source_normals[i]
        del source_normals
        before = sum(len(e.link_faces) > 2 for e in bm.edges)
        bad = [f for f in bm.faces if f.calc_area() < 5e-21]
        if bad:
            bmesh.ops.delete(bm, geom=bad, context='FACES')
        if not bm.faces:
            return 'empty surface'
        bm.normal_update()
        bm.verts.index_update()
        outline = _outline(bm)
        welded = _weld(bm, normals)
        bm.normal_update()
        edges = [e for e in bm.edges if _flat(e, normals)]
        if not bad and not welded and not edges:
            return 'unchanged'
        if edges:
            eligible = set(edges)
            verts = [v for v in bm.verts if v.is_manifold and
                     all(e in eligible for e in v.link_edges)]
            result = bmesh.ops.dissolve_limit(bm, angle_limit=.001, edges=edges,
                                              verts=verts, delimit={'NORMAL','MATERIAL','SHARP','SEAM'})
            faces = [f for f in result['region'] if len(f.verts) > 3]
            if faces:
                bmesh.ops.triangulate(bm, faces=faces, quad_method='BEAUTY', ngon_method='BEAUTY')
        if sum(len(e.link_faces) > 2 for e in bm.edges) > before:
            return 'non-manifold edge'
        if outline != _outline(bm):
            return 'outline drift'
        expected = np.array([tuple(loop[normals]) for face in bm.faces for loop in face.loops])
        bm.loops.layers.float_vector.remove(normals)
        bm.to_mesh(mesh)
        mesh.update()
        if mesh.validate(verbose=False, clean_customdata=False):
            return 'invalid topology'
        mesh.normals_split_custom_set(expected.tolist())
        if not np.allclose(_array(mesh.corner_normals, 'vector', 3), expected, atol=2e-4):
            return 'normal drift'
    finally:
        bm.free()


def _part(ob):
    source = ob.data
    before = _measure(source)
    row = dict(part=ob.name, before=before, after=before)
    allowed = {'sharp_face','sharp_edge','material_index','uv_seam','custom_normal',
               'GameLocal','GameGenerated','GamePartID'}
    if (source.shape_keys or ob.vertex_groups or source.uv_layers or
            any(not a.is_internal and not a.is_required and a.name not in allowed
                for a in source.attributes)):
        return dict(row, status='protected attributes')
    candidate = source.copy()
    try:
        reason = _repair(candidate)
        if reason:
            return dict(row, status=reason)
        after = _measure(candidate)
        if (after['triangles'] > before['triangles'] or after['zeroArea'] or
                after['belowQuality'] > before['belowQuality'] or
                after['minQuality'] + 1e-6 < before['minQuality'] or
                abs(after['area']-before['area']) > before['area']*1e-6):
            return dict(row, status='rejected geometry')
        if all(after[k] == before[k] for k in ('vertices','triangles','belowQuality')) and (
                after['minQuality'] <= before['minQuality']+1e-6):
            return dict(row, status='unchanged')
        ob.data = candidate
        return dict(row, status='repaired', after=after)
    finally:
        if candidate.users == 0:
            bpy.data.meshes.remove(candidate)


def apply(objects):
    """Return JSON-safe counts. Mutate only game copies with verified improvements."""
    parts = [_part(ob) for ob in objects]
    def totals(stage):
        return {key: sum(p[stage][key] for p in parts)
                for key in ('vertices','faces','triangles','zeroArea','belowQuality','area')}
    return dict(before=totals('before'), after=totals('after'), parts=parts,
                changed=sum(p['status']=='repaired' for p in parts))
