"""Dry mineral traces from vertical rain, plus polish from hand samples."""
import os
import re

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from aging import Field
from craft import MM


def _protected(item):
    return (item.get('game_ink') or item.get('runoff_protect') or
            re.search(r'\b(ink|print|text|label|lettering|decal|glyphs?)\b',
                      item.name.replace('_', ' '), re.I))


def _geometry(objects, contacts):
    """Use evaluated surfaces for both sky visibility and hand projection."""
    graph = bpy.context.evaluated_depsgraph_get()
    vertices, triangles, owners, touches = [], [], [], {}
    for obj in objects:
        evaluated = obj.evaluated_get(graph)
        mesh = evaluated.data
        world = evaluated.matrix_world
        points = [world @ v.co for v in mesh.vertices]
        faces = [tuple(t.vertices) for t in mesh.loop_triangles]
        if not faces:
            continue
        if world.to_3x3().determinant() < 0:
            faces = [f[::-1] for f in faces]
        if contacts.get(obj.name):
            part = BVHTree.FromPolygons(points, faces, all_triangles=True)
            touches[obj.name] = []
            for x, y, z, r in contacts[obj.name]:
                if r <= 0 or not np.isfinite([x, y, z, r]).all():
                    raise ValueError('Expected finite hand coordinates and a positive radius')
                point, normal, _, d = part.find_nearest(Vector((x, y, z))*MM, r*MM)
                if point is not None and d < r*MM:
                    touches[obj.name].append((point, normal, ((r*MM)**2-d*d)**.5))
        offset = len(vertices)
        triangles.extend((a+offset, b+offset, c+offset) for a, b, c in faces)
        vertices.extend(points)
        owners.extend([obj.name]*len(faces))
    if not triangles:
        raise ValueError('Rainfall needs at least one mesh surface')
    tree = BVHTree.FromPolygons(vertices, triangles, all_triangles=True)
    points = np.asarray(vertices)
    return tree, owners, points.min(axis=0), points.max(axis=0), touches


def _rain(tree, owners, low, high):
    # A dry border prevents water leaving the footprint from wrapping around.
    pitch = float(max(max(high[:2]-low[:2])/288, .08*MM))
    width, height = np.ceil((high[:2]-low[:2])/pitch).astype(int)+4
    origin = low[:2]-2*pitch
    bed = np.full((height, width), -2., dtype=float)
    hits = {}
    for j in range(2, height-2):
        y = origin[1]+(j+.5)*pitch
        for i in range(2, width-2):
            p, _, face, _ = tree.ray_cast((origin[0]+(i+.5)*pitch, y, high[2]+pitch),
                                         (0, 0, -1))
            if face is not None:
                bed[j, i] = max(0., (p.z-low[2])/pitch)
                name = owners[face]
                hits[name] = hits.get(name, 0)+1
    return bed, pitch, origin, hits


def _flow(bed, pitch, seed):
    """One rain pulse on a height field. Depth units are grid cells."""
    solid = bed >= 0
    rng = np.random.default_rng(seed)
    rain = .32*MM/pitch
    film = rain*rng.uniform(.65, 1.35, bed.shape)*solid
    initial = film.sum()
    traffic = np.zeros_like(film)
    falls = traffic.copy()
    evaporated = drained = 0.
    directions = ((1, 0), (-1, 0), (0, 1), (0, -1))
    # Split a bounded volume among lower neighbours in proportion to head.
    # A step across an open edge drains. A drop onto another surface lands.
    for step in range(28):
        head = bed+film
        downhill = [np.maximum(0., head-np.roll(head, d, (0, 1))) for d in directions]
        total = sum(downhill)
        moving = np.minimum(.79*film, .18*total)
        fraction = moving/np.maximum(total, 1e-12)
        film -= moving
        traffic += moving
        for (y, x), diff in zip(directions, downhill):
            flux = fraction*diff
            falls += flux*(diff > .8)
            film += np.roll(flux, (-y, -x), (0, 1))
        drained += film[~solid].sum()
        film[~solid] = 0
        drying = np.minimum(film, rain*(.009+.0008*step))
        film -= drying
        evaporated += drying.sum()
    # Remaining pools dry in place, concentrating the sediment at low points.
    residue = np.clip(.12*solid+.14*np.log1p(traffic/rain)+.48*film/rain, 0., 1.)
    streak = 1-np.exp(-falls/rain)
    stats = dict(rainMm3=float(initial*(pitch/MM)**3),
                 drainedMm3=float(drained*(pitch/MM)**3),
                 evaporatedMm3=float(evaporated*(pitch/MM)**3),
                 pooledMm3=float(film.sum()*(pitch/MM)**3),
                 peakFlow=float(traffic.max()/rain), peakPool=float(film.max()/rain))
    return residue, streak, stats


