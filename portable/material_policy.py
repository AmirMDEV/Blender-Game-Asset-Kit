"""Shared checks for Cycles targets and the exported static glTF material."""
import io
import json
import struct
from collections import Counter

import numpy as np


MODES = ('on', 'auto', 'off')


def check_geometry(folder, levels, retained):
    """Confirm the original triangle count survived on every named part."""
    ids = [levels[0]['parts'].index(name) for name in retained]
    for i, level in enumerate(levels):
        path = (folder / level['file']).with_suffix('.groups.json')
        row = json.loads(path.read_bytes())
        counts = Counter(row['groups'])
        actual = [counts[key] for key in ids]
        if not i:
            expected = actual
        if row['sha256'] != level['sha256'] or not all(actual) or actual != expected:
            raise ValueError(f"{level['file']} lost geometric relief detail")


def check_mode(export, mode, grips):
    if mode not in MODES or export['normalMap'] != mode:
        raise ValueError('Normal-map policy changed')
    if sorted(export['normalGeometry']) != (sorted(grips) if mode == 'off' else []):
        raise ValueError('Unexpected relief geometry fallback')
    for row in export['levels']:
        enabled = 'Normal' in row['channels']
        if mode != 'auto' and enabled != (mode == 'on'):
            raise ValueError('Wrong normal-map setting on '+row['file'])
        if set(row['channels']) != set(row['bakeChecks']):
            raise ValueError('Incomplete bake checks on '+row['file'])


def normal_enabled(mode, linked, transfers):
    if mode not in MODES:
        raise ValueError('Unknown normal-map policy')
    if mode == 'off' and transfers:
        raise ValueError('Normal transfers require a map. Keep the source mesh instead.')
    return mode == 'on' or mode == 'auto' and bool(linked or transfers)


def samples(triangles, size):
    """Sample inside the UV footprints, ignoring gutters and subpixel triangles."""
    uv = np.asarray(triangles).reshape(-1, 3, 2) * size
    # A triangle can be thinner than a texel. Only use pixel centres that
    # actually fall in it. Either winding is valid (glTF flips the V axis).
    found = []
    for weights in ((1/3, 1/3, 1/3), (.6,.2,.2), (.2,.6,.2), (.2,.2,.6)):
        pixel = np.floor(np.einsum('i,nij->nj', weights, uv))
        a = uv - (pixel[:, None, :] + .5)
        b = np.roll(a, 1, axis=1)
        cross = a[:,:,0]*b[:,:,1] - a[:,:,1]*b[:,:,0]
        inside = (cross.min(axis=1) > 0) | (cross.max(axis=1) < 0)
        x, y = pixel[inside].astype(int).T
        if np.any((x < 0) | (y < 0) | (x >= size) | (y >= size)):
            raise ValueError('Bake sample outside the atlas')
        found.append(y*size+x)
    result = np.unique(np.concatenate(found))
    if not len(result):
        raise ValueError('No sampleable UV interiors. Increase the atlas size.')
    return result


def projection_pixels(triangles, size):
    """Rasterise strict UV interiors. A small mark on a large quad needs dense checks."""
    mask = np.zeros((size,size), bool)
    for tri in np.asarray(triangles, dtype=float).reshape(-1,3,2) * size:
        if not np.isfinite(tri).all() or np.any(tri < 0) or np.any(tri > size):
            raise ValueError('Projection outside atlas')
        x0, y0 = np.floor(tri.min(axis=0)).astype(int)
        x1, y1 = np.ceil(tri.max(axis=0)).astype(int)
        x = np.arange(x0,x1) + .5
        edges = np.roll(tri,-1,axis=0) - tri
        sign = np.sign(np.linalg.det(edges[:2]))
        for start in range(y0,y1,128):
            y = np.arange(start,min(start+128,y1))[:,None] + .5
            inside = np.ones((len(y),len(x)),bool)
            for (u,v), (du,dv) in zip(tri,edges):
                inside &= sign * ((y-v)*du - (x-u)*dv) > 1e-4
            mask[start:start+len(y),x0:x1] |= inside
    pixels = np.flatnonzero(mask)
    if not len(pixels):
        raise ValueError('Empty projection footprint')
    return pixels


