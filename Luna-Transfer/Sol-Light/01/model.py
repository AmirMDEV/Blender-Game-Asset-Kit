import craft as c, press as p, stock as s, controls as ctl, patina
from math import sin, cos, tau
from make_target import form
c.reset()
def finish(n,col,r=.43):
    return c.finish(n,col,0,r,'fine')
shell=c.finish('Petrol enamel',(.032,.082,.108),0,.38,'fine',.08,.004)
dark=s.material('seal')
black=finish('Graphite',(.023,.029,.034))
metal=c.finish('Satin nickel',(.58,.56,.51),1,.34,'brushed',.035,.002)
trim=s.material('anodised')
orange=finish('Signal orange',(.92,.18,.025))
white=c.finish('Ivory',(.89,.86,.73),0,.48,'plain')
amber=c.finish('Amber',(.99,.55,.12),0,.45,'plain')
def box(n,m,x,y,z,w,d,h,b=.3,l=2):
    return form(n,m,l,'box',(x,y,z),(w,d,h),b)
def frame(n,m,x,y,z,w,h,a,b,d,r=3):
    return p.frame(n,(x,y,z),(w,h,r),(a,b,r-1),d,m,axis='Y')
def label(n,t,x,y,z,h,m=white,f='-Y',l=0):
    return c.label(n,t,(x,y,z),h,m,face=f,lod=l)
body=p.loft('Receiver shell',[(-18,182,106,6),(-17,187,111,7),(-14,191,115,8),(-9,192,116,8),(9,192,116,8),(15,190,114,8),(18,183,107,7)],shell,axis='Y')
p.loft('Impact band',[(-9,192,116,8),(-8,193,117,8),(-5,193,117,8),(-4,192,116,8)],black,axis='Y')
y=s.plane(body)
patina.exposed(body,'coated',sites=[(.04,.075,8),(.14,.026,4),(.96,.17,4)],intensity=1.34,seed=81)
frame('Face seal',dark,0,y-.45,0,181,105,178,102,.9,6)
frame('Front return',trim,0,y-.85,0,180,104,177,101,1.7,6)
box('Control deck',finish('Slate enamel',(.046,.069,.08)),37,y-.55,0,103,1.1,98,.48)
case_y=y
def key(n,t,x,z,w,h,d,m):
    ctl.push_key(n,(x,y,z),(w,h,d),(dark,black,m,white),'')
    label(n+' legend',t,x,y-d,z,min(h*.53,1.28*w/len(t)),l=2)
frame('Speaker gasket',dark,-51,y-1,4,74,80,69,75,2,7)
frame('Speaker surround',metal,-51,y-2,4,72,78,68,74,2,6)
box('Acoustic cloth',dark,-51,y-.45,4,68.5,.9,74.5, .35)
for i in range(31):
    z=4+(i-15)*2.3
    box('Louvre %02d'%i,black,-51,y-1.7,z,68.5,1.65,1.38,.3)
for i in range(3):
    box('Guard rib %d'%i,trim,-51+(i-1)*22,y-2.7,4,1.15,.72,74.6,.22)
box('Badge bed',dark,-51,y-.45,-43,69,.9,9,.4)
box('Badge',trim,-51,y-1,-43,68,.6,8,.24)
label('Model','ORBIT   47',-64,y-1.3,-43,5.1,l=2)
label('Type','WORLD RECEIVER',-33,y-1.3,-43,2.8,amber,l=2)
for i,x in enumerate([-83,-19]):
    p.screw('Badge fixing %d'%i,(x,y-1.3,-43),1.15,.4,metal,axis='Y',direction=-1,recess=.22,lod=0)
y=case_y-1.1
frame('Screen seal',dark,37,y-1,30,103,36,98,31,2,4)
frame('Screen lip',trim,37,y-2,30,101,34,97,30,2,3)
glass=box('Tuner glass',c.finish('Smoked LCD',(.018,.024,.021),0,.27,'plain',.02,.001),37,y-1,30,98,2,31,.55)
s.marked('Frequency','15 320',glass,28,30,17,amber,essential=True)
label('Unit','kHz',67,y-2,28,5,amber,l=2)
label('Signal scale','S',-4,y-2,19.6,3.5,amber,l=2)
for i in range(3):
    box('Cell meter %d'%i,amber,70+3*i,y-2.065,19.5,2,.13,3,.04)
