"""Cross sections, chart coordinates, closed shells and mechanical interfaces in millimetres."""
from math import pi,cos,sin
import numpy as np
import shapely

BASES={'F':[[1,0,0],[0,0,1],[0,-1,0]],'R':[[0,1,0],[0,0,1],[1,0,0]],
       'L':[[0,-1,0],[0,0,1],[-1,0,0]],'B':[[-1,0,0],[0,0,1],[0,1,0]],
       'T':[[1,0,0],[0,1,0],[0,0,1]],'D':[[1,0,0],[0,-1,0],[0,0,-1]]}
# The first four values define the projection in millimetres. Atlas y runs downwards.
CHART={'F':(-153,42,306,146,12,12,1600,764),
       'R':(-87,39,174,152,12,800,820,716),
       'L':(-87,39,174,152,856,800,820,716),
       'B':(-154,40,308,150,12,1540,928,452),
       'T':(-160,-96,320,192,962,1540,754,452),
       'H':(-153,195,306,36,12,2006,272,32)}
# The top strip has its own high-density strip for type.
CHART['H']=(-153,195,306,36,1640,12,384,46)
CHART['K']=(-62,201,124,26,1640,78,384,81)
def arr(m): return np.array(BASES[{'H':'F','K':'F'}.get(m,m)],dtype=float)
def atlas(q,chart):
    a,b,w,h,x,y,tw,th=CHART[chart]
    return np.column_stack(((x+(q[:,0]-a)*tw/w)/2048,1-(y+th-(q[:,1]-b)*th/h)/2048))
def rect(x,y,w,h,r,n):
    # Leave a real straight section on a stadium end, even after bevel offsets.
    r=min(r,w*.48,h*.48)
    pts=[]
    for j,(dx,dy) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
        for a in np.linspace(j*pi/2,(j+1)*pi/2,n+1):
            pts.append((x+dx*(w*.5-r)+r*cos(a),y+dy*(h*.5-r)+r*sin(a)))
    return np.array(pts)
def circle(x,y,r,n,phase=0):
    t=np.arange(n)*2*pi/n+phase
    return np.column_stack((x+r*np.cos(t),y+r*np.sin(t)))
def ring(x,y,w,h,r,n):
    if abs(w-h)<1e-6 and 2*r>=w-.0001:return circle(x,y,w/2,4*n)
    return rect(x,y,w,h,r,n)

