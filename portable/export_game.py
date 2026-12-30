"""Build three static, metre-scale GLBs from the active scene in a master blend.

Run in a disposable background Blender 5.3 process. See EXPORT.md for the contract.
"""
import argparse
import hashlib
import json
import math
import struct
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector


UV = "GameAtlas"
LOCAL = "GameLocal"
GENERATED = "GameGenerated"
SOURCE_UV = "GameSourceUV"
PART_ID = "GamePartID"


def select(objects):
    bpy.ops.object.select_all(action="DESELECT")
    for ob in objects:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]


def array(items, property_name, width):
    values = np.empty(len(items) * width, dtype=np.float32)
    items.foreach_get(property_name, values)
    return values.reshape(-1, width)


def coordinates(mesh, local):
    # A single Cycles bake keeps cost independent of object count. Capture the
    # coordinates first, before flattening the assembly into world space.
    origin = np.array(mesh.texspace_location, dtype=np.float32)
    span = np.array(mesh.texspace_size, dtype=np.float32)
    generated = .5 + .5 * (local - origin) / np.where(span == 0, 1, span)
    for name, vector in ((LOCAL, local), (GENERATED, generated)):
        attr = mesh.attributes.new(name, 'FLOAT_VECTOR', 'POINT')
        attr.data.foreach_set("vector", vector.ravel())
    original = next((uv for uv in mesh.uv_layers if uv.active_render), None)
    if original:
        values = array(original.data, "uv", 2)
        mesh.uv_layers.new(name=SOURCE_UV).data.foreach_set("uv", values.ravel())


def collect(warnings, sources=None, targets=(), transfers=None, adaptive=None, marks=()):
    scene = bpy.context.scene
    scale = scene.unit_settings.scale_length if scene.unit_settings.system != 'NONE' else 1
    graph = bpy.context.evaluated_depsgraph_get()
    parts = []
    fallback = bpy.data.materials.new("Missing material")
    copies = {}
    for ob in sorted(list(scene.objects) if sources is None else sources, key=lambda obj: obj.name):
        if ob.hide_render or not ob.visible_get():
            continue
        lod = ob.get("game_lod", 2)
        if type(lod) is not int or not -1 <= lod <= 2:
            raise ValueError(f"{ob.name}: game_lod must be -1, 0, 1 or 2")
        if lod == -1:
            continue
        if ob.is_instancer:
            warnings.append(f"{ob.name}: realise instances before export")
        if ob.type not in {'MESH', 'CURVE', 'FONT', 'SURFACE'}:
            continue
        evaluated = ob.evaluated_get(graph)
        mesh = bpy.data.meshes.new_from_object(evaluated, preserve_all_data_layers=True, depsgraph=graph)
        if ob.get('game_ink'):
            # Converted text may weld a counter wall in reverse. Correct the
            # export copy only, retaining the source glyphs and vertex positions.
            import bmesh
            bm=bmesh.new()
            bm.from_mesh(mesh)
            if any(e.is_manifold and not e.is_contiguous for e in bm.edges):
                bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
                if any(e.is_manifold and not e.is_contiguous for e in bm.edges):
                    raise ValueError(f'{ob.name}: could not orient glyph faces')
                bm.to_mesh(mesh)
                mesh.update()
                warnings.append(f'{ob.name}: corrected text winding')
            bm.free()
        if not mesh.polygons:
            warnings.append(f"{ob.name}: no surface to export")
            continue
        if not mesh.materials:
            mesh.materials.append(fallback)
            warnings.append(f"{ob.name}: using a default material")
        for i in range(len(mesh.materials)):
            if i < len(evaluated.material_slots):
                # Evaluated datablocks belong to the current dependency graph.
                # Only link persistent original materials into the new objects.
                mat = evaluated.material_slots[i].material
                mesh.materials[i] = mat.original if mat else fallback
        if sources is not None:
            # Rewiring the near atlas must not mutate source shaders for later bakes.
            for i, mat in enumerate(mesh.materials):
                if mat not in copies:
                    copies[mat] = mat.copy()
                mesh.materials[i] = copies[mat]
        positions = array(mesh.vertices, "co", 3)
        if ob.name in targets:
            if lod != 2:
                raise ValueError(f"{ob.name}: projected part must survive both distant levels")
            if 'game_proxy' in ob:
                import relief_proxy
                mesh, record = relief_proxy.proxy(ob,mesh,evaluated.matrix_world)
            else:
                import bake_grips
                mesh, record = bake_grips.proxy(ob,mesh,positions,evaluated.matrix_world)
            if adaptive and record.get('method') == 'paired':
                projected = record['maxDeviationUnits']*adaptive['pixels']/adaptive['spanUnits']
                if projected > .5:
                    raise ValueError(f"{ob.name}: projected relief exceeds half a pixel")
                record['deviationPx'] = projected
            record['partIndex'] = len(parts)
            transfers.append(record)
            positions = array(mesh.vertices, "co", 3)
        elif adaptive and ob.type == 'MESH' and lod >= adaptive['level'] and ob.name not in marks:
            import adaptive as reducer
            mesh = reducer.reduce_part(ob.name, mesh, positions, evaluated.matrix_world, adaptive)
            positions = array(mesh.vertices, "co", 3)
        if any(name in mesh.attributes for name in (UV, LOCAL, GENERATED, SOURCE_UV, PART_ID)):
            raise ValueError(f"{ob.name}: reserved game export attribute in use")
        part_id = mesh.attributes.new(PART_ID, 'INT', 'POINT')
        part_id.data.foreach_set("value", np.full(len(positions), len(parts), dtype=np.int32))
        coordinates(mesh, positions)
        world = evaluated.matrix_world.copy()
        if abs(world.to_3x3().determinant()) == 0:
            raise ValueError(f"{ob.name}: singular transform")
        # Preserve weighted normals and sharp edges under nonuniform scale.
        normals = array(mesh.corner_normals, "vector", 3) @ np.array(world.to_3x3().inverted())
        normals /= np.maximum(np.linalg.norm(normals, axis=1, keepdims=True), 1e-20)
        if world.to_3x3().determinant() < 0:
            for face in mesh.polygons:
                start = face.loop_start + 1
                end = face.loop_start + face.loop_total
                normals[start:end] = normals[start:end][::-1]
            mesh.flip_normals()
        mesh.transform(world)
        mesh.normals_split_custom_set(normals.tolist())
        part = bpy.data.objects.new("Part", mesh)
        parts.append((part, ob.name, lod, len(mesh.polygons)))
    for part, *_ in parts:
        scene.collection.objects.link(part)
    bpy.context.view_layer.update()
    if not any(item[2] == 2 for item in parts):
        raise ValueError("At least one visible surface must remain at LOD2")
    return parts, scale


