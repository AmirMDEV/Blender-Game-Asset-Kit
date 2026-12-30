"""Exercise actual Blender receiver selection, fallback and safe cleanup."""
from pathlib import Path
import sys

import bpy
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'portable'))
import curve_proxy


root=Path(sys.argv[-1])
bpy.ops.wm.open_mainfile(filepath=str(root/'Flute.blend'),load_ui=False,use_scripts=False)
ob=bpy.context.scene.objects['Flute']
original=ob.data
before=len(bpy.data.meshes)
assert curve_proxy.attach(ob,180,protected=['Flute'])['reason']=='protected'
assert curve_proxy.attach(ob,180,normal_map='off')['reason']=='normal maps disabled'
assert curve_proxy.attach(ob,100000)['decision']=='keep'
assert 'game_proxy' not in ob and len(bpy.data.meshes)==before
for edge in original.edges:
    edge.use_seam=True
fixed=curve_proxy.attach(ob,180)
assert fixed['decision']=='keep' and fixed['lockedEdges']==len(original.edges)
assert 'game_proxy' not in ob and len(bpy.data.meshes)==before
for edge in original.edges:
    edge.use_seam=False
result=curve_proxy.attach(ob,180)
assert result['decision']=='generated' and result['trials'][0]['rejected']
receiver=ob['game_proxy']
assert curve_proxy.attach(ob,180)['decision']=='manual'
assert receiver==ob['game_proxy'] and ob.data==original
assert len(bpy.data.meshes)==before+1 and len(bpy.context.scene.objects)==1
assert 2*len(receiver.vertices)-len(receiver.loop_triangles)==0
print('Curve controls passed')
