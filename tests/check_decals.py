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


def check_texture(path, transfer, near):
    pos, uv, _, _, triangles, _, sha = surface_audit.load(path)
    groups = kit.read(path.with_suffix('.groups.json'))
    assert sha == groups['sha256']
    ids = np.array(groups['groups'])
    assert (ids == transfer['markIndex']).sum() == (transfer['removedTriangles'] if near else 0)
    host = triangles[ids == transfer['hostIndex']]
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
                if not near and x==0 and z==10:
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
        for name, options in [('shared',()),('rebuilt',('--adaptive',420,190))]:
            folder = root/name
            run_blender('portable/export_game.py',master,folder,'--size',512,'--decals','auto',*options)
            report = kit.read(folder/'Export.json')
            assert before == kit.sha(master) == report['source_sha256']
            assert report['levels'][0]['sha256']==original['levels'][0]['sha256']
            for level, row in enumerate(report['levels']):
                records = [r for r in report['decalTransfers'] if r['level']==level]
                skips = [r['mark'] for r in report['decalSkipped'] if r['level']==level]
                assert set(skips)==(expected if level else set()) | ({'Square head'} if level==2 else set())
                assert 'Square head' in row['parts']
                assert expected.union({'Untagged','Receiver','Neighbor'}) <= set(row['parts'])
                if level:
                    assert {r['mark'] for r in records}=={'Patch','Side'}
                    assert all(r['host']=='Receiver' and r['changedTexels']>=8 and
                               r['mark'] not in row['parts'] for r in records)
                    assert sum(r['removedTriangles'] for r in records)==report['levels'][0]['triangles']-row['triangles']
                else:
                    assert not records and {'Patch','Side'}<=set(row['parts'])
                patch = next(r for r in report['decalTransfers'] if r['mark']=='Patch' and r['level']==max(1,level))
                check_texture(folder/row['file'], patch, level==0)
            print(name, [r['triangles'] for r in report['levels']], 'PBR, isolation, 6 rejection cases passed')


if __name__=='__main__':
    test()
