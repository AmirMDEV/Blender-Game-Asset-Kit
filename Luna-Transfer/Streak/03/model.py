import bpy, craft as c, controls as ctl, patina
from make_target import form
c.reset()
panelY=-118.0 # front face: panel centre -114 minus half depth 4
case=c.finish('Graphite enamel case',(.105,.125,.14),.78,.29,'brushed',.12,.012)
rub=c.finish('Rubber feet',(.025,.03,.032),0,.72,'rubber',.08,.01)
steel=c.finish('Machined alloy',(.38,.41,.42),.9,.25,'turned',.08,.004)
black=c.finish('Panel charcoal',(.022,.028,.031),.2,.46,'fine',.08,.004)
white=c.finish('Warm legend ink',(.78,.78,.7),0,.48,'plain',.01,0)
green=c.finish('Phosphor glass',(.13,.38,.19),.1,.18,'fine',.04,.002)
amber=c.finish('Indicator amber',(.8,.32,.045),.1,.3,'plain',.02,.001)
# tapered portable cabinet, recessed front face and deep CRT tunnel
form('Main formed cabinet',case,2,'box',(0,0,0),(300,225,150),8)
form('Front inset panel',black,2,'box',(0,-114,0),(286,8,136),5)
form('CRT steel bezel',steel,2,'box',(-30,-120,25),(132,5,96),5)
form('CRT dark glass',black,2,'box',(-30,-123,25),(119,2,83),3)
form('Green phosphor face',green,2,'box',(-30,-124.2,25),(108,1,72),2)
for i in range(11):
 x=-81+i*10.2
 form('Graticule vertical %02d'%i,white,1,'box',(x,-125,25),(0.32,.3,67),.15)
for i in range(8):
 z=-8+i*9.4
 form('Graticule horizontal %02d'%i,white,1,'box',(-30,-125,z),(105,.3,.32),.15)
for x,z in [(-128,48),(-128,-49),(128,48),(128,-49)]: form('Panel fastener',steel,0,'turn','Y',(x,-121,z),[(0,2.5),(2,2.5)],24)
for x in [-112,-80,-50,4,34,64,94,118]:
 ctl.selector('Calibrated control', (x,panelY,-43 if x<0 else 43), 8,8,(steel,case,steel),rub,amber,white,ticks=10,unit='V',lod=2)
for x,label in [(-105,'CH 1'),(-75,'CH 2'),(105,'TRIGGER')]:
 c.label('Panel legend '+label,label,(x,panelY,-59),4,white)
for x,label in [(-94,'INPUT 1'),(-43,'INPUT 2'),(18,'EXT TRIG')]:
 form('BNC socket',steel,2,'turn','Y',(x,panelY-2,-66),[(0,6),(5,6)],32)
 c.label('Connector legend '+label,label,(x,panelY,-57),3.2,white)
ctl.nameplate('Instrument identity',(82,panelY,-22),(70,24),(black,steel,white),'LUNA 465','DUAL TRACE 100 MHz',True,0)
# side cooling slots, carrying handle, rear access panel, feet and stand
for side in [-1,1]:
 for i in range(7): form('Side vent',black,1,'box',(side*151,25,-38+i*12),(2,72,2),.8)
 form('Rubber foot',rub,2,'box',(side*115,72,-77),(32,30,5),2)
form('Handle mount bar',case,2,'box',(0,-4,78),(155,12,8),3)
form('Top carry handle',rub,2,'bow',-4,[(-65,78,14,14),(-65,108,14,14),(65,108,14,14),(65,78,14,14)],2)
form('Rear service cover',case,2,'box',(0,115,0),(260,5,110),5)
form('Rear safety panel',black,1,'box',(0,118,0),(150,2,62),3)
c.label('Rear warning','HIGH VOLTAGE',(0,118,8),7,white,face='+Y')
patina.auto('Main formed cabinet','coated',contacts=[((140,-80,-70),14),((-140,-80,-70),14),((0,30,75),12)],protected=[((0,-114,25),60)],intensity=.78,seed=465,direction='X')
