"""Common Blender 5.3 background assembly, studio and runtime exporter."""
import json
import sys
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector

args=sys.argv[sys.argv.index('--')+1:]
job,src,dest=args[:3]
sys.path.insert(0,str(Path(__file__).resolve().parent))
from signature import mesh_signature,frame_example
fourth=third=True
product='Relay04'
src=Path(src).resolve()
dest=Path(dest).resolve()
if not bpy.app.background or bpy.data.filepath or bpy.context.scene.objects:
    raise ValueError('Use Blender background with --empty')
dest.mkdir(exist_ok=False,parents=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene.unit_settings.scale_length=1
def base(name):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    mat.use_backface_culling=True
    return mat,mat.node_tree,mat.node_tree.nodes.get('Principled BSDF')

def make_mesh(name,p,f,n,uv,mat,collection=None,quads=()):
    m=bpy.data.meshes.new(name)
    if quads:
        paired=set(quads);polys=[]
        for i,tri in enumerate(f.tolist()):
            if i-1 in paired:continue
            if i in paired:
                # Find the oriented perimeter of the two triangles.
                edges=set()
                for t in (tri,f[i+1].tolist()):
                    for a,b in zip(t,t[1:]+t[:1]):
                        if (b,a) in edges:edges.remove((b,a))
                        else:edges.add((a,b))
                follow=dict(edges);face=[tri[0]]
                for _ in range(3):face.append(follow[face[-1]])
                polys.append(face)
            else:polys.append(tri)
    else:polys=f.tolist()
    m.from_pydata(p.tolist(),[],polys)
    m.update()
    if m.validate(verbose=False):raise ValueError('Invalid topology '+name)
    ob=bpy.data.objects.new(name,m)
    (collection or scene.collection).objects.link(ob)
    m.materials.append(mat)
    if not fourth or np.any(uv):
        layer=m.uv_layers.new(name='PrintStencil' if fourth else 'UV0')
        idx=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',idx)
        layer.data.foreach_set('uv',np.ascontiguousarray(uv[idx].astype('f')).ravel())
    m.polygons.foreach_set('use_smooth',np.ones(len(m.polygons),dtype=bool))
    m.normals_split_custom_set_from_vertices(n.tolist())
    m.update()
    return ob

def load_master():
    global optics
    if third:optics=json.loads((src/'Optics.json').read_text())
    data=np.load(src/'Master.npz',allow_pickle=False)


    palette=json.loads(str(data['fin']))
    p=data['pos']*.001;f=data['face'];n=data['norm'];u=data['uv']
    mats={};groups={}
    a=b=0
    pairs=json.loads(str(data['pairs'])) if fourth else {}
    for number,(group,name,mat,axis,chart,v,t) in enumerate(json.loads(str(data['desc']))):
        if group not in groups:
            col=bpy.data.collections.new(group)
            scene.collection.children.link(col)
            groups[group]=col
        key=(mat,bool(chart))
        if key not in mats:mats[key]=base(mat+(' • print' if chart else ''))[0]
        make_mesh(name,p[a:a+v],f[b:b+t],n[a:a+v],u[a:a+v],mats[key],groups[group],pairs[number] if fourth else ())
        a+=v;b+=t
    bpy.context.view_layer.update()
    return len(f)

def aim(obj,center=(0,0,.15)):
    obj.rotation_euler=(Vector(center)-obj.location).to_track_quat('-Z','Y').to_euler()

def studio():
    scene.render.engine='CYCLES'
    scene.cycles.samples=int(args[3]) if len(args)>3 else 16
    scene.cycles.max_bounces=5
    scene.cycles.use_denoising=True
    scene.cycles.seed=13
    prefs=bpy.context.preferences.addons['cycles'].preferences
    for backend in ('OPTIX','CUDA'):
        try:
            prefs.compute_device_type=backend;prefs.refresh_devices()
            if any(d.type==backend for d in prefs.devices):
                for d in prefs.devices:d.use=d.type==backend
                scene.cycles.device='GPU'
                break
        except Exception:pass
    scene.render.threads_mode='FIXED';scene.render.threads=8
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.world=bpy.data.worlds.new('Cyclorama')
    scene.world.use_nodes=True
    wt=scene.world.node_tree
    env=wt.nodes.new('ShaderNodeTexEnvironment');env.location=(-390,50)
    path=Path(bpy.utils.system_resource('DATAFILES'))/'studiolights/world/studio.exr'
    if path.exists():
        env.image=bpy.data.images.load(str(path))
        wt.links.new(env.outputs[0],wt.nodes['Background'].inputs[0])
    wt.nodes['Background'].inputs[1].default_value=.48
    bpy.ops.mesh.primitive_plane_add(size=100,location=(0,0,-.000015))
    floor=bpy.context.object
    ground,tree,bs=base('Clay studio')
    bs.inputs['Base Color'].default_value=(.17,.184,.20,1)
    bs.inputs['Roughness'].default_value=.69
    floor.data.materials.append(ground)
    lights=[]
    for xyz,color,w,h,power in [((-.46,-.49,.85),(1,.944,.84),.63,.82,15.8),
        ((.68,-.32,.47),(.74,.865,1),.21,.72,3.4),
        ((.09,.64,.77),(.87,.946,1),.85,.21,18),
        ((-.48,.26,.41),(1,.97,.88),.24,.39,3.0)]:
        bpy.ops.object.light_add(type='AREA',location=xyz)
        light=bpy.context.object
        light.data.shape='RECTANGLE'
        light.data.size=w;light.data.size_y=h
        light.data.color=color;light.data.energy=power
        aim(light)
        lights.append(light)
    bpy.ops.object.camera_add()
    cam=bpy.context.object;scene.camera=cam
    views={'Hero':((.54,-1.08,.57),(.0,0,.15),81),
           'Front':((0,-1.15,.16),(0,0,.16),82),
           'Rear':((-.61,1.03,.56),(0,0,.15),80),
           'Controls':((.125,-.664,.224),(-.002,-.104,.111),62),
           'Grazing':((.82,-.78,.48),(0,0,.15),73),
           'Handle':((.5,-.44,.62),(0,.0,.261),78),
           'Side':((1.10,0,.16),(0,0,.16),83)}
    width=int(args[4]) if len(args)>4 else 1080
    # Restore the neutral rig on each camera change. A previous grazing shot
    # must never alter the next reference frame.
    baseline=[(light.location.copy(),light.rotation_euler.copy(),light.data.energy,
               light.data.size,light.data.size_y) for light in lights]
    for view in args[5:] or ['Hero']:
        for light,(loc,rot,energy,w,h) in zip(lights,baseline):
            light.location=loc
            light.rotation_euler=rot
            light.data.energy=energy
            light.data.size=w
            light.data.size_y=h
        wt.nodes['Background'].inputs[1].default_value=.48
        if job=='relight':
            # Diagnostic rigs stay out of both saved files and matched views.
            xyz,target,lens=views['Hero' if view=='Overcast' else 'Handle']
            for l in lights:l.data.energy=0
            if view=='Overcast':
                lights[0].location=(0,-.24,1.1)
                lights[0].data.size=2.4;lights[0].data.size_y=1.9
                lights[0].data.energy=57;aim(lights[0])
                wt.nodes['Background'].inputs[1].default_value=.35
            elif view in ('StripLeft','StripCentre','StripRight'):
                index=['StripLeft','StripCentre','StripRight'].index(view)
                wt.nodes['Background'].inputs[1].default_value=.19
                lights[0].location=(-.71+.43*index,.41,.86)
                lights[0].data.size=.088;lights[0].data.size_y=.85
                lights[0].data.energy=11
                aim(lights[0],(0,0,.25))
            elif view=='Lens':
                xyz=(.101,-.41,.194);target=(.006,-.109,.155);lens=77
                wt.nodes['Background'].inputs[1].default_value=.24
                lights[0].location=(-.07,-.75,.117)
                lights[0].data.size=.041;lights[0].data.size_y=.32
                lights[0].data.energy=.51;aim(lights[0],(.047,-.11,.166))
            else:raise ValueError('Unknown diagnostic '+view)
        else:
            xyz,target,lens=views[view]
        cam.location=xyz;cam.data.lens=lens;aim(cam,target)
        cam.data.type='ORTHO' if view in ('Front','Side') else 'PERSP'
        cam.data.ortho_scale=.478
        if view=='Grazing':
            lights[0].data.energy=1.4
            lights[1].location=(.63,.025,.45);lights[1].data.energy=10
            aim(lights[1])
        scene.render.resolution_x=width;scene.render.resolution_y=round(width*.8)
        scene.render.filepath=str(dest/(view+'.png'))
        bpy.ops.render.render(write_still=True)
        print('@@JSON@@'+json.dumps(dict(ok=True,view=view,device=scene.cycles.device,render=scene.render.filepath)),flush=True)

def save(name):
    if 'FINISHED' not in bpy.ops.wm.save_as_mainfile(filepath=str(dest/name),compress=True):
        raise RuntimeError('Save failed')
    print('@@JSON@@'+json.dumps(dict(ok=True,saved=name,meshCount=len(bpy.data.meshes))),flush=True)

def game_material(level):
    mat,tree,bs=base(product+'_PBR_'+str(level) if third else 'Relay_02_PBR_'+str(level))
    def tex(label,position):
        node=tree.nodes.new('ShaderNodeTexImage')
        node.location=position
        image=bpy.data.images.load(str(src/'Bakes'/f'L{level}_{label}.png'))
        if label not in ('Base','Emission'):image.colorspace_settings.name='Non-Color'
        image.pack()
        node.image=image
        return node.outputs[0]
    ln=tree.links.new
    ln(tex('Base',(-720,550)),bs.inputs['Base Color'])
    normal=tree.nodes.new('ShaderNodeNormalMap');normal.location=(-375,-310)
    ln(tex('Normal',(-720,-300)),normal.inputs['Color'])
    ln(normal.outputs[0],bs.inputs['Normal'])
    orm=tex('ORM',(-930,125))
    sep=tree.nodes.new('ShaderNodeSeparateColor');sep.location=(-510,40)
    ln(orm,sep.inputs[0]);ln(sep.outputs[1],bs.inputs['Roughness']);ln(sep.outputs[2],bs.inputs['Metallic'])
    # Blender glTF exporter recognises this optional occlusion socket.
    group=bpy.data.node_groups.get('glTF Material Output')
    if group is None:
        group=bpy.data.node_groups.new('glTF Material Output','ShaderNodeTree')
        group.interface.new_socket(name='Occlusion',in_out='INPUT',socket_type='NodeSocketFloat')
    occ=tree.nodes.new('ShaderNodeGroup');occ.node_tree=group;occ.location=(-330,340)
    ln(sep.outputs[0],occ.inputs['Occlusion'])
    ln(tex('Emission',(-780,-665)),bs.inputs['Emission Color'])
    bs.inputs['Emission Strength'].default_value=1
    return mat

def runtime():
    objects=[]
    for level in range(3):
        name=product+'_LOD'+str(level)
        data=np.load(src/'Retopology'/(name+'.npz'),allow_pickle=False)
        m=bpy.data.meshes.new(name)
        m.from_pydata((data['pos']*.001).tolist(),[],data['face'].tolist())
        m.update()
        if m.validate(verbose=False):raise ValueError('Invalid topology '+name)
        ob=bpy.data.objects.new(name,m);scene.collection.objects.link(ob)
        if job!='basis':m.materials.append(game_material(level))
        layer=m.uv_layers.new(name='UV0')
        layer.data.foreach_set('uv',data['uv'].ravel())
        m.polygons.foreach_set('use_smooth',np.ones(len(m.polygons),dtype=bool))
        if fourth:
            sharp,seams=[set(map(tuple,data[key])) for key in ('sharp','seams')]
            for e in m.edges:
                key=tuple(sorted(e.vertices))
                e.use_edge_sharp=key in sharp
                e.use_seam=key in seams
            groups=m.attributes.new('smooth_group','INT','FACE')
            groups.data.foreach_set('value',data['smooth'].astype(np.int32))
        m.normals_split_custom_set(data['norm'].reshape(-1,3).tolist())
        m.update()
        bpy.context.view_layer.update()
        if fourth:
            m.calc_tangents(uvmap='UV0')
            buf={}
            for kind,k in [('normal',3),('tangent',3),('bitangent_sign',1)]:
                x=np.empty(k*len(m.loops),'f')
                m.loops.foreach_get(kind,x)
                buf[kind]=x.reshape(-1,3,k)
            path='LOD%d.npz'%level
            if job=='basis':
                np.savez_compressed(dest/path,**buf)
                continue
            with np.load(src/'Basis'/path) as baked:
                if any(not np.allclose(baked[k],v,atol=1e-6) for k,v in buf.items()):
                    raise ValueError('Tangent basis changed after bake')
        bpy.context.view_layer.objects.active=ob
        ob.select_set(True)
        result=bpy.ops.export_scene.gltf(filepath=str(dest/(name+'.glb')),export_format='GLB',use_selection=True,
                   export_animations=False,export_yup=True,export_normals=True,export_tangents=True,export_lights=False,export_cameras=False)
        if 'FINISHED' not in result:raise ValueError('Failed GLB export')
        ob.select_set(False);ob.hide_render=level>0;ob.hide_set(level>0)
        objects.append(ob)
    if job=='basis':
        print('@@JSON@@'+json.dumps(dict(ok=True,levels=3,basis='MikkTSpace')))
        return
    bpy.context.view_layer.objects.active=objects[0]
    objects[0].select_set(True)
    save(product+'_Game.blend')
    if len(args)>3:studio()

if job in ('clay','master'):
    root=src
    src=root/'Design'
    load_master()
    if job=='clay':
        mat,_,bs=base('Clay')
        bs.inputs['Base Color'].default_value=(.34,.34,.34,1)
        bs.inputs['Roughness'].default_value=.36
        for ob in scene.objects:ob.data.materials[0]=mat
        (dest/'Geometry.json').write_text(json.dumps(mesh_signature()))
    else:
        from nodes import assemble
        assemble(root,dest)
        if mesh_signature()!=json.loads((root/'Clay/Geometry.json').read_text()):raise ValueError('Clay differs')
        save(product+'_Master.blend')
    studio()
if job in ('basis','runtime'):runtime()
if job=='inspect':
    file=src/args.pop(5)
    if 'FINISHED' not in bpy.ops.import_scene.gltf(filepath=str(file)):raise ValueError('Cannot reimport')
    studio()
if job=='relight':
    bpy.ops.wm.open_mainfile(filepath=str(src/'Master/Relay04_Master.blend'),load_ui=False,use_scripts=False)
    scene=bpy.context.scene
    studio()
if job=='proof':
    result={}
    for name in ['Master','Game']:
        bpy.ops.wm.open_mainfile(filepath=str(src/name/f'Relay04_{name}.blend'),load_ui=False,use_scripts=False)
        scene=bpy.context.scene
        import hashlib
        im=[v for v in bpy.data.images if v.source=='FILE']
        if not all(v.packed_file for v in im):raise ValueError('Unpacked data')
        maps={hashlib.sha256(v.packed_file.data).hexdigest() for v in im}
        expected=(set(json.loads((src/'Master/Lock.json').read_text())['maps'].values()) if name=='Master' else
            {hashlib.sha256((src/'Bakes'/f'L{i}_{role}.png').read_bytes()).hexdigest() for i in range(3) for role in ('Normal','Base','ORM','Emission')})
        if maps!=expected:raise ValueError('Wrong map data')
        result[name]=dict(**mesh_signature(),maps=len(im))
    (dest/'Packed.json').write_text(json.dumps(result,indent=2))
