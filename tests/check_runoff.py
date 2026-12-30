"""Run with Blender -b -t 2 --factory-startup --python-exit-code 1 -P tests/check_runoff.py."""
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'portable'))
import craft
import export_game
import runoff


def hydrology():
    bed = np.full((32, 32), -2.)
    bed[1:-1, 1:-1] = np.abs(np.arange(1, 31)-15)[None, :]*.28
    a, b, stats = runoff._flow(bed, .001, 7)
    assert np.array_equal(a, runoff._flow(bed, .001, 7)[0])
    assert not np.array_equal(a, runoff._flow(bed, .001, 8)[0])
    assert a[15, 15] > a[15, 4] and b[:, 1].max() > 0 and b[15, 15] == 0
    assert stats['peakPool'] > 1 and stats['peakFlow'] > 1
    assert abs(stats['rainMm3']-sum(stats[k] for k in
               ('drainedMm3', 'pooledMm3', 'evaporatedMm3'))) < 1e-6
    print('Water budget', json.dumps(stats))


def slab(name, z, size, mat):
    bpy.ops.mesh.primitive_cube_add(size=.001, location=(.03, -.015, z*.001), calc_uvs=False)
    o = bpy.context.object
    o.name = name
    o.scale = (size, size, 2)
    o.data.materials.append(mat)
    return o


def integration():
    craft.reset()
    mat = craft.finish('Coating', (.62, .55, .41), 0, .53, variation=0)
    roof = slab('Roof', 25, 52, mat)
    covered = slab('Covered', 5, 40, mat)
    ink = slab('Serial', 30, 18, mat)
    ink['game_ink'] = True
    others = bpy.data.objects.new('Other', roof.data)
    others.hide_render = True
    bpy.context.scene.collection.objects.link(others)
    group = [ink, covered, roof]
    os.environ['PROP_CLEAN'] = '1'
    assert runoff.apply(group)['clean'] and roof.active_material == mat
    del os.environ['PROP_CLEAN']
    stats = runoff.apply(group, contacts={'Roof': [(30, -15, 26, 14), (500, 0, 0, 2)]})
    print('Scene', json.dumps(stats, allow_nan=False))
    assert set(stats['exposedCells']) == {'Roof'}
    assert stats['handHits'] == {'Roof': 1}
    assert others.active_material == ink.active_material == mat
    assert roof.active_material != covered.active_material != mat
    assert not roof.data.uv_layers
    with TemporaryDirectory() as temp:
        path = Path(temp)/'Rain.blend'
        craft.save(path)
        bpy.ops.wm.open_mainfile(filepath=str(path))
        image = bpy.data.images['Rain catchment']
        assert image.packed_file and max(image.pixels[2::4]) > 1.
        warnings = []
        parts, scale = export_game.collect(warnings)
        assert scale == 1 and len(parts) == 3
        ob = export_game.atlas(parts, 256)
        maps = export_game.bake(ob, 256, warnings)
        assert not warnings, warnings
        orm = np.array(maps['MetalRough'].pixels[:]).reshape(-1, 4)
        rough = orm[orm[:, 0] > .99, 1]
        print('Baked roughness', rough.min(), rough.max())
        assert rough.min() < .38 and rough.max() > .56
        assert np.count_nonzero(np.abs(rough-.53) < .005) > 100
        assert 'Normal' in maps
        # Inspect triangle interiors on the actual joined game atlas.
        regions = {'Covered': [], 'Serial': [], 'Roof': []}
        uv = ob.data.uv_layers[export_game.UV].data
        ids = ob.data.attributes[export_game.PART_ID].data
        for face in ob.data.polygons:
            if face.normal.z < .99:
                continue
            name = parts[ids[face.vertices[0]].value][1]
            u, v = np.mean([uv[i].uv for i in face.loop_indices], axis=0)
            regions[name].append(float(orm[int(v*256)*256+int(u*256), 1]))
        for name in ('Covered', 'Serial'):
            assert regions[name] and np.allclose(regions[name], .53, atol=.005), regions
        print('Baked top faces', regions)
        craft.reset()


hydrology()
integration()
print('Runoff checks passed')
