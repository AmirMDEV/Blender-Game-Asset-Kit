"""Render registered material, clay and triangle views from a batch in Blender."""
import bpy
from mathutils import Vector
import numpy as np
from pathlib import Path
import json,sys,time,traceback
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'portable'))
from studio import load,setup


def treatment(wires):
    mat=bpy.data.materials.new('Triangle view' if wires else 'Neutral clay')
    mat.use_nodes=True
    tree=mat.node_tree
    bs=tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(.25,.25,.25,1)
    bs.inputs['Roughness'].default_value=.62
    if wires:
        wire=tree.nodes.new('ShaderNodeWireframe')
        wire.use_pixel_size=True
        wire.inputs['Size'].default_value=.66
        mix=tree.nodes.new('ShaderNodeMixRGB')
        facing=tree.nodes.new('ShaderNodeLayerWeight')
        shade=tree.nodes.new('ShaderNodeMixRGB')
        shade.inputs[1].default_value=(.037,.048,.064,1)
        shade.inputs[2].default_value=(.15,.196,.23,1)
        tree.links.new(facing.outputs['Facing'],shade.inputs[0])
        tree.links.new(shade.outputs[0],mix.inputs[1])
        mix.inputs[2].default_value=(.92,.975,1.,1)
        tree.links.new(wire.outputs[0],mix.inputs[0])
        emit=tree.nodes.new('ShaderNodeEmission')
        tree.links.new(mix.outputs[0],emit.inputs['Color'])
        tree.links.new(emit.outputs[0],tree.nodes.get('Material Output').inputs['Surface'])
    return mat


def view_normals():
    """Encode the shaded camera-space normal as RGB, with +Z toward the viewer."""
    mat=bpy.data.materials.new('View normals')
    mat.use_nodes=True
    tree=mat.node_tree
    geom=tree.nodes.new('ShaderNodeNewGeometry')
    transform=tree.nodes.new('ShaderNodeVectorTransform')
    transform.vector_type='NORMAL'
    transform.convert_from='WORLD'
    transform.convert_to='CAMERA'
    tree.links.new(geom.outputs['Normal'],transform.inputs[0])
    rgb=tree.nodes.new('ShaderNodeVectorMath')
    rgb.operation='MULTIPLY_ADD'
    # Cycles camera coordinates use positive depth into the scene.
    rgb.inputs[1].default_value=(.5,.5,-.5)
    rgb.inputs[2].default_value=(.5,.5,.5)
    tree.links.new(transform.outputs[0],rgb.inputs[0])
    emit=tree.nodes.new('ShaderNodeEmission')
    tree.links.new(rgb.outputs[0],emit.inputs[0])
    tree.links.new(emit.outputs[0],tree.nodes.get('Material Output').inputs['Surface'])
    return mat


def render(row):
    path=Path(row['file'])
    dest=Path(row['output'])
    dest.mkdir(exist_ok=True,parents=True)
    names=['normal'] if row.get('normalOnly') else ['final','grey','wire']
    if not row.get('rerender') and all((dest/(key+'.webp')).exists() for key in names) and (dest/'view.json').exists():
        return
    scene,points=load(path)
    # An explicitly labelled crop changes only the framing of a failed draft.
    if 'frameBounds' in row:
        lo,hi=np.array(row['frameBounds'])
        points=points[((points>=lo)&(points<=hi)).all(axis=1)]
        if not points.size:
            raise ValueError('No mesh vertices inside the requested framing bounds')
    low,high=points.min(0),points.max(0)
    center=Vector((low+high)*.5)
    scale=float(max(high-low))
    objs=[o for o in scene.objects if o.type in {'MESH','CURVE','FONT','SURFACE'} and not o.hide_render and o.visible_get()]
    camera,ground=setup(scene,center,scale,8)
    ground.location.z=float(low[2])-scale*.0001
    scene.view_settings.exposure=-.32
    scene.render.film_transparent=False
    scene.render.image_settings.file_format='WEBP'
    scene.render.image_settings.quality=93
    scene.render.resolution_x=row.get('width',800)
    scene.render.resolution_y=round(scene.render.resolution_x/1.13)
    scene.cycles.max_bounces=4
    scene.cycles.use_adaptive_sampling=False
    aspect=scene.render.resolution_x/scene.render.resolution_y
    direction=Vector(row.get('direction',[-.49,-1,.36])).normalized()
    rot=(-direction).to_track_quat('-Z','Y')
    coords=(points-np.array(center))@np.asarray(rot.to_matrix())
    mid=(coords.max(0)+coords.min(0))/2
    target=center+rot@Vector((mid[0],mid[1],0.))
    half=np.maximum(abs(coords[:,0]-mid[0]),aspect*abs(coords[:,1]-mid[1]))
    distance=float((coords[:,2]+half*2*1.14*100/36).max())
    camera.data.type='PERSP'
    camera.data.lens=100
    camera.data.sensor_fit='HORIZONTAL'
    camera.data.sensor_width=36
    camera.location=target+direction*distance
    camera.rotation_euler=rot.to_euler()
    bpy.context.view_layer.material_override=None
    for key in names:
        if key!='final':
            override=view_normals() if key=='normal' else treatment(key=='wire')
            for obj in objs:
                if not obj.material_slots:obj.data.materials.append(override)
                for slot in obj.material_slots:slot.material=override
        if key in ('wire','normal'):
            scene.world=bpy.data.worlds.new('Graphite')
            scene.world.color=(.012,.016,.022)
            ground.hide_render=True
            scene.cycles.max_bounces=0
        if key=='normal':
            scene.view_settings.view_transform='Raw'
            scene.view_settings.look='None'
            scene.view_settings.exposure=0
            scene.world.color=(.38,.38,.38)
        scene.cycles.samples={'final':10,'grey':6,'wire':14,'normal':6}[key]
        scene.cycles.use_denoising=key in ('final','grey')
        scene.render.filepath=str(dest/(key+'.webp'))
        bpy.ops.render.render(write_still=True)
    (dest/'view.json').write_text(json.dumps(dict(camera=list(camera.location),target=list(target),vertices=len(points),objects=len(objs),lens=100)))


if __name__=='__main__':
    failures=[]
    for row in json.loads(Path(sys.argv[-1]).read_bytes()):
        t=time.monotonic()
        try:render(row)
        except Exception as ex:
            traceback.print_exc()
            failures.append(row['output'])
            print('GALLERY-FAIL',row['output'],str(ex),flush=True)
        else:print('GALLERY-OK',row['output'],round(time.monotonic()-t,2),flush=True)
    if failures:raise RuntimeError('Failed to render '+repr(failures))
