"""Geometry readback, independent of shader graphs."""
import bpy,numpy as np,json,hashlib
from mathutils import Vector
def mesh_signature():
    h=hashlib.sha256()
    def add(label,data):
        x=np.ascontiguousarray(data)
        h.update(json.dumps([label,x.shape,x.dtype.str]).encode()+b'\0')
        h.update(x.tobytes())
    def field(items,name,k,dtype):
        a=np.empty(len(items)*k,dtype=dtype)
        items.foreach_get(name,a)
        add(name,a)
    objects=sorted((o for o in bpy.context.scene.objects if o.type=='MESH'),key=lambda o:o.name)
    scale=bpy.context.scene.unit_settings.scale_length
    add('metres',np.array([scale],'<f8'))
    tris=0
    for ob in objects:
        if ob.modifiers or ob.data.shape_keys or ob.constraints or ob.animation_data:
            raise ValueError('Unexpected geometry driver on '+ob.name)
        m=ob.data
        add(ob.name,np.array(ob.matrix_world,'<f4'))
        field(m.vertices,'co',3,'<f4')
        field(m.edges,'vertices',2,'<i4')
        field(m.edges,'use_seam',1,'?')
        field(m.edges,'use_edge_sharp',1,'?')
        field(m.polygons,'loop_start',1,'<i4')
        field(m.polygons,'use_smooth',1,'?')
        field(m.loops,'vertex_index',1,'<i4')
        field(m.corner_normals,'vector',3,'<f4')
        for uv in m.uv_layers:
            if uv.name in ('PrintStencil','UV0'):
                add('UV layer',np.frombuffer(uv.name.encode(),dtype='u1'))
                field(uv.data,'uv',2,'<f4')
        if m.attributes.get('smooth_group'):
            field(m.attributes['smooth_group'].data,'value',1,'<i4')
        tris+=len(m.loops)-2*len(m.polygons)
    return dict(meshes=len(objects),triangles=tris,geometry=h.hexdigest())

def frame_example():
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type!='VIEW_3D':continue
            view=area.spaces.active
            if not view.region_3d:continue
            view.clip_start=.001
            view.clip_end=100
            view.lens=59
            view.overlay.show_overlays=False
            view.shading.type='MATERIAL'
            view.shading.use_scene_lights=False
            view.shading.use_scene_world=False
            view.shading.studiolight_background_alpha=0
            view.shading.studiolight_rotate_z=.3
            rv=view.region_3d
            rv.view_perspective='PERSP'
            rv.view_location=(0,0,.156)
            rv.view_rotation=Vector((-.54,1.08,-.42)).to_track_quat('-Z','Y')
            rv.view_distance=.635