def _map(bed, residue, streak):
    """RGB carries dry deposits, rim outflow, and elevation in cells."""
    h, w = bed.shape
    image = bpy.data.images.new('Rain catchment', width=w, height=h, float_buffer=True)
    image.colorspace_settings.name = 'Non-Color'
    pixels = np.stack((residue, streak, bed, np.ones_like(bed)), axis=-1)
    image.pixels.foreach_set(pixels.astype('f').ravel())
    image.update()
    image.pack()
    return image


def _layout(tree, original, bsdf):
    """Arrange the new nodes in a frame below the artist's existing graph."""
    added = [node for node in tree.nodes if node not in original]
    frame = tree.nodes.new('NodeFrame')
    frame.label = 'Dried runoff and handling'
    frame.location = (bsdf.location.x-300, min(n.location.y for n in original)-540)
    depth, rows = {}, {}
    # The layer creates each socket before its consumers.
    consumers = {}
    for link in tree.links:
        consumers.setdefault(link.from_node, []).append(link.to_node)
    for node in reversed(added):
        level = 1+max((depth.get(n, 0) for n in consumers.get(node, [])), default=0)
        depth[node] = level
        row = rows.get(level, 0)
        rows[level] = row+1
        node.parent = frame
        node.location = (-level*260, -row*440)


