"""Run in factory Blender, see portable/FOUNDRY.md."""
import json
import os
from pathlib import Path
import sys
import tempfile

import bpy
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'portable'))
import craft
import export_game
import foundry


def pixels(obj):
    # Unlit data channels for a noise-free matched control under the same camera.
    mat = obj.active_material.copy()
    original = obj.active_material
    obj.active_material = mat
    tree = mat.node_tree
    bs = tree.nodes.get('Principled BSDF')
    rgb = tree.nodes.new('ShaderNodeCombineColor')
    for i, key in enumerate(('Base Color', 'Roughness', 'Metallic')):
        src = bs.inputs[key]
        if src.is_linked:
            tree.links.new(src.links[0].from_socket, rgb.inputs[i])
        else:
            rgb.inputs[i].default_value = src.default_value if i else src.default_value[0]
    emit = tree.nodes.new('ShaderNodeEmission')
    tree.links.new(rgb.outputs[0], emit.inputs[0])
    tree.links.new(emit.outputs[0], tree.get_output_node('CYCLES').inputs['Surface'])
    with tempfile.TemporaryDirectory() as folder:
        path = str(Path(folder)/'probe.exr')
        bpy.context.scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
        image = bpy.data.images.load(path, check_existing=False)
        data = np.array(image.pixels[:]).reshape(264, 264, 4)
        bpy.data.images.remove(image)
    obj.active_material = original
    bpy.data.materials.remove(mat)
    return data


def main():
    os.environ.pop('PROP_CLEAN', None)
    craft.reset()
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 1
    scene.cycles.use_denoising = False
    scene.render.resolution_x = scene.render.resolution_y = 264
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'OPEN_EXR'
    bpy.ops.object.camera_add(location=(.01, .01, .06))
    scene.camera = bpy.context.object
    scene.camera.data.type = 'ORTHO'
    scene.camera.data.ortho_scale = .022
    scene.camera.data.clip_start = .0001

    ring = [(0,0), (20,0), (20,10), (10,10), (10,20), (0,20)]
    vertices = [(x,y,z) for z in (0, .18) for x,y in ring]
    faces = [tuple(range(6)), tuple(range(6,12))]
    faces += [(i, (i+1)%6, (i+1)%6+6, i+6) for i in range(6)]
    mat = craft.finish('Paint', (.05, .05, .05), 0, .45, grain='plain')
    ob = craft.solid('Thin L', vertices, faces, mat)
    ob.data.uv_layers.new(name='Existing')
    copy = ob.copy()
    scene.collection.objects.link(copy)
    copy.location.x = .05
    def geometry():
        return ([tuple(v.co) for v in ob.data.vertices],
                [tuple(p.vertices) for p in ob.data.polygons],
                [tuple(v.uv) for v in ob.data.uv_layers['Existing'].data])
    initial = geometry()
    site = ((8, 0, .18), 6.)
    options = dict(contacts=[site], protected=[((10, 0, .18), 1.)])
    apply = foundry.finish
    first = apply(ob, **options)
    print('Foundry report', first)
    assert first['convexEdges'] == 17 and first['concaveEdges'] == 1
    assert first == json.loads(ob['finish_report'])
    assert first['clusters'][0]['angleDeg'] > 89
    assert first['clusters'][0]['radiusMM'] < .09
    assert copy.active_material == mat and ob.active_material != mat
    worn = pixels(ob)
    clean = apply(ob, used=False, **options)
    control = pixels(ob)
    os.environ['PROP_CLEAN'] = '1'
    assert apply(ob, **options) == clean
    assert np.array_equal(pixels(ob), control)
    os.environ.pop('PROP_CLEAN')
    assert apply(ob, **options) == first
    assert np.array_equal(worn, pixels(ob))
    assert apply(ob, seed=8, **options)['clusters'] != first['clusters']
    apply(ob, seed=8, used=False, **options)
    assert not np.array_equal(pixels(ob), control)
    assert not apply(ob, **dict(options, strength=0))['clusters']
    assert not apply(ob, contacts=[site], protected=[site])['clusters']
    assert not apply(ob, contacts=[((10,10,.09), .04)])['clusters']
    assert not apply(ob, contacts=[((100,100,100), 1)])['clusters']
    assert not apply(ob)['clusters']
    for wrong in (dict(contacts=[((1,2,3), 0)]), dict(process='missing'),
                  dict(protected=[((1,2,float('nan')), 1)]), dict(strength=-1)):
        try:
            apply(ob, **wrong)
        except ValueError:
            continue
        raise AssertionError(wrong)
    for kind in ('metal', 'cast', 'moulded'):
        report = apply(ob, process=kind, **options)
        assert report['clusters'] and report['nodes'] < 50
        assert not ob.active_material.node_tree.nodes['Principled BSDF'].inputs['Metallic'].is_linked
    assert geometry() == initial
    assert apply(ob, **options) == apply(copy, **options) == first
    warnings = []
    parts, _ = export_game.collect(warnings, [ob, copy])
    for part, *_ in parts:
        tree, *_ = export_game.material_inputs(part.data.materials[0], warnings)
        assert any(n.type == 'ATTRIBUTE' and n.attribute_name == 'GameLocal'
                   for n in tree.nodes)
        assert not any(n.type == 'TEX_COORD' and n.outputs['Object'].is_linked
                       for n in tree.nodes)
    assert len(parts) == 2 and not warnings, warnings
    # 12 px/mm with a 1 mm margin. Exclude the subpixel boundary of the keep-out.
    print('peak protected difference', np.abs(worn-control)[:,122:142].max(axis=(0,1)))
    diff = np.any(np.abs(worn-control) > 1e-5, axis=2)
    changed = int(diff.sum())
    assert changed and worn[:,:,2].max() > .1, (changed, worn[:,:,2].max())
    assert not diff[:,122:142].any() and not diff[16:].any()
    assert control[20:100,20:220,1].std() > .005
    print(f'FOUNDRY PASS changed={changed} protected=0 cleanRepeat=exact wornRepeat=exact '
          f'processes=4 exportRemaps={len(parts)} warnings={len(warnings)}')


if __name__ == '__main__':
    main()
