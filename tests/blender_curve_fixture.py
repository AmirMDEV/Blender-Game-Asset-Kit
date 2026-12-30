"""A solid toroidal grip with a non-circular section, a through-hole and angled fluting."""
import math
from pathlib import Path
import sys

import bpy
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'portable'))
import craft


craft.reset()
out = Path(sys.argv[-1])
n,m = 128,32
vertices=[]
faces=[]
for i in range(n):
    u=2*math.pi*i/n
    for j in range(m):
        v=2*math.pi*j/m
        r=.009+.000092*math.cos(32*u+4*v)
        s=.024+r*math.cos(v)
        vertices.append((s*math.cos(u),-.82*r*math.sin(v),s*math.sin(u)))
        a=i*m+j
        b=((i+1)%n)*m+j
        c=((i+1)%n)*m+(j+1)%m
        d=i*m+(j+1)%m
        faces.append((a,b,c,d))
mesh=bpy.data.meshes.new('Flute')
mesh.from_pydata(vertices,[],faces)
mesh.update()
for face in mesh.polygons:
    face.use_smooth=True
mesh.materials.append(craft.finish('Alloy',(.32,.16,.05),.85,.34,'plain'))
ob=bpy.data.objects.new('Flute',mesh)
bpy.context.scene.collection.objects.link(ob)
ob.rotation_euler.x=.26
bpy.context.view_layer.update()
craft.save(out/'Flute.blend')
