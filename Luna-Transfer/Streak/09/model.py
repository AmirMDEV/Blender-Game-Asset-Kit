import math
import craft as c
import press as p
import patina
import stock as s
from make_target import form

c.reset()

# Three-layer marine polymer shell, with a deep battery seam and removable back.
shell = s.material('coated', (.105,.137,.151), 'Deep tide enamel')
edge = s.material('rubber', (.026,.037,.040), 'Black elastomer')
guard = s.material('coated', (.42,.145,.035), 'Rescue ochre coating')
metal = s.material('steel', name='Salt brushed stainless')
dark = s.material('dark', name='Gunmetal controls')
screen = s.material('enamel', (.36,.43,.39), 'Pale green LCD substrate')
digits = c.finish('LCD ink', (.012,.027,.024), 0, .54, 'plain', 0, 0)
white = s.material('ink', (.88,.83,.68), 'Warm ivory markings')
blue = s.material('enamel', (.035,.17,.29), 'Emergency blue enamel')
optic = s.material('optic', name='Recessed optical black')

# Main drawn housing: tapered top and heel, broad hand-grip waist, rounded corners.
body = p.loft('R26 pressure shell', [(0,54,31,9),(3,59,35,10),(12,61,36,10),
    (28,60,35,9),(113,58,34,9),(137,60,35,9),(144,56,32,9)], shell, axis='Z', lod=2, corner_steps=4)
patina.exposed(body, 'coated', face='-Y', sites=[(.10,.12,8),(.90,.25,7),(.07,.88,5),(.93,.84,5)], seed=29, intensity=.78, direction='X')

# Moulded grip shoulders, with raised transverse palm ribs following the narrow sides.
for side in (-1,1):
    rail = p.loft(('Port' if side < 0 else 'Starboard')+' grip guard',
        [(10,5.2,30,2.4),(18,7.2,34,3),(40,7.5,35,3.1),(100,7.5,34,3),(126,6.4,32,2.6),(137,4.8,29,2)], guard, axis='Z', lod=2, corner_steps=3)
    rail.location.x = side*27.2*c.MM
    for z in (30,43,56,69,82,95,108):
        # Wide soft transverse ribs, inset to stay seated over the shoulder.
        form(('P' if side<0 else 'S')+' grip rib '+str(z), edge, 1, 'box',
             (side*30.8,-.2,z),(1.8,28,1.6),.7)

# Front display uses a real open bezel and a contrasting LCD plane.
front_y = s.plane(body, '-Y')
lcd = p.loft('LCD glass substrate', [(0,39,25,3),(1.1,39,25,3)], screen, axis='Y', lod=2, corner_steps=4)
lcd.location = (-2*c.MM, (front_y-1.1)*c.MM, 103*c.MM)
bezel_y = front_y-1.2
p.frame('Raised LCD bezel', (-2*c.MM,bezel_y*c.MM,103*c.MM), (44,30,4), (39,25,3), 2.4, dark, axis='Y', lod=2, steps=4)
# Primary channel is large enough to persist in game view; operational details remain legible.
s.marked('Primary channel 16', '16', lcd.name, -2, 102, 8.2, digits, essential=True)
c.label('LCD AIS status', 'AIS  STBY', (-2*c.MM,(front_y-1.11)*c.MM,111*c.MM), 2.4, digits, lod=2)
c.label('LCD GPS status', 'N 51  W 01', (-2*c.MM,(front_y-1.11)*c.MM,96*c.MM), 2.1, digits, lod=2)
c.label('LCD soft key row', 'SCAN   POS   MENU', (-2*c.MM,(front_y-1.11)*c.MM,92*c.MM), 1.65, digits, lod=2)

# Three physically seated soft keys and separated navigation controls.
for x, label in ((-15,'SCAN'),(-2,'POS'),(11,'MENU')):
    p.frame(label+' key well', (x*c.MM,(front_y-.35)*c.MM,84*c.MM), (9,5,1.6),(6.7,2.9,1.1),1.0,edge,axis='Y',lod=2,steps=3)
    form(label+' soft key', dark, 2, 'box', (x*c.MM,(front_y-1.2)*c.MM,84*c.MM),(6.2,2.2,2.5),.8)
    c.label(label+' key marking',label,(x*c.MM,(front_y-1.27)*c.MM,84*c.MM),1.3,white,lod=1)

