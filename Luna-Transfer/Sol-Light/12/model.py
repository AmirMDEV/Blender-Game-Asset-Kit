import stock as s, craft as c, press as p, patina
from make_target import form
from math import sin, cos, radians

paint = c.finish('Harbour green',(.045,.19,.17),0,.46,'cast',variation=.19,relief=.035)
trim = s.material('nickel')
steel = s.material('steel')
black = s.material('dark')
rubber = s.material('seal')
paper = s.material('enamel',(.83,.77,.59))
ink = s.material('ink',(.018,.028,.029))
red = s.material('enamel',(.64,.026,.012))
ivory = s.material('ink',(.91,.85,.73))
gold = s.material('brass')

def disk(n,m,x,y,z,profile,lod=2):
    return form(n,m,lod,'turn','Y',(x,y,z),profile,48)

def bolt(n,x,y,z,d=-1):
    p.screw(n,(x,y,z),3.5,2,steel,drive='slot',axis='Y',direction=d,lod=0,segments=16)

def label(n,t,h,x,z,size,m=ink,side=-1):
    if n.startswith("Kerb"):
        side=1
    f='-Y' if side<0 else '+Y'
    if 'numeral' in n:
        s.marked(n,t,h,x,z,size,m,face=f,essential=True)
    else:
        c.label(n,t,(x,s.plane(h,f),z),size,m,face=f,resolution=5)

def box(n,m,x,y,z,w,d,h,b=1,lod=2):
    return form(n,m,lod,'box',(x,y,z),(w,d,h),b)

base = form('Post socket',paint,2,'turn','Z',(0,0,0),[(0,41),(2,44),(9,44),(11,42),(45,42),(53,49),(61,49)],48)
form('Sleeve lip',steel,2,'tube','Z',(0,0,0),[(0,41),(0,34),(8,34),(8,41)],48)
body = p.loft('Vault casting',[(61,100,92,20),(67,118,103,21),(82,128,106,17),(239,128,106,17),(248,140,106,19),(264,158,106,22),(287,165,106,25)],paint,axis='Z')
patina.track(body,'coated',face='-X',start=(.12,.13),end=(.15,.71),radius=12,intensity=1.5)
crown=disk('Clock case',paint,0,0,374,[(-53,87),(-49,94),(-42,97),(-3,97),(-1,95),(1,95),(3,97),(42,97),(49,94),(53,87)])
patina.track(crown,'coated',face='-X',start=(.1,.35),end=(.13,.73),radius=13,intensity=1.5)
patina.exposed(base,'coated',face='-X',sites=[(.33,.1,13),(.6,.9,10)],floor_wear=True,intensity=1.5)
form('Crown seam',rubber,2,'tube','Y',(0,0,374),[(-1,95),(1,95),(1,96),(-1,96)],48)
throat=p.loft('Clock throat',[(287,165,106,25),(307,140,106,22),(325,115,106,19)],paint,axis='Z')
for d,side in [(-1,'Street'),(1,'Kerb')]:
    s.ring(side+' gasket',(0,53*d,374),87,75,2,rubber,face=side==1 and '+Y' or '-Y')
    rim=form(side+' rolled bezel',trim,2,'tube','Y',(0,55*d,374),[(v*d,r) for v,r in [(0,83),(2,85),(6,85),(9,82),(9,76),(7,73),(0,73)]],48)
    dial=disk(side+' dial',paper,0,54*d,374,[(-1,75),(1,75)])
    patina.exposed(rim,'metal',face='-Y' if d<0 else '+Y',sites=[(.12,.22,8),(.43,.04,11)],floor_wear=False,intensity=1.4)
    for i in range(61):
        angle=radians(120-i*4)
        length=8 if i%10==0 else 5 if i%5==0 else 3
        r=69-length/2
        w=.9 if i%5==0 else .4
        outline=[(u*cos(angle)+v*sin(angle),374+v*cos(angle)-u*sin(angle)) for u,v in [(-w,69-length),(w,69-length),(w,69),(-w,69)]]
        form(side+' minute '+str(i),ink,2 if i%5==0 else 1,'plate','Y',55.25*d,.5,outline,.08)
        if i%10==0:
            label(side+' numeral '+str(i),str(i),dial,52*sin(angle),374+52*cos(angle),13)
    label(side+' unit','MIN',dial,0,353,8)
    label(side+' city','PORT  17',dial,0,341,12)
    label(side+' limit','1 HOUR',dial,0,328,12)
    a=radians(22*d)
    needle=form(side+' hand',red,2,'plate','Y',57.5*d,1.5,[(-4,-10),(4,-10),(3,42),(0,60),(-3,42)],.4)
    needle.location.z=.374
    needle.rotation_euler.y=a
    disk(side+' arbor',gold,0,57*d,374,[(v*d,r) for v,r in [(-2,7),(2,7),(3,5)]])
    for x in (-79,79):
        bolt(side+' rim screw '+str(x),x,64*d,374,d)

