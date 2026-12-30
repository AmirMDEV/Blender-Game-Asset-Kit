"""Conservative transfer of thin prints and explicitly tagged fastener heads."""
import numpy as np

AXES = ('+X','-X','+Y','-Y','+Z','-Z')


def fastener(mark, host, axis, slot_angle=None):
    """Request a far-only circular imprint. Axis is the outward world direction."""
    name = host if isinstance(host, str) else host.name
    if not name or name == mark.name or axis not in AXES or mark.get('game_ink'):
        raise ValueError('Expected a non-print head, separate support and signed world axis')
    if slot_angle is not None and not np.isfinite(float(slot_angle)):
        raise ValueError('Expected a finite slot angle in radians')
    mark['game_fastener'] = axis
    mark['game_fastener_host'] = name
    if slot_angle is not None:
        mark['game_slot_angle'] = float(slot_angle)
    elif 'game_slot_angle' in mark:
        del mark['game_slot_angle']
    return mark


def bind(mark, host):
    """Designate a print and constrain automatic support detection to this host."""
    name = host if isinstance(host, str) else host.name
    if not name or mark.name == name:
        raise ValueError("A print needs a distinct support")
    mark['game_ink'] = True
    mark['game_ink_host'] = name
    return mark


class Unsupported(ValueError):
    pass


def candidates(objects, protected):
    """Read the source shader before Cycles temporarily rewires its output."""
    result = {}
    for ob in objects:
        axis = ob.get('game_fastener')
        if not ob.get('game_ink') and axis is None:
            continue
        reason = None
        if ob.name in protected:
            reason = 'protected geometry'
        elif len(ob.material_slots) != 1 or not ob.material_slots[0].material:
            reason = 'expected one print material'
        else:
            tree = ob.material_slots[0].material.node_tree
            out = tree.get_output_node('CYCLES') if tree else None
            links = out.inputs['Surface'].links if out else []
            bsdf = links[0].from_node if links else None
            if not bsdf or bsdf.type != 'BSDF_PRINCIPLED' or any(
                    bsdf.inputs[s].is_linked or bsdf.inputs[s].default_value != value
                    for s, value in (('Alpha', 1), ('Transmission Weight', 0), ('Emission Strength', 0))):
                reason = 'expected opaque non-emissive ink'
        host = ob.get('game_fastener_host' if axis is not None else 'game_ink_host')
        result[ob.name] = (host, reason, axis, ob.get('game_slot_angle'))
    return result


def cross(a, b):
    return a[..., 0]*b[..., 1] - a[..., 1]*b[..., 0]


def weights(xy, triangle):
    a, b, c = triangle
    d = cross(b-a, c-a)
    u, v = cross(xy-a, c-a)/d, cross(b-a, xy-a)/d
    return np.stack((1-u-v, u, v), axis=-1)


def clip(triangle, receiver):
    """Clip to each receiver edge. Preserve barycentric coordinates on both faces."""
    patch = np.column_stack((np.eye(3), weights(triangle, receiver)))
    for col in (3, 4, 5):
        if np.min(patch[:, col]) >= 0:
            continue
        out = []
        prev = patch[-1]
        for point in patch:
            if (prev[col] < 0) != (point[col] < 0):
                out.append(prev + (point-prev)*(prev[col]/(prev[col]-point[col])))
            if point[col] >= 0:
                out.append(point)
            prev = point
        if len(out) < 3:
            return
        patch = np.array(out)
    for j in range(1, len(patch)-1):
        piece = patch[[0, j, j+1]]
        fraction = abs(np.linalg.det(piece[:, :3]))
        if fraction > 1e-10:
            yield piece[:, :3], piece[:, 3:], fraction