def project_charts(mesh, uv):
    """Use short planar patches. Stop at sharp shading transitions or silhouettes."""
    verts = array(mesh.vertices, 'co', 3).astype('d')
    indices = np.empty(len(mesh.loops), dtype=np.int32)
    mesh.loops.foreach_get('vertex_index', indices)
    tri = indices.reshape(-1,3)
    normals = array(mesh.corner_normals, 'vector', 3).reshape(-1,3,3)
    xyz = verts[tri]
    face = np.cross(xyz[:,1]-xyz[:,0], xyz[:,2]-xyz[:,0])
    area = np.linalg.norm(face, axis=1)
    if np.any(area < 1e-20):
        raise ValueError('Zero area source triangle. Check part geometry.')
    face /= area[:,None]
    neighbors = [[] for _ in tri]
    cuts = [set() for _ in tri]
    edges = {}
    smooth = math.cos(math.radians(.75))
    for i, corners in enumerate(tri.tolist()):
        for j, a in enumerate(corners):
            b = corners[(j+1)%3]
            pair = edges.pop((b,a),None)
            if pair is None:
                edges[a,b] = (i,j)
                continue
            k,l = pair
            if (normals[i,j] @ normals[k,(l+1)%3] > smooth and
                    normals[i,(j+1)%3] @ normals[k,l] > smooth):
                neighbors[i].append(k)
                neighbors[k].append(i)
            else:
                cuts[i].add(k)
                cuts[k].add(i)
    chart = np.full(len(tri),-1,dtype=np.int32)
    axes = []
    for seed in np.argsort(-area,kind='stable'):
        if chart[seed]>=0:
            continue
        normal = face[seed]
        key = len(axes)
        chart[seed] = key
        axis = xyz[seed,1]-xyz[seed,0]
        axis /= np.linalg.norm(axis)
        axes.append((axis,np.cross(normal,axis)))
        stack = [seed]
        while stack:
            for other in neighbors[stack.pop()]:
                # A second path around a bevel must not reconnect a split normal.
                if (chart[other]<0 and normal @ face[other] > .94
                        and not any(chart[j]==key for j in cuts[other])):
                    chart[other] = key
                    stack.append(other)
    basis = np.array(axes)[chart]
    coords = np.einsum('nij,nkj->nik',xyz,basis)
    # Shared positions in a chart get identical UVs. Different charts must
    # already be distinct at their shared edge before Blender packs them.
    extent = float(np.ptp(verts,axis=0).max())
    coords = coords/(4*extent)+.42
    coords[:,:,0] += ((chart%53)*.001)[:,None]
    coords[:,:,1] += (((chart//53)%53)*.001)[:,None]
    uv.data.foreach_set('uv',np.ascontiguousarray(coords,dtype=np.float32).ravel())


def usable_layout(coords):
    # Islands can span the whole tile while almost every pixel is padding.
    if (not np.isfinite(coords).all() or coords.min() < -1e-6 or coords.max() > 1.000001
            or np.ptp(coords,axis=0).min() <= .1):
        return False
    tri=coords.astype(np.float64).reshape(-1,3,2)
    a,b=tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]
    return .5*np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0]).sum() >= .01