def frame(n,x,z,y,w,h,bore,depth,mat):
    return p.frame(n,(x,y-depth/2,z),(w,h,6),bore,depth,mat,axis='Y')
mouth=frame('Coin mouth',-43,262,-53,36,54,(5,29,2),8,trim)
patina.track(mouth,'metal',face='-Y',start=(.6,.28),end=(.6,.72),radius=4,intensity=1.5)
box('Coin chute',black,-43,-53.5,262,9,1,33,.25)
for x in (-55,-31):
    bolt('Slot screw '+str(x),x,-61,262)
label('Denomination','25c',body,-30,227,11,ivory)
label('Rate','30 MIN',body,-30,215,10,ivory)
disk('Ratchet collar',black,21,-53,254,[(-7,30),(-2,31),(0,29)])
s.ring('Bearing',(21,-60,254),25,16,6,trim)
disk('Winder shaft',steel,21,-60,254,[(-14,15),(0,17)])
arm=box('Crank arm',trim,21,-79,231,23,10,68,5)
patina.track(arm,'metal',face='-Y',start=(.12,.3),end=(.12,.78),radius=4,intensity=1.5)
disk('Crank pivot',gold,21,-84,254,[(-4,9),(-3,11),(0,11)])
disk('Grip spindle',steel,21,-84,208,[(-9,9),(0,11)])
grip=disk('Bakelite handle',black,21,-93,208,[(-38,11),(-35,16),(-32,17),(-31,15),(-29,15),(-28,17),(-23,17),(-22,15),(-20,15),(-19,17),(-14,17),(-13,15),(-11,15),(-10,17),(-7,16),(0,12)])
patina.track(grip,'plastic',face='-X',start=(.17,.55),end=(.77,.59),radius=7,intensity=1.5)
bolt('Handle retainer',21,-131,208)
label('Turn','TURN',body,-30,202,11,ivory)
form('Turn arrow',paper,2,'plate','Y',-53.35,.7,[(-46,193),(-36,197),(-36,195),(-17,195),(-17,191),(-36,191),(-36,189)],.15)
box('Door seal',rubber,0,-54,133,104,2,99,1)
door=box('Collection hatch',paint,0,-58,133,101,6,96,2)
patina.track(door,'coated',face='-Y',start=(.04,.08),end=(.73,.04),radius=12,intensity=1.5)
form('Hinge pin',black,2,'turn','X',(0,-58,183),[(-51,2.6),(51,2.6)],24)
for i,(x,w) in enumerate([(-39,21),(0,54),(39,21)]):
    form('Hinge '+str(i),steel,2,'turn','X',(x,-58,183),[(-w/2,5),(w/2,5)],24)
disk('Vault lock',trim,0,-61,105,[(-6,16),(-4,18),(0,18)])
disk('Key core',gold,0,-67,105,[(-2,10),(0,11)])
box('Keyway',black,0,-69.4,105,3,1,13,.4)
disk('Keyway shoulder',black,0,-69,109,[(-.9,3),(0,3)])
label('Serial','M  0247',door,0,147,15,ivory)
label('District','BAY  06',door,0,130,10,ivory)
back=box('Regulation plate',paper,0,55,208,94,4,130,1.6)
for x in [-40,40]:
    for z in [150,266]:
        bolt('Plate screw '+str(x)+' '+str(z),x,57,z,1)
for j,(t,z,h) in enumerate([('PORT 17',250,14),('PARKING',230,13),('8 AM - 6 PM',205,11),('MON - SAT',189,11),('1 HR MAX',166,13)]):
    label('Rule '+str(j),t,back,0,z,h,ink,1)

