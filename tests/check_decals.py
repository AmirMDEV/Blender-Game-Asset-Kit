"""Blender integration and embedded GLB texture proof for automatic prints."""
import io
import json
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image

from check_portable import kit, run_blender

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'tools'))
import surface_audit


def textures(path):
    raw = path.read_bytes()
    size, = struct.unpack_from('<I',raw,12)
    doc = json.loads(raw[20:20+size])
    pbr = doc['materials'][0]['pbrMetallicRoughness']

    def texture(name):
        source = doc['textures'][pbr[name]['index']]['source']
        view = doc['bufferViews'][doc['images'][source]['bufferView']]
        start = 28+size+view.get('byteOffset',0)
        return np.array(Image.open(io.BytesIO(raw[start:start+view['byteLength']])).convert('RGB'))

    return texture('baseColorTexture'), texture('metallicRoughnessTexture')


def check_texture(path, parts, stamped):
    pos, uv, _, _, triangles, _, sha = surface_audit.load(path)
    groups = kit.read(path.with_suffix('.groups.json'))
    assert sha == groups['sha256']
    ids = np.array(groups['groups'])
    for mark, count in [('Patch',12), ('Side',44)]:
        assert (ids == parts.index(mark)).sum() == (0 if stamped else count)
    host = triangles[ids == parts.index('Receiver')]
    assert len(host) == 12
    base, data = textures(path)
    # glTF +Z is Blender -Y. Probe the middle of the patch, outside its edge,
    # then through the receiver on its opposite face.
    for x, z in ((0,10),(8,10),(0,-10)):
        surface = host[np.all(np.isclose(pos[host,2]*1000,z),axis=1)]
        assert len(surface)==2
        for face in surface:
            w = np.linalg.solve(np.vstack((pos[face,:2].T*1000,np.ones(3))),[x,0,1])
            if w.min() >= -1e-6:
                i,j = ((w @ uv[face])*base.shape[0]).astype(int)
                if stamped and x==0 and z==10:
                    assert base[j,i,0]>210 and data[j,i,1]<60 and data[j,i,2]>250
                else:
                    assert base[j,i,0]<50 and data[j,i,1]>195 and data[j,i,2]<5
                break
        else:
            raise AssertionError('Missing receiver surface')


def test():
    with TemporaryDirectory(prefix='print-check-') as tmp:
        root = Path(tmp)
        master = root/'fixture.blend'
        run_blender('tests/decal_fixture.py',master)
        before = kit.sha(master)
        expected = {'Floating','Overhang','Relief','Tiny','Wrong'}
        run_blender('portable/export_game.py',master,root/'off','--size',512)
        original = kit.read(root/'off/Export.json')
        assert 'decalTransfers' not in original
        assert all({'Patch','Side'}<=set(r['parts']) for r in original['levels'])
        assert 'Square head' not in original['levels'][2]['parts']
        # Adaptive exports defer persistent type until LOD2. At a far span of
        # 190 px these marks remain legible geometry. At 12 px both can stamp.
        cases = [('shared',(),{1,2}), ('landmarks',('--adaptive',420,190),set()),
                 ('rebuilt',('--adaptive',420,12),{2})]
        marks = {'Patch','Side'}
        for name, options, stamped_levels in cases:
            folder = root/name
            run_blender('portable/export_game.py',master,folder,'--size',512,'--decals','auto',*options)
            report = kit.read(folder/'Export.json')
            assert before == kit.sha(master) == report['source_sha256']
            assert report['levels'][0]['sha256']==original['levels'][0]['sha256']
            parts = report['levels'][0]['parts']
            for level, row in enumerate(report['levels']):
                records = [r for r in report['decalTransfers'] if r['level']==level]
                skips = {r['mark']:r for r in report['decalSkipped'] if r['level']==level}
                rejected = expected if level==2 or (level==1 and name=='shared') else set()
                if level==2:
                    rejected = rejected | {'Square head'}
                    if name=='landmarks':
                        rejected |= marks
                        assert all(skips[m]['retainedGeometry'] and
                                   skips[m]['reason']=='landmark lettering kept sharp as geometry' for m in marks)
                assert set(skips)==rejected
                assert 'Square head' in row['parts']
                assert expected.union({'Untagged','Receiver','Neighbor'}) <= set(row['parts'])
                if level in stamped_levels:
                    assert {r['mark'] for r in records}==marks
                    assert all(r['host']=='Receiver' and r['changedTexels']>=8 and
                               r['markIndex']==parts.index(r['mark']) and r['hostIndex']==parts.index('Receiver') and
                               r['mark'] not in row['parts'] for r in records)
                    assert sum(r['removedTriangles'] for r in records)==report['levels'][0]['triangles']-row['triangles']
                else:
                    assert not records and marks<=set(row['parts'])
                check_texture(folder/row['file'], parts, level in stamped_levels)
            print(name, [r['triangles'] for r in report['levels']], 'PBR, isolation, 6 rejection cases passed')


if __name__=='__main__':
    test()
