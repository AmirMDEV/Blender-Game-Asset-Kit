"""Fitted pressings and mounted hardware on a horizontal, constant-section housing.

X is the forming axis, -X the service face and -Y the control side.
No object names, colours, type, positions or part selections are required by the library.
"""
import os
import json
import layout
from math import cos, sin, pi
from random import Random

import craft as c
import form
import foundry
import aging
import exposure
import instrument
import decals


def rectangle(w,h,r,n=4):
    if not 0 < r < min(w,h)/2:
        raise ValueError('Choose a corner smaller than both half spans')
    return [(x*(w/2-r)+r*cos(t+i*pi/(n*2)), y*(h/2-r)+r*sin(t+i*pi/(n*2)))
            for x,y,t in ((1,1,0),(-1,1,pi/2),(-1,-1,pi),(1,-1,1.5*pi)) for i in range(n+1)]


def plate(name,axis,center,size,gauge,corner,mat,lod=2):
    x,y,z=center
    u,v,t={'X':(y,z,x),'Y':(x,z,y),'Z':(x,y,z)}[axis]
    points=[(a+u,b+v) for a,b in rectangle(*size,corner)]
    e=min(.6,corner*.4,gauge*.35)
    f,b=t-gauge/2,t+gauge/2
    return form.press(name,points,[(f,e),(f+e,0),(b-e,0),(b,e)],mat,axis,lod)


def turned(name,axis,station,rows,mat,lod=2,n=20):
    u,v=station
    def point(t,a,b):
        return (t,u+a,v+b) if axis=='X' else (u+a,t,v+b)
    return c._rings(name, [[point(t,r*cos(2*pi*i/n),r*sin(2*pi*i/n)) for i in range(n)]
                           for t,r in rows],mat,lod)


def fastener(name,axis,center,r,mat,lod=1):
    x,y,z=center
    a,station=(x,(y,z)) if axis=='X' else (y,(x,z))
    return turned(name,axis,station,[(a-r*t,r*k) for t,k in
        ((-.015,1),(.17,1),(.32,.9),(.44,.68),(.49,.37))],mat,lod,16)


def _bend(name,path,width,gauge,mat):
    """A strip bent through an XZ section, with an eased edge across Y."""
    rings=[]
    for x,z,nx,nz in path:
        rings.append([(x+nx*d,u,z+nz*d) for u,d in rectangle(width,gauge,min(.6,gauge*.34),3)])
    return c._rings(name,rings,mat,2)


def _die(name,outline,y,gauge,mat):
    """Stamp an XZ outline. The bevel is applied before inspection and wear."""
    from mathutils import Vector
    points=[Vector(p) for p in outline]
    if form.area(outline)<0:
        points.reverse()
    def left(v):
        return Vector((-v.y,v.x)).normalized()
    inset=[]
    for i,p in enumerate(points):
        a,b=left(p-points[i-1]),left(points[(i+1)%len(points)]-p)
        inset.append((a+b)/(1+a.dot(b)))
    edge=min(gauge*.29,.74)
    rings=[]
    # Stamp a shallow strengthening bead following the silhouette of the blank.
    for t,d in ((0,edge+3.0),(-.48,edge+2.1),(-.48,edge+1.4),(0,edge),
                (.32*edge,.32*edge),(edge,0),(gauge-edge,0),
                (gauge-.32*edge,.32*edge),(gauge,edge)):
        rings.append([(p.x+d*n.x,y-gauge+t,p.y+d*n.y) for p,n in zip(points,inset)])
    return c._rings(name,rings,mat,2)