def head_geometry(index, axis, angle, ids, xyz, normals, uv):
    """Accept a short concentric stack of regular rings with two complete caps."""
    if axis not in AXES or (angle is not None and not np.isfinite(angle)):
        raise Unsupported('invalid fastener orientation')
    dim = 'XYZ'.index(axis[1])
    n = np.eye(3)[dim] * (1 if axis[0]=='+' else -1)
    plane = np.delete(np.eye(3),dim,axis=1)
    faces = np.flatnonzero(ids==index)
    vertices = np.unique(xyz[faces].reshape(-1,3),axis=0)
    depth, ring, counts = np.unique(vertices @ n,return_inverse=True,return_counts=True)
    sides = counts[0]
    if (len(depth)<2 or sides<12 or not np.all(counts==sides)
            or len(faces)!=len(vertices)*2-4):
        raise Unsupported('expected a closed circular head')
    origin = vertices[ring==0].mean(axis=0)
    local = (vertices-origin) @ plane
    radius = np.linalg.norm(local,axis=1)
    r = radius[ring==0].mean()
    height = depth[-1]-depth[0]
    if not (0<height<=min(1.,.4*r)):
        raise Unsupported('fastener too tall')
    last = r
    for k in range(len(depth)):
        points = local[ring==k]
        angles = np.sort(np.arctan2(points[:,1],points[:,0]))
        extent = radius[ring==k]
        if (np.ptp(extent)>.001 or not .6*r<=extent.mean()<=last+.001
                or not np.allclose(np.diff(angles),2*np.pi/sides,atol=.0001)):
            raise Unsupported('expected concentric circular rings')
        last = extent.mean()
    seat = faces[(normals[faces] @ n)<-.99999]
    top = faces[(normals[faces] @ n)>.99999]
    for cap,d in ((seat,depth[0]),(top,depth[-1])):
        if len(cap)!=sides-2 or not np.allclose(xyz[cap] @ n,d,rtol=0,atol=.0001):
            raise Unsupported('missing fastener cap')
    return dict(n=n, plane=plane, origin=origin, radius=r, seat=seat, angle=angle,
                height=height, samples=uv[top].mean(axis=1).astype(int))


def project(index, hint, hosts, ids, xyz, normals, area, uv, head=None):
    """Work in millimetres. Require complete support, including counters and cutouts."""
    faces = np.flatnonzero(ids == index)
    points = xyz[faces]
    if head:
        n, origin, plane = head['n'], head['origin'], head['plane']
        thickness = 0.
    else:
        seed = faces[area[faces].argmax()]
        n = normals[seed]
        origin = xyz[seed, 0]
        depths = (points-origin) @ n
        thickness = np.ptp(depths)
        if thickness > .1 or np.max(np.minimum(depths-depths.min(), depths.max()-depths)) > .0005:
            raise Unsupported('thick or non-planar print')
        tangent = xyz[seed, 1]-origin
        tangent /= np.linalg.norm(tangent)
        plane = np.stack((tangent, np.cross(n, tangent)), axis=1)
    nearby = np.flatnonzero(hosts[ids] & np.all(xyz.max(axis=1) >= points.min(axis=(0,1))-.5, axis=1)
                            & np.all(xyz.min(axis=1) <= points.max(axis=(0,1))+.5, axis=1))
    best, nearby_gaps = [], {}
    for sign in ((1,) if head else (1, -1)):
        cap = head['seat'] if head else faces[(normals[faces] @ (sign*n)) > .99999]
        if not len(cap):
            continue
        front = (xyz[cap]-origin) @ (sign*n)
        if not head and (np.ptp(front) > .0005 or front.min() < (depths*sign).max()-.0005):
            continue
        support = nearby[(normals[nearby] @ (sign*n)) > (.93 if head else .95)]
        target = (xyz[support]-origin) @ plane
        lower, upper = target.min(axis=1), target.max(axis=1)
        coverage, pieces, gaps = {}, {}, {}
        for k, face in enumerate(cap):
            tri = (xyz[face]-origin) @ plane
            overlap = np.all(lower <= tri.max(axis=0), axis=1) & np.all(upper >= tri.min(axis=0), axis=1)
            for j in np.flatnonzero(overlap):
                receiver = support[j]
                host = int(ids[receiver])
                for src, dst, fraction in clip(tri, target[j]):
                    gap = (src @ xyz[face] - dst @ xyz[receiver]) @ (sign*n)
                    # The base of a seated head can penetrate the housing slightly.
                    if gap.min() < (-.05 if head else thickness-.001) or gap.max() > .5:
                        continue
                    if host not in coverage:
                        coverage[host] = np.zeros(len(cap))
                        pieces[host], gaps[host] = [], []
                    coverage[host][k] += fraction
                    source = tri/head['radius'] if head else uv[face]
                    pieces[host].append((src @ source, dst @ uv[receiver]))
                    gaps[host].append(abs(gap) if head else gap)
        for host, fractions in coverage.items():
            nearby_gaps[host] = min(nearby_gaps.get(host, np.inf), float(np.min(gaps[host])))
            if np.all(np.abs(fractions-1) < 1e-5):
                best.append((float(np.max(gaps[host])), host, pieces[host]))
    if not best:
        raise Unsupported('no complete nearby support')
    best.sort(key=lambda r: (r[0], r[1]!=hint))
    gap, host, patches = best[0]
    if any(h!=host and d < gap-.001 for h,d in nearby_gaps.items()):
        raise Unsupported('competing support beneath part of print')
    if hint is None and len(best)>1 and best[1][0]-gap < .001:
        raise Unsupported('ambiguous support')
    if hint is not None and host != hint:
        raise Unsupported('bound support missing or farther away')
    return host, patches, len(faces), gap


