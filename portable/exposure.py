"""Broken coating, mineral streaks and pooled dirt in local millimetres."""
import os
from random import Random
import aging
from craft import MM


def _texture(f, pitch, shift):
    p=f.make('ShaderNodeVectorMath')
    p.operation='MULTIPLY_ADD'
    f.link(f.p,p.inputs[0])
    p.inputs[1].default_value=tuple(n/MM for n in pitch)
    p.inputs[2].default_value=shift
    noise=f.make('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value=1
    noise.inputs['Detail'].default_value=3.4
    noise.inputs['Roughness'].default_value=.64
    f.link(p.outputs[0],noise.inputs['Vector'])
    return noise.outputs['Fac']


def _clamp(v):
    v.node.use_clamp=True
    return v


def patina(mat,sites,seed,base=None,upper=None):
    """Sites are risk areas. Only the disconnected peaks actually expose metal."""
    if os.getenv('PROP_CLEAN')=='1':
        return
    rng=Random(seed)
    f=aging.Field(mat)
    op=f.op
    def noise(*pitch):
        return _texture(f,pitch,tuple(rng.uniform(-31,31) for _ in range(3)))
    def mul(x,y):
        return op('MULTIPLY',x,y)
    def add(x,y):
        return op('ADD',x,y)
    def sub(x,y):
        return op('SUBTRACT',x,y)
    def gate(x,threshold,contrast):
        return _clamp(mul(sub(x,threshold),contrast))
    cloud=noise(.028,.028,.022)
    grain=noise(.59,.59,.68)
    flake=noise(.125,.135,.187)
    if base is not None and upper is not None:
        xyz=f.make('ShaderNodeSeparateXYZ')
        f.link(f.p,xyz.inputs[0])
        height=sub(mul(xyz.outputs['Z'],1/MM),base)
        # The fold retains water and oxide. The sun hits the upper surface.
        crest=_clamp(mul(height,1/max(upper-base,1)))
        wet=gate(sub(add(mul(cloud,24),mul(flake,14)),height),2.,.043)
        streak=noise(.42,.42,.018)
        run=gate(add(mul(streak,.72),mul(cloud,.28)),.505,4.6)
        f.coat(mul(mul(crest,cloud),.24),(.44,.383,.265),.66,None)
        f.coat(mul(run,.28),(.052,.037,.021),.64,0.)
        f.coat(mul(wet,.84),(.055,.026,.013),.73,0.)
        tide=gate(add(add(mul(grain,.49),mul(flake,.51)),mul(wet,.29)),.814,18.)
        f.coat(tide,(.129,.049,.016),.76,0.)
        f.height(tide,.091,.69)
    if not sites:
        return
    closest=None
    for p,r in sites:
        # Do not repeat an artist's mirrored ellipse. Leave empty islands of paint.
        radii=tuple(max(.12,t*rng.uniform(.72,1.1)) for t in r)
        d=mul(f.distance(p,radii),rng.uniform(.79,1.39))
        closest=d if closest is None else op('MINIMUM',closest,d)
    salt=add(mul(sub(grain,.5),2.94),mul(sub(flake,.5),2.28))
    torn=add(salt,mul(sub(cloud,.5),1.84))
    risk=sub(torn,closest)
    oxide=gate(risk,-1.1,1.3)
    primer=gate(risk,-.38,12.)
    bare=gate(risk,-.058,14.)
    bright=gate(risk,.23,6.)
    f.coat(mul(oxide,.54),(.122,.048,.016),.7,0.)
    f.coat(primer,(.092,.033,.012),.64,0.)
    f.coat(bare,(.28,.19,.11),.53,.62)
    f.coat(bright,(.43,.39,.315),.3,1.)
    f.height(primer,.106,.66,True)


def handled(obj,sites,seed):
    """Skin polish and trapped oxide on hardware use a dedicated material."""
    if os.getenv('PROP_CLEAN')=='1':
        return
    obj.active_material=obj.active_material.copy()
    f=aging.Field(obj.active_material)
    grain=_texture(f,(.49,.34,.27),(seed*.117,.32,.81))
    oil=_clamp(f.op('MULTIPLY',f.op('SUBTRACT',grain,.44),3.8))
    f.coat(oil,(.124,.078,.043),.51,.62)
    aging.contact(obj.active_material,sites,primer=None,core=(.438,.386,.323),metal=.92,polish=.21)
