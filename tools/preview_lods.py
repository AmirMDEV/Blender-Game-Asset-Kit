"""Blender background step. Produce view-only LODs for sources without a delivery."""
import bpy, json, sys, traceback, math
import numpy as np
from pathlib import Path


def colour(mat):
    if not mat:
        return (.24,.24,.24)
    value=mat.diffuse_color
    if mat.use_nodes:
        shader=next((n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
        if shader:
            value=shader.inputs['Base Color'].default_value
    return tuple(value[:3])


def preview(job, out):
    bpy.ops.wm.open_mainfile(filepath=job['source'],load_ui=False,use_scripts=False)
    ctx=bpy.context
    dg=ctx.evaluated_depsgraph_get()
    palette={}
    points,faces,colours=[],[],[]
    start=0
    for ob in list(ctx.scene.objects):
        if ob.hide_render or not ob.visible_get() or ob.type not in {'MESH','CURVE','FONT','SURFACE'}:
            continue
        ev=ob.evaluated_get(dg)
        me=ev.to_mesh()
        if not me or not me.polygons:
            ev.to_mesh_clear()
            continue
        v=np.empty((len(me.vertices),3),np.float32)
        me.vertices.foreach_get('co',v.ravel())
        m=np.asarray(ev.matrix_world)
        v=v@m[:3,:3].T+m[:3,3]
        me.calc_loop_triangles()
        t=me.loop_triangles
        f=np.empty((len(t),3),np.int32)
        t.foreach_get('vertices',f.ravel())
        if np.linalg.det(m[:3,:3])<0:
            f=f[:,::-1]
        local=[colour(s) for s in me.materials] or [colour(None)]
        lut=np.array([palette.setdefault(c,len(palette)) for c in local])
        ids=np.empty(len(f),np.int32)
        t.foreach_get('material_index',ids)
        if job.get('crop'):
            keep=(abs(v[f])<.6).all((1,2))
            f,ids=f[keep],ids[keep]
        points.append(v)
        faces.append(f+start)
        colours.append(lut[ids.clip(0,len(lut)-1)])
        start+=len(v)
        ev.to_mesh_clear()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    verts=np.vstack(points)
    tris=np.vstack(faces)
    me=bpy.data.meshes.new('Preview')
    me.from_pydata(verts.tolist(),[],tris.tolist())
    for i in palette:
        me.materials.append(bpy.data.materials.new('Swatch'))
    me.polygons.foreach_set('material_index',np.concatenate(colours).astype(np.int32))
    me.validate()
    me.update()
    ob=bpy.data.objects.new('Preview',me)
    bpy.context.collection.objects.link(ob)
    bpy.context.view_layer.objects.active=ob
    ob.select_set(True)
    # Never write or re-save the source. All reductions happen on this copy.
    original=len(me.polygons)
    near=min(original,45000 if job['primary'] else 9500)
    for level,ratio in enumerate([1,.53,.24]):
        me=ob.data
        goal=max(4,int(near*ratio))
        if len(me.polygons)>goal:
            mod=ob.modifiers.new('Reduce','DECIMATE')
            mod.ratio=goal/len(me.polygons)
            mod.use_collapse_triangulate=True
            bpy.ops.object.modifier_apply(modifier=mod.name)
        me=ob.data
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(65),island_margin=.002,scale_to_bounds=True)
        bpy.ops.object.mode_set(mode='OBJECT')
        me.calc_loop_triangles()
        t=me.loop_triangles
        v=np.empty((len(me.vertices),3),np.float32)
        me.vertices.foreach_get('co',v.ravel())
        f=np.empty((len(t),3),np.int32)
        t.foreach_get('vertices',f.ravel())
        l=np.empty_like(f)
        t.foreach_get('loops',l.ravel())
        uv=np.empty((len(me.loops),2),np.float32)
        me.uv_layers.active.uv.foreach_get('vector',uv.ravel())
        ids=np.empty(len(t),np.int32)
        t.foreach_get('material_index',ids)
        swatches=np.array(list(palette),np.float32)
        np.savez(out/(job['id']+'-'+str(level)+'.npz'),v=v,f=f,c=swatches[ids],uv=uv[l],source=original)
    print('READY',job['id'],original,len(t),flush=True)


if __name__=='__main__':
    manifest,worker,n=sys.argv[sys.argv.index('--')+1:]
    folder=Path(manifest).parent/'previews'
    folder.mkdir(exist_ok=True)
    jobs=[j for j in json.loads(Path(manifest).read_bytes()) if not j['keys']]
    for job in jobs[int(worker)::int(n)]:
        if (folder/(job['id']+'-2.npz')).exists():
            continue
        try:
            preview(job,folder)
        except Exception:
            traceback.print_exc()
            print('FAILED',job['id'],flush=True)
