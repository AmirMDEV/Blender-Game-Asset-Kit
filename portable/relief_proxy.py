"""Check a matching, local-space Blender mesh before projecting an opaque part."""
import bpy
import numpy as np
from fit_probe import Part


def shell(ob, mesh, world, scale):
    """Reject open, inverted, disconnected or damaged solids before ray projection."""
    if not mesh.vertices or not mesh.polygons:
        raise ValueError(f'{ob.name}: empty surface')
    part = Part(ob, mesh, world, scale)
    if (len(part.used) != len(mesh.vertices) or
            any(part.report[key] for key in ('bad_faces', 'boundary_edges', 'loose_edges'))):
        raise ValueError(f'{ob.name}: expected a closed, consistently wound mesh')
    adjacency = [[] for _ in mesh.vertices]
    for edge in mesh.edges:
        a, b = edge.vertices
        adjacency[a].append(b)
        adjacency[b].append(a)
    stack, reached = [0], {0}
    while stack:
        for j in adjacency[stack.pop()]:
            if j not in reached:
                stack.append(j)
                reached.add(j)
    a, b, c = (part.points[part.tris] - part.low).transpose(1, 0, 2)
    volume = np.sum(np.cross(a, b) * c)
    if len(reached) != len(mesh.vertices) or volume <= 0:
        raise ValueError(f'{ob.name}: use one connected outward-facing solid per projection')
    if any(i < j and set(part.tris[i]).isdisjoint(part.tris[j])
           for i, j in part.tree.overlap(part.tree)):
        raise ValueError(f'{ob.name}: self-intersection in projection pair')
    return part


def deviation(part, other):
    samples = np.vstack([part.used, part.points[part.tris].mean(axis=1), part.segments.mean(axis=1)])
    return max(other.tree.find_nearest(p)[3] for p in samples)


def measure(ob, mesh, world, scale=1.):
    """Distances use the caller's units. The proof uses mm and Cycles uses scene units."""
    target = ob['game_proxy']
    if (ob.type != 'MESH' or ob.modifiers or not isinstance(target, bpy.types.Mesh)
            or target.shape_keys or ob.data.shape_keys or world.to_3x3().determinant() <= 0):
        raise ValueError(f'{ob.name}: apply modifiers, shape keys and mirroring before pairing meshes')
    if any(obj.type == 'MESH' and obj.data == target for obj in bpy.context.scene.objects):
        raise ValueError(f'{ob.name}: game_proxy must be an unlinked Mesh, not a second scene surface')
    if not 0 < len(target.loop_triangles) < len(mesh.loop_triangles):
        raise ValueError(f'{ob.name}: proxy must save triangles')
    high = shell(ob, mesh, world, scale)
    low = shell(ob, target, world, scale)
    # Connected closed orientable solids must retain the same number of through-holes.
    if len(high.points)*2 - len(high.tris) != len(low.points)*2 - len(low.tris):
        raise ValueError(f'{ob.name}: proxy changes through-holes')
    error = max(deviation(high, low), deviation(low, high))
    span = float(np.max(high.high - high.low))
    if not span * 1e-7 < error <= span * .025:
        raise ValueError(f'{ob.name}: expected shallow, aligned relief within 2.5% of the part span')
    return error, len(low.tris)


def proxy(ob, mesh, world):
    distance, count = measure(ob, mesh, world)
    low = ob['game_proxy'].copy()
    low.materials.clear()
    for mat in mesh.materials:
        low.materials.append(mat)
    for poly in low.polygons:
        poly.material_index = 0
    # All authored channels will be ray-projected from the original object.
    reach = distance * 1.5
    return low, dict(part=ob.name, method='paired', sourceTriangles=len(mesh.loop_triangles),
                     proxyTriangles=count, maxDeviationUnits=distance,
                     extrusionUnits=reach, maxRayUnits=reach * 2)
