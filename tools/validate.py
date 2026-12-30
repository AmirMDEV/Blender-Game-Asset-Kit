"""Validate a generated GLB and its schema before building the viewer."""
from pathlib import Path
import hashlib,json,sys
from texture_variants import parse_glb
from budgets import run,VALIDATE,measure,check

def validate(root,deps):
    data=json.loads((Path(__file__).resolve().parents[1]/'samples/budgets.json').read_text())
    levels=[]
    for i,rule in enumerate(data['lods']):
        glb=root/'Game'/(rule['name']+'.glb')
        raw=glb.read_bytes()
        doc,_=parse_glb(raw)
        validation=run(['node','-e',VALIDATE,glb],cwd=deps)
        values=measure(doc,validation,len(raw))
        errors=check(values,{**data['limits'],**rule.get('limits',{}),
                 'triangles':rule['triangles'],'vertices':rule['vertices']})
        if errors:raise ValueError((i,errors))
        levels.append(dict(name=rule['name'],sha256=hashlib.sha256(raw).hexdigest(),
                           measured=values,warnings=validation['issues']['numWarnings']))
    path=root/'Game/Checks.json'
    path.write_text(json.dumps({'pass':True,'levels':levels},indent=2))
    return levels

if __name__=='__main__':
    print(validate(*[Path(s).resolve() for s in sys.argv[1:]]))
