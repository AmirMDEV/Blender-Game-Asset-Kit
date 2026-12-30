"""Relay 04.2 material revision. Local projections in mm, independent of UV0 and print charts."""
from pathlib import Path
import hashlib,json
import artist
import numpy as np

# u,v vectors, lower left and dimensions in mm. U,V linear forms are shared
# between Blender Object coordinates and the mm-space Embree hit position.
X=(1,0,0);Y=(0,1,0);Z=(0,0,1)
PLANES={
 'Console':(X,Z,-160,32,320,196,12),
 'Cover':(X,Z,-90,129,152,52,22),
 'Deck':(X,Y,-180,-110,360,220,9),
 'Bridge':(X,Z,-150,224,300,104,12),
 'Along':(X,Y,-150,-27,300,54,15),
 'Palm':(X,(0,.57,.82),-85,216,170,72,14),
 'Valley':(X,(0,.57,.82),-85,216,170,72,14),
 'Intake':(Y,Z,-102,30,204,170,9),
 'Exhaust':((0,-1,0),Z,-102,30,204,170,8),
 'Sill':(X,Z,-182,0,364,60,10),
 'Skids':(X,Y,-180,-110,360,220,5),
 'Back':(X,Z,-178,27,356,180,6),
 'Housing':((.86,.49,0),Z,-215,17,430,210,6),
}
for i,s in enumerate((1,-1)):
    for j,t in enumerate((-1,1)):
        PLANES['Toe'+str(i*2+j)]=((s*.707107,-t*.707107,0),Z,-10,8,120,210,10)

def zone(group,name):
    if group=='Sleeve':return 'Palm' if name=='Herringbone grip' else 'Valley'
    if group.startswith('Guard'):
        return 'Toe'+str((2 if group.split()[1]=='-1' else 0)+(group.split()[2]=='1'))
    if group=='Sole':return 'Skids' if name in ('Silicone runner','Drain channel lip') else 'Sill'
    if group=='Window':return 'Cover'
    if group=='Bridge':return 'Bridge'
    if group in ('DuctR','WallR','Inlet'):return 'Intake'
    if group in ('DuctL','WallL'):return 'Exhaust'
    if group=='Back':return 'Back'
    if group in ('Deck', 'Seat 1','Seat -1') or (group=='Hood' and name=='Rolled shoulder'):return 'Deck'
    if group in ('Housing','Hood') and name in ('Gas assisted moulding','Perimeter labyrinth','Environmental seal'):return 'Housing'
    return 'Console'

def palette(spec):
    # sRGB; perceptual roughness, metallic, micro bump strength.
    for key,values in {
      'slate':('3c4b54',.395,0,.41),'grip':('252628',.646,0,.53),
      'anodised':('bcbab5',.358,1,.046),'skin':('5e635d',.398,0,.24),
      'tray':('303638',.561,0,.37),'seal':('15171b',.58,0,.21),
      'rail':('24282c',.55,0,.45),'rubber':('1f2123',.645,0,.46),
      'poly':('25272a',.434,0,.29),'cartridge':('343a3b',.351,0,.18),
      'clear':('fafcff',.09,0,.006),'metal':('afb2b1',.318,1,.091),
      'bolt':('817d76',.351,1,.075),'face':('3e4347',.366,0,.23)
    }.items():spec[key]=values
    return spec

