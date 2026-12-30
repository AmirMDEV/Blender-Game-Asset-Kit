"""Background Blender integration test with a rectangular service enclosure."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'portable'))
import craft as c
import sheet
import fit_probe

c.reset()
m=c.finish('test',(.1,.1,.1),0,.4)
metal=c.finish('metal',(.3,.3,.3),1,.38)
p=[(x,z+90) for x,z in sheet.rectangle(200,180,19)]
h=sheet.Housing(p,315,metal,m)
h.sleeve('wall',m)
h.cover('panel',m)
h.feet('rails',141,18,metal)
h.lever('paddle',55,68,210,46,42,m,direction=-1)
h.clip('spring',26,24,metal)
h.hinge('pin',-54,45,4,metal)
h.pull('strap',116,72,16,metal)
h.print_face('asset','621',0,60,21,m)
h.print_side('maker','AX',-52,71,40,m)
parts,_,_=fit_probe.inventory()
result=fit_probe.contacts(parts)
hits={}
for name,part in parts.items():
    n=sum(1 for i,j in part.tree.overlap(part.tree)
          if i<j and set(part.tris[i]).isdisjoint(part.tris[j]))
    if n:
        hits[name]=n
print('assemblies',len(result['groups']),'self-crossings',hits, 'triangles',
      sum(p.report['triangles'] for p in parts.values()))
if len(result['groups'])!=1:
    print(result['groups'])
assert len(result['groups'])==1 and not hits
