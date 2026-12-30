"""Isolated Cycles projection for paired meshes and automatic craft.knurl carriers."""
from contextlib import contextmanager
import math

import bmesh
import bpy
import numpy as np


def proxy(ob, mesh, positions, world):
    """Qualify the local axial ring mesh before substituting a smooth shell."""
    def reject():
        raise ValueError(f"{ob.name}: expected one unmodified craft.knurl grip with uniform scale")

    if mesh.uv_layers or len(mesh.materials) != 1 or ob.modifiers:
        reject()
    mat = np.asarray(world.to_3x3())
    scale = np.linalg.norm(mat[:, 0])
    if scale <= 0 or not np.allclose(mat.T @ mat / scale**2, np.eye(3), atol=1e-5):
        reject()
    x, counts = np.unique(positions[:, 0], return_counts=True)
    n = int(counts[0])
    if len(x) < 3 or len(x)%2 == 0 or n < 16 or n%2 or np.any(counts != n):
        reject()
    rings = positions.astype(float).reshape(len(x), n, 3)
    cy, cz = center = rings[0, :, 1:].mean(axis=0)
    r = np.linalg.norm(rings[:, :, 1:] - center, axis=2)
    valley, tip = r.min(), r.max()
    pattern = np.indices(r.shape).sum(axis=0)%2 == 0
    pattern[[0, -1]] = False
    angle = np.arange(n)*math.tau/n
    radial = np.column_stack((-np.cos(angle),np.sin(angle)))
    source_tris = len(mesh.loop_triangles)
    if (not 0 < tip-valley < valley*.3 or source_tris != 2*n*len(x)-4 or
            not np.allclose(rings[:,:,0], x[:,None]) or
            not np.allclose(r, np.where(pattern, tip, valley), atol=tip*1e-5) or
            not np.allclose(rings[:,:,1:]-center, radial*r[:,:,None],atol=tip*1e-5)):
        reject()

    # A half-height silhouette limits the radial error. Flat caps remain flat.
    radius = (tip+valley)/2
    sides = min(48, n)
    pts = [(a, cy-radius*math.cos(i*math.tau/sides), cz+radius*math.sin(i*math.tau/sides))
           for a in (x[0],x[-1]) for i in range(sides)]
    faces = [(i,i+sides,(i+1)%sides+sides,(i+1)%sides) for i in range(sides)]
    faces += [tuple(range(sides)), tuple(reversed(range(sides, 2*sides)))]
    if 4*sides-4 >= source_tris:
        reject()
    low = bpy.data.meshes.new("Knurl carrier")
    low.from_pydata(pts, [], faces)
    low.materials.append(mesh.materials[0])
    for f in low.polygons:
        f.use_smooth = f.index < sides
    low.update()
    offset = scale*((tip-valley) + tip*(1-math.cos(math.pi/sides)))*1.25
    return low, dict(part=ob.name,sourceTriangles=source_tris,proxyTriangles=4*sides-4,
                     extrusionUnits=float(offset),maxRayUnits=float(offset*2))


@contextmanager
def source_channel(high, channel, emit_channel):
    """Preserve original UVs, generated coordinates and material assignments."""
    changes = []
    try:
        if channel != 'Normal':
            for mat in dict.fromkeys(slot.material for slot in high.material_slots):
                if not mat or not mat.node_tree:
                    raise ValueError(f'{high.name}: expected a material on every source slot')
                tree = mat.node_tree
                surface = tree.get_output_node('CYCLES').inputs['Surface']
                original = surface.links[0].from_socket
                nodes = emit_channel(tree,original.node,surface,channel)
                changes.append((tree,surface,original,nodes))
        yield
    finally:
        for tree,surface,original,nodes in reversed(changes):
            tree.links.new(original,surface)
            for node in nodes:
                tree.nodes.remove(node)


def transfer(ob, records, image, uv, part_id, margin, channel, emit_channel):
    """Bake one isolated source at a time, leaving all other atlas regions intact."""
    pixels = np.empty(len(image.pixels), dtype=np.float32)
    image.pixels.foreach_get(pixels)
    for record in records:
        high = bpy.context.scene.objects[record['part']]
        low = ob.copy()
        low.data = ob.data.copy()
        bpy.context.scene.collection.objects.link(low)
        bm = bmesh.new()
        bm.from_mesh(low.data)
        ids = bm.verts.layers.int[part_id]
        remove = [v for v in bm.verts if v[ids] != record['partIndex']]
        bmesh.ops.delete(bm, geom=remove, context='VERTS')
        bm.to_mesh(low.data)
        bm.free()
        low.data.update()
        if len(low.data.loop_triangles) != record['proxyTriangles']:
            raise ValueError('Lost the carrier during atlas projection')
        bpy.ops.object.select_all(action='DESELECT')
        high.select_set(True)
        low.select_set(True)
        bpy.context.view_layer.objects.active = low
        try:
            footprint = None
            if record.get('method') == 'paired':
                import material_policy
                coords = np.empty(len(low.data.loops)*2, dtype=np.float32)
                low.data.uv_layers[uv].data.foreach_get('uv', coords)
                footprint = material_policy.projection_pixels(coords,image.size[0])
                if channel == 'MetalRough':
                    # Clear the red coverage marker only on this carrier. A missed
                    # ray must not inherit the fallback material from the base bake.
                    pixels.reshape(-1,4)[footprint,0] = 0
                    image.pixels.foreach_set(pixels)
                    image.update()
            with source_channel(high,channel,emit_channel):
                status = bpy.ops.object.bake(type='NORMAL' if channel=='Normal' else 'EMIT',
                                            normal_space='TANGENT', uv_layer=uv,
                                            normal_r='POS_X', normal_g='POS_Y', normal_b='POS_Z',
                                            use_clear=False, margin_type='EXTEND', margin=margin,
                                            use_selected_to_active=True, use_cage=True,
                                            cage_extrusion=record['extrusionUnits'],
                                            max_ray_distance=record['maxRayUnits'])
        finally:
            bpy.data.objects.remove(low, do_unlink=True)
        after = np.empty_like(pixels)
        image.pixels.foreach_get(after)
        if 'FINISHED' not in status:
            raise RuntimeError(f'{high.name}: {channel} projection failed')
        if footprint is not None:
            stats = material_policy.check_samples(channel, after.reshape(-1,4)[footprint,:3])
            record.setdefault('projectionChecks',{})[channel] = stats
        if channel == 'Normal':
            xy = after.reshape(-1,4)[:,:2]
            changed = np.max(np.abs(xy - pixels.reshape(-1,4)[:,:2]), axis=1) > .015
            if footprint is not None:
                changed = changed[footprint]
            record['changedTexels'] = int(changed.sum())
            if changed.sum() < 16:
                raise RuntimeError(f"{high.name}: no usable relief reached the normal map")
        pixels = after