# Cross-pad, with raised cardinal buttons around an inset centre.
p.frame('Navigation pad socket',(0,(front_y-.3)*c.MM,67*c.MM),(25,19,3),(20,14,2.6),1.5,edge,axis='Y',lod=2,steps=4)
for x,z,word in ((0,73,'UP'),(0,61,'DN'),(-7,67,'L'),(7,67,'R')):
    form('Nav '+word, metal, 2, 'box',(x*c.MM,(front_y-1.15)*c.MM,z*c.MM),(5,2.2,4),1.3)
form('Nav enter',blue,2,'box',(0,(front_y-1.25)*c.MM,67*c.MM),(6,2.5,3.5),1.1)

# Distress-safe and volume key, each with a stepped seat and readable legend.
for x, z, title, mat in ((-17,53,'CALL',blue),(17,53,'CLR',dark)):
    p.frame(title+' key gasket',(x*c.MM,(front_y-.25)*c.MM,z*c.MM),(12,9,2.2),(8.5,5.5,1.7),1.2,edge,axis='Y',lod=2,steps=3)
    form(title+' control',mat,2,'box',(x*c.MM,(front_y-1.12)*c.MM,z*c.MM),(8,2.4,5),1.7)
    c.label(title+' legend',title,(x*c.MM,(front_y-1.24)*c.MM,(z-4)*c.MM),1.6,white,lod=2)

# Speaker: open perimeter frame, dark backing and individually raised drainage slots.
p.frame('Speaker grille rolled rim',(0,(front_y-.2)*c.MM,28*c.MM),(45,34,4),(40,29,3),1.5,metal,axis='Y',lod=2,steps=5)
for z in (17,21,25,29,33,37,41):
    form('Speaker drain '+str(z),edge,2,'box',(0,(front_y-1.1)*c.MM,z*c.MM),(31,1.8,1.15),.55)
for x in (-18,18):
    form('Speaker end port '+str(x),optic,2,'box',(x*c.MM,(front_y-1.1)*c.MM,29*c.MM),(1.5,1.7,17),.7)
c.label('AquaQuake legend','AQUAQUAKE',(0,(front_y-1.2)*c.MM,10*c.MM),2.2,white,lod=2)

# Model identity and lower waterproof battery parting line.
c.label('Radio model mark','LUNA  R26',(0,(front_y-.03)*c.MM,122*c.MM),3.1,white,lod=2)
c.label('Radio class mark','VHF  DSC / AIS',(0,(front_y-.03)*c.MM,117*c.MM),1.8,white,lod=1)
form('Battery joint shadow',edge,2,'box',(0,(front_y-.4)*c.MM,7*c.MM),(50,1.4,1.2),.5)
for x in (-20,20):
    # exposed stainless captive screws on the replaceable lower pack
    form('Battery captive screw '+str(x),metal,2,'turn','Y',(x,(front_y-1.1),7),[(0,1.8),(-.7,1.8),(-1.2,1.25),(-1.2,.5),(-.75,.5),(-.75,0)],24)

# Top hardware: antenna ferrule, flexible aerial and two differentiated rotary knobs.
form('Antenna mount',dark,2,'turn','Z',(0,0,144),[(0,5.5),(2,6),(5,5.4),(7,4.4),(7.5,3.2)],48)
form('Flexible whip aerial',edge,2,'turn','Z',(0,0,151),[(0,3.2),(2,3),(7,2.6),(22,2.3),(31,1.9)],32)
for x, name, radius in ((-18,'SQL',7.5),(18,'VOL',8.5)):
    form(name+' knob boot',edge,2,'turn','Z',(x,0,144),[(0,radius+1),(1,radius+1.4),(3,radius+1.2),(3.5,radius)],48)
    form(name+' rotary grip',dark,2,'turn','Z',(x,0,147),[(0,radius),(1,radius+1),(7,radius+1),(8,radius-.6),(8,radius*.72)],48)
    form(name+' index cap',metal,2,'turn','Z',(x,0,155),[(0,radius*.72),(1,radius*.65),(1.2,0)],32)
    c.label(name+' top legend',name,(x*c.MM,-(radius+1.5)*c.MM,144*c.MM),1.9,white,face='-Y',lod=1)

