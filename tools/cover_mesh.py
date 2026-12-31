"""Render reduced wireframes and view normals with the camera from tools/gallery.py."""
import base64
import json
import sys
import zlib
from pathlib import Path

import cv2
import numpy as np
from numba import njit
from frontpage import read


def decode(data, count):
    raw = zlib.decompress(base64.b64decode(data))
    values = np.frombuffer(raw, 'u1').reshape(4, -1).T.copy().view('<i4')
    return values.reshape(3, count).cumsum(axis=1).T


def mesh(key, level):
    path = Path('docs/inspect') / key / f'{level}.js'
    d = json.loads(path.read_text().split('(', 1)[1].rsplit(')', 1)[0])
    assert d['id'] == key and d['level'] == level
    v = d['lo'] + decode(d['v'], d['vertices']) * (np.array(d['span']) / 65535)
    f = decode(d['f'], d['faces'])
    assert f.min() >= 0 and f.max() < len(v)
    normals = decode(d['norm'], len(v)) if d.get('norm') else None
    return v, f, normals


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def camera(row, v, width, height):
    if row['key'].endswith('Sol-Light/12/Draft001/Master.blend'):
        v = v[(np.abs(v) < .6).all(axis=1)]
    x = .54 if row['key'].startswith('Relay') else -.49
    z = unit(np.array([x, -1., .36]))
    right = unit(np.cross([0, 0, 1], z))
    rot = np.stack([right, np.cross(z, right), z], axis=1)
    center = (v.min(0) + v.max(0)) / 2
    coords = (v - center) @ rot
    mid = (coords.max(0) + coords.min(0)) / 2
    mid[2] = 0
    half = np.maximum(abs(coords[:,0] - mid[0]), width/height * abs(coords[:,1] - mid[1]))
    dist = (coords[:,2] + half * 2 * 1.14 * 100 / 36).max()
    return rot, center + rot @ mid, dist


@njit
def raster(p, faces, normals, width, height, wire):
    depth = np.full((height, width), -np.inf)
    rgb = np.full((height, width, 3), 40, np.uint8)
    for a, b, c in faces:
        x, y, z = p[a]
        u, v, s = p[b]
        m, n, t = p[c]
        det = (u-x)*(n-y)-(v-y)*(m-x)
        if abs(det) < 1e-7 or min(z,s,t) <= 0:
            continue
        la, lb, lc = np.hypot(u-m,v-n), np.hypot(m-x,n-y), np.hypot(u-x,v-y)
        for j in range(max(0,int(min(y,v,n))),min(height,int(max(y,v,n))+1)):
            for i in range(max(0,int(min(x,u,m))),min(width,int(max(x,u,m))+1)):
                dx, dy = i+.5-x, j+.5-y
                B = (dx*(n-y)-dy*(m-x))/det
                C = (dy*(u-x)-dx*(v-y))/det
                A = 1-B-C
                if min(A,B,C) < -1e-8:
                    continue
                d = z*A+s*B+t*C
                if d <= depth[j,i]:
                    continue
                depth[j,i] = d
                if wire:
                    edge = min(A/la,B/lb,C/lc)*abs(det)
                    amt = max(0., min(1., 1.24-edge))
                    for k in range(3):
                        rgb[j,i,k] = 54+6*k + 163*amt
                else:
                    for k in range(3):
                        value = (normals[a,k]*z*A+normals[b,k]*s*B+normals[c,k]*t*C)/d
                        rgb[j,i,k] = min(255.,max(0.,127.5*(1+value)))
    return rgb, np.isfinite(depth)


def render(data, cam, size, wire):
    v, f, normals = data
    rot, target, distance = cam
    w, h = size
    q = (v-target) @ rot
    if normals is None and not wire:
        a,b,c = q[f].transpose(1,0,2)
        normals = np.repeat(unit(np.cross(b-a,c-a)),3,axis=0)
        q = q[f].reshape(-1,3)
        f = np.arange(len(q)).reshape(-1,3)
    elif normals is not None:
        normals = unit(normals @ rot)
    else:
        normals = np.zeros((1,3))
    q[:,2] = 1 / (distance-q[:,2])
    q[:,:2] *= q[:,2:] * np.array([w,-w]) * (100/36)
    q[:,:2] += [w/2,h/2]
    pixels, mask = raster(q,f,normals,w,h,wire)
    return cv2.resize(pixels,(w//2,h//2),interpolation=cv2.INTER_AREA), mask


def cluster(v, faces, resolution):
    """Only for header previews. Merge subpixel features without dropping entire panels."""
    step = np.ptp(v, axis=0).max()/resolution
    _, ids = np.unique(np.rint(v/step).astype('i8'), axis=0, return_inverse=True)
    ids = ids.ravel()
    positions = np.stack([np.bincount(ids, weights=c) for c in v.T], axis=1)
    positions /= np.bincount(ids)[:,None]
    triangles = ids[faces]
    good = (triangles != np.roll(triangles,1,axis=1)).all(axis=1)
    return positions, triangles[good], None


def build(row, baked):
    key = row['id']
    folder = Path('docs/gallery') / key
    h,w = cv2.imread(str(folder/'final.webp')).shape[:2]
    near = mesh(key,0)
    level = 3 if key in baked else 1
    low = mesh(key,level)
    assert len(low[1]) < len(near[1]), key
    cam = camera(row,near[0],w,h)
    normal, first = render(near,cam,(2*w,2*h),False)
    wire, second = render(low,cam,(2*w,2*h),True)
    overlap = (first & second).sum()/max(1,(first | second).sum())
    if overlap < .96 and not row['primary']:
        for resolution in (160,320,640,1280):
            candidate = cluster(near[0],near[1],resolution)
            if len(candidate[1]) >= len(near[1]):
                continue
            result, mask = render(candidate,cam,(2*w,2*h),True)
            score = (mask & first).sum()/max(1,(first | mask).sum())
            if score >= .985:
                low,wire,overlap,level = candidate,result,score,'header'
                break
    if overlap < .96:
        raise ValueError(f'Check the silhouette of {key}')
    report = folder/'header.json'
    report.write_text(json.dumps(dict(level=level,triangles=len(low[1]),near=len(near[1]),
                                      silhouette=round(float(overlap),5)))+'\n')
    print(key,level,len(low[1]),round(overlap,4),round(first.mean(),3),flush=True)
    for name, pixels in [('normal',normal), ('reduced',wire)]:
        if key=='relay-original' and name=='normal':
            continue  # Keep the registered Blender master pass.
        assert cv2.imwrite(str(folder/(name+'.webp')),pixels[:,:,::-1],[cv2.IMWRITE_WEBP_QUALITY,94])


if __name__=='__main__':
    optimized = read('docs/inspect/optimized.js')
    for row in read('docs/gallery/data.js'):
        if len(sys.argv)==1 or row['id'] in sys.argv[1:]:
            build(row,optimized)
