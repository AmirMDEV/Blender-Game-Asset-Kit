"""Build a reviewed local artist recipe in a fresh headless Blender process."""
from pathlib import Path
import sys
import json
import runpy

import bpy
sys.path.insert(0, str(Path(__file__).resolve().parent))
import craft, repair, fit_probe, identity
import interfaces


def main(job, dest):
    craft.reset()
    settings=json.loads((job/'Plan.json').read_bytes())
    craft.product_span_mm=settings['size']
    runpy.run_path(str(job / 'model.py'), run_name='__main__')
    bpy.context.view_layer.update()
    objects = list(bpy.context.scene.objects)
    if not objects or any(ob.type != 'MESH' or len(ob.material_slots) != 1 for ob in objects):
        raise ValueError('One material per mesh, no other objects')
    physical = [ob for ob in objects if not ob.get('game_ink')]
    metrics = repair.apply(physical)
    bpy.context.view_layer.update()
    seats=interfaces.seat(min(1.2,settings['size']*.006)) if settings.get('autoSeat') else []
    parts, _, warnings = fit_probe.inventory()
    ink_seats=[]
    if settings.get('autoSeat'):
        interfaces.labels(parts,ink_seats)
        if ink_seats:
            bpy.context.view_layer.update()
            parts, _, warnings = fit_probe.inventory()
    body = {ob.name: parts[ob.name] for ob in physical}
    contact_report = fit_probe.contacts(body)
    groups = contact_report['groups']
    offsets = [(name,host,move.round(3).tolist()) for _,_,name,host,move in
               interfaces.gaps(body,groups,min(30,settings['size']*.15))]
    lo, hi = fit_probe.bounds(parts, parts)
    patterns=interfaces.preserve_patterns(body,contact_report,float(max(hi-lo)))
    finishes={ob.name:json.loads(ob['patina_report']) for ob in physical if 'patina_report' in ob}
    missed={k:v.get('missed') for k,v in finishes.items()}
    hero=[]
    access=[]
    hidden=interfaces.hidden(parts,hero,access)
    record = dict(size=(hi-lo).tolist(), geometry=identity.geometry(parts), warnings=warnings,
                  missedContacts={k:v for k,v in missed.items() if v},
                  wearReview={k:dict(contacts=v['contacts'],edges=len(v['clusters']),
                                     path=v.get('trail',False),direction=v['direction'])
                              for k,v in finishes.items()},
                  groups=sorted(groups,key=len,reverse=True), repaired=metrics['changed'],seats=seats,
                  labelReview=interfaces.labels(parts),hidden=hidden,heroOcclusion=hero,gaps=offsets,
                  inkSeats=ink_seats,patterns=patterns,driverAccess=access,
                  topology={ob.name:parts[ob.name].report for ob in physical
                            if any(parts[ob.name].report[k] for k in ('boundary_edges','overused_edges',
                                    'inconsistent_winding_edges','loose_edges','degenerate_triangles'))},
                  **metrics['after'], printed=len(objects)-len(physical),
                  materials=len({ob.active_material.name for ob in objects}),
                  retained=[ob.name for ob in physical if ob.get('game_lod',2)==2])
    craft.save(dest / 'Master.blend')
    (dest / 'Evidence.json').write_text(json.dumps(record, indent=2), encoding='utf8')


if __name__ == '__main__':
    main(*map(Path, sys.argv[sys.argv.index('--')+1:]))