class Housing:
    """Derive mounting surfaces from a supplied convex contour. All units are mm."""
    def __init__(self,profile,length,trim,shadow,seed=1,flexible=True):
        self.flexible=flexible
        self.wall=[]
        self.front=[]
        self.p=profile
        self.a=-length/2
        self.b=length/2
        self.trim,self.shadow=trim,shadow
        self.rng=Random(seed)
        self.seed=seed
        self.left=min(u for u,v in profile)
        self.bottom=min(v for u,v in profile)
        self.top=max(v for u,v in profile)
        flat=[v for u,v in profile if abs(u-self.left)<1e-5]
        self.low,self.high=min(flat),max(flat)
        self.face=None
        self.parts={}

    def _coat(self,ob,sites=(),kind='coated'):
        foundry.finish(ob,kind,self.rng.randrange(100000),contacts=sites)
        self.parts[ob.name]=ob
        return ob

    def sleeve(self,name,mat,gauge=1.6):
        if not 1<=gauge<=4:
            raise ValueError('Use a sheet thickness of 1 to 4 mm')
        a,b,p=self.a,self.b,self.p
        ob=form.press(name,p,[(a,0),(b,0),(b,gauge),(a,gauge)],mat,closed=True)
        # Return the ends around a hem and seat the rear closing panel.
        form.press(name+' rear',p,[(b-1,gauge+.06),(b,gauge),(b+1.3,gauge+.22),
                   (b+2.1,gauge+1.2)],mat)
        for sign,t in [(-1,a),(1,b)]:
            rows=[(t+sign*x,d) for x,d in
                  ((-4.4,-.16),(-4,-.73),(-3,-1.31),(0,-1.31),(1,-.82),
                   (1.35,.02),(1.35,gauge+.19),(.56,gauge+.73),(0,gauge+.73),
                   (0,.03),(-4.4,.03))]
            form.press(name+' folded edge',p,rows,mat,closed=True)
        self.body=self._coat(ob,[((a+6,self.left,self.low+3),27),((b-7,self.left,self.low),19),
                                 ((a+40,self.left,self.high),18)])
        self.gauge=gauge
        return ob

    def cover(self,name,mat,depth=7,rim=None):
        if depth<4:
            raise ValueError('Cover depth includes the gasket and folded edge')
        x=self.face=self.a-depth
        p=self.p
        form.press(name+' gasket',p,[(self.a-2.3,-.62),(self.a-1.35,-.62),
                   (self.a-1.35,2.3),(self.a-2.3,2.3)],self.shadow,closed=True)
        # The front skin returns into a thicker hem. The centre stays flat for printing.
        ob=form.press(name,p,[(x,1.8),(x+.35,.6),(x+1.1,-.19),(x+2,-.45),
                      (self.a-2.3,-.45)],mat)
        form.press(name+' draw bead',p,[(x+.01,3),(x-1.22,3.55),(x-1.86,4.4),
                   (x-1.86,5.75),(x-.96,6.62),(x+.01,7.25)],rim or mat,closed=True)
        self.door=self._coat(ob,[((x,self.left+6,self.low),17),((x,21,self.top-3),18),
                                 ((x,-self.left-1,self.high),11)])
        return ob

    def print_face(self,name,text,u,z,size,mat):
        ob=instrument.end_ink(name,text,self.face-.009,u,z,size,mat,lod=2,side=-1,resolution=9)
        self.front.append(self._box(ob,1))
        return decals.bind(ob,self.door)

    @staticmethod
    def _box(obj,axis):
        a=[v.co[axis]/c.MM for v in obj.data.vertices]
        b=[v.co.z/c.MM for v in obj.data.vertices]
        return (min(a)-3,min(b)-3,max(a)+3,max(b)+3)

    @staticmethod
    def _log(obj,requested,seated):
        obj['seat_report']=json.dumps(dict(requested=requested,seated=seated,
                                       moved=list(requested)!=list(seated)))

    def print_side(self,name,text,x,z,size,mat):
        ob=c.ink(name,text,x,self.left-.009,z,size,mat,lod=2,resolution=7)
        a,b,d,e=self._box(ob,0)
        u,v=layout.place(x,z,(self.a+6+x-a,self.low+z-b,self.b-6+x-d,self.high+z-e),
                         [(a-x,b-z,d-x,e-z)],self.wall,self.flexible)
        for vert in ob.data.vertices:
            vert.co.x+=(u-x)*c.MM
            vert.co.z+=(v-z)*c.MM
        ob.data.update()
        self.wall.append(self._box(ob,0))
        self._log(ob,(x,z),(u,v))
        return decals.bind(ob,self.body)

    def feet(self,name,span,width,mat):
        for side in (-1,1):
            y=side*span/2
            plate(name,'Z',(0,y,self.bottom-3.5),(self.b*2-32,width),7,4,mat)
            for x in (self.a+33,self.b-33):
                plate(name+' pad','Z',(x,y,self.bottom-8.4),(22,width+3),2.8,4,self.shadow)
                if side==-1:
                    fastener(name+' fastening','Y',(x,y-width/2,self.bottom-3.5),2.8,self.trim)
        return self

    def pull(self,name,z,span,projection,mat):
        """Form a strap with a clear finger channel and integral mounting lands."""
        if not (projection>=12 and span>=34):
            raise ValueError('Allow a 12 mm projection and 34 mm clear span')
        requested=z
        _,z=layout.place(0,z,(0,self.bottom+33,0,self.top-54),
                         [(-span/2-11,-15,span/2+11,15)],self.front,self.flexible)
        x=self.face
        outer=x-projection
        # Two ears, with the bridge rolled around each end of the channel.
        for side in (-1,1):
            y=side*span/2
            plate(name+' foot','X',(x-1.2,y,z),(18,26),2.4,5,mat)
            plate(name+' ear','Y',((x-2.4+outer)/2,y,z),(x-2.4-outer,10),4,2,mat)
            for dz in (-8.6,8.6):
                fastener(name+' rivet','X',(x-2.4,y,z+dz),2.65,self.trim)
        bar=plate(name,'X',(outer-1.75,0,z),(span+12,16),3.5,5,mat)
        self._log(bar,(0,requested),(0,z))
        self._coat(bar,[((outer-3.5,-span*.23,z-7),11)],'metal')
        exposure.handled(bar,[((outer-3.5,-span*.2,z-5),(span*.18,span*.24,6))],self.seed)
        return bar

    def hinge(self,name,y,length,z,mat):
        """Horizontal pin and interleaved leaves bridging a front opening."""
        x=self.face
        r=4.4
        u=x-r
        plate(name+' front leaf','X',(x-1.15,y,z+7),(length*.48,14),2.3,2.4,mat)
        for dy in (-length*.38,length*.38):
            # A folded tab continues to the floor return.
            plate(name+' strap','Y',((x+self.a+10)/2,y+dy,z-1.5),
                  (self.a+10-x,4),length*.19,1.2,mat)
        fastener(name+' fixing','X',(x-2.3,y,z+9),2.7,self.trim)
        for a,b in ((-.5,-.26),(-.245,.245),(.26,.5)):
            lo,hi=y+a*length,y+b*length
            knuckle=turned(name+' sleeve','Y',(u,z),[(lo,r-.3),(lo+.35,r),(hi-.35,r),(hi,r-.3)],mat)
            exposure.handled(knuckle,[((u-r,lo+3,z),(3,8,3))],self.seed+lo)
        turned(name+' pin','Y',(u,z),[(y-length/2-.65,2.9),(y+length/2+.65,2.9)],self.trim)
        return self

    def clip(self,name,width,drop,mat):
        x,z=self.face,self.top
        # Curved spring bridges the rolled shell edge and hooks the keeper below.
        path=[(self.a+36,z+.94,0,1),(self.a+18,z+.94,0,1),(self.a+12,z+1.5,0,1),
              (self.a+7,z+3.1,0,1),(x,z+3.1,0,1)]
        for k in range(1,7):
            a=k*pi/12
            path.append((x-6*sin(a),z-2.9+6*cos(a),-sin(a),cos(a)))
        path.extend([(x-6,z-drop+5,-1,0),(x-4.8,z-drop,-1,0),
                     (x-5.5,z-drop-3,-1,0),(x-11,z-drop-7,-.5,.866)])
        ob=_bend(name,path,width,1.9,mat)
        plate(name+' keeper','X',(x-2.1,0,z-drop+1),(width+9,9),4.2,2,mat)
        for t in (self.a+22,self.a+31):
            rings=[[(t+r*cos(k*pi/8),r*sin(k*pi/8),z+d) for k in range(16)]
                   for d,r in ((1.89,2.9),(2.56,2.9),(3.14,1.8))]
            c._rings(name+' stud',rings,self.trim,1)
        self._coat(ob,[((x-6,0,z-drop),17)],'metal')
        exposure.handled(ob,[((x-9,-.17*width,z-drop-6),(5,width*.44,4))],self.seed+3)
        return ob

    def lever(self,name,x,z,rise,reach,height,mat,direction=1,arm=18):
        """Stamped offset operating paddle with a captive limit stop."""
        if direction not in (-1,1) or arm<14 or reach<=arm+5:
            raise ValueError('Check lever orientation and plate width')
        top=rise+z
        requested=(x,z)
        limit=min(self.high-24,top-height-12)
        x,z=layout.place(x,z,(self.a+35,self.low+24,self.b-35,limit),
                         [(-31,-24,31,24),(-arm/2-2,0,arm/2+2,top-self.low)],self.wall,self.flexible)
        self.wall.extend([(x-31,z-24,x+31,z+24),(x-arm/2-2,z,x+arm/2+2,top)])
        y=self.left
        plate(name+' bracket','Y',(x,y-1.6,z),(56,43),3.2,8,self.trim)
        for dx,dz in [(-20,12),(20,12),(-20,-12),(20,-12)]:
            fastener(name+' screw','Y',(x+dx,y-3.2,z+dz),3.1,self.shadow)
        def shaft(suffix,rows,finish):
            return turned(name+suffix,'Y',(x,z),[(y-t,r) for t,r in rows],finish)
        shaft(' boss',[(3.2,15),(4.6,15),(6,13.8),(7.8,13.8)],self.shadow)
        shaft(' spacer',[(7.8,12),(10,12)],self.trim)
        a=arm/2
        path=[(-a,z),(0,z-a),(a,z),(a,top-height-5),(a+5,top-height),
              (reach-4,top-height),(reach,top-height+4),(reach,top-4),
              (reach-4,top),(-a+4,top),(-a,top-4)]
        paddle=_die(name,[(x+direction*u,v) for u,v in path],y-10,2.8,mat)
        self._log(paddle,requested,(x,z))
        shaft(' flange',[(12.8,10),(14.4,10),(14.95,9.2)],self.trim)
        shaft(' pivot',[(14.95,6),(17,6),(18.2,4.6)],self.shadow)
        plate(name+' slot','Y',(x,y-18.23,z),(7.4,1.45),.09,.61,self.trim,lod=1)
        for sign in (-1,1):
            turned(name+' stop','Y',(x+sign*(a+3.15),z+14),
                   [(y-3.2,3),(y-13.6,3),(y-14,2.4)],self.trim,1,16)
        return self._coat(paddle,[((x+reach*direction,y-12.8,top-5),16),
                                  ((x-a*direction,y-12.8,z+16),14)])

    def weather(self,ob,sites,strokes=(),dust=()):
        """Use local mm surface strikes. Dust is a separate sheltered deposit."""
        if os.getenv('PROP_CLEAN')=='1':
            return
        mat=ob.active_material
        if ob==self.body:
            def skin(p):
                return (max(self.a,min(self.b,p[0])),*layout.closest(p[1:],self.p))
            sites=[(skin(p),r) for p,r in sites]
            strokes=[(skin(a),skin(b),r) for a,b,r in strokes if skin(a)!=skin(b)]
            dust=[(skin(p),r) for p,r in dust]
        if ob in (getattr(self,'door',None),self.body):
            exposure.patina(mat,sites,self.seed+(17 if ob==self.body else 59),self.bottom,self.top)
        elif sites:
            exposure.patina(mat,sites,self.seed+213)
        if strokes:
            aging.abrasion(mat,strokes,tint=(.105,.047,.023),bright=.5)
        if dust:
            aging.contact(mat,dust,primer=None,core=None,soil=(.04,.026,.016))