def atlas(parts, size, ceiling=None):
    select([item[0] for item in parts])
    if len(parts) > 1:
        bpy.ops.object.join()
    ob = bpy.context.object
    triangulate = ob.modifiers.new("Freeze triangles", 'TRIANGULATE')
    triangulate.keep_custom_normals = True
    bpy.ops.object.modifier_apply(modifier=triangulate.name)
    mesh = ob.data
    # Keep the original render UV available for unconnected image vector inputs.
    if SOURCE_UV in mesh.uv_layers:
        mesh.uv_layers[SOURCE_UV].active_render = True
    uv = mesh.uv_layers.new(name=UV, do_init=False)
    if not uv or uv.name != UV:
        raise ValueError("Reserve one free UV layer named GameAtlas for the bake")
    mesh.uv_layers.active = uv
    while True:
        project_charts(mesh,uv)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.select_all(action='SELECT')
        bpy.ops.uv.pack_islands(shape_method='AABB', rotate_method='CARDINAL',
                                margin_method='FRACTION', margin=max(2.4, size / 700) / size)
        bpy.ops.object.mode_set(mode="OBJECT")
        uv=mesh.uv_layers[UV]
        coords=array(uv.data,'uv',2)
        if usable_layout(coords):
            break
        if not ceiling or size>=ceiling:
            raise ValueError('Atlas too dense for the UV padding budget')
        size=min(ceiling,size*2)
        print('Retrying UV layout at',size,flush=True)
    ob['packed_size']=size
    return ob


def material_inputs(material, warnings):
    tree = material.node_tree
    output = tree.get_output_node('CYCLES')
    surface = output.inputs['Surface'] if output else None
    bsdf = surface.links[0].from_node if surface and surface.is_linked else None
    if not bsdf or bsdf.type != 'BSDF_PRINCIPLED':
        raise ValueError(f"{material.name}: connect a Principled BSDF directly to Material Output")
    for key, default in (("Alpha", 1), ("Transmission Weight", 0), ("Coat Weight", 0),
                         ("Anisotropic", 0), ("Subsurface Weight", 0)):
        socket = bsdf.inputs.get(key)
        if socket and (socket.is_linked or socket.default_value != default):
            warnings.append(f"{material.name}: {key} flattened or omitted")
    for node in list(tree.nodes):
        if node.type == 'TEX_COORD':
            for key, attr in [('Object', LOCAL), ('Generated', GENERATED)]:
                if key == 'Object' and node.object:
                    continue
                links = list(node.outputs[key].links)
                if links:
                    data = tree.nodes.new("ShaderNodeAttribute")
                    data.attribute_name = attr
                    for link in links:
                        tree.links.new(data.outputs['Vector'], link.to_socket)
        elif node.type in {'TEX_NOISE', 'TEX_VORONOI', 'TEX_WAVE', 'TEX_CHECKER',
                            'TEX_GRADIENT', 'TEX_BRICK', 'TEX_MAGIC'} and not node.inputs['Vector'].is_linked:
            attr = tree.nodes.new("ShaderNodeAttribute")
            attr.attribute_name = GENERATED
            tree.links.new(attr.outputs['Vector'], node.inputs['Vector'])
        elif node.type in {'OBJECT_INFO', 'GROUP'}:
            warnings.append(f"{material.name}: inspect object-dependent or nested node inputs")
    target = tree.nodes.new('ShaderNodeTexImage')
    tree.nodes.active = target
    return tree, bsdf, surface, target


def feed(tree, src, dest):
    if src.is_linked:
        tree.links.new(src.links[0].from_socket, dest)
    else:
        dest.default_value = src.default_value


def emit_channel(tree, bsdf, surface, channel):
    """Route unlit values for both a shared atlas and an isolated projection."""
    emit = tree.nodes.new("ShaderNodeEmission")
    created = [emit]
    if channel == 'MetalRough':
        rgb = tree.nodes.new("ShaderNodeCombineColor")
        created.append(rgb)
        rgb.inputs[0].default_value = 1
        feed(tree, bsdf.inputs['Roughness'], rgb.inputs[1])
        feed(tree, bsdf.inputs['Metallic'], rgb.inputs[2])
        tree.links.new(rgb.outputs[0], emit.inputs[0])
    elif channel == 'Base':
        feed(tree, bsdf.inputs['Base Color'], emit.inputs[0])
    else:
        feed(tree, bsdf.inputs['Emission Color'], emit.inputs[0])
        feed(tree, bsdf.inputs['Emission Strength'], emit.inputs[1])
    tree.links.new(emit.outputs[0], surface)
    return created


