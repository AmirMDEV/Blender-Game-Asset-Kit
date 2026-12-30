import numpy as np


def seat(x, t, n, rect):
    return rect(x + np.sign(x)*4*t, 0, 68-19*t, 112-46*t, 26-8*t, n)


def hand(x, d, rect):
    s = x / 80
    swell = 1.3*np.cos(np.pi*s) + 2.3*s**12
    size = swell + 2*d
    section = rect(0, 307, 47.5+size, 36.15+size, 10.6+d, 14)
    fade = np.clip((307-section[:, 1])/12, 0, 1)
    scallop = 1.15*(1-np.cos(2*np.pi*x/26))
    section[:, 1] += scallop*(1-s**8)*fade
    return section


def face_outline(n, fillet):
    return fillet([(-155,172), (-137,192), (137,192), (155,172),
                   (155,125), (148,109), (148,61), (130,38),
                   (-130,38), (-148,61), (-148,109), (-155,125)], n, .41)


def grille(y, h, n, fillet):
    lo, hi = y-h/2, y+h/2
    return fillet([(-53,lo), (61,lo), (73,lo+12), (73,hi-20),
                   (54,hi), (-60,hi), (-73,hi-13), (-73,lo+17)], n, .39)


def pressure(spot, body, fleck):
    broad = .88*spot(0, 253, 47, 32)
    thumb = .37*spot(-22, 249, 21, 17, -.14)
    return np.clip(broad + thumb + .056*body + .032*fleck, 0, 1)


def charging_pad(box):
    return box(2, -2, 32.5, 55, 7, .12)


def drag_marks():
    return [(40,23,58,25,1.2), (44,22,53,23,.35),
            (38,25.6,46,26.5,.47), (50,28,56,29.2,.27),
            (46,20,49,20.4,.22)]
