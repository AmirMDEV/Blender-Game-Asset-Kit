"""One complete artist recipe. Profiles in mm. Supply hooks through an explicit trusted Python file."""
from math import pi,cos
import numpy as np

def seat(x,t,n,rect):
    # Broad sloped mounting flange narrowing toward the carry yoke.
    return rect(x+np.sign(x)*4*t,0,68-19*t,112-46*t,26-8*t,n)
def face_outline(n,fillet):
    return fillet([(-155,172),(-137,192),(137,192),(155,172),(155,125),(148,109),(148,61),
        (130,38),(-130,38),(-148,61),(-148,109),(-155,125)],n,.41)
def grille(y,h,n,fillet):
    return fillet([(-61,y-h/2+14),(-47,y-h/2),(48,y-h/2),(61,y-h/2+13),
                   (61,y+h/2-14),(47,y+h/2),(-48,y+h/2),(-61,y+h/2-13)],n,.39)

def hand(x,d,rect):
    swell=1.32*cos(x*pi/80)+2.43*(abs(x)/80)**8
    finger=(.45+.55*cos((x+1)*pi/13))*(1-(abs(x)/80)**6)
    q=rect(0,307,47.5+swell+2*d,36.15+swell+2*d,10.6,14)
    q[:,1]+=np.clip((307-q[:,1])/12,0,1)*finger*2.27
    return q

def pressure(spot,body,fleck):
    return np.clip(.84*spot(8,253,47,32,-.055)+.45*spot(-22,257,21,24)+.17*body+.09*fleck,0,1)

def charging_pad(box):
    return box(2,-2,32.5,55,7,.127)

def drag_marks():
    return [(40,23,58,25,1.25),(45,21.4,57,22.9,.32),(47,27.1,56,28,.42),
            (59,32.5,65,33.7,.44),(38,18.7,48,19.1,.44),(49,25.8,59,26.9,.16)]
