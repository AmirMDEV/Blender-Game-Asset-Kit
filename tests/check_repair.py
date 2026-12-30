"""blender -b -t 2 --factory-startup --python-exit-code 1 -P tests/check_repair.py"""
import json
from pathlib import Path
import sys

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'portable'))
import repair


square = [(0,0,0), (1,0,0), (1,1,0), (0,1,0)]
split = [*square, square[0], square[2]]
faces = [(0,1,2), (4,5,3)]


def build(name, vertices, polygons):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], polygons)
    mesh.update()
    mesh.attributes.new('GamePartID','INT','POINT')
    mesh.attributes.new('GameGenerated','FLOAT_VECTOR','POINT')
    mesh.attributes.new('GameLocal','FLOAT_VECTOR','POINT')
    for i, v in enumerate(vertices):
        mesh.attributes['GamePartID'].data[i].value = 17
        mesh.attributes['GameGenerated'].data[i].vector = v
        mesh.attributes['GameLocal'].data[i].vector = v
    mesh.normals_split_custom_set([(0,0,1)]*len(mesh.loops))
    return bpy.data.objects.new(name, mesh)


def run(ob):
    report = repair.apply([ob])
    print(ob.name, json.dumps(report['parts'][0], allow_nan=False))
    return report


def main():
    ob = build('split', split, faces)
    original = ob.data
    assert run(ob)['after']['vertices'] == 4
    assert len(original.vertices) == 6
    for i, v in enumerate(ob.data.vertices):
        assert ob.data.attributes['GamePartID'].data[i].value == 17
        for key in ('GameGenerated','GameLocal'):
            assert tuple(ob.data.attributes[key].data[i].vector) == tuple(v.co)
    assert run(ob)['changed'] == 0

    fan = [(i,(i+1)%4,4) for i in range(4)]
    ob = build('fan', [*square,(.5,.5,0)], fan)
    for face in ob.data.polygons:
        face.use_smooth = True
    ob.data.normals_split_custom_set([(.6,0,.8)]*len(ob.data.loops))
    assert run(ob)['after']['triangles'] == 2
    assert all(abs(c.vector.x-.6) < .0002 for c in ob.data.corner_normals)
    assert {tuple(v.co) for v in ob.data.vertices} == set(square)
    ob = build('raised', [*square,(.5,.5,.001)], fan)
    assert run(ob)['changed'] == 0
    ob = build('source discontinuity', split, faces)
    ob.data.attributes['GameLocal'].data[4].vector = (0,0,1)
    assert run(ob)['changed'] == 0
    ob = build('near contact', [*square,(0,0,1e-8),square[2]], faces)
    assert run(ob)['changed'] == 0

    ob = build('skinny', [(0,0,0),(1,0,0),(2,.01,0),(0,1,0)], [(0,1,2),(0,2,3)])
    report = run(ob)
    assert report['before']['belowQuality'] == 1 and report['after']['belowQuality'] == 0
    assert run(ob)['changed'] == 0

    ob = build('zero', [*square,(2,0,0)], [(0,1,2),(0,2,3),(0,1,4)])
    assert run(ob)['after']['zeroArea'] == 0
    ob = build('rollback', [(0,0,0),(1,0,0),(2,0,0)], [(0,1,2)])
    original = ob.data
    assert run(ob)['changed'] == 0 and ob.data == original

    for key in ('use_seam','use_edge_sharp','use_smooth','material_index','uv','normals'):
        ob = build(key, split, faces)
        mesh = ob.data
        if key in ('use_seam','use_edge_sharp'):
            edge = next(e for e in mesh.edges if set(e.vertices) == {0,2})
            setattr(edge,key,True)
        elif key == 'uv':
            mesh.uv_layers.new()
        elif key == 'normals':
            mesh.normals_split_custom_set([(0,0,1)]*3 + [(.6,0,.8)]*3)
        elif key == 'material_index':
            for i in range(2):
                mesh.materials.append(bpy.data.materials.new('surface'))
            mesh.polygons[1].material_index = 1
        else:
            mesh.polygons[1].use_smooth = True
        assert run(ob)['changed'] == 0 and ob.data == mesh
    # A second part in the batch must retain its own identity and materials.
    a = build('one', split, faces)
    b = build('two', split, faces)
    for i, ob in enumerate((a,b)):
        ob.data.materials.append(bpy.data.materials.new(ob.name))
        for item in ob.data.attributes['GamePartID'].data:
            item.value = i
    report = repair.apply([a,b])
    assert report['changed'] == 2 and report['after']['vertices'] == 8
    for i, ob in enumerate((a,b)):
        assert {item.value for item in ob.data.attributes['GamePartID'].data} == {i}
        assert ob.data.materials[0].name == ob.name
    print("REPAIR PASS")


if __name__ == '__main__':
    main()
