import sys,bpy,json
from pathlib import Path
from mathutils import Vector
p,dest,*tail=sys.argv[sys.argv.index('--')+1:]
dest=Path(dest).resolve()
dest.mkdir(parents=True,exist_ok=False)
job='match'
args=[None,None,None]+tail
if Path(p).suffix.lower()=='.blend':bpy.ops.wm.open_mainfile(filepath=str(Path(p).resolve()),load_ui=False,use_scripts=False)
else:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(Path(p).resolve()))
scene=bpy.context.scene
def base(name):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    mat.use_backface_culling=True
    return mat,mat.node_tree,mat.node_tree.nodes.get('Principled BSDF')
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

studio()