label('Band','SW   19 m',4,y-2,41,3.8,amber,l=2)
label('Mode','AM    WIDE',36,y-2,41,3.6,amber,l=2)
label('Time','18:42',74,y-2,41,4,amber,l=2)
for i in range(10):
    h=1.1+i*.25
    box('Signal %d'%i,amber,2+i*2.4,y-2.06,18+h/2,1.5,.12,h,.04)
label('Preset','MEM    04',45,y-2,19.4,3.3,amber,l=2)
for i,t in enumerate(['1','2','3','4','5','6','7','8','9','M','0','ENT']):
    x=-5+16*(i%3)
    z=3-12*(i//3)
    key('Key '+t,t,x,z,13,9,3.6,orange if t=='ENT' else trim)
for i,t in enumerate(['FM','MW','SW','SSB']):
    key('Band '+t,t,43,3-i*12,13,9,3.6,orange if t=='SW' else black)
dial=ctl.selector('Tuning',(70,y,-10),16,12,(metal,black,trim),dark,orange,white,ticks=20,segments=48)
cap=y-12
for i in range(32):
    a=tau*i/32
    x,z=70+13.6*sin(a),-10+13.6*cos(a)
    form('Knurl %02d'%i,trim,2,'rod',(x,y-1.4,z),(x,y-8.1,z),.52,8)
patina.exposed(next(o for o in dial if o.name=='Tuning cap'),'plastic',sites=[(.18,.26,3),(.82,.55,2)],seed=23,intensity=.8)
s.ring('Finger well',(70,cap,-15),4.1,3.2,1.1,metal,segments=32)
form('Thumb pad',black,2,'turn','Y',(70,cap,-15),[(-.65,3.3),(0,3.3)],32)
label('Step','1 kHz',70,y,7.5,2.8,amber)
label('Tune legend','TUNING',70,y,-36,3.6)
key('Power','POWER',69,-44,28,8,3.5,orange)
label('Entry','DIRECT   ENTRY',11,y,-43,3.5)
label('Bands','BAND',43,y,-43,3.2)
for i,x in enumerate([-85,85]):
    for j,z in enumerate([-47,47]):
        p.screw('Rear screw %d%d'%(i,j),(x,18,z),2.3,.8,metal,axis='Y',lod=0)
frame('Cell bay seam',dark,-22,18.6,-19,116,51,111,46,1.2,5)
door=box('Cell hatch',black,-22,19,-19,112,2,47, .8)
for i in (0,1,2,6,7,8):
    box('Release tread %d'%i,trim,23,20.4,-31+i*3,8,.8,1.6,.28)
for i,z in enumerate([-32,-6]):
    box('Hinge seat %d'%i,trim,-79,19,z,5,2,12,.5)
    form('Hinge barrel %d'%i,metal,2,'turn','Z',(-79,20,z),[(-6,2),(-5.5,2.4),(5.5,2.4),(6,2)],24)
p.screw('Hatch lock',(23,20,-19),3,1,metal,axis='Y',drive='slot')
label('Cells','4 x AA    6 V',-30,20,-14,5,white,'+Y')
for i in range(4):
    x=-58+i*18
    box('Cell guide %d'%i,trim,x,20.3,-27,15,.6,6,.25)
    label('Polarity %d'%i,'+   -' if i%2==0 else '-   +',x,20.6,-27,4,white,'+Y')
patina.exposed(door,'plastic',face='+Y',sites=[(.92,.68,7),(.13,.15,4)],seed=42,intensity=.85)
box('Band chart backing',dark,-22,18.35,29,112,.7,37,.32)
box('Band chart',trim,-22,18.95,29,111,.5,36,.24)
box('Chart divider',metal,-6,19.55,29,.45,.7,30,.12)
label('Rear identity','ORBIT   47',14,19.2,38,5,white,'+Y')
label('Serial','S/N  04312',14,19.2,29,3.5,white,'+Y')
label('Supply','DC   6 V',14,19.2,21,3.5,amber,'+Y')
label('Guide','SHORTWAVE    kHz',-40,19.2,42,4.5,white,'+Y')
for i,t in enumerate(['49 m     5900 - 6200','31 m     9400 - 9900','25 m   11600 - 12100','19 m   15100 - 15800']):
    label('Range %d'%i,t,-40,19.2,34-i*6,4,white,'+Y')
for i,x in enumerate([-74,30]):
    for j,z in enumerate([14,44]):
        p.screw('Chart fixing %d%d'%(i,j),(x,19.2,z),1.3,.55,metal,axis='Y',lod=0)
for i,x in enumerate([-68,31]):
    box('Stand lug %d'%i,black,x,19.8,8,9,3.6,4,.6)
    form('Stand axle %d'%i,metal,2,'turn','X',(x,22,8),[(-5,1.6),(-4.6,2),(4.6,2),(5,1.6)],24)
    box('Stand arm %d'%i,trim,x,23.5,-20,4,2.6,56,.62)
box('Stand crossbar',trim,-18.5,23.5,-47,103,2.6,4,.65)
for i,x in enumerate([-64,27]):
    box('Stand pad %d'%i,dark,x,23.5,-48.6,14,3.2,2.8,.75)
frame('Rear vent trim',trim,61,19,0,40,80,36,76,2,4)
box('Vent backing',dark,61,18.5,0,37,1,77,.45)
for i in range(18):
    box('Vent vane %d'%i,black,61,19.6,-34+i*4,36.5,1.6,2.5,.5)
for i,x in enumerate([-73,73]):
    box('Foot %d'%i,dark,x,1,-59,26,24,3,.8)
for i,z in enumerate([28,5,-20]):
    s.ring('Port %d'%i,(-96,4,z),5,3.3,2,metal,face='-X')
    form('Socket %d'%i,dark,2,'turn','X',(-96,4,z),[(-1,3.4),(0,3.4)],32)
    label('Port legend %d'%i,['ANT','PH','DC'][i],-96,4,z-9,3,white,'-X',2)
    s.ring('Jack liner %d'%i,(-97,4,z),3.15,2.05,1.4,black,face='-X')
form('Supply pin',metal,2,'turn','X',(-97,4,-20),[(-1.1,.55),(-.9,.72),(0,.72)],16)
box('Volume recess',dark,-96.5,4,-40,1,20,12,.4)
form('Volume roller',trim,2,'turn','Y',(-97,4,-40),[(-7,4),(-6.5,5),(6.5,5),(7,4)],32)
for i in range(20):
    a=tau*i/20
    x,z=-97+5*cos(a),-40+5*sin(a)
    form('Volume tooth %d'%i,black,2,'rod',(x,-2,z),(x,10,z),.43,8)
label('Volume legend','VOL',-96,4,-49,3,white,'-X',2)
for i,z in enumerate([30,0,-30]):
    box('Grip base %d'%i,black,96.8,4,z,1.6,19,22,.6)
    for j in range(5):
        box('Grip %d %d'%(i,j),dark,98,4,z-8+j*4,1.2,16,2,.4)
box('Pivot saddle',black,-80,4,59,17,15,3,.8)
form('Aerial pivot',metal,2,'turn','Y',(-80,4,62),[(-6,3),(-5,4),(5,4),(6,3)],32)
for i,side in enumerate([-1,1]):
    box('Pivot cheek %d'%i,trim,-80,4+side*6,61,10,2,6,.8)
    s.ring('Pivot washer %d'%i,(-80,4+side*7,62),2.85,1.65,.5,metal,face='-Y' if i==0 else '+Y')
    form('Pivot head %d'%i,black,2,'turn','Y',(-80,4+side*7,62),sorted([(0,1.8),(side*.7,1.8),(side*.94,1.55)]),24)
for i,(a,b,r) in enumerate([(-80,-27,3),(-27,21,2.55),(21,60,2.1),(60,82,1.65),(82,86,2.7)]):
    form('Whip %d'%i,metal,2,'turn','X',(0,4,62),[(a,r),(b-.45,r),(b,r-.35)],24)
box('Whip rest',black,75,4,59.25,8,9,3.5,.5)
for i,side in enumerate([-1,1]):
    box('Rest clip %d'%i,trim,75,4+side*2.1,62,6,1.4,4,.52)
for i,x in enumerate([26,47]):
    box('Top seat %d'%i,dark,x,-8,58.55,17,7,1.1,.45)
    box('Top switch %d'%i,orange if i==0 else trim,x,-8,59.7,13,5,1.4,.45)
    label('Top legend %d'%i,['LIGHT','LOCK'][i],x,-8,60.4,2.6,white,'+Z')

