"""Generate conservative curved receivers in Blender before submitting a master."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import relief_proxy


def locked_edges(mesh):
    """Retain designed creases, material transitions and marked UV seams exactly."""
    owners = {}
    fixed = set()
    for poly in mesh.polygons:
        for edge in poly.edge_keys:
            old = owners.setdefault(edge, poly)
            if old.material_index != poly.material_index or old.normal.dot(poly.normal) < .707107:
                fixed.add(edge)
    fixed.update(edge.key for edge in mesh.edges if edge.use_seam or edge.use_edge_sharp)
    return fixed


def edge_points(mesh, edges):
    return {tuple(sorted(tuple(mesh.vertices[i].co) for i in pair)) for pair in edges}


def collapse(mesh, ratio, fixed):
    """Evaluate the modifier only on a disposable copy. Keep one unlinked mesh."""
    copy = mesh.copy()
    temp = bpy.data.objects.new('Curve trial', copy)
    bpy.context.scene.collection.objects.link(temp)
    try:
        modifier = temp.modifiers.new('Reduce', 'DECIMATE')
        modifier.decimate_type = 'COLLAPSE'
        modifier.use_collapse_triangulate = True
        modifier.ratio = ratio
        if fixed:
            group = temp.vertex_groups.new(name='Pin')
            group.add(sorted({i for edge in fixed for i in edge}), 1., 'REPLACE')
            modifier.vertex_group = group.name
            modifier.vertex_group_factor = 1000.
        graph = bpy.context.evaluated_depsgraph_get()
        graph.update()
        evaluated = temp.evaluated_get(graph)
        return bpy.data.meshes.new_from_object(evaluated, depsgraph=graph)
    finally:
        bpy.data.objects.remove(temp, do_unlink=True)
        bpy.data.meshes.remove(copy)


def silhouette(high, low):
    """Compare projected extents along the axes and 64 sphere directions."""
    i = np.arange(64)
    z = (i + .5)/32 - 1
    angle = i * (np.pi * (3 - np.sqrt(5)))
    radius = np.sqrt(1-z*z)
    directions = np.vstack([np.eye(3),np.column_stack((radius*np.cos(angle),radius*np.sin(angle),z))])
    def limits(points):
        extent = []
        for direction in directions:
            projection = points @ direction
            extent.extend((projection.min(),projection.max()))
        return np.array(extent)
    return float(np.max(np.abs(limits(high)-limits(low))))


def attach(ob, middle_px=320, protected=(), normal_map='on', span=None):
    """Attach a checked receiver in memory. The default span is the part's own size."""
    if normal_map not in ('on','auto','off') or not np.isfinite(middle_px) or middle_px <= 0:
        raise ValueError('Use a positive pixel span and a recognised normal-map mode')
    result = dict(part=ob.name, decision='keep', trials=[])
    def keep(reason):
        return dict(result, reason=reason)
    if ob.name in protected:
        return keep('protected')
    if normal_map == 'off':
        return keep('normal maps disabled')
    if ob.type != 'MESH' or ob.hide_render or not ob.visible_get() or ob.get('game_lod',2) != 2:
        return keep('not a visible persistent mesh')
    if 'game_proxy' in ob:
        return dict(result, decision='manual', reason='existing receiver left untouched')
    if ob.modifiers or ob.data.shape_keys or ob.matrix_world.to_3x3().determinant() <= 0:
        return keep('apply modifiers, shape keys and mirroring first')
    if ob.get('game_ink') or ob.get('pattern')=='diamond':
        return keep('use the dedicated print or grip transfer')
    mesh = ob.data
    count = len(mesh.loop_triangles)
    result['sourceTriangles'] = count
    if count < 64:
        return keep('too few faces for automatic reduction')
    if not mesh.materials or any(not m or not m.node_tree for m in mesh.materials):
        return keep('no projectable source material')
    world = ob.matrix_world.copy()
    try:
        high = relief_proxy.shell(ob, mesh, world, 1.)
    except ValueError as exc:
        return keep(str(exc))
    extent = float(np.max(high.high-high.low))
    if span is None:
        span = extent
    if not np.isfinite(span) or span <= 0:
        raise ValueError('Use a positive assembly span in scene units')
    px = middle_px/span
    fixed = locked_edges(mesh)
    required = edge_points(mesh, fixed)
    result.update(spanUnits=span, middlePx=middle_px, lockedEdges=len(fixed))
    for ratio in (.08,.16,.30,.50,.70,.85):
        trial = dict(ratio=ratio)
        result['trials'].append(trial)
        candidate = None
        try:
            candidate = collapse(mesh, ratio, fixed)
            triangles = len(candidate.loop_triangles)
            trial['triangles'] = triangles
            if not 0 < triangles < count:
                raise ValueError('no triangle saving')
            if required and not required.issubset(edge_points(candidate, (e.key for e in candidate.edges))):
                raise ValueError('changed a crease, seam or material border')
            low = relief_proxy.shell(ob, candidate, world, 1.)
            if len(high.points)*2-len(high.tris) != len(low.points)*2-len(low.tris):
                raise ValueError('changed through-hole count')
            trial['silhouettePx'] = silhouette(high.used,low.used)*px
            if trial['silhouettePx'] > .25:
                raise ValueError('silhouette exceeds 0.25 px')
            error = max(relief_proxy.deviation(high,low),relief_proxy.deviation(low,high))
            trial['deviationPx'] = error*px
            if not extent*1e-7 < error <= extent*.025 or error*px > .5:
                raise ValueError('outside projection tolerance')
            candidate.name = ob.name + ' receiver'
            ob['game_proxy'] = candidate
            return dict(result, decision='generated', proxyTriangles=triangles)
        except (ValueError,RuntimeError) as exc:
            trial['rejected'] = str(exc)
        finally:
            if candidate is not None and not candidate.users:
                bpy.data.meshes.remove(candidate)
    return keep('no safe trial')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--middle-px',type=int,required=True)
    parser.add_argument('--parts',nargs='+')
    parser.add_argument('--protect-parts',nargs='+',default=[])
    parser.add_argument('--normal-map',choices=('on','off','auto'),default='on')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    source=args.source.resolve(strict=True)
    if source.suffix.lower()!='.blend' or args.out.exists() or args.middle_px<=0:
        parser.error('Use a .blend master, new destination and positive screen width')
    if source.with_name('Proposal.json').is_file():
        parser.error('Generate receivers before locking an artist decision')
    bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
    if bpy.context.mode!='OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    bpy.context.view_layer.update()
    scene=bpy.context.scene
    targets=args.parts or sorted(ob.name for ob in scene.objects if ob.type=='MESH')
    if len(set(targets))!=len(targets) or any(name not in scene.objects for name in targets+args.protect_parts):
        parser.error('Use distinct, exact part names')
    records=[attach(scene.objects[name],args.middle_px,args.protect_parts,args.normal_map)
             for name in targets]
    args.out.mkdir(parents=True)
    dest=args.out/'Master.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(dest.resolve()),copy=True,compress=True)
    data=dict(sourceSHA256=hashlib.sha256(source.read_bytes()).hexdigest(),
              derivedSHA256=hashlib.sha256(dest.read_bytes()).hexdigest(),
              normalMap=args.normal_map,parts=records,
              bakeParts=sorted(r['part'] for r in records if r['decision'] in ('generated','manual')),
              protected=args.protect_parts)
    (args.out/'Receivers.json').write_text(json.dumps(data,indent=2,allow_nan=False),encoding='utf8')
    print('Generated receivers',data['bakeParts'])


if __name__=='__main__':main()
