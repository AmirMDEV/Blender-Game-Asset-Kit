"""Inspect exported normal texels on the smooth grip walls of kit-generated GLBs."""
import hashlib
import io
import json
import struct

import numpy as np
from PIL import Image


def inspect_glb(path, level, transfers, near):
    """Read the actual GLB normal texture and sample it on smooth grip walls."""
    raw = path.read_bytes()
    groups = json.loads(path.with_suffix('.groups.json').read_bytes())
    if not (hashlib.sha256(raw).hexdigest() == level['sha256'] == groups['sha256']):
        raise ValueError("Invalid exported normal data in "+path.name)
    n = struct.unpack_from('<I',raw,12)[0]
    gltf = json.loads(raw[20:20+n])
    def values(index, width):
        acc = gltf['accessors'][index]
        view = gltf['bufferViews'][acc['bufferView']]
        dtype = np.dtype({5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[acc['componentType']])
        offset = 28+n+view.get('byteOffset',0)+acc.get('byteOffset',0)
        return np.ndarray((acc['count'],width),dtype,raw,offset,
                          (view.get('byteStride',width*dtype.itemsize),dtype.itemsize))
    primitive, = gltf['meshes'][0]['primitives']
    triangles = values(primitive['indices'],1).reshape(-1,3)
    if not (len(triangles) == level['triangles'] == len(groups['groups'])):
        raise ValueError("Invalid exported normal data in "+path.name)
    if not near:
        attrs = primitive['attributes']
        if not ('TANGENT' in attrs):
            raise ValueError("Invalid exported normal data in "+path.name)
        uv = values(attrs['TEXCOORD_0'],2)
        normals = values(attrs['NORMAL'],3)
        index = gltf['materials'][primitive['material']]['normalTexture']['index']
        image = gltf['images'][gltf['textures'][index]['source']]
        view = gltf['bufferViews'][image['bufferView']]
        start = n+28+view.get('byteOffset',0)
        data = raw[start:start+view['byteLength']]
        texels = np.asarray(Image.open(io.BytesIO(data)).convert('RGB'))
    result = {}
    for transfer in transfers:
        name = transfer['part']
        faces = triangles[np.array(groups['groups'])==transfer['partIndex']]
        if not (len(faces) == transfer['sourceTriangles'] if near else (
            0 < len(faces) <= transfer['proxyTriangles'] < transfer['sourceTriangles'])):
            raise ValueError("Wrong triangle count for "+name)
        row = result[name] = dict(triangles=len(faces))
        if near:
            continue
        # Both ends have planar caps, which should not contain the diamond pattern.
        walls = faces[np.ptp(normals[faces],axis=1).max(axis=1)>.001]
        samples = np.array([(i,j,9-i-j) for i in range(1,8) for j in range(1,9-i)])/9
        xy = (samples @ uv[walls]).reshape(-1,2)
        x,y = (xy*np.array(texels.shape[1::-1])).astype(int).T
        rgb = texels[y,x].astype(float)/127.5-1
        if not (len(rgb)>0 and np.all(np.isfinite(rgb))):
            raise ValueError("Invalid exported normal data in "+path.name)
        active = np.mean(np.linalg.norm(rgb[:,:2],axis=1) > .045)
        valid = np.mean((rgb[:,2]>0) & (np.abs(np.linalg.norm(rgb,axis=1)-1)<.03))
        row.update(samples=len(rgb),reliefFraction=round(float(active),4),
                   validFraction=round(float(valid),4))
        if not (active>.5 and valid>.95): raise ValueError((path.name,name,row))
    return result
