"""Build a two-material embossed plate, a low receiver and a misaligned negative control."""
import math
from pathlib import Path
import sys

import bpy

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'portable'))
import craft
import decisions
from fit_probe import inventory


def plate(name, n, depth):
    vertices, faces, bright = [], [], []
    for row in range(n+1):
        for col in range(n+1):
            x,z = col*40/n-20, row*32/n-16
            radius = math.hypot(x,z)
            height = depth * max(0,1-abs(radius-10)/1.75)
            vertices.append((x,-2-height,z))
            if col and row:
                k = len(vertices)-1
                faces.append((k-n-2,k-n-1,k,k-1))
                if height > 0:
                    bright.append(len(faces)-1)
    # Walk the front perimeter counterclockwise and close it on the flat back.
    step = n+1
    rim = [*range(n),*(n+i*step for i in range(n)),
           *(step*step-1-i for i in range(n)),*(step*(n-i) for i in range(n))]
    base = len(vertices)
    vertices.extend((vertices[i][0],2,vertices[i][2]) for i in rim)
    center = len(vertices)
    vertices.append((0,2,0))
    for i,a in enumerate(rim):
        j = (i+1)%len(rim)
        faces.extend([(a,base+i,base+j,rim[j]),(base+i,center,base+j)])
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([tuple(x*.001 for x in row) for row in vertices],[],faces)
    mesh.update()
    return mesh,bright


craft.reset()
out = Path(sys.argv[-1])
high,bright = plate('Stamp',64,.10)
high.materials.append(craft.finish('Paint',(.018,.036,.05),0,.58,'plain'))
high.materials.append(craft.finish('Brass',(.73,.48,.14),.98,.27,'plain'))
for face in bright:
    high.polygons[face].material_index = 1
ob = bpy.data.objects.new('Plaque',high)
bpy.context.scene.collection.objects.link(ob)
low,_ = plate('Receiver',1,0.)
ob['game_proxy'] = low
ob.rotation_euler.y = .10
bpy.context.view_layer.update()
parts, _, _ = inventory()
facts = decisions.inspect(parts,dict(decide=['Plaque'],middlePx=180),bpy.context.scene.objects)
decision = decisions.decide({'Plaque':dict(action='normal',why='Shallow pressed ring on a solid back')},
                            facts,['Plaque'])
assert decision['bakeParts'] == ['Plaque']
assert abs(decision['parts']['Plaque']['reliefMM']-.1)<.001
craft.save(out/'Plate.blend')
for vertex in low.vertices:
    vertex.co.y += .006
low.update()
craft.save(out/'Misaligned.blend')
