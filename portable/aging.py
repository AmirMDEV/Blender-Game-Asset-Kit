"""Contact-driven coating loss and weave, in craft's local millimetres."""
from math import pi
from craft import MM


class Field:
    def __init__(self, mat):
        tree = mat.node_tree
        self.make, self.link = tree.nodes.new, tree.links.new
        self.bs = next(n for n in tree.nodes if n.type == 'BSDF_PRINCIPLED')
        self.p = self.make('ShaderNodeTexCoord').outputs['Object']

    def op(self, operation, a, b=None):
        n = self.make('ShaderNodeMath')
        n.operation = operation
        for i, value in enumerate((a, b)):
            if isinstance(value, (float, int)):
                n.inputs[i].default_value = value
            elif value is not None:
                self.link(value, n.inputs[i])
        return n.outputs[0]

    def noise(self, frequency):
        node = self.make('ShaderNodeTexNoise')
        node.inputs['Scale'].default_value = frequency / MM
        node.inputs['Detail'].default_value = 3.2
        node.inputs['Roughness'].default_value = .65
        self.link(self.p, node.inputs['Vector'])
        return self.op('SUBTRACT', node.outputs['Fac'], .5)

    def distance(self, xyz, radius):
        if min(radius) <= 0:
            raise ValueError('Supply positive local radii in millimetres')
        out = self.p
        for operation, v in [('SUBTRACT', xyz), ('DIVIDE', radius), ('LENGTH', None)]:
            n = self.make('ShaderNodeVectorMath')
            n.operation = operation
            self.link(out, n.inputs[0])
            if v is not None:
                n.inputs[1].default_value = tuple(i * MM for i in v)
            out = n.outputs[0]
        return n.outputs['Value']

    def coat(self, mask, color, roughness, metallic):
        for key, value in [('Base Color', color), ('Roughness', roughness), ('Metallic', metallic)]:
            if value is None:
                continue
            dest = self.bs.inputs[key]
            mix = self.make('ShaderNodeMixRGB')
            self.link(mask, mix.inputs[0])
            if dest.is_linked:
                self.link(dest.links[0].from_socket, mix.inputs[1])
            elif key == 'Base Color':
                mix.inputs[1].default_value = dest.default_value
            else:
                mix.inputs[1].default_value = (dest.default_value,) * 3 + (1,)
            mix.inputs[2].default_value = (*value, 1) if key == 'Base Color' else (value,) * 3 + (1,)
            self.link(mix.outputs[0], dest)

    def height(self, mask, depth, strength, inward=False):
        dest = self.bs.inputs['Normal']
        bump = self.make('ShaderNodeBump')
        bump.inputs['Distance'].default_value = depth * MM
        bump.inputs['Strength'].default_value = strength
        bump.invert = inward
        self.link(mask, bump.inputs['Height'])
        if dest.is_linked:
            self.link(dest.links[0].from_socket, bump.inputs['Normal'])
        self.link(bump.outputs['Normal'], dest)


def contact(mat, sites, *, soil=(.092,.051,.022), primer=(.066,.036,.016),
            core=(.31,.25,.165), metal=1., polish=.34):
    """Join local ellipsoids, fracture their boundaries and reveal substrate in layers.

    Sites are (centre, radii) pairs. Set primer=None for an unpainted surface.
    Use core=None for dirt alone. The nominal clean finish remains outside the sites.
    """
    f = Field(mat)
    op = f.op
    distance = None
    for center, radii in sites:
        d = f.distance(center, radii)
        distance = d if distance is None else op('MINIMUM', distance, d)
    if distance is None:
        raise ValueError('Name at least one actual contact')
    contour = op('ADD', distance, op('ADD', op('MULTIPLY', f.noise(.58), 1.86),
                                    op('MULTIPLY', f.noise(3.4), 1.45)))

    def mask(limit, slope):
        v = op('MULTIPLY', op('SUBTRACT', limit, contour), slope)
        v.node.use_clamp = True
        return v

    f.coat(op('MULTIPLY', mask(1.8, .76), .52), soil, .61, 0.)
    if primer is not None:
        loss = mask(1.01, 14.)
        f.coat(loss, primer, .62, 0.)
        f.height(loss, .075, .72, True)
    if core is not None:
        f.coat(mask(.69 if primer else .97, 13.), core, polish, metal)
    return mat


def abrasion(mat, strokes, *, tint=(.185,.134,.08), metal=.76, bright=.48):
    """Battered edges or tooling scores. Each site is a start, end and radius in mm."""
    from mathutils import Vector
    f = Field(mat)
    op = f.op
    distance = None
    for start, end, width in strokes:
        if width <= 0 or tuple(start) == tuple(end):
            raise ValueError('Positive scratch width and distinct endpoints required')
        # Point-to-segment distance. Clamping t gives rounded end caps.
        delta = Vector(end)-Vector(start)
        def vec(kind, a, b):
            n = f.make('ShaderNodeVectorMath')
            n.operation = kind
            f.link(a, n.inputs[0])
            if hasattr(b, 'node'):
                f.link(b, n.inputs[1])
            else:
                n.inputs[1].default_value = b
            return n.outputs['Value' if kind in ('DOT_PRODUCT','DISTANCE') else 'Vector']
        v = vec('SUBTRACT', f.p, Vector(start) * MM)
        t = vec('DOT_PRODUCT', v, delta / (delta.length_squared * MM))
        t = op('ADD', t, 0.)
        t.node.use_clamp = True
        nearest = vec('MULTIPLY', t, delta * MM)
        d = op('DIVIDE', vec('DISTANCE', v, nearest), width * MM)
        distance = d if distance is None else op('MINIMUM', distance, d)
    if distance is None:
        raise ValueError('Supply at least one scratch')
    rough = op('ADD', op('MULTIPLY', f.noise(1.67), 3.85), op('MULTIPLY', f.noise(.34), 2.35))
    loss = op('SUBTRACT', 1., op('ADD', distance, rough))
    mask = op('MULTIPLY', loss, 5.)
    mask.node.use_clamp = True
    glint = op('MULTIPLY', op('SUBTRACT', loss, .55), 2.)
    glint.node.use_clamp = True
    f.coat(mask, tint, .52, metal)
    f.coat(glint, (bright, bright*.89, bright*.71), .31, metal)
    f.height(mask, .052, .65, True)
    return mat


def braid(mat, circumferential_count, pitch, offset_y=0.):
    """Two crossing threads on a continuous sleeve. Integer repeats close the seam."""
    if not isinstance(circumferential_count, int) or circumferential_count < 1 or pitch <= 0:
        raise ValueError('Use a positive whole thread count and positive pitch')
    f = Field(mat)
    op = f.op
    xyz = f.make('ShaderNodeSeparateXYZ')
    f.link(f.p, xyz.inputs[0])
    x, y, z = xyz.outputs
    phase = op('MULTIPLY', op('ARCTAN2', op('SUBTRACT', y, offset_y * MM), x), circumferential_count)
    rise = op('MULTIPLY', z, 2*pi / (pitch * MM))
    wires = op('MAXIMUM', op('COSINE', op('ADD', phase, rise)),
               op('COSINE', op('SUBTRACT', phase, rise)))
    profile = op('MAXIMUM', wires, 0.)
    f.coat(profile, (.115,.096,.069), .46, .8)
    f.height(profile, .17, .86)
    return mat
