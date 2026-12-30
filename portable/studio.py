"""Render a rigid prop and its exported copies with identical studio and world-space framing."""
import argparse
import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

VIEWS = {'Hero': (-.32, -1, .37), 'Front': (0, -1, 0), 'Reverse': (.33, 1, .3)}


def load(path):
    if path.suffix.lower() == '.blend':
        bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    elif path.suffix.lower() == '.glb':
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=str(path))
    else:
        raise ValueError('Expected .blend or .glb')
    scene = bpy.context.scene
    if scene.unit_settings.system != 'NONE' and abs(scene.unit_settings.scale_length-1) > 1e-6:
        raise ValueError('Studio expects a metre-based scene at scale 1')
    scene.use_nodes = False
    scene.render.use_compositing = False
    scene.render.use_sequencer = False
    for ob in list(scene.objects):
        if ob.type in {'CAMERA','LIGHT'}:
            bpy.data.objects.remove(ob, do_unlink=True)
    bpy.context.view_layer.update()
    points = []
    deps = bpy.context.evaluated_depsgraph_get()
    for ob in scene.objects:
        if ob.type not in {'MESH','CURVE','FONT','SURFACE'} or ob.hide_render or not ob.visible_get():
            continue
        obj = ob.evaluated_get(deps)
        mesh = obj.to_mesh()
        if mesh and mesh.vertices:
            xyz = np.empty(3*len(mesh.vertices), dtype=np.float32)
            mesh.vertices.foreach_get('co',xyz)
            transform = np.array(obj.matrix_world)
            points.append(xyz.reshape(-1,3) @ transform[:3,:3].T + transform[:3,3])
        obj.to_mesh_clear()
    if not points:
        raise ValueError('No visible product geometry')
    return scene, np.concatenate(points)


