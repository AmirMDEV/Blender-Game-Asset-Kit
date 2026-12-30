"""Deterministic 2D seat selection on a rectangular mounting face."""
from math import isfinite


def place(x,y,limits,footprints,obstacles,flexible=True):
    """Closest Euclidean legal centre using exact corners of forbidden rectangles.

    Limits apply to the anchor, footprints are relative to it, obstacles are absolute.
    """
    x0,y0,x1,y1=limits
    if not (x0<=x1 and y0<=y1 and all(map(isfinite,(x,y,*limits)))):
        raise ValueError('Invalid mounting limits or centre')
    def clamp(value,lo,hi):
        return max(lo,min(value,hi))
    xs={clamp(x,x0,x1),x0,x1}
    ys={clamp(y,y0,y1),y0,y1}
    blocked=[]
    for left,bottom,right,top in footprints:
        for a,b,c,d in obstacles:
            space=(a-right,b-top,c-left,d-bottom)
            xs.update((space[0],space[2]))
            ys.update((space[1],space[3]))
            blocked.append(space)
    possible=[]
    for u in sorted(xs):
        for v in sorted(ys):
            if not x0<=u<=x1 or not y0<=v<=y1:
                continue
            if any(a<u<c and b<v<d for a,b,c,d in blocked):
                continue
            if flexible or (x==u and y==v):
                possible.append(((x-u)**2+(y-v)**2,u,v))
    if not possible:
        raise ValueError('No clear seat for this part on the specified face')
    _,u,v=min(possible)
    return u,v


def closest(point,contour):
    """Snap a requested mark to the nearest actual segment of the section."""
    u,v=point
    def segment(a,b):
        x,y=a
        dx,dy=b[0]-x,b[1]-y
        t=min(1,max(0,((u-x)*dx+(v-y)*dy)/(dx*dx+dy*dy)))
        xx,yy=x+t*dx,y+t*dy
        return ((xx-u)**2+(yy-v)**2,xx,yy)
    _,x,y=min(segment(a,b) for a,b in zip(contour,contour[1:]+contour[:1]))
    return x,y
