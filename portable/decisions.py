"""Check an artist's choices against measured geometry. Never author a choice."""
import math


def estimates(rules):
    """Translate the design dimensions into units the artist can use before a build."""
    rows={}
    for name in rules['decide']:
        row=rules['estimates'][name]
        protected=name in rules['protected']
        out=dict(protected=protected,kind=row['kind'])
        if 'proxyTriangles' in row:
            out.update(triangles=row['triangles'],proxyTriangles=row['proxyTriangles'],
                       middleReliefPx=round(row['depthMM']*rules['middlePx']/rules['spanMM'],5),
                       lastLevel=row['lastLevel'])
        elif row['kind']=='diamond':
            out.update(triangles=4*row['teeth']*(2*row['rows']+1)-4,
                       middleReliefPx=round(row['depthMM']*rules['middlePx']/rules['spanMM'],5),
                       lastLevel=row['lastLevel'])
        rows[name]=out
    return rows


def decide(plan, facts, required=()):
    if not isinstance(plan,dict) or set(plan)!=set(required):
        raise ValueError('Give one decision per required part, using exact names')
    chosen=[]
    rows={}
    for name in sorted(plan):
        item=plan[name]
        if not isinstance(item,dict) or not isinstance(item.get('why'),str) or len(item['why'].strip())<12:
            raise ValueError('Give the visual or functional reason for '+name)
        if name not in facts['parts']:
            raise ValueError('No such part: '+name)
        part=facts['parts'][name]
        depth=part.get('reliefMM')
        pixels=None
        paired='proxyTriangles' in part
        if paired or part.get('pattern')=='diamond':
            if not isinstance(depth,(int,float)) or not math.isfinite(depth) or depth<=0:
                raise ValueError('Missing measured relief for '+name)
            pixels=depth*facts['middlePx']/facts['spanMM']
        if paired:
            saves=(type(part['proxyTriangles']) is int and
                   0 < part['proxyTriangles'] < part['triangles'])
        else:
            saves=part['triangles']>=800
        candidate=(pixels is not None and pixels<=.5 and saves
                   and part['lastLevel']==2 and name not in facts['protected'])
        action=item.get('action')
        if action!=('normal' if candidate else 'mesh'):
            raise ValueError('Revisit the treatment in the detail guide for '+name)
        if candidate:
            chosen.append(name)
        rows[name]=dict(action=action,why=item['why'],middleReliefPx=pixels,**part)
    return dict(parts=rows,bakeParts=chosen,spanMM=facts['spanMM'],middlePx=facts['middlePx'])


def inspect(parts,rules,objects):
    import json
    import numpy as np
    names=rules['decide']
    span=float(np.max(np.max([p.high for p in parts.values()],axis=0)
                      -np.min([p.low for p in parts.values()],axis=0)))
    if not math.isfinite(span) or span<=0 or rules['middlePx']<=0:
        raise ValueError('Invalid camera or object span')
    evidence={}
    for name in names:
        ob=objects[name]
        p=parts[name]
        relief=None
        extra={}
        if 'game_proxy' in ob:
            import bpy
            import relief_proxy
            scene=bpy.context.scene
            scale=1000*(scene.unit_settings.scale_length if scene.unit_settings.system!='NONE' else 1)
            relief,extra['proxyTriangles']=relief_proxy.measure(ob,ob.data,ob.matrix_world,scale)
        elif ob.get('pattern')=='diamond':
            yz=p.used[:,1:]-(p.low[1:]+p.high[1:])/2
            radii=np.linalg.norm(yz,axis=1)
            relief=float(np.ptp(radii))
            if abs(ob['relief_mm']-relief)>.005:
                raise ValueError('Knurl not in expected X-axis frame: '+name)
        evidence[name]=dict(triangles=p.report['triangles'],lastLevel=ob.get('game_lod',2),
                            pattern=ob.get('pattern'),reliefMM=relief,**extra)
    contacts={name:json.loads(objects[name]['contacts']) for name in parts if 'contacts' in objects[name]}
    return dict(spanMM=span,middlePx=rules['middlePx'],protected=rules.get('protected',[]),
                parts=evidence,contacts=contacts)


def check_estimates(drawing,actual):
    preview={name:dict(pattern=row['kind'],reliefMM=drawing['estimates'][name].get('depthMM'),
                       lastLevel=row.get('lastLevel',2),triangles=row.get('triangles',0),
                       **({'proxyTriangles':row['proxyTriangles']} if 'proxyTriangles' in row else {}))
             for name,row in estimates(drawing).items()}
    return decide(actual,dict(parts=preview,middlePx=drawing['middlePx'],spanMM=drawing['spanMM'],
                              protected=drawing['protected']),drawing['decide'])


if __name__=='__main__':
    import json
    from pathlib import Path
    import argparse
    cli=argparse.ArgumentParser(description='Compute costs without choosing the action.')
    cli.add_argument('drawing',type=Path)
    cli.add_argument('--check',type=Path)
    opts=cli.parse_args()
    drawing=json.loads(opts.drawing.read_bytes())
    costs=estimates(drawing)
    print(json.dumps(costs,indent=2))
    if opts.check:
        actual=json.loads(opts.check.read_bytes())
        check_estimates(drawing,actual)
        print('Design estimates checked. Saved geometry still requires inspection.')