def _shade(mat, image, origin, floor, pitch, touches, seed):
    original = set(mat.node_tree.nodes)
    f = Field(mat)
    mat.node_tree.nodes.remove(f.p.node)  # Replace Field's local coordinates with world space.
    out = mat.node_tree.get_output_node('CYCLES')
    f.bs = out.inputs['Surface'].links[0].from_node
    op = f.op

    def vector(operation, source, v, scalar=False):
        node = f.make('ShaderNodeVectorMath')
        node.operation = operation
        f.link(source, node.inputs[0])
        node.inputs[1].default_value = v
        return node.outputs['Value' if scalar else 'Vector']

    def clamp(socket):
        socket.node.use_clamp = True
        return socket

    geo = f.make('ShaderNodeNewGeometry')
    p, n = geo.outputs['Position'], geo.outputs['True Normal']
    nz = vector('DOT_PRODUCT', n, (0, 0, 1), True)
    # Sample just inside the wall so a vertical face picks up its rim's flux.
    offset = vector('MULTIPLY', n, (-pitch*.6, -pitch*.6, 0))
    inset = f.make('ShaderNodeVectorMath')
    inset.operation = 'ADD'
    f.link(p, inset.inputs[0])
    f.link(offset, inset.inputs[1])
    local = vector('SUBTRACT', inset.outputs[0], (*origin, floor))
    uv = vector('DIVIDE', local, (pitch*image.size[0], pitch*image.size[1], pitch))
    tex = f.make('ShaderNodeTexImage')
    tex.image = image
    tex.interpolation = 'Closest'
    tex.extension = 'CLIP'
    f.link(uv, tex.inputs['Vector'])
    split = f.make('ShaderNodeSeparateColor')
    f.link(tex.outputs['Color'], split.inputs[0])
    dry, run, top = split.outputs[:3]
    z = vector('DOT_PRODUCT', uv, (0, 0, 1), True)
    distance = op('ABSOLUTE', op('SUBTRACT', top, z))
    exposed = op('LESS_THAN', distance, 1.3)
    flat = op('MULTIPLY', dry, op('MULTIPLY', exposed, op('MAXIMUM', nz, 0.)))
    side = clamp(op('SUBTRACT', 1., op('MULTIPLY', op('ABSOLUTE', nz), 2.)))
    fade = clamp(op('SUBTRACT', 1., op('MULTIPLY', distance, pitch/(95*MM))))
    trail = op('MULTIPLY', run, op('MULTIPLY', side, fade))
    grain = f.make('ShaderNodeTexNoise')
    grain.inputs['Scale'].default_value = 1.
    grain.inputs['Detail'].default_value = 3.
    coords = vector('MULTIPLY', p, (540, 540, 78))
    f.link(vector('ADD', coords, (seed%457, 0, 0)), grain.inputs['Vector'])
    breakup = clamp(op('MULTIPLY', op('SUBTRACT', grain.outputs['Fac'], .33), 3.1))
    mask = op('MULTIPLY', op('ADD', flat, trail), op('MULTIPLY', breakup, .69))
    hand = None
    for point, normal, radius in touches:
        d = vector('DISTANCE', p, point, True)
        weight = clamp(op('SUBTRACT', 1., op('DIVIDE', d, max(radius, 1e-8))))
        alignment = vector('DOT_PRODUCT', n, normal, True)
        pressure = op('MULTIPLY', weight, op('MAXIMUM', 0., alignment))
        hand = pressure if hand is None else op('MAXIMUM', hand, pressure)
    if hand is not None:
        # The same motion wipes away grit and polishes the original finish.
        mask = op('MULTIPLY', mask, op('SUBTRACT', 1., hand))
    f.coat(mask, (.093, .068, .044), .78, 0.)
    if hand is not None:
        f.coat(hand, None, .17, None)
    _layout(mat.node_tree, original, f.bs)
    mat['runoff_applied'] = True


def apply(objects, seed=7, contacts=None):
    """Apply once to a fresh master. Hand samples are (x, y, z, radius) in world mm."""
    if os.getenv('PROP_CLEAN') == '1':
        return dict(clean=True)
    contacts = contacts or {}
    targets = sorted({o for o in objects if o.type == 'MESH' and not o.hide_render
                      and not _protected(o)}, key=lambda o: o.name)
    if not targets:
        return dict(clean=False, materials=0)
    if any(slot.material and slot.material.get('runoff_applied')
           for obj in targets for slot in obj.material_slots):
        raise ValueError('Apply runoff only once per fresh master')
    tree, owners, low, high, touches = _geometry(targets, contacts)
    bed, pitch, origin, hits = _rain(tree, owners, low, high)
    dry, run, stats = _flow(bed, pitch, seed)
    image = _map(bed, dry, run)
    # World-space mapping allows identical untouched parts to share a graph.
    copies = {}
    for obj in targets:
        samples = touches.get(obj.name, [])
        for slot in obj.material_slots:
            mat = slot.material
            if not mat or _protected(mat) or not mat.node_tree:
                continue
            out = mat.node_tree.get_output_node('CYCLES')
            links = out.inputs['Surface'].links if out else []
            if not links or links[0].from_node.type != 'BSDF_PRINCIPLED':
                continue
            key = (mat, obj.name if samples else None)
            if key not in copies:
                copies[key] = mat.copy()
                _shade(copies[key], image, origin, low[2], pitch, samples, seed)
            slot.link = 'OBJECT'
            slot.material = copies[key]
    stats.update(clean=False, materials=len(copies), pitchMm=float(pitch/MM),
                 exposedCells=hits, handHits={k: len(v) for k, v in touches.items()})
    return stats