def build_map(zone,seed,out):
    import cv2
    from PIL import Image
    _,_,a,b,w,h,k=PLANES[zone]
    rng=np.random.default_rng(seed)
    shape=(h*k,w*k)
    y=b+h-(np.arange(h*k,dtype='f')[:,None]+.5)/k
    x=a+(np.arange(w*k,dtype='f')[None,:]+.5)/k
    def noise(dx,dy=None):
        field=rng.standard_normal((max(2,round(h/(dy or dx))),max(2,round(w/dx))),dtype='f')
        return cv2.resize(field,shape[::-1],interpolation=cv2.INTER_CUBIC)
    def sat(f):return np.clip(f,0,1)
    def spot(u,v,rx,ry,tilt=0):
        return np.exp(-(((x-u)/rx)**2+((y-v-(x-u)*tilt)/ry)**2))
    def box(u,v,rx,ry,r=0,angle=0):
        q=np.abs(x-u+angle*(y-v))-rx+r
        l=np.abs(y-v-angle*(x-u))-ry+r
        return np.hypot(np.maximum(q,0),np.maximum(l,0))+np.minimum(np.maximum(q,l),0)-r
    def ridge(d,spread):return np.exp(-(d/spread)**2)
    micro=noise(.13);fine=noise(.46);fleck=noise(1.5);body=noise(6.2);wide=noise(22)
    grit=sat(.10+.30*micro+.18*fine+.135*fleck+.09*body)
    speck=sat((micro+.47*fine+.28*fleck-1.83)*1.95)
    torn=sat(.6+.19*micro+.21*fine+.22*fleck+.18*body)
    dust=(grit*.009+speck*.046)*sat(.54+.25*wide+.24*body)
    rough=.018*body+.016*wide+.012*fleck+.018*fine+.022*micro
    relief=.024*micro+.013*fine+.009*body
    def drag(strokes,wear=1):
        nonlocal dust,rough,relief
        wipe=np.zeros(shape,'f')
        for X0,Y0,X1,Y1,r in strokes:
            for n in range(5):
                u=rng.uniform(.01,.4);v=rng.uniform(.55,1.05)
                shift=rng.normal()*.65*r if n else 0
                def point(t):return (round((X0+t*(X1-X0)-a)*k),round((b+h-Y0-t*(Y1-Y0)-shift)*k))
                cv2.line(wipe,point(0 if not n else u),point(1 if not n else v),float(1 if not n else rng.uniform(.13,.68)),max(1,round(k*r*(.64 if not n else .18))))
        stamp=cv2.GaussianBlur(wipe,(0,0),.52)*(.27+.73*torn)*wear
        dust+=stamp*.385
        rough+=stamp*.069
        relief-=stamp*.245
    if zone.startswith('Toe'):
        right=zone=='Toe0'
        scale=[1,.36,.54,.19][int(zone[-1])]
        end=sat(1-(y-12)/33)
        catch=sum(ridge(y-z,.73) for z in (28.4,34.4,40.4,46.4,52.4))
        recess=sum(ridge(y-z,1.08) for z in (23.4,29.5,35.6,41.6))
        dust+=scale*(.9*end**2+.39*catch+.28*recess)*(.34*grit+.22*speck+.023*torn)
        dust+=scale*.22*grit*spot(23,183,14,2)
        dust+=(.16+.22*scale)*(grit+.25*speck)*sat(.64+.21*body+.31*wide)*sum(ridge(y-z,.88) for z in (184.5,190.5,196.5))
        dust+=scale*(.25+.75*torn)*(.045+.69*speck+.28*grit)*spot(43,21,26,7,-.05)
        dust+=scale*.21*catch*sat(.32+.41*body+.16*fine)*torn
        rub=spot(49,23,24,13)
        rough-=.144*scale*rub*torn
        if right:
            drag(artist.drag_marks())
            dust*=1-.84*ridge(y-24,.56)-.68*ridge(y-29.8,.68)
            # No isolated bright scratch where the injection-moulded return meets the side plate.
            rough-=.025*spot(53,58,14,6)*sat(.55+.26*body)
        if zone=='Toe2':drag([(29,18,38,19.3,.52),(30,19,34,19.6,.32)],.52)
    elif zone=='Sill':
        broken=sat(.17+.27*wide+.23*body+.13*fleck+.66*spot(138,14,52,17)+.28*spot(-121,12,32,11))
        dust+=broken*(sat((26-y)/18)**1.3+.42*ridge(y-26.4,.86)+.26*ridge(y-34.9,.8))*(.5*grit+.145*speck+.032*torn)
        dust+=(.12+.55*grit+.72*speck)*broken*sat(.4+.59*fleck+.22*fine)*spot(130,19,72,6,.035)
        dust+=(.19*grit+.36*speck+.021*torn)*spot(-120,20,34,6,-.04)
        dust+=.41*broken*ridge(y-26.3,1.5)*(.51*torn+.31*grit)
        drag([(106,15,121,15.7,.57),(110,14,117,14.2,.23),(-84,12,-77,13,.38)],.86)
    elif zone=='Skids':
        channel=ridge(((y+8.0)%16)-8,1.45)
        dust+=(.12+.3*channel+.25*sat((abs(y)-64)/25))*grit
        rough-=.164*sat(.5+.25*noise(1,14)+.16*wide)*(1-channel)
    elif zone=='Palm' or zone=='Valley':
        pressure=artist.pressure(spot,body,fleck)
        if zone=='Palm':
            rough-=.219*pressure
            relief*=1-.47*pressure
            dust+=(speck*.24+grit*.018)*(1-pressure)
            drag([(-13,261,-12,257,.16),(30.5,256,30.1,254,.17)],.34)
        else:
            rough+=.018
            dust+=sat(.48+.33*body+.24*wide)*(.16*grit+.47*speck)*(.36+.62*sat((y-230)/28))
    elif zone=='Bridge':
        # Tool lines follow the return of the yoke round each bearing.
        u=np.maximum(0,abs(x)-90-10.3*sat((321-y)/65))
        v=np.maximum(0,y-281)
        radius=np.hypot(u,v)
        # Respect the source sampling rate. Match the grain to the bend radius,
        # combining fine tooling tracks with a lower-frequency satin variation.
        def trace(rate):
            q=(radius*rate+.027*body+.022*fleck).astype('f')
            return cv2.remap(rng.standard_normal((2,1900),dtype='f'),q,np.zeros(shape,'f'),cv2.INTER_LINEAR)
        tool=trace(4.85)
        satin=trace(1.37)
        envelope=sat(.73+.13*wide+.115*body)
        brush=(.74*tool+.46*satin)*envelope+.17*micro
        relief=.059*brush+.006*fine
        rough=.048*brush+.025*satin+.015*body+.012*wide
        dust*=.22
        drag([(123.5,300.8,128.7,304.3,.4),(124.1,300.3,126,301.7,.13)],.62)
        for u in (-121,121):
            dust+=ridge(np.hypot(x-u,y-262)-10,.86)*grit*.18
        ring=np.hypot(x-121,y-262)
        dust+=ridge(ring-2.2,.2)*sat((x-120.5)*2)*torn*.32
    elif zone=='Along':
        brush=.71*noise(9,.145)+.44*noise(21,.63)
        rough=.058*brush+.018*body+.011*wide
        relief=.066*brush+.011*micro
        dust*=.23
    elif zone=='Cover':
        dx=x-51.4;dy=y-169
        q=np.hypot(dx-.3*dy+.026*dy**2+.045*fleck,dy*.72)
        fade=spot(50.8,169.5,5.9,7.3,.34)*sat(.55-.11*dx+.11*dy+.23*body)
        partial=(.22+.78*ridge((q%.51)-.23,.12))*sat((q-1.72)*1.3)
        rough=fade*(.048+.055*partial)*torn+.002*body+.002*wide
        relief=np.zeros(shape,'f');dust=np.zeros(shape,'f')
    elif zone=='Console':
        dust*=.45
        grub=.25*grit+.23*speck+.024*torn
        dust+=.076*grit*spot(-112,159,6,3)+.21*grit*spot(-111,63,5,2)
        dust+=.21*grit*ridge(box(0,211,59,9.7,3),1.25)
        for u,v,rx,ry,r in [(-47,81,36,26,3),(33,81.4,29,25.6,6),(101,81.4,29,25.6,6),(-14,155,75,25,8),(0,115,151,74,17)]:
            d=box(u,v,rx,ry,r)
            dust+=grub*ridge(d,.71)*sat(.5+.25*body+.24*wide)
        for u,v,r in [(-113,83,20),(-114,155,16.6),(-139,167,3),(139,167,3),(-127,49.74,3),(127,49.74,3)]:
            dust+=grub*ridge(np.hypot(x-u,y-v)-r,.85)*.87
        rough-=.132*spot(-112.6,154,5.8,5.2)*(.78+.22*torn)+.097*spot(78,136,5,2)
        rough-=.114*spot(-63,94,11,6)+.07*spot(31,86,20,19)
        dust+=grub*ridge(box(-63,94,6,3,2),1.25)*.74
        drag([(-74.2,95.9,-68.8,95,.68),(-72,92,-68.7,92.6,.38),(-60.8,99.6,-61.3,96.7,.33),
              (-75.6,98.9,-68,96.1,.42),(-73.3,99.2,-67,97,.25),(25.1,97.7,30.1,94.4,.39),
              (-54,95,-57.1,94.5,.26),(28.7,96.4,30.6,94.2,.59),(29.4,94.8,31,93.3,.22),
              (16.2,68.6,18.5,69.7,.43),(40.5,72.2,42.7,71.5,.31),(-112,62,-109,63,.34)],.87)
        drag([(-35,43,-17,42.6,.32),(116,42,123,43,.36),(114,42,121,42.6,.15)],.48)
    elif zone=='Deck':
        footprint=artist.charging_pad(box)
        pad=box(0,0,80,72,11)
        wipe=sat(.52-.096*footprint+.096*body+.051*fleck)
        rough-=.095*wipe+.026*ridge(footprint,2.52)*torn
        dust+=(.021+.084*grit+.068*speck)*sat(.6+.19*body+.15*wide)*sat(-pad)*(1-.96*wipe)
        dust+=ridge(footprint-1.7,3.5)*(.018+.048*grit)*sat(.64+.31*body+.29*wide)
        dust+=ridge(pad,1.85)*(.23*grit+.14*speck+.012*torn)
        for u in (-120,120):
            shoe=box(u,0,32,54,17)
            dust+=(.23*grit+.145*speck+.014*torn)*(ridge(shoe,2.6)+ridge(shoe-3.5,6)*sat(.45+y/96))
            for j in (-1,1):
                for v,centre,r in [(u,46.5*j,4.8),(1.2*u,76*j,3.4)]:
                    dust+=ridge(np.hypot(x-v,y-centre)-r,1.1)*(.27*grit+.014*torn)
        drag([(28,11,27.3,15,.23),(27.8,11,27.4,13,.16),(-65,-32,-61,-34,.19)],.45)
    elif zone in ('Intake','Exhaust'):
        right=zone=='Intake'
        low=99 if right else 50
        lip=ridge(y-low,1.95)+.4*ridge(y-179,.88)+.42*ridge(y-(low+180)*.5,.74)
        dust+=lip*sat(.55+.25*body+.15*wide)*(.43*grit+.15*speck+.018*torn)
        dust+=spot(-38,low+14,54,19)*(.05*grit+.12*speck)
        if right:drag([(-64,69,-60,67,.48),(-60,70,-58,69,.22)],.53)
    elif zone=='Back':
        dust+=ridge(box(0,114.5,75,40,5),1.27)*grit*.115
        drag([(109,66,122,62,.46),(-96,157,-88,155,.26)],.41)
    else:
        dust+=.077*grit*ridge(y-37,2.4)+.052*grit*ridge(y-193,1.7)
    # R = local deposit opacity, G = roughness offset, B = relief, 0.16 mm full range.
    dust*=dict(Console=1.65,Sill=2.1,Deck=1.48,Intake=1.86,Exhaust=1.75).get(zone,1.92 if zone.startswith('Toe') else 1.)
    if zone not in ('Cover','Bridge','Along'):
        relief+=.049*fine+.03*micro
        dust+=.018*sat(.15+.64*fine+.34*fleck+.35*body)
    rough+=.24*dust
    relief+=.29*dust
    raw=np.stack([dust,128/255+rough/.8,128/255+relief],axis=-1)
    img=np.clip(np.rint(raw*255),0,255).astype('uint8')
    Image.fromarray(img).save(out/(zone+'.png'),compress_level=3)
    return dict(dimensions=list(img.shape[:2][::-1]),ranges=[list(map(int,(im.min(),im.max()))) for im in np.moveaxis(img,-1,0)])

def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def generate(out):
    meta={}
    for i,z in enumerate(PLANES):
        meta[z]=build_map(z,7123+i,out)
        print(z,meta[z],flush=True)
    (out/'Surfaces.json').write_text(json.dumps(meta,indent=2))