def bake(ob, size, warnings, transfers=(), normal_map='on', checks=None):
    import material_policy
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 1
    scene.cycles.seed = 0
    scene.cycles.use_denoising = False
    scene.render.bake.use_clear = True
    inputs = [material_inputs(mat, warnings) for mat in dict.fromkeys(ob.data.materials)]
    channels = ["Base", "MetalRough"]
    linked = any(bsdf.inputs['Normal'].is_linked for _, bsdf, _, _ in inputs)
    if material_policy.normal_enabled(normal_map, linked, transfers):
        channels.insert(0, 'Normal')
    if any(bsdf.inputs['Emission Strength'].is_linked or bsdf.inputs['Emission Strength'].default_value
           for _, bsdf, _, _ in inputs):
        channels.append('Emission')
    images = {}
    pixels = material_policy.samples(array(ob.data.uv_layers[UV].data,'uv',2),size)
    for channel in channels:
        for tree, bsdf, surface, target in inputs:
            if channel != 'Normal':
                emit_channel(tree, bsdf, surface, channel)
        projected = [r for r in transfers if channel == 'Normal' or r.get('method') == 'paired']

        def attempt(retry):
            select([ob])
            scene.cycles.samples = 4 if retry else 1
            image = bpy.data.images.new(channel, width=size, height=size, alpha=False)
            if channel in {'MetalRough', 'Normal'}:
                image.colorspace_settings.name = 'Non-Color'
            for tree, _, _, target in inputs:
                target.image = image
                tree.nodes.active = target
            try:
                mode = 'NORMAL' if channel == 'Normal' else 'EMIT'
                result = bpy.ops.object.bake(type=mode, uv_layer=UV, use_clear=True, margin_type='EXTEND',
                        normal_space='TANGENT', normal_r='POS_X', normal_g='POS_Y', normal_b='POS_Z',
                        margin=max(2, size // 512), use_selected_to_active=False)
                if 'FINISHED' not in result or not image.is_dirty:
                    raise RuntimeError(f"Failed {channel} bake")
                if projected:
                    import bake_grips
                    if retry:
                        # Only the matching source is selected, so a modestly
                        # longer projection cannot pick up neighbouring parts.
                        for record in projected:
                            record['extrusionUnits'] *= 1.25
                            record['maxRayUnits'] *= 1.25
                    bake_grips.transfer(ob,projected,image,UV,PART_ID,max(2,size//512),channel,emit_channel)
                    select([ob])
                buf = np.empty(len(image.pixels), dtype=np.float32)
                image.pixels.foreach_get(buf)
                stats = material_policy.check_samples(channel,buf.reshape(-1,4)[pixels,:3])
                if checks is not None:
                    checks[channel] = dict(**stats,attempts=1+int(retry))
                image.pack()
                return image
            except RuntimeError:
                bpy.data.images.remove(image,do_unlink=True)
                raise

        images[channel] = material_policy.checked_bake(channel,attempt,warnings)
    return images


def runtime_material(images):
    material = bpy.data.materials.new("Game PBR")
    tree = material.node_tree
    bsdf = next(n for n in tree.nodes if n.type == 'BSDF_PRINCIPLED')
    for channel, image in images.items():
        texture = tree.nodes.new('ShaderNodeTexImage')
        texture.image = image
        color = texture.outputs[0]
        if channel == 'MetalRough':
            rgb = tree.nodes.new('ShaderNodeSeparateColor')
            tree.links.new(color, rgb.inputs[0])
            tree.links.new(rgb.outputs[1], bsdf.inputs['Roughness'])
            tree.links.new(rgb.outputs[2], bsdf.inputs['Metallic'])
        elif channel == 'Normal':
            normal = tree.nodes.new('ShaderNodeNormalMap')
            tree.links.new(color, normal.inputs['Color'])
            tree.links.new(normal.outputs[0], bsdf.inputs['Normal'])
        elif channel == 'Emission':
            bsdf.inputs['Emission Strength'].default_value = 1
            tree.links.new(color, bsdf.inputs['Emission Color'])
        else:
            tree.links.new(color, bsdf.inputs['Base Color'])
    return material


def distorted(mesh):
    """Reject collapsed edges, flipped UVs and stretching from optional simplification."""
    mesh.calc_loop_triangles()
    corners = np.empty(len(mesh.loop_triangles)*3, dtype=np.int32)
    mesh.loop_triangles.foreach_get('loops',corners)
    ids = np.empty(len(mesh.loops), dtype=np.int32)
    mesh.loops.foreach_get('vertex_index',ids)
    uv = array(mesh.uv_layers[UV].data,'uv',2).astype('d')[corners].reshape(-1,3,2)
    pos = array(mesh.vertices,'co',3).astype('d')[ids[corners]].reshape(-1,3,3)
    a,b = pos[:,1]-pos[:,0],pos[:,2]-pos[:,0]
    d,e = uv[:,1]-uv[:,0],uv[:,2]-uv[:,0]
    det = d[:,0]*e[:,1]-d[:,1]*e[:,0]
    area = np.linalg.norm(np.cross(a,b),axis=1)
    if np.any(det<=0) or np.any(area<1e-20):
        return True
    # Frobenius norm squared over determinant equals k + 1/k for
    # singular value ratio k. Bound k below the audit threshold of 2.
    trace = (np.sum((b*d[:,0,None]-a*e[:,0,None])**2,axis=1)
             + np.sum((b*d[:,1,None]-a*e[:,1,None])**2,axis=1))
    return bool(np.any(trace/(area*det)>2.45))


def simplify(result, parts, ratio, warnings, locked=()):
    """Limit collapse to selected interiors. Reject changes to part envelopes."""
    import bmesh
    original = result.data.copy()
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_mode(type='VERT')
    bpy.ops.mesh.select_all(action='DESELECT')
    bm = bmesh.from_edit_mesh(result.data)
    ids = bm.verts.layers.int[PART_ID]
    uv = bm.loops.layers.uv[UV]
    eligible = [faces >= 128 and i not in locked for i, (_, _, _, faces) in enumerate(parts)]
    for v in bm.verts:
        if not eligible[v[ids]] or not v.is_manifold or v.is_boundary:
            continue
        if any(not edge.smooth for edge in v.link_edges):
            continue
        if len({tuple(loop[uv].uv) for loop in v.link_loops}) == 1:
            v.select_set(True)
    bm.select_flush_mode()
    bmesh.update_edit_mesh(result.data)
    if result.data.total_vert_sel:
        bpy.ops.mesh.decimate(ratio=ratio)
    bpy.ops.object.mode_set(mode='OBJECT')

    def bounds(mesh):
        indices = np.empty(len(mesh.vertices), dtype=np.int32)
        mesh.attributes[PART_ID].data.foreach_get("value", indices)
        vertices = array(mesh.vertices, "co", 3)
        lower = np.full((len(parts), 3), np.inf)
        upper = -lower
        np.minimum.at(lower, indices, vertices)
        np.maximum.at(upper, indices, vertices)
        active = np.isfinite(lower[:, 0])
        return lower[active], upper[active]

    low, high = bounds(original)
    new_low, new_high = bounds(result.data)
    tolerance = np.maximum(1e-6, .01 * (high - low))
    if (low.shape != new_low.shape or np.any(np.abs(new_low - low) > tolerance)
            or np.any(np.abs(new_high - high) > tolerance)):
        warnings.append(f"{result.name}: >1% part boundary drift, kept unsimplified mesh")
        result.data = original
    elif distorted(result.data):
        warnings.append(f"{result.name}: UV distortion, kept tagged geometry")
        result.data = original
    else:
        bpy.data.meshes.remove(original)


def build_level(ob, parts, scale, material, level, ratio, warnings, removed=(), locked=()):
    import bmesh
    mesh = ob.data.copy()
    mesh.materials.clear()
    mesh.materials.append(material)
    for layer in list(mesh.uv_layers)[::-1]:
        if layer.name != UV:
            mesh.uv_layers.remove(layer)
    mesh.uv_layers[UV].active_render = True
    mesh.uv_layers.active = mesh.uv_layers[UV]
    if level:
        bm = bmesh.new()
        bm.from_mesh(mesh)
        ids = bm.verts.layers.int[PART_ID]
        remove = [vert for vert in bm.verts if parts[vert[ids]][2] < level or vert[ids] in removed]
        if remove:
            bmesh.ops.delete(bm, geom=remove, context='VERTS')
            bm.to_mesh(mesh)
        bm.free()
    mesh.transform(Matrix.Scale(scale, 4))
    result = bpy.data.objects.new(f"LOD{level}", mesh)
    bpy.context.scene.collection.objects.link(result)
    select([result])
    if ratio < 1:
        simplify(result, parts, ratio, warnings, locked)
    return result


def save_groups(path, raw, gltf, primitive, mesh, digest):
    """Reassociate exported faces with physical parts even when mating rings coincide."""
    n = struct.unpack_from('<I',raw,12)[0]
    def read(index, width):
        acc = gltf['accessors'][index]
        view = gltf['bufferViews'][acc['bufferView']]
        dtype = np.dtype({5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[acc['componentType']])
        offset = 28+n+view.get('byteOffset',0)+acc.get('byteOffset',0)
        return np.ndarray((acc['count'],width),dtype,raw,offset,
                          (view.get('byteStride',width*dtype.itemsize),dtype.itemsize))
    pos = read(primitive['attributes']['POSITION'],3)
    tex = read(primitive['attributes']['TEXCOORD_0'],2)
    indices = read(primitive['indices'],1).reshape(-1,3)
    source = array(mesh.vertices,'co',3)[:,[0,2,1]].copy()
    source[:,2] *= -1
    uv = array(mesh.uv_layers[UV].data,'uv',2)
    uv[:,1] = 1-uv[:,1]
    ids = np.empty(len(mesh.vertices),dtype=np.int32)
    mesh.attributes[PART_ID].data.foreach_get('value',ids)
    mesh.calc_loop_triangles()
    groups = {}
    def key(points):
        return tuple(sorted(points))
    for tri in mesh.loop_triangles:
        corners = list(tri.vertices)
        group = int(ids[corners[0]])
        if any(ids[i]!=group for i in corners):
            raise ValueError('A triangle spans multiple parts')
        code = key([(*source[i].tolist(),*uv[j].tolist()) for i,j in zip(corners,tri.loops)])
        if code in groups:
            raise ValueError('Duplicate face with identical UVs')
        groups[code]=group
    exported = np.column_stack((pos,tex)).tolist()
    mapped = [groups.pop(key([tuple(exported[i]) for i in row])) for row in indices.tolist()]
    if groups:
        raise ValueError('Lost faces during glTF export')
    with path.with_suffix('.groups.json').open('x',encoding='utf8') as stream:
        json.dump(dict(sha256=digest,groups=mapped),stream,separators=(',',':'))


def export(path,pack=False,channels=None,size=None):
    status = bpy.ops.export_scene.gltf(filepath=str(path), export_format='GLB',
                                        use_selection=True, export_animations=False,
                                        export_tangents=True, export_vertex_color='NONE')
    if 'FINISHED' not in status:
        raise RuntimeError(f"Export failed: {path}")
    raw = path.read_bytes()
    original=len(raw)
    if pack:
        from texture_budget import pack_glb
        raw=pack_glb(raw)
        path.write_bytes(raw)
    length = struct.unpack_from("<I", raw, 12)[0]
    gltf = json.loads(raw[20:20 + length])
    mesh, = gltf['meshes']
    primitive, = mesh['primitives']
    pbr = gltf['materials'][primitive['material']]['pbrMetallicRoughness']
    if not {'baseColorTexture', 'metallicRoughnessTexture'} <= pbr.keys():
        raise RuntimeError("Missing PBR textures")
    if channels is not None:
        import material_policy
        material_policy.textures(raw,gltf,channels,size)
    position = gltf['accessors'][primitive['attributes']['POSITION']]
    save_groups(path,raw,gltf,primitive,bpy.context.view_layer.objects.active.data,
                hashlib.sha256(raw).hexdigest())
    return dict(file=path.name, bytes=len(raw), beforeCompression=original,sha256=hashlib.sha256(raw).hexdigest(),
                vertices=position['count'], triangles=gltf['accessors'][primitive['indices']]['count'] // 3,
                min_xyz_m=position['min'], max_xyz_m=position['max'])


def main():
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    import material_policy
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--size", type=int, choices=(256, 512, 1024, 2048, 4096), default=2048)
    parser.add_argument('--bake-parts', nargs='+', default=[], metavar='PART')
    parser.add_argument('--normal-map', choices=material_policy.MODES, default='on')
    parser.add_argument('--decals', choices=['auto'], help='Bake tagged ink at LOD1/2 and tagged fasteners at LOD2')
    parser.add_argument('--adaptive', nargs=2, type=int, metavar=('MID_PX', 'FAR_PX'))
    parser.add_argument('--atlas-sizes',type=int,nargs=3,choices=(256,512,1024,2048,4096))
    parser.add_argument('--protect-parts', nargs='+', default=[], metavar='PART')
    parser.add_argument("--ratios", nargs=2, type=float, default=(1, 1), metavar=("MID", "FAR"))
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    if args.atlas_sizes and (not args.adaptive or args.atlas_sizes[0]!=args.size or args.atlas_sizes!=sorted(args.atlas_sizes,reverse=True)):
        parser.error('Independent atlases need adaptive levels, in descending order from --size')
    sizes=args.atlas_sizes or [args.size]*3
    if not 0 < args.ratios[1] <= args.ratios[0] <= 1:
        parser.error("Require 0 < FAR <= MID <= 1")
    if args.adaptive and not 0 < args.adaptive[1] < args.adaptive[0]:
        parser.error("Require 0 < FAR_PX < MID_PX")
    if args.protect_parts and not args.adaptive:
        parser.error("--protect-parts requires --adaptive")
    source, output = args.source.resolve(), args.output.resolve()
    if not source.is_file() or source.suffix.lower() != '.blend':
        parser.error("Expected a master .blend file")
    if any((output / name).exists() for name in ('LOD0.glb', 'LOD1.glb', 'LOD2.glb', 'Export.json',
            'LOD0.groups.json', 'LOD1.groups.json', 'LOD2.groups.json')):
        parser.error("Use a fresh output directory to preserve previous exports")
    bpy.ops.wm.open_mainfile(filepath=str(source), load_ui=False, use_scripts=False)
    if bpy.context.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    warnings = []
    retained = args.bake_parts if args.normal_map == 'off' else []
    if retained:
        args.bake_parts = []
    marks = {}
    key_prints = set()
    decal_transfers, decal_skipped = [], []
    if args.decals:
        import decals
        marks = decals.candidates(bpy.context.scene.objects, args.protect_parts)
        for name in retained:
            marks.pop(name,None)
        if args.adaptive:
            # Preserve legible information on a persistent face when atlas
            # coverage is too small for a reliable stamp. Explicitly tagged
            # readouts also qualify when the chosen projection is smaller.
            objs = [o for o in bpy.context.scene.objects if o.visible_get() and
                    not o.hide_render and o.type=='MESH' and o.get('game_lod',2)>=0]
            if objs:
                corners = np.array([[tuple(o.matrix_world @ Vector(v)) for v in o.bound_box] for o in objs])
                extent = float(np.ptp(corners.reshape(-1,3),axis=0).max())
                for ob, xyz in zip(objs,corners):
                    if ob.name in marks and ob.get('game_ink'):
                        projected = sorted(np.ptp(xyz,axis=0))[1]*args.adaptive[1]/max(extent,1e-9)
                        if ob.get('keep_readout') or projected >= 3.0:
                            key_prints.add(ob.name)
    sources = list(bpy.context.scene.objects) if args.bake_parts or args.adaptive else None
    transfers = []
    adaptive = []
    if sources and not args.adaptive:
        distant, _ = collect(warnings,sources,args.bake_parts,transfers)
        if sorted(args.bake_parts) != sorted(r['part'] for r in transfers):
            raise ValueError('Choose distinct visible parts by exact name')
    parts, scale = collect(warnings,sources)
    if retained and sorted(retained) != sorted(name for _,name,lod,_ in parts if lod==2 and name in retained):
        raise ValueError('Choose distinct visible parts that survive both distant levels')
    if args.adaptive:
        names = {name for _,name,_,_ in parts}
        choices = args.bake_parts + args.protect_parts
        if len(set(choices)) != len(choices) or set(choices)-names:
            raise ValueError('Choose distinct visible bake and protected parts by exact name')
        span = float(np.ptp(np.vstack([array(part.data.vertices,"co",3)
                                      for part,*_ in parts]),axis=0).max())
        if not span > 0:
            raise ValueError('Expected a nonzero source extent')
    print('Collected',len(parts),'parts',flush=True)
    ob = atlas(parts, args.size)
    print('Unwrapped',len(ob.data.polygons),'triangles',flush=True)
    checks = {}
    images = bake(ob, args.size, warnings,normal_map=args.normal_map,checks=checks)
    material = runtime_material(images)
    output.mkdir(parents=True, exist_ok=True)
    levels = []
    previous = None
    prior_removed = set()
    for level, ratio in enumerate([1, *args.ratios]):
        if level and args.adaptive:
            previous = None
            state = dict(level=level, pixels=args.adaptive[level-1], spanUnits=span,
                         limitPx=.4, protected=list(dict.fromkeys(args.protect_parts+retained)), parts=[])
            records = []
            parts,_ = collect(warnings, sources, args.bake_parts, records, state, marks)
            ob = atlas(parts,sizes[level],sizes[level-1])
            sizes[level]=ob['packed_size']
            checks = {}
            images = bake(ob,sizes[level],warnings,records,args.normal_map,checks)
            material = runtime_material(images)
            if level == 1:
                transfers = records
            state['normalTransfers'] = records
            adaptive.append(state)
            ratio = 1.
        elif level == 1 and transfers:
            # Never carry a near-level mesh into the separately packed normal atlas.
            previous = None
            parts = distant
            ob = atlas(parts,args.size)
            checks = {}
            images = bake(ob,args.size,warnings,transfers,args.normal_map,checks)
            material = runtime_material(images)
        removed, locked = set(), set()
        runtime = material
        if level and args.decals:
            # Preserve explicitly tagged hardware until its replacement is verified.
            parts = [(obj,name,2 if name in key_prints or name in marks and marks[name][2] is not None else last,faces)
                     for obj,name,last,faces in parts]
            # A stamp can succeed at 1K but fail at 512. Keep essential type
            # as geometry until the last level so fallback never adds it back.
            defer = {name for _,name,last,_ in parts if last==2} if args.adaptive else ()
            painted, succeeded, skipped = decals.transfer(
                ob,parts,images,scale,level,marks,UV,PART_ID,array,defer=defer,readouts=key_prints)
            for record in skipped:
                if record['mark'] in key_prints:
                    # No unsupported label should be left floating at distance.
                    if record['reason']=='support absent at this distance':
                        key_prints.discard(record['mark'])
                        parts=[(obj,name,0 if name==record['mark'] else last,faces)
                               for obj,name,last,faces in parts]
                    else:
                        record['retainedGeometry']=True
            decal_transfers.extend(succeeded)
            decal_skipped.extend(skipped)
            if succeeded:
                runtime = runtime_material(painted)
                removed = {row['markIndex'] for row in succeeded}
                locked = {row['hostIndex'] for row in succeeded}
            if prior_removed-removed:
                previous = None  # Never inherit a mesh missing an unverified mark.
        keep_shape = locked | {i for i,(_,name,_,_) in enumerate(parts)
                               if name in marks or name in retained or name in args.bake_parts}
        current = build_level(ob, parts, scale, runtime, level, ratio, warnings, removed, keep_shape)
        current.data.calc_loop_triangles()
        inherited = bool(previous and len(current.data.loop_triangles) >= levels[-1]['triangles'])
        if inherited:
            # A rejected aggressive collapse can restore more geometry than the
            # preceding accepted level. Remove detail from that level instead.
            # Its positions are already in metres and its atlas is unchanged.
            bpy.data.objects.remove(current,do_unlink=True)
            current = build_level(previous,parts,1.,runtime,level,1.,warnings,removed)
            warnings.append(f"LOD{level}: inherited LOD{level-1} with distance tags applied")
        if removed:
            present = np.empty(len(current.data.vertices),dtype=np.int32)
            current.data.attributes[PART_ID].data.foreach_get('value',present)
            if removed.intersection(present) or not locked.issubset(present):
                raise RuntimeError(f'LOD{level}: failed to replace ink geometry on its host')
        report = export(output / f"LOD{level}.glb",bool(args.atlas_sizes),images,sizes[level])
        report.update(channels=list(images),bakeChecks=checks)
        report['atlasSize']=sizes[level]
        report['inherited'] = inherited
        if levels and report['triangles'] > levels[-1]['triangles']:
            raise ValueError('A farther mesh grew after the fallback')
        previous = current
        prior_removed = removed
        report["parts"] = [name for i, (_, name, last, _) in enumerate(parts)
                           if last >= level and i not in removed]
        report["ratio_requested"] = ratio
        if levels and report['triangles'] >= levels[-1]['triangles']:
            warnings.append(f"LOD{level}: no triangle reduction")
        levels.append(report)
    report = dict(source=source.name, source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                  blender=bpy.app.version_string, metres_per_unit=scale, axes="glTF Y-up",
                  levels=levels, atlas_size=args.size, channels=list(images), warnings=sorted(set(warnings)),
                  normalMap=args.normal_map, normalGeometry=retained,
                  limitations=["Opaque static geometry at the current frame and viewport modifier settings.",
                               "Single shared 8-bit atlas per channel. HDR values clip. No ray projection or AO.",
                               "Inspect UV seams, small legends, shading and optional simplification at every level."])
    if retained:
        material_policy.check_geometry(output,levels,retained)
    if transfers:
        report['normalTransfers'] = transfers
        report['limitations'][1] = 'Near atlas retains relief geometry. Middle and far share a tangent-projected atlas. No AO.'
    if adaptive:
        report['adaptive'] = adaptive
        report['limitations'][1] = 'Separate atlases per level. Chord tolerance applies to reduced rings only. No AO.'
    if args.decals:
        report.update(decalTransfers=decal_transfers, decalSkipped=decal_skipped)
        if decal_transfers and not adaptive:
            report['limitations'][1] = 'Separate base colour and metallic/roughness atlases for distant prints. No AO.'
        report['limitations'].append('Opaque prints and tagged fastener footprints only. Inspect legibility at target size.')
    (output / "Export.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print("Exported triangles", [item["triangles"] for item in levels], "warnings", report["warnings"])


if __name__ == "__main__":
    main()
