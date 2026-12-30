"""Millimetre interfaces shared by the hero, the projection cages and the inspection pass."""
from math import pi, sqrt
import numpy as np
from tooling import rect, circle

FANS = (-27.5, 27.5)
HEIGHT = 139.
BORE = 25.
SCREWS = [(s * 60., z) for s in (-1, 1) for z in (47., 183.)]


def blade_openings():
    return [circle(x, HEIGHT, BORE, 100) for x in FANS]


def body(factory):
    # Extrude across X so both sides of the moulding share two continuous air passages.
    factory.group_at('Housing', 'R')
    rows = []
    for t in np.linspace(0, pi/2, 18):
        d = 24*(1-np.sin(t))
        rows.append((rect(0, 114.6, 199-2*d, 155, 4.6, 10), -147-24*np.cos(t)))
    factory.loft('Gas assisted moulding', 'slate', rows+[(p,-x) for p,x in rows[::-1]],
                 blade_openings())


def guard_profile(s,t,r,angles):
    # The returns end short of the two cassettes. Preserve the radius over the corner.
    x, y = np.abs(np.cos(angles)), np.abs(np.sin(angles))
    u = 147 + r*x
    v = 75.5 + r*y
    # Keep the front/rear end at x > 156.5 on both the inner and outer curve.
    u = 147 + np.sqrt((r*x)**2 + 9.35**2 * np.clip((y-.76)/.217,0,1)**2)
    v -= (r*.2144 + 3.7)*np.clip((x-.81)/.167,0,1)**2
    return np.column_stack([s*u,t*v])


def openings():
    # Each bank follows the swept disc, with solid lands at the centre and outer rim.
    apertures = []
    for cx in FANS:
        for i in range(-4,5):
            u = 5.32*i
            h = 2*sqrt(24.6**2-(abs(u)+1.65)**2)
            q = rect(u,0,3.25,h,1.55,7)
            angle = .115*np.sign(cx)
            a,b = np.cos(angle),np.sin(angle)
            apertures.append(q@np.array([[a,b],[-b,a]]) + [cx,HEIGHT])
    return apertures


def ventilate(factory,axis,outline):
    P,D = factory.pad,factory.disc
    factory.group_at('Wall'+axis,axis,axis)
    P('Seal','seal',0,115,137,153,10,171,172.08,.43,12,blade_openings())
    P('Air duct','rail',0,115,135,151,9,172.08,174.1,.83,12,blade_openings())
    for x,z in SCREWS:
        factory.screw(x,z,174.1,.91)
    factory.group_at('Duct'+axis,axis,axis)
    for cx in FANS:
        # A stationary spider and a hub share the shaft. Leave a radial running gap.
        for i in range(4):
            angle = pi/4 + i*pi/2
            u,v = np.cos(angle),np.sin(angle)
            arm = rect(15.25,0,19.5,2.1,.84,4) @ np.array([[u,v],[-v,u]]) + [cx,HEIGHT]
            factory.loft('Motor spider','dark',[(arm,164.2),(arm,165.8)])
        D('Motor plate','dark',cx,HEIGHT,6.4,164.2,167.7,.45,11)
        D('Hub','poly',cx,HEIGHT,7.25,167.7,171.45,.5,14)
        D('Axle plug','bolt',cx,HEIGHT,2.2,171.45,171.79,.12,8)
        for a in np.arange(9)*2*pi/9:
            q = np.array([[cx+r*np.cos(a+t),HEIGHT+r*np.sin(a+t)] for r,t in
                          [(7.18,0),(17,.06),(23.65,.195),(23.65,.532),(17,.476),(7.18,.45)]])
            factory.loft('Swept vane','rail',[(q,168.35),(q,170.28)])
    # The rigid perforated guard is seated on the flat carrier. Separate profiles for
    # the panel, the gasket and the rolled trim leave a narrow continuous reveal.
    factory.die('Raked open louvres','rail',outline,
                [(4.13,174.1),(4.13,179.42),(4.32,179.91),(4.74,180.09)],openings())
    factory.rim('Air intake return','slate',outline,
        [(-1.25,174.96),(-1.65,177.6),(-1.3,179.86),(-.42,181.09),(.67,181.53),
         (2.09,181.17),(3.04,180.16),(3.65,178),(3.65,174.96)])
    factory.rim('Duct weather strip','seal',outline,
        [(-2.41,174.1),(-2.56,174.55),(-2.26,174.96),(3.71,174.96),(3.71,174.1)])
