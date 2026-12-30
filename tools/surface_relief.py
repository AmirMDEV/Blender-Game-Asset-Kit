"""Find and project shallow surface detail independently of object names or mesh layout.

Work on welded geometry, never UV connectivity. Each connected region must admit a
one-to-one projection onto a plane bounded by the original rim(s). Keep every rim
vertex, even on holes, and reject a patch if any edge or area is lost.
"""
from collections import Counter
import numpy as np
import shapely
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

if __package__:
    from .relief import unit
else:
    from relief import unit


def clusters(tri, normals, labels):
    # Match opposite, unambiguous geometric edges within a single part. Never
    # follow coincident shells, backwards faces or sharp changes in direction.
    edges = np.stack((tri.ravel(), np.roll(tri, -1, 1).ravel()), axis=1)
    keys = np.column_stack((np.sort(edges, axis=1), labels.repeat(3)))
    _, index, counts = np.unique(keys, axis=0, return_inverse=True, return_counts=True)
    idx = index.ravel()
    pairs = np.argsort(idx, kind='stable')[np.repeat(counts == 2, counts)].reshape(-1, 2)
    left, right = pairs.T
    i, j = left // 3, right // 3
    ok = (edges[left, 0] == edges[right, 1]) & ((normals[i]*normals[j]).sum(1) > .5)
    graph = coo_matrix((np.ones(int(ok.sum())), (i[ok], j[ok])), shape=(len(tri),)*2)
    _, region = connected_components(graph, directed=False)
    order = np.argsort(region, kind='stable')
    yield from np.split(order, np.cumsum(np.bincount(region))[:-1])


def boundary(tri):
    edges = Counter(edge for a, b, c in tri.tolist() for edge in ((a, b), (b, c), (c, a)))
    if any(count > 1 for count in edges.values()):
        return set()
    return {(a, b) for a, b in edges if (b, a) not in edges}


def project(points, tri, faces, normals, budget):
    """Return a patch or an explicit reason to keep the original geometry."""
    high = tri[faces]
    rim = boundary(high)
    if len(rim) < 3 or len(rim) >= len(high):
        return 'no interior savings'
    edges = np.array(sorted(rim))
    ids = np.unique(edges)
    if len(ids) != len(rim):
        return 'branched boundary'
    origin = points[ids].mean(0)
    _, _, axes = np.linalg.svd(points[ids]-origin, full_matrices=False)
    z = axes[2]
    if normals[faces].sum(0) @ z < 0:
        z = -z
    if (normals[faces] @ z).min() < .35:
        return 'undercut or curvature'
    u = axes[0]
    v = np.cross(z, u)
    # Nonplanar regions go to the adaptive curved fitter in scan().
    rel = points[np.unique(high)]-origin
    span = float(np.linalg.norm(np.ptp(rel, axis=0)))
    tol = max(span*1e-5, 1e-10)
    if np.max(np.abs((points[ids]-origin) @ z)) > tol:
        return 'nonplanar rim'
    height = float(np.max(np.abs(rel @ z)))
    if height < tol*2:
        return 'flat surface'
    if height > min(budget, .06*span):
        return 'depth budget'
    xy = (points-origin) @ np.stack((u, v)).T
    segments = shapely.multilinestrings(xy[edges])
    area = shapely.build_area(segments)
    if area.geom_type != 'Polygon' or area.is_empty or not area.is_valid:
        return 'ambiguous boundary'
    flat = xy[high]
    ab, ac = flat[:, 1]-flat[:, 0], flat[:, 2]-flat[:, 0]
    if not np.isclose(np.linalg.det(np.stack((ab, ac), axis=1)).sum()/2,
                      area.area, rtol=1e-6, atol=tol**2):
        return 'folded projection'
    # A constrained triangulation preserves concavities, openings and T-junction
    # vertices along the rim. Check directed edges after restoring 3D winding.
    lookup = {tuple(xy[i]): i for i in ids}
    tiles = shapely.constrained_delaunay_triangles(area)
    coords = shapely.get_coordinates(tiles).reshape(-1, 4, 2)[:, :3]
    low = np.array([[lookup[tuple(p)] for p in t] for t in coords])
    if len(low) >= len(high) or not len(low):
        return 'no interior savings'
    flip = np.linalg.det(coords[:, 1:]-coords[:, :1]) < 0
    low[flip] = low[flip, ::-1]
    if boundary(low) != rim:
        return 'changed boundary'
    xy -= flat.min(axis=(0, 1))
    return dict(kind='surface', indices=faces, size=xy[high].max(axis=(0, 1)),
                src=xy[high], projected=xy[low], low=points[low], height=height,
                normal=z, tangent=u, holes=len(area.interiors), weight=1.)


def scan(v, f, labels, screen=1024, limit=.5, protected=()):
    """Account for every source face including protected and rejected regions."""
    if __package__:
        from .curved import regions
    else:
        from curved import regions
    if not np.isfinite([screen, limit]).all() or screen <= 0 or limit <= 0:
        raise ValueError('Positive projected span and displacement required')
    points, inverse = np.unique(v, axis=0, return_inverse=True)
    tri = inverse.reshape(-1)[f]
    corners = v[f]
    normals = unit(np.cross(corners[:, 1]-corners[:, 0], corners[:, 2]-corners[:, 0]))
    pixels = float(screen / np.max(np.ptp(v, axis=0)))
    skip = Counter()
    eligible = []
    for faces in clusters(tri, normals, labels):
        group = int(labels[faces[0]])
        if group in protected:
            skip['protected'] += len(faces)
            continue
        if len(faces) < 4:
            skip['no interior savings'] += len(faces)
            continue
        try:
            patch = project(points, tri, faces, normals, limit/pixels)
        except (shapely.errors.GEOSException, np.linalg.LinAlgError, KeyError):
            patch = 'ambiguous projection'
        if isinstance(patch, str):
            remaining=len(faces)
            if len(faces)>=32 and patch in ('nonplanar rim','depth budget','undercut or curvature',
                                             'no interior savings'):
                for curved in regions(points,tri,faces,normals,limit/pixels):
                    curved.update(part=group,deviation_px=curved['height']*pixels)
                    eligible.append(curved)
                    remaining-=len(curved['indices'])
            if remaining:skip[patch]+=remaining
            continue
        patch.update(part=group, pixels=patch['height']*pixels)
        eligible.append(patch)
    eligible.sort(key=lambda p: len(p['low'])-len(p['indices']))
    return eligible, dict(screenPx=screen, maxDisplacementPx=limit, triangles=len(f),
                          keptTriangles=dict(skip), eligible=[describe(p) for p in eligible])


def describe(p):
    if p['kind']=='curved':
        return dict(part=p['part'],kind='curved',before=len(p['indices']),after=len(p['low']),
                    openings=p['holes'],lockedVertices=p['locked'],bendMM=round(1000*p['bend'],5),
                    deviationPx=round(p['deviation_px'],6),deviationMM=round(1000*p['height'],6))
    return dict(part=p['part'],kind='surface',before=len(p['indices']), after=len(p['low']),
                openings=p['holes'], depthPx=round(p['pixels'], 5),
                depthMM=round(1000*p['height'], 5))


def proxy(p):
    if p['kind']=='curved':
        if __package__:
            from .curved import proxy as fit
        else:
            from curved import proxy as fit
        return fit(p)
    pos = p['low']
    n = np.broadcast_to(p['normal'], pos.shape)
    t = np.broadcast_to(np.r_[p['tangent'], -1.], (*pos.shape[:2], 4))
    return pos, n, t, p['projected']