class Tooling:
    def __init__(self,level):
        self.level=level
        self.hi=level<0
        self.data=[]
        self.axis='F'
        self.group='Enclosure'
        self.project=''
        self.segs=[4,2,1,12][level]
    def mesh(self,name,mat,points,faces,caps=None):
        pts=np.array(points,dtype=np.float64)
        world=pts@arr(self.axis)
        f=np.asarray(faces,dtype=np.int32)
        a,b,c=world[f[:,0]],world[f[:,1]],world[f[:,2]]
        cross=np.cross(b-a,c-a)
        area=np.linalg.norm(cross,axis=1)
        if np.min(area)<1e-10:raise ValueError((name,np.min(area)))
        cross/=area[:,None]
        vnorm=np.zeros_like(world)
        for k in range(3):
            u=world[f[:,(k+1)%3]]-world[f[:,k]]
            v=world[f[:,(k+2)%3]]-world[f[:,k]]
            angle=np.arctan2(area,(u*v).sum(1))
            np.add.at(vnorm,f[:,k],cross*angle[:,None])
        vnorm/=np.maximum(np.linalg.norm(vnorm,axis=1)[:,None],1e-9)
        if caps is not None:
            for sign,z in zip((-1,1),caps):
                vnorm[abs(pts[:,2]-z)<1e-6]=sign*arr(self.axis)[2]
        if not np.isfinite(vnorm).all():raise ValueError(name)
        self.data.append((self.group,name,mat,self.axis,self.project,world,f,vnorm))
    @staticmethod
    def bridge(faces,a,b,n,reverse=False):
        for i in range(n):
            j=(i+1)%n
            for tri in [(a+i,a+j,b+j),(a+i,b+j,b+i)]:
                faces.append(tri[::-1] if reverse else tri)
    def loft(self,name,mat,sections,holes=()):
        # Sections are ordered from back to front. Extrude true holes into the part.
        n=len(sections[0][0]);pts=[];faces=[]
        for outline,z in sections:
            if len(outline)!=n:raise ValueError(name)
            off=len(pts)
            pts.extend((x,y,z) for x,y in outline)
            if off:self.bridge(faces,off-n,off,n)
        top=len(pts)-n
        if not holes:
            for j in range(1,n-1):
                faces.extend([(0,j+1,j),(top,top+j,top+j+1)])
        else:
            tags=[]
            for loop in holes:
                m=len(loop)
                k=len(pts)
                a,b=sections[0][1],sections[-1][1]
                tangent=np.roll(loop,-1,axis=0)-np.roll(loop,1,axis=0)
                out=np.column_stack((tangent[:,1],-tangent[:,0]))
                out/=np.linalg.norm(out,axis=1)[:,None]
                radius=min((b-a)*.18,.34)
                steps=[(0,a),(0,a+radius),(0,b-radius)]
                steps.extend((radius*(1-cos(t)),b-radius+radius*sin(t)) for t in np.linspace(pi/8,pi/2,4))
                for delta,z in steps:
                    off=len(pts)
                    pts.extend((x,y,z) for x,y in loop+delta*out)
                    if off!=k:self.bridge(faces,off-m,off,m,True)
                tags.append((loop,loop+radius*out,k,off))
            for rev,outer,off in ((True,sections[0][0],0),(False,sections[-1][0],top)):
                ids={tuple(q):off+i for i,q in enumerate(outer)}
                cutouts=[]
                for bottom,opening,k,off2 in tags:
                    loop=bottom if rev else opening
                    ids.update({tuple(q):(k if rev else off2)+i for i,q in enumerate(loop)})
                    cutouts.append(loop)
                poly=shapely.Polygon(outer,cutouts)
                if not poly.is_valid:raise ValueError((name,shapely.is_valid_reason(poly)))
                for tri in shapely.constrained_delaunay_triangles(poly).geoms:
                    ii=[ids[tuple(q)] for q in list(tri.exterior.coords)[:3]]
                    if bool(tri.exterior.is_ccw)==rev:ii.reverse()
                    faces.append(tuple(ii))
        self.mesh(name,mat,pts,faces,(sections[0][1],sections[-1][1]))
    def pad(self,name,mat,x,y,w,h,r,back,front,b=0,n=None,holes=()):
        assert front>back
        n=n or self.segs
        b=min(b,(front-back)*.46,r*.93)
        if b<.001:
            profile=[(0,back),(0,front)]
        else:
            steps=5 if self.hi else 1
            profile=[(b*(1-cos(a)),back+b-b*sin(a)) for a in np.linspace(pi/2,0,steps+1)]
            profile.extend((b*(1-cos(a)),front-b+b*sin(a)) for a in np.linspace(0,pi/2,steps+1))
        self.loft(name,mat,[(ring(x,y,w-2*d,h-2*d,r-d,n),z) for d,z in profile],holes)
    def disc(self,name,mat,x,y,r,lo,hi,b=.2,n=None,holes=()):
        self.pad(name,mat,x,y,r*2,r*2,r,lo,hi,b,n,holes)
    def bezel(self,name,mat,x,y,w,h,r,profile,n=None):
        rings=[(ring(x,y,w-2*d,h-2*d,r-d,n or self.segs),z) for d,z in profile]
        pts=[];faces=[];m=len(rings[0][0])
        for loop,z in rings:
            assert len(loop)==m
            pts.extend((u,v,z) for u,v in loop)
        for j in range(len(rings)):
            self.bridge(faces,j*m,(j+1)%len(rings)*m,m)
        self.mesh(name,mat,pts,faces)
    def screw(self,x,y,z,size=1):
        if not self.hi:return
        self.disc('Counterbore','black',x,y,3.4*size,z-.25,z+.32,.16,7)
        # Six-lobe drive with a real inset and blackened floor
        a=np.arange(36)*pi/18
        r=(1.22+.25*np.cos(6*a))*size
        star=np.column_stack((x+r*np.cos(a),y+r*np.sin(a)))
        self.disc('T20 recessed fastener','alloy',x,y,2.73*size,z+.18,z+.86,.22,8,[star])
    def group_at(self,group,axis,project=''):
        self.group=group;self.axis=axis;self.project=project