def setup(scene, center, scale, samples):
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = samples
    scene.cycles.max_bounces = 5
    scene.cycles.use_denoising = True
    scene.cycles.seed = 7
    scene.cycles.device = 'CPU'
    # Consecutive views share the same meshes, shaders and light tree.
    scene.render.use_persistent_data = True
    prefs = bpy.context.preferences.addons['cycles'].preferences
    for kind in ('OPTIX', 'CUDA', 'HIP', 'METAL'):
        try:
            prefs.compute_device_type = kind
            prefs.refresh_devices()
            if any(d.type == kind for d in prefs.devices):
                for d in prefs.devices:
                    d.use = d.type == kind
                scene.cycles.device = 'GPU'
                if kind == 'OPTIX':
                    try:
                        scene.cycles.denoiser = 'OPTIX'
                    except (TypeError, AttributeError):
                        pass
                break
        except (TypeError,RuntimeError):
            continue
    scene.render.resolution_percentage = 100
    scene.render.pixel_aspect_x = scene.render.pixel_aspect_y = 1
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.render.use_stamp = scene.render.use_border = scene.render.film_transparent = False
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.view_settings.exposure = .1
    scene.view_settings.gamma = 1.
    world = bpy.data.worlds.new('Silver studio')
    scene.world = world
    world.use_nodes = True
    nodes = world.node_tree
    background = nodes.nodes['Background']
    background.inputs[0].default_value = (.44,.48,.52,1)
    background.inputs[1].default_value = .55
    path = Path(bpy.utils.system_resource('DATAFILES')) / 'studiolights/world/studio.exr'
    if path.exists():
        env = nodes.nodes.new('ShaderNodeTexEnvironment')
        env.image = bpy.data.images.load(str(path))
        nodes.links.new(env.outputs[0], background.inputs[0])
    bpy.ops.mesh.primitive_plane_add(size=scale*100, location=(center.x,center.y,center.z-scale*.6))
    plane = bpy.context.object
    ground = bpy.data.materials.new('Slate')
    ground.use_nodes = True
    ground.node_tree.nodes.get('Principled BSDF').inputs[0].default_value = (.135,.155,.18,1)
    plane.data.materials.append(ground)
    for offset, w, h, power, color in (
            ((-.5,-.8,1.2),1.35,.72,30,(1,.94,.86)),
            ((.9,-.75,.17),.19,1.1,10,(.77,.88,1)),
            ((.1,.83,.97),1.48,.19,33,(.78,.87,1)),
            ((-1,.25,.03),.15,.89,7,(1,.94,.89))):
        bpy.ops.object.light_add(type='AREA', location=center+Vector(offset)*scale)
        lamp = bpy.context.object
        lamp.data.shape = 'RECTANGLE'
        lamp.data.size, lamp.data.size_y = scale*w,scale*h
        lamp.data.energy = power*scale**2
        lamp.data.color = color
        lamp.rotation_euler = (-Vector(offset)).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add()
    cam = bpy.context.object
    scene.camera = cam
    cam.data.type = 'ORTHO'
    cam.data.clip_start = scale*.0001
    cam.data.clip_end = scale*100
    return cam,plane


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('master', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--game', type=Path, help='Folder with LOD0.glb to LOD2.glb')
    parser.add_argument('--samples', type=int, default=12)
    parser.add_argument('--width', type=int, default=1440)
    parser.add_argument('--front', choices=['YNEG','XNEG'], default='YNEG')
    parser.add_argument('--ev',type=float,default=.1,help='Fixed shared exposure in stops')
    parser.add_argument('--aspect', type=float, default=1.72, help='Width divided by height, 1 to 3')
    parser.add_argument('--views', nargs='+', choices=tuple(VIEWS), default=tuple(VIEWS))
    parser.add_argument('--detail-mm', type=float, nargs=4, metavar=('X','Y','Z','WIDTH'),
                        help='Centre and frame width for an oblique detail in millimetres')
    parser.add_argument('--proof', action='store_true', help='Add a neutral clay master')
    parser.add_argument('--product', action='store_true', help='Use a long product lens for hero and rear')
    parser.add_argument('--far-layout',action='store_true',help='Preview distance tags before baking')
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    out = args.out.resolve()
    if args.front=='XNEG':
        VIEWS.update(Hero=(-.87,-1,.46),Front=(-1,0,0),Reverse=(.66,1,.35),Detail=(-1,-.42,.27))
    elif args.product:
        VIEWS.update(Hero=(-.45,-1,.37),Reverse=(.5,1,.32))
    out.mkdir(parents=True, exist_ok=False)
    paths = {'Master':args.master.resolve(strict=True)}
    if args.game:
        paths.update({f'LOD{i}':(args.game / f'LOD{i}.glb').resolve(strict=True) for i in range(3)})
    frames = {}
    records = {}
    aspect = args.aspect
    if not 1 <= aspect <= 3:
        parser.error('Use a square or landscape aspect from 1 to 3')
    for name,path in paths.items():
        scene,points = load(path)
        low,high = points.min(0),points.max(0)
        if name == 'Master':
            center = Vector((low+high)/2)
            scale = float(max(high-low))
            floor_z = float(low[2])-scale*.0001
        camera,ground = setup(scene,center,scale,args.samples)
        scene.view_settings.exposure=args.ev
        ground.location.z = floor_z
        records[name] = dict(min_m=low.tolist(),max_m=high.tolist(),vertices=len(points))
        views = list(args.views)
        if args.detail_mm:
            views.append('Detail')
        if name == 'Master' and args.proof:
            views.append('Clay')
        for view in views:
            direction = Vector(VIEWS.get(view,(-.14,-1,.18) if view=='Detail' else VIEWS['Hero'])).normalized()
            rotation = (-direction).to_track_quat('-Z','Y')
            coords = (points-np.array(center)) @ np.asarray(rotation.to_matrix())
            if name == 'Master':
                span = np.ptp(coords,axis=0)
                mid = (coords.max(0)+coords.min(0))/2
                target = center + rotation @ Vector((mid[0],mid[1],0))
                frames[view] = dict(target=list(target), width_m=float(max(span[0],aspect*span[1])*1.12))
                if args.product and view in ('Hero','Reverse'):
                    # Exact lens fit including the nearest projected corners. Use
                    # one master camera pose for every imported game copy.
                    lens=105.
                    half=np.maximum(abs(coords[:,0]-mid[0]),aspect*abs(coords[:,1]-mid[1]))
                    distance=float((coords[:,2]+half*2*1.135*lens/36).max())
                    frames[view].update(distance=distance,lens=lens)
                if view == 'Detail':
                    frames[view] = dict(target=[u*.001 for u in args.detail_mm[:3]],
                                        width_m=args.detail_mm[3]*.001)
                if view == 'Clay':
                    clay = bpy.data.materials.new('Clay inspection')
                    clay.use_nodes = True
                    clay.node_tree.nodes.get('Principled BSDF').inputs[0].default_value=(.43,.46,.49,1)
                    bpy.context.view_layer.material_override = clay
            settings = frames[view]
            camera.rotation_euler = rotation.to_euler()
            camera.data.type='PERSP' if 'lens' in settings else 'ORTHO'
            camera.data.sensor_fit='HORIZONTAL'
            camera.data.sensor_width=36
            camera.data.lens=settings.get('lens',50.)
            camera.location = Vector(settings['target'])+direction*settings.get('distance',scale*3)
            camera.data.ortho_scale = settings['width_m']
            scene.render.resolution_x = args.width
            scene.render.resolution_y = round(args.width/aspect)
            scene.render.filepath = str(out / f'{name}-{view}.png')
            bpy.ops.render.render(write_still=True)
            if args.far_layout and name=='Master' and view=='Hero':
                # Remove short-range geometry without changing the beauty render.
                # Final atlas coverage and actual LODs still require GLB review.
                omitted=[ob for ob in scene.objects if ob.get('game_lod',2)<2 and not ob.hide_render]
                for ob in omitted:ob.hide_render=True
                scene.render.filepath=str(out/'FarLayout.png')
                scene.render.resolution_x=480
                scene.render.resolution_y=round(480/aspect)
                bpy.ops.render.render(write_still=True)
                for ob in omitted:ob.hide_render=False
    (out/'Studio.json').write_text(json.dumps(dict(frames=frames,models=records),indent=2),encoding='utf8')


if __name__=='__main__':
    main()
