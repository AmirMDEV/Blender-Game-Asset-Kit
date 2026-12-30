"""Second pass when review calls for more material response or measured uniform scale."""
import sys, json
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
import craft, foundry, aging, exposure, make_target, fit_probe, identity


def detail(spec,master):
    # The base run already computed shelter and wiped paths. Add local damage at
    # the projecting boundary nearest each contact and at the exposed front rim.
    info={}
    byname={p[0]:p for p in spec['parts']}
    for index,ob in enumerate(sorted(bpy.context.scene.objects,key=lambda o:o.name)):
        if ob.name not in byname or ob.get('game_ink') or not ob.active_material:continue
        material=spec['materials'][byname[ob.name][1]]
        rubber=material[5]=='rubber'
        metal=material[3]>.5
        process='moulded' if rubber else ('metal' if metal else 'coated')
        points=[v.co/ .001 for v in ob.data.vertices]
        lo=Vector(tuple(min(p[i] for p in points) for i in range(3)))
        hi=Vector(tuple(max(p[i] for p in points) for i in range(3)))
        span=max(hi-lo)
        hits=spec['contacts'].get(ob.name,[])
        if not hits and span<spec['size']*.20:continue
        # A rolled return with a large screen footprint remains visible at the
        # last switch. Preserve the seam even when its wall thickness is tiny.
        if (byname[ob.name][3]=='tube' and span/spec['size']>.32 and
                not ob.get('game_ink')):
            ob['game_lod']=2
        if 'glass' in byname[ob.name][1].casefold():
            # Opaque lens proxy. Dust collects at its lower gasket and
            # soot near the cowl. Never reveal a metal substrate on glass.
            ob.active_material=ob.active_material.copy()
            field=aging.Field(ob.active_material)
            noise=exposure._texture(field,(.115,.11,.12),(2.6,8.4,1.1))
            streak=exposure._texture(field,(.42,.42,.021),(.93,1.,-3.))
            xyz=field.make('ShaderNodeSeparateXYZ')
            field.link(field.p,xyz.inputs[0])
            z=field.op('SUBTRACT',field.op('MULTIPLY',xyz.outputs['Z'],1000.),lo.z)
            z=field.op('MULTIPLY',z,1/max(hi.z-lo.z,.01))
            edge=field.op('ABSOLUTE',field.op('SUBTRACT',z,.5))
            deposit=field.op('ADD',field.op('MULTIPLY',noise,.18),edge)
            deposit=field.op('ADD',deposit,field.op('MULTIPLY',streak,.14))
            band=exposure._clamp(field.op('MULTIPLY',field.op('SUBTRACT',deposit,.48),6.2))
            field.coat(field.op('MULTIPLY',band,.87),(.054,.022,.009),.68,0.)
            field.height(band,.065,.53)
            info[ob.name]='rim deposits'
            continue
        sites=[]
        for x,y,z,r in hits:
            v=Vector((x,y,z))
            for move in master['movements']:
                if ob.name in move['group']:v+=Vector(move['deltaMM'])
            p=min(points,key=lambda t:(t-v).length)
            sites.append((p,min(r,span*.28)))
        if span>spec['size']*.20:
            for u in ((.13,.0,.9),(.87,.0,.19)):
                v=Vector([lo[k]+(hi[k]-lo[k])*u[k] for k in range(3)])
                sites.append((min(points,key=lambda t:(t-v).length),span*.075))
        if not sites:continue
        seed=347+index
        report=foundry.finish(ob,process,seed,contacts=[(tuple(p),r*1.6) for p,r in sites],strength=1.)
        info[ob.name]=len(report['clusters'])
        if not rubber:
            exposure.patina(ob.active_material,[(tuple(p),(r*1.45,r*.77,r*.93)) for p,r in sites],seed)
        else:
            # Rubber wear exposes a dusty polymer. Keep metallic zero.
            field=aging.Field(ob.active_material)
            flakes=exposure._texture(field,(.58,.37,.62),(3.,-2.,.51))
            grain=exposure._texture(field,(.098,.19,.13),(8.,1.,.17))
            mixed=field.op('ADD',flakes,grain)
            mask=exposure._clamp(field.op('MULTIPLY',field.op('SUBTRACT',mixed,.99),4.))
            field.coat(field.op('MULTIPLY',mask,.42),(.19,.145,.103),.67,0.)
            field.height(mask,.065,.7)
    return info


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    job,run=map(Path,args[:2])
    spec=json.loads((job/'Design.json').read_bytes())
    make_target.build(job,run/'Base')
    record=json.loads((run/'Base/Build.json').read_bytes())
    if '--wear' in args:
        record['service']=detail(spec,record)
    if '--fit' in args:
        factor=spec['size']/max(record['sizeMM'])
        if spec.get('locked') or not .8<=factor<=1.2:
            raise ValueError('Revise drawing instead of resizing a locked or outlying assembly')
        for ob in bpy.context.scene.objects:ob.scale*=factor
        bpy.context.view_layer.update()
        parts,_,_=fit_probe.inventory()
        bounds=fit_probe.bounds(parts,parts)
        record.update(originalSizeMM=record['sizeMM'],uniformFactor=factor,
                      sizeMM=(bounds[1]-bounds[0]).tolist(),geometry=identity.geometry(parts),
                      groups=fit_probe.contacts(parts)['groups'])
    craft.save(run/'Master.blend')
    (run/'Build.json').write_text(json.dumps(record,indent=2),encoding='utf8')
