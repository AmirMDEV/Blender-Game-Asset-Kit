"""Conservative, pre-atlas simplification of closed indexed ring grids."""
import numpy as np


def columns(rings, forced, tolerance):
    """Keep a common subset of original columns across all cross sections.

    Split the worst chord recursively. A nearer target refines the same tree.
    Positions are in world units, including non-uniform object transforms.
    """
    n = rings.shape[1]
    selected = set(forced) | {i*n//4 for i in range(4)}
    indices = sorted(selected) + [n]
    stack = list(zip(indices, indices[1:]))
    maximum = 0.
    while stack:
        a, b = stack.pop()
        if b <= a+1:
            continue
        origin = rings[:, a:a+1]
        chord = rings[:, [b % n]] - origin
        rel = rings[:, a+1:b] - origin
        t = (rel * chord).sum(axis=2) / np.maximum((chord**2).sum(axis=2), 1e-30)
        d = np.linalg.norm(rel - t.clip(0, 1)[:,:,None]*chord, axis=2).max(axis=0)
        i = int(d.argmax())
        if d[i] > tolerance:
            mid = a+1+i
            selected.add(mid)
            stack.extend(((a,mid), (mid,b)))
        else:
            maximum = max(maximum, float(d[i]))
    return sorted(selected), maximum


def grid(mesh):
    """Require every face of an ordered sweep, capped or wrapped, exactly once."""
    caps = [p for p in mesh.polygons if len(p.vertices) != 4]
    size = len(mesh.vertices)
    if len(caps) == 2:
        n = len(caps[0].vertices)
    elif not caps:
        # Index 0 touches 1, n-1, n and the last row's first vertex.
        neighbours = sorted(sum(edge.vertices) for edge in mesh.edges if 0 in edge.vertices)
        if len(neighbours) != 4:
            return
        n = neighbours[2]
    else:
        return
    rows = size // n
    if n <= 8 or size % n or rows < (2 if caps else 3):
        return
    bands = rows - bool(caps)
    if len(mesh.polygons) != n*bands + len(caps):
        return
    by_vertices = {frozenset(f.vertices): f for f in mesh.polygons}
    ends = []
    if caps:
        for offset in (0, size-n):
            end = by_vertices.get(frozenset(range(offset, offset+n)))
            if end is None or any((a-b)%n not in (1,n-1) for a,b in end.edge_keys):
                return
            ends.append(end)
    strips = []
    for row in range(bands):
        strip = []
        for k in range(n):
            a, b = row*n+k, row*n+(k+1)%n
            face = by_vertices.get(frozenset((a,b,(a+n)%size,(b+n)%size)))
            if face is None or tuple(sorted((a,b))) not in face.edge_keys:
                return
            strip.append(face)
        if len({f.use_smooth for f in strip}) != 1:
            return
        strips.append(strip)
    return n, rows, strips, ends


def convex_sections(rings):
    """Decline concave slots, twisted sections and non-planar cap boundaries."""
    p = rings - rings.mean(axis=1, keepdims=True)
    q = np.roll(p, -1, axis=1)
    axis = np.cross(p,q).sum(axis=1, keepdims=True)
    length = np.linalg.norm(axis, axis=2, keepdims=True)
    if np.any(length == 0):
        return False
    axis /= length
    radius = np.linalg.norm(p, axis=2).max(axis=1, keepdims=True)
    if np.any(np.abs((p*axis).sum(axis=2)) > radius*1e-4):
        return False
    edge = q-p
    turns = np.cross(edge,np.roll(edge, -1, axis=1))
    return bool(np.all((turns*axis).sum(axis=2) > 0))


def reduce_part(name, mesh, positions, world, state):
    import bpy
    # No implicit reconstruction of hand-painted UVs or named shader attributes.
    if (name in state['protected'] or len(mesh.materials) != 1 or mesh.uv_layers or
            any(not a.is_internal and not a.is_required and
                a.name not in {'sharp_edge','sharp_face','material_index','custom_normal'}
                for a in mesh.attributes)):
        return mesh
    layout = grid(mesh)
    if layout is None:
        return mesh
    n, rows, strips, ends = layout
    scale = state['pixels'] / state['spanUnits']
    rings = (positions @ np.asarray(world.to_3x3()).T).reshape(rows,n,3)
    if not convex_sections(rings):
        return mesh
    sharp = {tuple(sorted(e.vertices)) for e in mesh.edges if e.use_edge_sharp}
    forced = {a%n for a,b in sharp if a%n == b%n}
    # Preserve incident edge transitions even when only part of a ring is sharp.
    for row in range(rows):
        band = [tuple(sorted((row*n+k,row*n+(k+1)%n))) in sharp for k in range(n)]
        forced.update(k for k in range(n) if band[k] != band[k-1])
    keep, error = columns(rings, forced, state['limitPx']/scale)
    m = len(keep)
    if m == n:
        return mesh
    vertices = [row*n+k for row in range(rows) for k in keep]
    remap = {v:i for i,v in enumerate(vertices)}
    faces, smooth, normals, new_sharp = [], [], [], set()
    source_normals = [tuple(c.vector) for c in mesh.corner_normals]

    def add(face, pairs):
        faces.append([remap[v] for v,_ in pairs])
        smooth.append(face.use_smooth)
        normals.extend(source_normals[f.loop_start+list(f.vertices).index(v)] for v,f in pairs)

    for row, strip in enumerate(strips):
        for i, k in enumerate(keep):
            j = keep[(i+1)%m]
            a, b = row*n+k, row*n+j
            c, d = (a+n)%len(positions), (b+n)%len(positions)
            left, right = strip[k], strip[j-1]
            pairs = [(a,left),(b,right),(d,right),(c,left)]
            loop = list(left.vertices)
            if loop[(loop.index(a)+1)%4] == c:
                pairs.reverse()
            add(left,pairs)
            if tuple(sorted((a,c))) in sharp:
                new_sharp.add(tuple(sorted((remap[a],remap[c]))))
    for row in range(rows):
        for i,k in enumerate(keep):
            if tuple(sorted((row*n+k,row*n+(k+1)%n))) in sharp:
                new_sharp.add(tuple(sorted((row*m+i,row*m+(i+1)%m))))
    for end in ends:
        add(end, [(v,end) for v in end.vertices if v in remap])
    low = bpy.data.meshes.new('Projected rings')
    low.from_pydata(positions[vertices].tolist(), [], faces)
    low.materials.append(mesh.materials[0])
    for f, shading in zip(low.polygons, smooth):
        f.use_smooth = shading
    for edge in low.edges:
        edge.use_edge_sharp = tuple(sorted(edge.vertices)) in new_sharp
    low.update()
    low.normals_split_custom_set(normals)
    state['parts'].append(dict(part=name, rows=rows, wrapped=not ends,
                               sourceSides=n, retainedSides=m, maxChordPx=error*scale,
                               sourceTriangles=len(mesh.loop_triangles),
                               triangles=len(low.loop_triangles)))
    return low
