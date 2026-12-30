"""New packed materials on the verified source. No geometry operators."""
import json,re,bpy,numpy as np
from finish import PLANES,zone,palette,sha
from signature import mesh_signature,frame_example

def surface(key,spec,images,optics):
    kind,z,ink=key
    color,rough,metal,grain=spec
    def linear(c):return [v/3294.6 if v<=10 else ((v/255+.055)/1.055)**2.4 for v in bytes.fromhex(c)]+[1]
    mat=bpy.data.materials.new('Field | '+z+' | '+kind+(' | ink' if ink else ''))
    mat.use_nodes=True
    mat.diffuse_color=linear(color)
    mat.use_backface_culling=kind!='clear'
    tree=mat.node_tree
    nodes=tree.nodes
    nodes.clear()
    def node(t,x,y,title=''):
        o=nodes.new('ShaderNode'+t);o.location=(x,y);o.label=title
        return o
    def wire(val,inp):
        if isinstance(val,bpy.types.NodeSocket):tree.links.new(val,inp)
        else:inp.default_value=val
    def math(op,x,y,*values,label=''):
        o=node('Math',x,y,label);o.operation=op
        for i,s in enumerate(values):wire(s,o.inputs[i])
        return o.outputs[0]
    def blend(x,y,a,b,t,label):
        o=node('MixRGB',x,y,label)
        for i,s in enumerate((t,a,b)):wire(s,o.inputs[i])
        return o.outputs[0]
    bs=node('BsdfPrincipled',790,320,'Substrate • '+kind)
    out=node('OutputMaterial',1320,320)
    wire(bs.outputs[0],out.inputs[0])
    coord=node('TexCoord',-1610,240)
    def sample(name,y):
        u,v,a,b,w,h,_=PLANES[name]
        uv=node('CombineXYZ',-1040,y,'Object projection in mm')
        for i,(axis,ofs,span) in enumerate([(u,a,w),(v,b,h)]):
            dot=node('VectorMath',-1400,y-230*i);dot.operation='DOT_PRODUCT'
            wire(coord.outputs['Object'],dot.inputs[0]);wire(axis,dot.inputs[1])
            wire(math('MULTIPLY_ADD',-1220,y-230*i,dot.outputs['Value'],1000/span,-ofs/span),uv.inputs[i])
        tex=node('TexImage',-855,y,name+' • contact, gloss, height')
        tex.image=images[name];tex.extension='EXTEND'
        wire(uv.outputs[0],tex.inputs[0])
        return tex.outputs[0]
    data=sample(z,320)
    if z in ('Deck','Console','Sill','Back','Intake','Exhaust','Skids'):
        xyz=node('SeparateXYZ',-1008,-340);wire(coord.outputs['Normal'],xyz.inputs[0])
        axis=2 if z in ('Deck','Skids') else 0 if z in ('Intake','Exhaust') else 1
        f=math('ABSOLUTE',-808,-384,xyz.outputs[axis])
        data=blend(-557,292,(0,128/255,128/255,1),data,f,'Fade on perpendicular walls')
    if kind=='anodised':
        xyz=node('SeparateXYZ',-850,-690);wire(coord.outputs['Normal'],xyz.inputs[0])
        f=math('ABSOLUTE',-645,-690,xyz.outputs[1])
        data=blend(-554,237,sample('Along',-180),data,f,'Brush around the return')
        bs.inputs['Anisotropic'].default_value=.52
        tangent=node('VectorMath',255,-750,'Bend tangent');tangent.operation='CROSS_PRODUCT'
        geo=node('NewGeometry',38,-765)
        wire(geo.outputs['Normal'],tangent.inputs[0]);wire((0,1,.07),tangent.inputs[1])
        wire(tangent.outputs[0],bs.inputs['Tangent'])
    elif kind in ('metal','bolt'):bs.inputs['Anisotropic'].default_value=.28
    split=node('SeparateColor',-340,320,'Deposit / Δ roughness / relief')
    wire(data,split.inputs[0])
    residue=split.outputs[0]
    delta=math('MULTIPLY_ADD',-100,140,split.outputs[1],.8,rough-.8*128/255,label='Perceptual roughness')
    albedo=linear(color)
    if kind in ('glass','green'):residue=0;delta=rough
    if z.startswith('Toe') and kind=='rubber':
        residue=math('MULTIPLY',-103,560,residue,.38,label='Sliding land')
    if metal:
        residue=math('MULTIPLY',-99,524,residue,.56)
        wire(math('SUBTRACT',359,99,metal,residue),bs.inputs['Metallic'])
    if kind in ('rubber','seal','grip','tray','orange'):bs.inputs['IOR'].default_value=optics['siliconeIOR']
    elif not metal:bs.inputs['IOR'].default_value=optics['polycarbonateIOR']
    if kind=='green':
        wire(albedo,bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=1.6
    if ink:
        tex=node('TexImage',-546,913,'Locked pad print')
        tex.image=images['Print'];tex.extension='CLIP'
        if kind=='glass':
            wire(tex.outputs[0],bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=1.4
            bs.inputs['Coat Weight'].default_value=.48;bs.inputs['Coat Roughness'].default_value=.105
    base=blend(178,552,albedo,(.263,.203,.144,1),residue,'Dry mineral transfer')
    if ink:base=blend(438,572,base,tex.outputs[0],tex.outputs['Alpha'],'Protect artwork')
    wire(base,bs.inputs['Base Color'])
    wire(delta,bs.inputs['Roughness'])
    if kind not in ('clear','glass','green'):
        noise=node('TexNoise',-344,-170,'Mould grain')
        noise.inputs['Scale'].default_value=3140 if kind in ('grip','rubber') else 2060
        noise.inputs['Detail'].default_value=2.6
        wire(coord.outputs['Object'],noise.inputs[0])
        grainnode=node('Bump',-65,-284,'Microstructure')
        grainnode.inputs['Distance'].default_value=.000195
        grainnode.inputs['Strength'].default_value=grain
        wire(noise.outputs[0],grainnode.inputs['Height'])
        bump=node('Bump',356,-255,'Working relief • 160 µm span')
        bump.inputs['Distance'].default_value=.00016
        bump.inputs['Strength'].default_value=1
        wire(split.outputs[2],bump.inputs['Height']);wire(grainnode.outputs[0],bump.inputs['Normal'])
        wire(bump.outputs[0],bs.inputs['Normal'])
    if kind=='clear':
        # Thin transparent sheet. Reflect only on its outer face.
        see=node('BsdfTransparent',810,696)
        reflected=node('BsdfAnisotropic',795,1030,'Polycarbonate reflection')
        wire(delta,reflected.inputs['Roughness'])
        f=node('Fresnel',409,1020);f.inputs[0].default_value=optics['polycarbonateIOR']
        side=node('NewGeometry',155,1250)
        weight=math('SUBTRACT',605,1160,f.outputs[0],side.outputs['Backfacing'])
        weight.node.use_clamp=True
        sheet=node('MixShader',1108,810);wire(weight,sheet.inputs[0]);wire(see.outputs[0],sheet.inputs[1]);wire(reflected.outputs[0],sheet.inputs[2])
        wire(sheet.outputs[0],out.inputs[0])
        nodes.remove(bs)
    return mat

def assemble(root,dest):
    before=mesh_signature()
    old_mats=list(bpy.data.materials)
    old_images=list(bpy.data.images)
    design=root/'Design'
    optics=json.loads((design/'Optics.json').read_text())
    fin=palette(json.loads(str(np.load(design/'Master.npz')['fin'])))
    maps={}
    for name in ['Print',*PLANES]:
        im=bpy.data.images.load(str(design/(name+'.png')),check_existing=False)
        if name!='Print':im.colorspace_settings.name='Non-Color'
        im.pack();maps[name]=im
    assigned={};counts={}
    for ob in bpy.context.scene.objects:
        if ob.type!='MESH':continue
        group=ob.users_collection[0].name
        part=re.sub(r'\.\d+$','',ob.name)
        kind=ob.data.materials[0].name.split(' •')[0]
        z=zone(group,part)
        key=(kind,z,bool(ob.data.uv_layers.get('PrintStencil')))
        if key not in assigned:assigned[key]=surface(key,fin[kind],maps,optics)
        ob.data.materials[0]=assigned[key]
        counts[z]=counts.get(z,0)+1
    for mat in old_mats:
        if not mat.users:bpy.data.materials.remove(mat)
    for im in old_images:
        if not im.users and im.source=='FILE':bpy.data.images.remove(im)
    if set(counts)!=set(PLANES)-{'Along'}:raise ValueError(str(counts))
    frame_example()
    bpy.context.view_layer.update()
    after=mesh_signature()
    if before!=after:raise ValueError('Modelling changed in surface pass')
    (dest/'Lock.json').write_text(json.dumps(dict(before=before,after=after,materials=len(assigned),
        assigned=counts,maps={k:sha(design/(k+'.png')) for k in maps}),indent=2))
    print('Field material sets',len(assigned),counts,flush=True)
