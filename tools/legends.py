"""Pad-print stencils in physical panel coordinates and deterministic contact masks."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import os
from tooling import CHART

def typeface(font):
    override=os.environ.get('RELAY_FONTS')
    if override:
        f=Path(override)/font
        if not f.is_file():raise FileNotFoundError(f)
        return f
    for folder in [Path(os.environ.get('WINDIR','/'))/'Fonts',Path('/usr/share/fonts/truetype/dejavu'),Path('/Library/Fonts')]:
        for name in (font,{'arialbd.ttf':'DejaVuSans-Bold.ttf','consolab.ttf':'DejaVuSansMono-Bold.ttf'}.get(font,'DejaVuSans.ttf')):
            f=folder/name
            if f.is_file():return f
    raise FileNotFoundError('Set RELAY_FONTS to a directory with '+font)

def print_art(out):
    im=Image.new('RGBA',(4096,4096))
    d=ImageDraw.Draw(im)
    def xy(x,z):
        a,b,w,h,u,v,m,n=CHART[c]
        return (round(2*(u+(x-a)*m/w)),round(2*(v+n-(z-b)*n/h)))
    def size(mm):return max(1,round(2*mm*CHART[c][6]/CHART[c][2]))
    bone='#e3e1d5';amber='#ff903f';smoke='#a9b0aa';dim='#3b504f';jade='#7ff2be';ice='#dcefed'
    def label(x,z,s,h,col=bone,font='bahnschrift.ttf',anchor='mm'):
        d.text(xy(x,z),s,font=ImageFont.truetype(str(typeface(font)),size(h)),fill=col,anchor=anchor)
    def line(x,z,X,Z,col=smoke,w=.34):d.line([xy(x,z),xy(X,Z)],fill=col,width=size(w))
    def box(x,z,w,h,col=bone):d.rectangle([xy(x-w/2,z+h/2),xy(x+w/2,z-h/2)],fill=col)
    def arc(x,z,r,start,end,col=bone,w=.81):d.arc([xy(x-r,z+r),xy(x+r,z-r)],start,end,fill=col,width=size(w))
    c='K'
    for i in range(3):
        x=-46+3.73*i
        d.polygon([xy(x,207),xy(x+2.35,207),xy(x+5.62,215),xy(x+3.27,215)],fill=amber if i==0 else bone)
    label(-14,210.9,'R E L A Y',8.54,bone,'arialbd.ttf')
    line(10,206.93,10,215.04,smoke,.5)
    label(29.54,211,'R4   /   1200',5.41,bone)
    c='F'
    for j in range(34):arc(-60.8,155,17.62,126+j*8.73,132+j*8.73,jade if j<27 else dim,2.02)
    label(-62.9,155.1,'78',15.61,ice,'arialbd.ttf')
    label(-51.64,153.66,'%',4.37,jade)
    label(-60.8,142,'LFP',3.36,jade)
    line(-36.5,139,-36.5,171,dim,.47)
    for x,s in [(-16,'INPUT'),(25,'OUTPUT')]:
        label(x,167,s,3.67,ice)
        label(x,156,'000',12.74,ice,'consolab.ttf')
        label(x+14,153.4,'W',4.64,jade)
    line(-29,147,49,147,dim,.37)
    label(-15,141.4,'DC   ON',3.55,jade)
    label(24,141.4,'STANDBY',3.55,ice)
    arc(-114,155,5.15,301,598,bone,1);line(-114,161,-114,155.34,bone,1.17)
    label(-114,134.7,'POWER',4.07);label(103,136,'LIGHT',4.13)
    line(76,136,82,136,bone,.59);line(79,133.9,79,138.1,bone,.6)
    label(-113,115.38,'DC    12 V',4.22);label(-113,83,'12V',6.42)
    line(-118,78,-108,78,bone,.48)
    for x in [-118,-114.6,-111.2]:line(x,76.5,x+2.44,76.5,bone,.39)
    label(-113,54.16,'10 A MAX',3.36,smoke)
    label(-59,116,'USB   OUTPUT',4.02);label(-15,116,'DC',3.73)
    label(-63,86.8,'C1    100 W',3.22);label(-31,86.8,'C2    30 W',3.22)
    for x in (-63,-31):label(x,64.35,'18 W',3.34)
    for x in (-89,-4):line(x,57,x,109,'#788586',.28)
    label(43,116,'AC    230 V    ~    50 Hz',4.1);label(107,116,'AC',3.66)
    for x in [33,101]:
        label(x-11,76.4,'N',2.31,'#838584');label(x+11,76.4,'L',2.31,'#838584')
    label(66,49.8,'PURE SINE WAVE    /    1200 W TOTAL',3.34,smoke)
    c='T'
    for r in (21,25):arc(0,0,r,0,360,'#676e69',.43)
    label(0,0,'15 W',7.24,'#9d9e92')
    c='R'
    label(-40,89,'AC  INPUT',4.23);label(28,89,'SOLAR   /   DC',4.23);label(24,67,'MPPT',5.97,smoke)
    c='B'
    label(-41,142,'RELAY    R4',9.36,bone,'arialbd.ttf');label(34,142,'FIELD POWER UNIT',5.14)
    line(-66,134,66,134,bone,.49)
    for j,t in enumerate(['MODEL       R4-UK    /    1024 Wh','BATTERY    LiFePO4     51.2 V','OUTPUT      230 V    ~    50 Hz','KEEP AIR INLETS CLEAR','SERVICE BY QUALIFIED PERSONNEL']):
        label(-65,127-j*7,t,3.92,bone,anchor='lm')
    rng=np.random.default_rng(4004)
    x=11
    while x<63:
        w=rng.choice([.44,.76,1.13]);box(x,115,w,22,bone);x+=w+rng.choice([.6,1.25,.72])
    label(37,98,'R4   04  0036',4.24,smoke,'consolab.ttf')
    line(-66,91,66,91,bone,.44)
    label(0,84,'R4    /    FIELD SERIES           •           DESIGNED FOR INDOOR USE',3.86,smoke)
    im.save(out/'Print.png')
