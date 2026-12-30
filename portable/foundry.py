"""Manufacturing traces and bounded, contact-driven convex wear in local mm."""
import json
from math import degrees, isfinite, sqrt
import os
from random import Random

import bmesh
import bpy
from mathutils import Vector

from aging import Field
from craft import MM


# Local cycles/mm (long draw along X), roughness range, relief in mm, cut width.
_PROCESSES = {
    'coated': ((1.9, 1.9, 1.9), .16, .022, .62),
    'metal': ((.09, 8., 8.), .22, .009, .29),
    'moulded': ((.55, 3.8, 3.8), .14, .014, .36),
    'cast': ((2.4, 2.4, 2.4), .25, .052, .48),
}
_SOURCE = '_foundry_source'


def _sites(pairs):
    result = []
    for center, radius in pairs:
        if (len(center) != 3 or not all(isfinite(x) for x in (*center, radius))
                or radius <= 0):
            raise ValueError('Supply finite local XYZ and positive radius in mm')
        result.append((Vector(center), radius))
    return result


def _stroke(a, axis, length, center, radius, protected, width, rng):
    # Intersect the centreline with the handling sphere, then cut away keep-outs.
    # Inflate by the full shader support so even ragged ends stay clear.
    def interval(point, r):
        rel = point - a
        t = rel.dot(axis)
        square = r*r - (rel - axis*t).length_squared
        if square <= 0:
            return None
        offset = sqrt(square)
        return t - offset, t + offset

    zone = interval(center, radius-width)
    if not zone:
        return
    spans = [(max(0., zone[0]), min(length, zone[1]))]
    for point, keep in protected:
        cut = interval(point, keep + width + .001)
        if cut:
            lo, hi = cut
            spans = [(s, e) for x, y in spans for s, e in
                     ((x, min(y, lo)), (max(x, hi), y)) if e > s]
    target = (center-a).dot(axis)
    spans = [(x, y) for x, y in spans if y-x > width*.5]
    if not spans:
        return
    x, y = min(spans, key=lambda p: max(p[0]-target, target-p[1], 0))
    size = min(y-x, radius*rng.uniform(.65, 1.6), rng.uniform(5., 13.))
    start = min(max(x, target-size*rng.uniform(.28, .72)), y-size)
    return a + axis*start, a + axis*(start+size)


def _select(mesh, contacts, protected, size, rng):
    bm = bmesh.new()
    chosen = {}
    convex = concave = 0
    try:
        bm.from_mesh(mesh)
        bm.normal_update()
        for edge in bm.edges:
            if not edge.is_contiguous:
                continue
            angle = degrees(edge.calc_face_angle_signed(0.))
            if angle < -4:
                concave += 1
            if angle < 4:
                continue
            convex += 1
            if not contacts:
                continue
            a, b = (v.co/MM for v in edge.verts)
            length = (b-a).length
            if length < .01:
                continue
            axis = (b-a)/length
            for i, (center, radius) in enumerate(contacts):
                t = min(length, max(0., (center-a).dot(axis)))
                gap = (center-a-axis*t).length
                if gap >= radius:
                    continue
                score = (1.-gap/radius) * min(90., angle)**.5 * rng.uniform(.78, 1.)
                if i in chosen and score <= chosen[i][0]:
                    continue
                # Keep the footprint smaller than narrow returns on thin stock.
                span = min(max((v.co/MM-a).cross(axis).length for v in face.verts)
                           for face in edge.link_faces)
                width = min(size*rng.uniform(.54, 1.), radius*.21, span*.42)
                if width <= .001:
                    continue
                ends = _stroke(a, axis, length, center, radius, protected, width, rng)
                if ends:
                    chosen[i] = score, dict(contact=i, edge=edge.index, angleDeg=angle,
                                            startMM=list(ends[0]), endMM=list(ends[1]),
                                            radiusMM=width)
    finally:
        bm.free()
    ranked = sorted(chosen.values(), key=lambda item: -item[0])
    return convex, concave, [item for _, item in ranked[:4]]


def _vector(f, operation, a, b):
    node = f.make('ShaderNodeVectorMath')
    node.operation = operation
    f.link(a, node.inputs[0])
    if hasattr(b, 'node'):
        f.link(b, node.inputs[1])
    else:
        node.inputs[1].default_value = b
    return node.outputs['Value' if operation in ('DOT_PRODUCT', 'DISTANCE') else 'Vector']


def _clamp(socket):
    socket.node.use_clamp = True
    return socket


def visible_pitch(span_mm):
    # At 900 px draft width, a typical hero occupies about 680 px. Hold the
    # secondary surface variation near four pixels. Keep fine relief physical.
    return max(.32,min(2.,170./span_mm)) if span_mm and span_mm>0 else .54


