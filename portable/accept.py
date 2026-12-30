"""Apply a drawing's named dimensions and camera directions before rendering."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
from fit_probe import inventory, test_pair, contacts, bounds, select_group
from sight import measure


def verify(parts, rules):
    failures = []
    pairs = [test_pair(parts,p) for p in rules['pairs']]
    for p in pairs:
        if p['errors']:
            failures.append([p['spec'].get('name',str(p['a'])),p['errors']])
    sizes = {}
    for name,limits in rules['bounds'].items():
        low,high=bounds(parts,select_group(parts,name))
        values=dict(zip(('xmin','ymin','zmin','xmax','ymax','zmax'),[*low,*high]))
        sizes[name]={key:round(float(v),5) for key,v in values.items()}
        for key,(minimum,maximum) in limits.items():
            if not minimum<=values[key]<=maximum:
                failures.append([name,key,round(float(values[key]),4),[minimum,maximum]])
    crossings={}
    for name in rules.get('no_self_crossing',[]):
        part=parts[name]
        tree=part.tree
        hits=sum(1 for i,j in tree.overlap(tree)
                 if i<j and set(part.tris[i]).isdisjoint(part.tris[j]))
        crossings[name]=hits
        if hits:
            failures.append([name,'intersecting non-neighbour triangles',hits])
    views=measure(parts,rules['views'])
    for view in views:
        if not view['passed']:
            failures.append([view['part'],'hidden from '+view['view'],view['occluders']])
    graph=contacts(parts)
    if rules.get('single_assembly') and len(graph['groups'])!=1:
        failures.append(['disconnected',len(graph['groups']),graph['isolated']])
    return dict(pairs=pairs,bounds=sizes,selfCrossings=crossings,views=views,groups=graph['groups'],failures=failures,
                passed=not failures,triangles=sum(p.report['triangles'] for p in parts.values()))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('master',type=Path)
    parser.add_argument('rules',type=Path)
    parser.add_argument('report',type=Path)
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    master=args.master.resolve(strict=True)
    rules=json.loads(args.rules.read_text(encoding='utf-8-sig'))
    bpy.ops.wm.open_mainfile(filepath=str(master),load_ui=False,use_scripts=False)
    parts,scale,warnings=inventory()
    result=verify(parts,rules)
    import identity
    result['geometrySHA256']=identity.geometry(parts)
    if 'reference' in rules:
        import form
        shape=form.measure(parts,rules['reference'])
        result['reference']=shape
        if not shape['passed']:
            result['failures'].append(['reference',shape['part'],shape['maxErrorMM']])
    if 'silhouettes' in rules:
        match=identity.inspect(parts,rules['silhouettes'])
        result['silhouettes']=match
        if not match['passed']:
            result['failures'].append(['repeated silhouette',match['scores']])
    process={obj.name:json.loads(obj['finish_report']) for obj in bpy.context.scene.objects
             if obj.name in parts and 'finish_report' in obj}
    result['finishes']=process
    result['seats']={obj.name:json.loads(obj['seat_report']) for obj in bpy.context.scene.objects
                     if obj.name in parts and 'seat_report' in obj}
    for name,kind in rules.get('finishes',{}).items():
        if process.get(name,{}).get('process')!=kind:
            result['failures'].append(['missing manufacturing finish',name,kind])
    result['passed']=not result['failures']
    result['seatShifts']={ob.name:json.loads(ob['seatShifts']) for ob in bpy.context.scene.objects
                          if 'seatShifts' in ob}
    if rules.get('decide'):
        from decisions import inspect
        result['detail']=inspect(parts,rules,bpy.context.scene.objects)
    result.update(sha256=hashlib.sha256(master.read_bytes()).hexdigest(),
                  rulesSHA256=hashlib.sha256(args.rules.read_bytes()).hexdigest(),
                  mmPerUnit=scale,warnings=warnings)
    with args.report.open('x',encoding='utf-8') as f:
        json.dump(result,f,indent=2,allow_nan=False)
    print(json.dumps(dict(passed=result['passed'],errors=result['failures'],groups=len(result['groups']))))
    if not result['passed']:
        sys.exit(3)


if __name__=='__main__':
    main()