def raster(patches, size, head=None):
    """Fixed 4x4 coverage. Rasterize the actual cap triangles, including holes."""
    uses = []
    expected = 0.
    for source, dest in patches:
        a, b, c = dest
        area = abs(cross(b-a, c-a)) / 2
        if area < 1e-10:
            continue
        expected += area
        left, bottom = np.floor(dest.min(axis=0)*4).astype(int)
        right, top = np.ceil(dest.max(axis=0)*4).astype(int)
        if min(left,bottom)<0 or max(right,top)>size*4:
            raise Unsupported('receiver outside atlas')
        for start in range(bottom, top, 128):
            y, x = np.mgrid[start:min(start+128,top), left:right]
            w = weights((np.stack((x,y),axis=-1)+.5)/4, dest)
            inside = w.min(axis=2) >= -1e-8
            if not np.any(inside):
                continue
            sample = w[inside] @ source
            if head:
                angle = head['angle']
                source_index = np.zeros(len(sample),dtype=int)
                if angle is not None:
                    c,s = np.cos(angle),np.sin(angle)
                    u,v = (sample @ np.array([[c,-s],[s,c]])).T
                    source_index = (np.maximum(abs(u)-.63,0)**2 + v**2 < .16**2).astype(int)
            else:
                u, v = np.floor(sample).astype(int).T
                if min(u.min(), v.min())<0 or max(u.max(),v.max())>=size:
                    raise Unsupported('print outside atlas')
                source_index = v*size+u
            uses.append(np.stack((y[inside]*(size*4)+x[inside],source_index),axis=1))
    if expected < 8 or not uses:
        raise Unsupported('undersampled print')
    samples = np.concatenate(uses)
    sub, first = np.unique(samples[:,0], return_index=True)
    if abs(len(sub)/16-expected) > .2*expected:
        raise Unsupported('undersampled or overlapping projection')
    target = sub//(size*16)*size + sub%(size*4)//4
    pixels, group, counts = np.unique(target, return_inverse=True, return_counts=True)
    return pixels, group, counts, samples[first,1]