def _manufacture(f, process, rng, refined=False, direction='X'):
    pitch, variation, depth, _ = _PROCESSES[process]
    if process=='metal':
        pitch=tuple(pitch[0] if axis==direction else pitch[1] for axis in 'XYZ')
    op = f.op
    f.p = _vector(f, 'ADD', f.p, tuple(rng.uniform(-.1, .1) for _ in range(3)))
    shifted = f.p
    # Low-frequency roll or die variation under the finer surface texture.
    roll = f.noise(.072)
    f.p = _vector(f, 'MULTIPLY', shifted, pitch)
    grain = f.noise(1.)
    f.p = shifted
    if process == 'cast':
        pits = _clamp(op('MULTIPLY', op('SUBTRACT', grain, .115), 9.))
        grain = op('SUBTRACT', grain, pits)
    rough = f.bs.inputs['Roughness']
    base = rough.links[0].from_socket if rough.is_linked else rough.default_value
    weight=(.028 if process=='metal' else .16) if refined else 1.
    broad = op('MULTIPLY',roll,weight) if refined else roll
    strength=(.32 if process=='metal' else .78) if refined else 1.
    delta = op('MULTIPLY', op('ADD', grain, broad), variation*strength)
    if refined:
        # Microscopic grain alone disappears in a reduced atlas. Add a second,
        # resolvable scale of die texture or parallel tool marks, in mm.
        import craft
        support=visible_pitch(getattr(craft,'product_span_mm',None))
        spacing=tuple(support*.064 if axis==direction else support for axis in 'XYZ')
        f.p=_vector(f,'MULTIPLY',shifted,spacing) if process=='metal' else shifted
        satin=f.noise(1. if process=='metal' else support)
        f.p=shifted
        if process!='metal':
            # Faint pigment variation remains visible outside the specular
            # highlight. Multiplication preserves hue and linked base maps.
            albedo=f.bs.inputs['Base Color']
            mix=f.make('ShaderNodeMixRGB')
            mix.blend_type='MULTIPLY'
            mix.inputs[0].default_value=1.
            if albedo.is_linked:
                f.link(albedo.links[0].from_socket,mix.inputs[1])
            else:
                mix.inputs[1].default_value=albedo.default_value
            gain=op('ADD',1.,op('MULTIPLY',satin,.56 if process=='cast' else .40))
            f.link(gain,mix.inputs[2])
            f.link(mix.outputs[0],albedo)
        delta=op('ADD',delta,op('MULTIPLY',satin,.24 if process=='metal' else .28))
        f.height(satin,.012 if process=='metal' else .034,.41)
    f.link(_clamp(op('ADD', base, delta)), rough)
    f.height(roll, .085*weight, .38)
    f.height(grain, depth*((.46 if process=='metal' else .91) if refined else 1.), .53)


def _wear(f, local, process, strokes, strength):
    op = f.op
    nearest = None
    for stroke in strokes:
        a, b = Vector(stroke['startMM']), Vector(stroke['endMM'])
        delta = (b-a)*MM
        rel = _vector(f, 'SUBTRACT', local, a*MM)
        t = _vector(f, 'DOT_PRODUCT', rel, delta/delta.length_squared)
        closest = _vector(f, 'MULTIPLY', _clamp(op('ADD', t, 0.)), delta)
        gap = _vector(f, 'DISTANCE', rel, closest)
        d = op('DIVIDE', gap, stroke['radiusMM']*MM)
        nearest = d if nearest is None else op('MINIMUM', nearest, d)

    fractured = op('ADD', op('MULTIPLY', f.noise(.73), 2.8),
                   op('MULTIPLY', f.noise(4.1), 1.8))
    limit = _clamp(op('ADD', .48, fractured))
    cut = op('SUBTRACT', limit, nearest)
    mask = _clamp(op('MULTIPLY', cut, 8.*strength))
    if process == 'coated':
        f.coat(mask, (.095, .061, .042), .57, 0.)
        core = _clamp(op('MULTIPLY', op('SUBTRACT', cut, .23), 9.*strength))
        f.coat(core, (.42, .39, .35), .31, 1.)
    else:
        # Polish the existing substrate. Dyed polymer stays dielectric.
        f.coat(mask, None, {'metal': .13, 'moulded': .23, 'cast': .29}[process], None)
    f.height(mask, .038 if process == 'coated' else .011, .52, True)


def finish(obj, process='coated', seed=7, contacts=(), protected=(), used=True, strength=1., refined=False, direction='X'):
    """Replace this object's foundry pass. A clean pass retains the process finish."""
    if process not in _PROCESSES:
        raise ValueError('Choose coated, metal, moulded or cast')
    if type(seed) is not int or not isfinite(strength) or strength < 0:
        raise ValueError('Supply an integer seed and finite nonnegative strength')
    if (obj.type != 'MESH' or obj.modifiers or len(obj.material_slots) != 1
            or not obj.active_material):
        raise ValueError('Supply an applied mesh with one craft finish')
    previous = obj.active_material
    source = previous.get(_SOURCE, previous)
    if not source.node_tree or sum(n.type == 'BSDF_PRINCIPLED' for n in source.node_tree.nodes) != 1:
        raise ValueError('Supply one Principled BSDF')
    contacts, protected = _sites(contacts), _sites(protected)
    used = bool(used) and os.getenv('PROP_CLEAN') != '1'
    convex, concave, strokes = _select(obj.data, contacts if used and strength else [],
                                        protected, _PROCESSES[process][3], Random(seed))
    mat = source.copy()
    mat[_SOURCE] = source
    f = Field(mat)
    local = f.p
    _manufacture(f, process, Random(seed),refined,direction)
    if strokes:
        _wear(f, local, process, strokes, strength)
    if obj.data.users > 1 and obj.material_slots[0].link == 'DATA':
        obj.data = obj.data.copy()
    obj.active_material = mat
    if previous.users == 0 and _SOURCE in previous:
        bpy.data.materials.remove(previous)
    report = dict(process=process, seed=seed, used=used, strength=strength,
                  convexEdges=convex, concaveEdges=concave, clusters=strokes,
                  nodes=len(mat.node_tree.nodes))
    obj['finish_report'] = json.dumps(report, sort_keys=True, separators=(',', ':'))
    return report