# Side push-to-talk and accessory cover have gasket lands and proud tactile plungers.
for side in (-1,1):
    sign='Port' if side<0 else 'Starboard'
    for z in ((88,74) if side>0 else (103,)):
        p.frame(sign+' side button seat',(side*29.6*c.MM,0,z*c.MM),(8,13,2.5),(5,9,2),1.4,edge,axis='X',lod=2,steps=3)
        form(sign+' side button',guard if side>0 else dark,2,'box',(side*31.0*c.MM,0,z*c.MM),(2.8,9,7),1.8)
    if side < 0:
        # waterproof accessory socket is capped; annular rim makes the purpose clear.
        p.frame('Accessory port cover seat',(-29.7*c.MM,0,119*c.MM),(9,13,2.4),(5,9,1.8),1.2,edge,axis='X',lod=2,steps=3)
        form('Accessory port cap',dark,2,'box',(-31.0*c.MM,0,119*c.MM),(2.8,9,7),1.7)

# Reverse shell panel, perimeter gasket, clip, raised hinge feet and protected distress switch.
rear_y=s.plane(body,'+Y')
rear= p.loft('Replaceable battery cover',[(6,51,2.4,1.0),(10,55,2.4,1.0),(124,52,2.4,1.0),(135,47,2.4,1.0)],dark,axis='Z',lod=2,corner_steps=4)
rear.location.y=(rear_y+1.1)*c.MM
form('Rear perimeter seal',edge,2,'box',(0,(rear_y+1.05)*c.MM,70*c.MM),(50,1.1,112),7)
# Deep-set belt clip rails and sprung bow, mechanically attached at both ends.
for x in (-13,13):
    p.screw('Clip shoe screw '+str(x),(x*c.MM,(rear_y+2.4)*c.MM,30*c.MM),1.9,1.3,metal,drive='hex',axis='Y',direction=1,lod=2)
    p.screw('Clip upper screw '+str(x),(x*c.MM,(rear_y+2.4)*c.MM,111*c.MM),1.9,1.3,metal,drive='hex',axis='Y',direction=1,lod=2)
form('Belt clip upper shoe',metal,2,'box',(0,(rear_y+2.0)*c.MM,111*c.MM),(34,2.2,11),2.2)
form('Belt clip heel shoe',metal,2,'box',(0,(rear_y+2.0)*c.MM,30*c.MM),(34,2.2,11),2.2)
form('Belt clip spring bow',metal,2,'bow',(rear_y+4.1)*c.MM,[(-16,37,5,2),(-15,51,4,2),(-12,83,3,1.8),(-9,103,3,1.8),(-8,108,7,2.5)],1.5)

# Distress switch is a tactile red-free safety control, ring guarded and labelled.
form('Distress surround plate',guard,2,'box',(0,(rear_y+1.2)*c.MM,83*c.MM),(28,2.4,23),4)
p.frame('Distress guard opening',(0,(rear_y+2.6)*c.MM,83*c.MM),(17,14,2.2),(11,8,1.7),1.5,metal,axis='Y',lod=2,steps=3)
form('Distress guarded plunger',guard,2,'box',(0,(rear_y+3.5)*c.MM,83*c.MM),(9,2.3,6),1.8)
c.label('Rear distress legend','DISTRESS  HOLD 3 SEC',(0,(rear_y+1.2)*c.MM,69*c.MM),2.0,white,face='+Y',lod=2)
c.label('Rear safety legend','LUNA R26   IPX7',(0,(rear_y+1.2)*c.MM,58*c.MM),1.8,white,face='+Y',lod=1)

# Four subtly different contact paths: worn left thumb, right palm, heel and clip edges.
patina.auto(rail, 'coated', contacts=[((0,-15,47),4),((0,15,72),3)], protected=(), seed=51, intensity=.66, direction='Z', floor_wear=False)
