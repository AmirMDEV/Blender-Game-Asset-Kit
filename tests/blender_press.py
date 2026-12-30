"""Run with blender -b -t 4 --factory-startup --python-exit-code 1 -P tests/blender_press.py."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'portable'))
import bpy
import bmesh
import craft,press,patina,stock,housing,controls,interfaces,fit_probe
import numpy as np
from export_game import usable_layout
from foundry import visible_pitch
assert visible_pitch(340)==.5 and visible_pitch(170)==1.
assert visible_pitch(10)==2. and visible_pitch(1200)==.32

assert usable_layout(np.asarray([[0.,0.],[1.,0.],[0.,1.]]))
assert not usable_layout(np.asarray([[0.,0.],[.001,0.],[0.,.001],
                                     [1.,1.],[1.,.999],[.999,1.]]))
assert not usable_layout(np.asarray([[0.,0.],[1.,0.],[0.,np.nan]]))

craft.reset()
mat=stock.material('rubber')
assert craft.print_resolution(14,2)==2
craft.product_span_mm=200
assert craft.print_resolution(14,2)>=5 and craft.print_resolution(1,2)==2
assert craft.print_resolution(10,9)==9
del craft.product_span_mm
for axis in 'XYZ':
    for lip in [None,0,.1]:
        obj=press.frame('Test',(11.,4.,12.),(125,93,9),(113,81,5),3,mat,axis,lip=lip)
        bpy.context.view_layer.update()
        expected=[125,93]
        expected.insert('XYZ'.index(axis),3)
        assert all(abs(d/craft.MM-w)<.001 for d,w in zip(obj.dimensions,expected))
        bm=bmesh.new()
        bm.from_mesh(obj.data)
        assert bm.calc_volume(signed=True)>0 and all(e.is_manifold and e.is_contiguous for e in bm.edges)
        assert min(face.calc_area() for face in bm.faces)>1e-13
        bm.free()
        if lip is None:
            assert len(obj.data.polygons)>80
try:
    press.frame('Fault',(0,0,0),(25,25,12),(24,24,1),3,mat)
except ValueError:
    pass
else:
    raise AssertionError('Bore crossed a rounded corner')

craft.reset()
rubber=stock.material('rubber')
ink=stock.material('ink')
metal=stock.material('nickel')
shell=housing.cabinet('Fixture',(0,0,0),180,120,70,stock.material('coated'),rubber,legend=ink)
body=shell['body']
y=stock.plane(body)
sites=patina.auto(body,'coated')['sites']
assert len(sites)>=2 and len(set(r for point,r in sites))>1
result=patina.exposed(body,'coated',sites=[(.4,.4,5)])
assert not result['missed'] and abs(result['sites'][0][0][1]-y)<.002
track=patina.track(body,'coated',start=(.18,.38),end=(.63,.37),radius=4)
assert track['trail'] and track['direction']=='X' and track['contacts']==4
assert track['sites']==patina.track(body,'coated',start=(.18,.38),end=(.63,.37),radius=4)['sites']
try:
    patina.track(shell['frame'],start=(.1,.1),end=(.7,.7),radius=2)
except ValueError:
    pass
else:
    raise AssertionError('Check the actual path across an aperture')
try:
    patina.exposed(shell['frame'],sites=[(.5,.5,2)])
except ValueError:
    pass
else:
    raise AssertionError('A ray through the opening must miss')
controls.push_key('Button',(27,y,4),(30,18,4),(rubber,metal,rubber,ink),'OPEN',ink)
stock.marked('Type','4A',body,-26,4,6,ink)
bpy.context.view_layer.update()
parts,_,_=fit_probe.inventory()
physical={o.name:parts[o.name] for o in bpy.context.scene.objects if not o.get('game_ink')}
groups=fit_probe.contacts(physical)['groups']
assert len(groups)==1,groups
assert not interfaces.labels(parts),interfaces.labels(parts)
bpy.data.objects['Type'].location.y-=.0006
bpy.context.view_layer.update()
parts,_,_=fit_probe.inventory()
assert any(r['name']=='Type' for r in interfaces.labels(parts))
seated=[]
interfaces.labels(parts,seated)
assert len(seated)==1 and abs(seated[0]['mm'][1]-.60)<.002,seated
bpy.context.view_layer.update()
parts,_,_=fit_probe.inventory()
assert not interfaces.labels(parts)

for obj in bpy.context.scene.objects:
    if obj.name.startswith('Button'):
        obj.location.y-=.00065
bpy.context.view_layer.update()
parts,groups=interfaces.inventory()
assert len(groups)>1
offsets=list(interfaces.gaps(parts,groups,3.))
assert offsets and .1<offsets[0][-1][1]<1.,offsets
assert interfaces.seat(1.) and len(interfaces.inventory()[1])==1
parts,_,_=fit_probe.inventory()
obscured=[]
interfaces.hidden(parts,obscured)
assert not any(row['label']=='Type' for row in obscured)
press.loft('Hood',[(y-37,9,25,2,-39,14),(y-18,9,25,2,-39,14)],metal,'Y')
bpy.context.view_layer.update()
parts,_,_=fit_probe.inventory()
interfaces.hidden(parts,obscured)
assert any(row['label']=='Type' and row['by']=='Hood' for row in obscured),obscured
print('PASS press profiles, contact wear, assembly and labels')

craft.reset()
mat=stock.material('steel')
press.loft('Panel',[(-6,180,60,6),(6,180,60,6)],mat,'Y')
for i in range(5):
    x=i*15-40
    press.loft('Repeat',[(-8,10,10,2,x,0),(-6.4,10,10,2,x,0)],mat,'Y',1)
bpy.context.view_layer.update()
parts,_=interfaces.inventory()
assert interfaces.preserve_patterns(parts,fit_probe.contacts(parts),180)['Repeat']['status']=='review host'
assert len(interfaces.seat(.6))==5
parts,groups=interfaces.inventory()
assert len(groups)==1
assert interfaces.preserve_patterns(parts,fit_probe.contacts(parts),180,10)['Repeat']['status']=='review budget'
assert interfaces.preserve_patterns(parts,fit_probe.contacts(parts),180)['Repeat']['status']=='retained'
print('PASS patterned structures, support, budget and batch seating')

press.screw('Case screw',(0,6,0),3,1.5,mat,axis='Y',direction=1)
press.loft('Partial cover',[(7.7,8,10,1,6,0),(8.2,8,10,1,6,0)],mat,'Y')
bpy.context.view_layer.update()
parts,_,_=fit_probe.inventory()
access=[]
interfaces.hidden(parts,[],access)
assert len(access)==1 and access[0]['by']=='Partial cover' and 0<access[0]['rays']<9,access
print('PASS tool access, partial rim obstruction')