def transfer(ob, parts, images, scale, level, marks, uv_name, part_id, array, defer=(),readouts=()):
    """Return fresh atlas images and only the removals verified against the new pixels."""
    import bpy
    mesh = ob.data
    names = [name for _,name,_,_ in parts]
    records, skipped = [], []
    if not set(names).intersection(marks):
        return images, records, skipped
    size = images['Base'].size[0]
    vertex = np.empty(len(mesh.loops), dtype=np.int32)
    mesh.loops.foreach_get('vertex_index', vertex)
    ids = np.empty(len(mesh.vertices), dtype=np.int32)
    mesh.attributes[part_id].data.foreach_get('value', ids)
    ids = ids[vertex[::3]]
    xyz = array(mesh.vertices,'co',3)[vertex].astype(float).reshape(-1,3,3)*(1000*scale)
    uv = array(mesh.uv_layers[uv_name].data,'uv',2).astype(float).reshape(-1,3,2)*size
    face = np.cross(xyz[:,1]-xyz[:,0], xyz[:,2]-xyz[:,0])
    area = np.linalg.norm(face,axis=1)
    normals = face / area[:,None]
    hosts = np.array([name not in marks for name in names])
    retained = hosts & np.array([last>=level for _,_,last,_ in parts])
    buffers = {}
    claimed = np.zeros(size*size, dtype=bool)
    for index, name in enumerate(names):
        if name not in marks:
            continue
        hint, reason, axis, angle = marks[name]
        if level<2 and (axis is not None or name in defer):
            continue
        try:
            if reason:
                raise Unsupported(reason)
            bound = names.index(hint) if hint in names else (-1 if hint is not None else None)
            head = None
            if axis is not None:
                if bound is None or bound<0 or not retained[bound]:
                    raise Unsupported('missing fastener support')
                head = head_geometry(index,axis,angle,ids,xyz,normals,uv)
            host, patches, count, gap = project(index,bound,retained if head else hosts,
                                                ids,xyz,normals,area,uv,head)
            if parts[host][2]<level:
                raise Unsupported('support absent at this distance')
            if name in readouts:
                raise Unsupported('landmark lettering kept sharp as geometry')
            pixels, group, counts, source = raster(patches, size, head)
            if claimed[pixels].any():
                raise Unsupported('overlapping prints')
            if not buffers:
                for key in ('Base','MetalRough'):
                    data = np.empty(size*size*4, dtype=np.float32)
                    images[key].pixels.foreach_get(data)
                    buffers[key] = data.reshape(-1,4)
            # The unused red channel was baked to one. Black indicates a missing sample.
            if head:
                x,y = head['samples'].T
                samples_at = y*size+x
                if angle is not None and source.sum()<16:
                    raise Unsupported('undersampled slot')
            else:
                samples_at = source
            if min(buffers['MetalRough'][samples_at,0].min(), buffers['MetalRough'][pixels,0].min())<.99:
                raise Unsupported('undersampled atlas')
            changes = {}
            changed = np.zeros(len(pixels),dtype=bool)
            for key, data in buffers.items():
                rgb = data[pixels,:3]
                samples = np.zeros_like(rgb)
                if head:
                    finish = np.median(data[samples_at,:3],axis=0)
                    slot = [.008,.008,.008] if key=='Base' else [1.,.7,0.]
                    ink = np.array([finish,slot])[source]
                else:
                    ink = data[source,:3]
                np.add.at(samples, group, ink)
                color = rgb*(1-counts[:,None]/16) + samples/16
                changed |= np.max(np.abs(color-rgb),axis=1) > .01
                changes[key] = color
            if changed.sum()<8:
                raise Unsupported('insufficient changed texels')
            for key, color in changes.items():
                buffers[key][pixels,:3] = color
            claimed[pixels] = True
            records.append(dict(mark=name, host=names[host], level=level, markIndex=index,
                                hostIndex=host, changedTexels=int(changed.sum()),
                                removedTriangles=count, maxGapMm=round(gap,6)))
            if head:
                records[-1].update(kind='fastener', axis=axis, slotAngleRad=angle,
                                   centerMm=head['origin'].round(5).tolist(),
                                   diameterMm=round(float(2*head['radius']),5),
                                   heightMm=round(float(head['height']),5))
        except Unsupported as error:
            skipped.append(dict(mark=name,level=level,reason=str(error)))
    result = dict(images)
    if records:
        for key, data in buffers.items():
            image = bpy.data.images.new(f'{key} LOD{level}', width=size, height=size, alpha=False)
            image.colorspace_settings.name = images[key].colorspace_settings.name
            image.pixels.foreach_set(data.ravel())
            image.update()
            image.pack()
            readback = np.empty_like(data)
            image.pixels.foreach_get(readback.ravel())
            if not np.allclose(data[claimed], readback[claimed], atol=.005):
                raise RuntimeError(f'LOD{level}: failed {key} decal readback')
            result[key] = image
    return result, records, skipped
