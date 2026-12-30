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
    runpy.run_path(str(job / 'model.py'), run_name='__main__')
    bpy.context.view_layer.update()
    objects = list(bpy.context.scene.objects)
    if not objects or any(ob.type != 'MESH' or len(ob.material_slots) != 1 for ob in objects):
        raise ValueError('One material per mesh, no other objects')
    physical = [ob for ob in objects if not ob.get('game_ink')]
    metrics = repair.apply(physical)
    bpy.context.view_layer.update()
    settings=json.loads((job/'Plan.json').read_bytes())
    seats=interfaces.seat(min(1.2,settings['size']*.006)) if settings.get('autoSeat') else []
    parts, _, warnings = fit_probe.inventory()
    body = {ob.name: parts[ob.name] for ob in physical}
    groups = fit_probe.contacts(body)['groups']
    offsets = [(name,host,move.round(3).tolist()) for _,_,name,host,move in
               interfaces.gaps(body,groups,min(30,settings['size']*.15))]
    lo, hi = fit_probe.bounds(parts, parts)
    record = dict(size=(hi-lo).tolist(), geometry=identity.geometry(parts), warnings=warnings,
                  groups=sorted(groups,key=len,reverse=True), repaired=metrics['changed'],seats=seats,
                  labelReview=interfaces.labels(parts),hidden=interfaces.hidden(parts),gaps=offsets,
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