def rain(part):
    tree=part.active_material.node_tree
    shader=next(node for node in tree.nodes if node.type=='BSDF_PRINCIPLED')
    color=shader.inputs['Base Color']
    position=tree.nodes.new('ShaderNodeNewGeometry').outputs['Position']
    stretch=tree.nodes.new('ShaderNodeVectorMath')
    stretch.operation='MULTIPLY'
    stretch.inputs[1].default_value=(85,85,18)
    tree.links.new(position,stretch.inputs[0])
    noise=tree.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value=1
    noise.inputs['Detail'].default_value=5
    noise.inputs['Distortion'].default_value=.28
    tree.links.new(stretch.outputs[0],noise.inputs['Vector'])
    stain=tree.nodes.new('ShaderNodeValToRGB')
    stain.color_ramp.elements[0].position=.31
    stain.color_ramp.elements[0].color=(.67,.62,.51,1)
    stain.color_ramp.elements.new(.38).color=(.84,.82,.77,1)
    stain.color_ramp.elements.new(.51).color=(1,1,1,1)
    stain.color_ramp.elements[1].position=.68
    stain.color_ramp.elements[1].color=(1.13,1.11,1.08,1)
    tree.links.new(noise.outputs['Fac'],stain.inputs[0])
    blend=tree.nodes.new('ShaderNodeMixRGB')
    blend.blend_type='MULTIPLY'
    blend.inputs[0].default_value=1
    if color.links:
        tree.links.new(color.links[0].from_socket,blend.inputs[1])
    else:
        blend.inputs[1].default_value=color.default_value
    # Cast relief at the scale of the visible highlights.
    grain=tree.nodes.new('ShaderNodeTexNoise')
    grain.inputs['Scale'].default_value=760
    grain.inputs['Detail'].default_value=2
    tree.links.new(position,grain.inputs['Vector'])
    bump=tree.nodes.new('ShaderNodeBump')
    bump.inputs['Distance'].default_value=.00012
    bump.inputs['Strength'].default_value=.76
    tree.links.new(grain.outputs['Fac'],bump.inputs['Height'])
    normal=shader.inputs['Normal']
    if normal.links:
        tree.links.new(normal.links[0].from_socket,bump.inputs['Normal'])
    tree.links.new(bump.outputs['Normal'],normal)
    fleck=tree.nodes.new('ShaderNodeValToRGB')
    fleck.color_ramp.elements[0].position=.28
    fleck.color_ramp.elements[0].color=(.72,.72,.7,1)
    fleck.color_ramp.elements[1].position=.72
    fleck.color_ramp.elements[1].color=(1.23,1.23,1.2,1)
    tree.links.new(grain.outputs['Fac'],fleck.inputs[0])
    tree.links.new(fleck.outputs[0],blend.inputs[2])
    weather=tree.nodes.new('ShaderNodeMixRGB')
    weather.blend_type='MULTIPLY'
    weather.inputs[0].default_value=1
    tree.links.new(blend.outputs[0],weather.inputs[1])
    tree.links.new(stain.outputs[0],weather.inputs[2])
    tree.links.new(weather.outputs[0],color)

for part in (body,crown,door,base,throat):
    rain(part)

# Irregular contact bands centred on the key, vault lip and coin guide.
def rubbed(part, sites, tint):
    tree=part.active_material.node_tree
    shader=next(node for node in tree.nodes if node.type=='BSDF_PRINCIPLED')
    color=shader.inputs['Base Color']
    position=tree.nodes.new('ShaderNodeNewGeometry').outputs['Position']
    noise=tree.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value=610
    noise.inputs['Detail'].default_value=3
    tree.links.new(position,noise.inputs['Vector'])
    for centre,extent in sites:
        offset=tree.nodes.new('ShaderNodeVectorMath')
        offset.operation='SUBTRACT'
        offset.inputs[1].default_value=tuple(v*.001 for v in centre)
        tree.links.new(position,offset.inputs[0])
        stretch=tree.nodes.new('ShaderNodeVectorMath')
        stretch.operation='MULTIPLY'
        stretch.inputs[1].default_value=tuple(1000/v for v in extent)
        tree.links.new(offset.outputs[0],stretch.inputs[0])
        distance=tree.nodes.new('ShaderNodeVectorMath')
        distance.operation='LENGTH'
        tree.links.new(stretch.outputs[0],distance.inputs[0])
        mask=tree.nodes.new('ShaderNodeMath')
        mask.operation='MULTIPLY_ADD'
        mask.inputs[1].default_value=2.6
        tree.links.new(noise.outputs['Fac'],mask.inputs[0])
        tree.links.new(distance.outputs['Value'],mask.inputs[2])
        mix=tree.nodes.new('ShaderNodeMixRGB')
        threshold=tree.nodes.new('ShaderNodeMapRange')
        threshold.inputs['From Min'].default_value=1.84
        threshold.inputs['From Max'].default_value=1.48
        tree.links.new(mask.outputs[0],threshold.inputs['Value'])
        tree.links.new(threshold.outputs[0],mix.inputs[0])
        if color.links:
            tree.links.new(color.links[0].from_socket,mix.inputs[1])
        else:
            mix.inputs[1].default_value=color.default_value
        mix.inputs[2].default_value=(*tint,1)
        tree.links.new(mix.outputs[0],color)

rubbed(door,[((-28,-61,86),(37,5,5)),((-17,-61,102),(10,4,7))],(.32,.27,.19))
rubbed(body,[((-58,-44,102),(12,11,31)),((-62,-37,158),(8,10,17))],(.28,.23,.16))
rubbed(base,[((-28,-32,6),(23,19,8))],(.25,.18,.1))
rubbed(mouth,[((-43,-61,250),(9,4,7))],(.21,.16,.1))
rubbed(grip,[((9,-119,217),(11,26,10))],(.11,.098,.085))