def check_samples(channel, rgb):
    if not len(rgb) or not np.isfinite(rgb).all() or rgb.min() < 0 or rgb.max() > 1:
        raise RuntimeError(f'Invalid {channel} data')
    if channel == 'MetalRough':
        # Red is a coverage marker. A black metal or polished dielectric can
        # legitimately have zero in either or both of the other channels.
        if np.any(rgb[:,0] < .99):
            raise RuntimeError('Missing MetalRough coverage')
    if channel == 'Normal':
        vector = rgb * 2 - 1
        # Allow 8-bit rounding and grazing directions at projection boundaries.
        if np.any(vector[:,2] < -.03) or np.any(abs(np.linalg.norm(vector,axis=1)-1) > .03):
            raise RuntimeError('Invalid tangent normals')
    return dict(samples=len(rgb), minimum=rgb.min(axis=0).tolist(), maximum=rgb.max(axis=0).tolist())


def checked_bake(channel, attempt, warnings):
    """Only retry transient bake failures. Never relax a check or drop a channel."""
    try:
        return attempt(False)
    except RuntimeError as error:
        warnings.append(f'{channel} bake retried on a fresh target: {error}')
    return attempt(True)


def textures(raw, doc, channels, size):
    """Verify the actual GLB bindings after any PNG recompression."""
    primitive, = doc['meshes'][0]['primitives']
    material = doc['materials'][primitive['material']]
    pbr = material['pbrMetallicRoughness']
    if not {'Base','MetalRough'} <= set(channels) or not {'NORMAL','TEXCOORD_0'} <= primitive['attributes'].keys():
        raise ValueError('Missing required PBR or mesh channels')
    if (pbr.get('metallicFactor',1) != 1 or pbr.get('roughnessFactor',1) != 1
            or pbr.get('baseColorFactor',[1]*4) != [1]*4 or material.get('alphaMode','OPAQUE') != 'OPAQUE'):
        raise ValueError('Unexpected PBR factors or alpha mode')
    refs = {'Base':pbr.get('baseColorTexture'), 'MetalRough':pbr.get('metallicRoughnessTexture')}
    if 'normalTexture' in material:
        refs['Normal'] = material['normalTexture']
        if 'TANGENT' not in primitive['attributes'] or refs['Normal'].get('scale',1) != 1:
            raise ValueError('Expected tangent basis and unit normal scale')
    if 'emissiveTexture' in material:
        refs['Emission'] = material['emissiveTexture']
    if set(refs) != set(channels) or len(doc['images']) != len(refs):
        raise ValueError('GLB textures differ from the requested channels')
    images = {}
    used = set()
    start = 28 + struct.unpack_from('<I',raw,12)[0]
    for channel, ref in refs.items():
        if not ref or ref.get('texCoord',0) != 0 or ref.get('extensions'):
            raise ValueError(f'Missing or transformed {channel} texture')
        source = doc['textures'][ref['index']]['source']
        img = doc['images'][source]
        view = doc['bufferViews'][img['bufferView']]
        offset = start + view.get('byteOffset',0)
        png = memoryview(raw)[offset:offset+view['byteLength']]
        if (source in used or view['buffer'] != 0 or img['mimeType'] != 'image/png'
                or len(png) != view['byteLength'] or png[:8] != b'\x89PNG\r\n\x1a\n'
                or struct.unpack_from('>II',png,16) != (size,size)):
            raise ValueError(f'Invalid embedded {channel} image')
        used.add(source)
        images[channel] = png
    return images


def readback(path, row):
    """Audit decoded exported data using the UVs and triangles in this LOD."""
    from PIL import Image
    raw = path.read_bytes()
    n = struct.unpack_from('<I',raw,12)[0]
    doc = json.loads(raw[20:20+n])
    primitive, = doc['meshes'][0]['primitives']
    size = row['atlasSize']
    images = textures(raw,doc,row['channels'],size)

    def values(index, width):
        acc = doc['accessors'][index]
        view = doc['bufferViews'][acc['bufferView']]
        dtype = np.dtype({5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[acc['componentType']])
        offset = 28+n+view.get('byteOffset',0)+acc.get('byteOffset',0)
        return np.ndarray((acc['count'],width),dtype,raw,offset,
                          (view.get('byteStride',width*dtype.itemsize),dtype.itemsize))

    uv = values(primitive['attributes']['TEXCOORD_0'],2)
    indices = values(primitive['indices'],1).reshape(-1,3)
    pixels = samples(uv[indices],size)
    result = {}
    for key, png in images.items():
        with Image.open(io.BytesIO(png)) as image:
            rgb = np.asarray(image.convert('RGB')).reshape(-1,3)[pixels] / 255.
        result[key] = check_samples(key,rgb)
    return result
