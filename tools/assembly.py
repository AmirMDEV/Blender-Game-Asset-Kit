"""Relay 04 field supply. Original millimetre sections, outward bases, native strip quads."""
from pathlib import Path
import json,sys
import numpy as np
from math import pi,cos,sin
import shapely
from tooling import Tooling,rect,circle,arr,atlas
from optics import optical
import artist
from mechanics import body, guard_profile, ventilate

# sRGB, estimated finish roughness, metallic fraction, fine grain.
FIN={
 'slate':('414f56',.395,0,.33), 'rail':('22292d',.53,0,.43),
 'rubber':('1a1e20',.666,0,.53), 'face':('42494a',.349,0,.22),
 'seal':('111417',.59,0,.19), 'skin':('606762',.39,0,.25),
 'orange':('ed6523',.41,0,.34),'sand':('bbb8aa',.41,0,.28),
 'dark':('101215',.399,0,.23),'metal':('acafad',.335,1,.095),
 'bolt':('807b74',.318,1,.074),'gold':('ddae60',.28,1,.022),
 'liner':('080b0e',.59,0,.141),'glass':('070e12',.127,0,.016),
 'clear':('fafcff',.071,0,.009),'green':('a0f5c6',.18,0,.014),
 'diffuser':('d5cdc1',.285,0,.075),'silver':(optical()['aluminiumRGB'],.254,1,.054),
 'ink':('d2cdba',.51,0,.16),'grip':('252827',.613,0,.45),
 'tray':('343b39',.603,0,.37),'poly':('262829',.38,0,.27),
 'anodised':('b9b5a9',.352,.94,.119),'cartridge':('353a3b',.288,.03,.113)}
def fillet(vertices,n=8,f=.26):
    """Round a die line without losing its drafted sides or concave returns."""
    p=np.array(vertices,float)
    if not shapely.Polygon(p).exterior.is_ccw:p=p[::-1]
    curves=[]
    for i,b in enumerate(p):
        l=p[i-1]-b;r=p[(i+1)%len(p)]-b
        a=b+l*min(f,10/np.linalg.norm(l))
        c=b+r*min(f,10/np.linalg.norm(r))
        t=np.linspace(0,1,n+1)[:,None]
        curves.append((1-t)**2*a+2*t*(1-t)*b+t*t*c)
    return np.vstack(curves)
def portal(w,h,r,wall,n,base=228):
    """Tapered yoke with thicker pivot webs and a shallow bowed crown."""
    a=w*.5-r;z=base+h-r
    def bend(x,lo,hi,r):
        return [(x+r*cos(t),z+r*sin(t)) for t in np.linspace(lo,hi,n+1)]
    pts=[(w/2,base)]+bend(a,0,pi/2,r)+bend(-a,pi/2,pi,r)
    pts+=[(-w/2,base),(-w/2+wall,base)]
    pts+=bend(-a,pi,pi/2,r-wall)+bend(a,pi/2,0,r-wall)+[(w/2-wall,base)]
    q=np.asarray(pts)
    for i,(x,y) in enumerate(q):
        side=1 if x>0 else -1
        outside=i<=2*n+3
        q[i,0]+=side*( (10.3 if outside else 3.3)*np.clip((321-y)/65,0,1) - (0 if outside else 4.7)*np.clip((y-245)/43,0,1))
        if y==base:q[i,0]+=side*(6 if outside else 7)
    return q
def seat(x,t,n):return artist.seat(x,t,n,rect)
def face_outline(n):return artist.face_outline(n,fillet)
def grille(y,h,n):return artist.grille(y,h,n,fillet)
def offset(q,d):
    a=q-np.roll(q,1,axis=0);a/=np.linalg.norm(a,axis=1)[:,None]
    a=a[:,::-1]*[1,-1]
    b=np.roll(a,-1,axis=0)
    return q-d*(a+b)/(1+(a*b).sum(1,keepdims=True))

class Factory(Tooling):
    def __init__(self):
        super().__init__(-1)
        self.start=[];self.patches=[];self.flat=[]
    def bridge(self,f,a,b,n,reverse=False):
        self.start.extend(range(len(f),len(f)+2*n,2))
        Tooling.bridge(f,a,b,n,reverse)
    def mesh(self,name,mat,points,faces,caps=None):
        # Triangles are explicit for transfer. Preserve the original strip pairs
        # in the editable source. Avoid a high-valence fan across a flat end.
        if caps and getattr(self,'uncut',False):
            n=self.endlen;k=len(points)-n
            faces=faces[:-2*(n-2)]
            for off,rev in [(0,True),(k,False)]:
                outline=np.asarray(points)[off:off+n,:2]
                idx={tuple(q):i+off for i,q in enumerate(outline)}
                for tri in shapely.constrained_delaunay_triangles(shapely.Polygon(outline)).geoms:
                    t=[idx[tuple(q)] for q in list(tri.exterior.coords)[:3]]
                    if bool(tri.exterior.is_ccw)==rev:t.reverse()
                    faces.append(tuple(t))
        self.patches.append(self.start);self.start=[]
        super().mesh(name,mat,points,faces,caps)
    def loft(self,name,mat,sections,holes=()):
        self.uncut=not holes;self.endlen=len(sections[0][0])
        super().loft(name,mat,sections,holes)
    def screw(self,x,y,z,size=1):
        self.disc('Moulded counterbore','liner',x,y,size*3.55,z,z+.18,.07,8)
        self.disc('Pan washer','metal',x,y,size*3.12,z+.18,z+.36,.073,9,[circle(x,y,size*1.68,30)])
        a=np.arange(48)*pi/24
        rr=size*(1.24+.251*np.cos(6*a))
        a+=.418*sin(x*.87+y*.41+z)
        slot=np.column_stack([x+rr*np.cos(a),y+rr*np.sin(a)])
        self.disc('T20 drive','bolt',x,y,size*2.86,z+.36,z+1.02+.08*cos(x*7+y),.26,11,[slot])
    def skin(self):
        P=self.pad
        body(self)
        self.group_at('Sole','T')
        for s in (-1,1):
            P('Silicone runner','rubber',s*120,0,76,178,13,0,9.1,3.5)
            for j in range(-6,7):
                P('Drain channel lip','rubber',s*120,j*12,68,5.3,2.46,1.3,6.2,1.43,4)
        def layers(name,m,seq):
            self.loft(name,m,[(rect(0,0,w,d,r,20),z) for w,d,r,z in seq])
        layers('Drop cradle','rail',[(324,190,20,6.8),(330,196,21,7.3),(336,201,22,9),
            (351,211,24,19),(353,212,24.5,22),(353,212,24.5,32),
            (352,211,24,34),(350,209,23,35),(347,206,22,35.32)])
        P('Base parting seam','seal',0,0,345,201,22,34.9,37.2,.7)
        for z in (23.8,29.6):
            P('Crush rib','rail',0,0,354,213,25,z,z+2.75,1.15,16)
        self.group_at('Hood','T')
        P('Perimeter labyrinth','seal',0,0,345,201,22,192,197.22,1)
        P('Environmental seal','orange',0,0,346,202,22,194,195.5,.39)
        layers('Rolled shoulder','slate',[(344,202,22,196.73),(348,206,23,197.82),(349,207,23,199.93),
            (349,207,23,212),(348.4,206.4,23,216),(346,204,23,219.45),(341,199,23,222.27),
            (335,193,22,224),(330,188,20,224.65),(324,182,19,224.81)])
        self.group_at('Hood','F','K')
        P('Recessed makers plate','dark',0,210.97,118,18.94,4.19,102.86,104.75,.79)
        P('Etched field serial','face',0,210.97,115.86,16.85,3.6,104.6,105.06,.193)
        for i in (-1,1):
            self.screw(54*i,211,105.06,.68)
        self.group_at('Deck','T','T')
        P('Storage well','seal',0,0,164,148,19,224.35,225.74,.65)
        P('Wireless pad','tray',0,0,159,143,17,225.4,226.56,.48)
        for s in (-1,1):
            for z in range(4):
                P('Grip flute','rubber',0,s*(49+5.36*z),115,2.06,.94,226.27,227.22,.31,4)
            for t in (-1,1):self.screw(144*s,76*t,224.81,.96)
        # Each guard wraps a moulded corner and meets the cradle at its toe.
        for s in [-1,1]:
            for t in [-1,1]:
                self.group_at(f'Guard {s} {t}','T')
                def wrap(name,m,rows):
                    seq=[]
                    angle={(1,1):0,(-1,1):pi/2,(-1,-1):pi,(1,-1):1.5*pi}[s,t]
                    for z,r,e in rows:
                        a=np.linspace(angle+.216,angle+pi/2-.216,31)
                        curve=[]
                        for rad,q in [(r,a),(18,a[::-1])]:
                            curve.extend(guard_profile(s,t,rad,q))
                        seq.append((np.array(curve),z))
                    self.loft(name,m,seq)
                wrap('Wraparound crush guard','rail',[(13,28,0),(16,31,0),(21,33.54,0),(34,34,0),(42,33.2,0),(51,31.1,0),(64,29.47,0),(80,28.97,0),(145,28.97,0),(161,29.6,0),(174,31.2,0),(192,33.13,0),(207,33.1,0),(209,32.81,0),(211,31.91,0),(212.4,30.84,0),(212.92,29.1,0),(213,26,0)])
                for z,rr in [(25,34),(31,34),(37,33.87),(43,33.15),(49,31.88),(181,32.67),(187,33.1),(193,33.49)]:
                    wrap('Grip welt','rubber',[(z,rr-.63,0),(z+.62,rr+.69,0),(z+1.48,rr+.97,0),(z+2.35,rr+.88,0),(z+3.41,rr-.52,0)])
    def rim(self,name,mat,q,profile):
        loops=[offset(q,d) for d,z in profile]
        pts=[];faces=[];m=len(q)
        for loop,(_,z) in zip(loops,profile):pts.extend((u,v,z) for u,v in loop)
        for j in range(len(loops)):self.bridge(faces,j*m,(j+1)%len(loops)*m,m)
        self.mesh(name,mat,pts,faces)
    def die(self,name,m,q,seq,holes=()):
        self.loft(name,m,[(offset(q,d) if d else q,z) for d,z in seq],holes)
    def handle(self):
        P=self.pad;D=self.disc
        for s in (-1,1):
            self.group_at(f'Seat {s}','T')
            x=120*s
            self.loft('Isolator skirt','seal',[(seat(x,t,21),z) for t,z in [(0,224.81),(.04,225.63),(.13,226.24)]])
            self.loft('Flared bearing shoe','slate',[(seat(x,t,21),z) for t,z in [(.067,226.24),(.10,226.74),(.18,227.45),(.32,228.15),(.56,230.6),(.75,234.6),(.82,238.4),(.88,241.29),(.98,242.68),(1.05,242.93)]])
            P('Compression gasket','orange',s*126,0,43,58,16,242.93,244.79,1)
            P('Throat','dark',s*126,0,42,56,15,244.79,248.13,1.77)
            for t in (-1,1):
                D('Seat counterbore','seal',x,48*t,4.63,226.24,231.26,.51,12)
                self.screw(x,48*t,231.26,1.05)
        self.group_at('Bridge','F')
        rings=[]
        for t in np.linspace(pi/2,0,12):
            d=6.8*(1-cos(t))
            rings.append((portal(260-2*d,72.87-d,40-d,28-2*d,27,248.13),-14-6.8*sin(t)))
        rings+= [(q,-z) for q,z in rings[::-1]]
        self.loft('Tapered aluminium yoke','anodised',rings)
        for s in [-1,1]:
            x=121*s
            shape=fillet([(s*u,v) for u,v in [(105,248.13),(137,248.13),(134,265),(127,279),(112,293),(102,288)]],11,.4)
            self.die('Keyed pivot cheek','rail',shape,[(.3,20.8),(0,20.95),(.11,21.44),(.63,22.11),(1.55,22.37)])
            for r,z,m in [(10.26,23.19,'seal'),(9.4,23.58,'dark'),(7.75,23.97,'metal'),(6.9,24.46,'bolt')]:
                D('Shoulder ferrule',m,x,262,r,21.71,z,.32)
            self.screw(x,262,24.46,1.08)
        self.group_at('Sleeve','R')
        def hand(x,d=0):return artist.hand(x,d,rect)
        self.loft('Palm swell','grip',[(hand(x),x) for x in np.linspace(-80,80,161)])
        for x in np.linspace(-71,71,29):
            self.loft('Herringbone grip','grip',[(hand(x+u,d),x+u) for u,d in [(-1.5,-.15),(-1.28,.29),(-.9,.62),(.79,.62),(1.21,.38),(1.5,-.15)]])
        for s in [-1,1]:
            self.loft('Tactile stop','rubber',[(hand(s*77.2+u,d),s*77.2+u) for u,d in [(-1.8,-.24),(-1.45,.89),(-.8,1.28),(.8,1.28),(1.45,.89),(1.8,-.24)]])
    def console(self):
        P=self.pad;D=self.disc
        self.group_at('Front','F')
        q=face_outline(12)
        self.die('Weather seal','seal',q,[(1,98.24),(0,99.72),(.23,101.65)])
        self.group_at('Front','F','F')
        self.die('Instrument tub','face',q,[(1,100.44),(.43,102.16),(.96,103.44),(2,104.31)])
        self.rim('Wraparound impact lip','slate',q,[(0,101.25),(-.71,104.36),(-.65,107.78),(-.14,109.2),(.91,110.17),(2.3,110.42),(3.7,109.93),(4.7,108.32),(5.41,105.44),(6.56,104.03),(6.9,101.75)])
        # Punched instrument sheet. Separate instruments sit through the returns.
        dash=fillet([(-149,134),(-139,123),(-80,123),(-73,120),(59,120),(66,123),(134,123),
                      (149,138),(149,168),(132,186),(-132,186),(-149,168)],10)
        self.die('Recessed dash','skin',dash,[(.35,103.83),(0,105.79),(.2,106.34),(.72,106.78)],
                 [rect(-14,155,152.3,52.2,8.7,17),circle(-114,155,16.68,64),rect(98.5,159,59,27.5,6.5,12),rect(79,136,19.7,9.35,4.22,9)])
        skirt=fillet([(-141,107),(-134,112),(134,112),(142,104),(142,62),(130,45),(-128,45),(-141,63)],10,.22)
        self.die('Port carrier','poly',skirt,[(.35,103.95),(0,106.51),(.35,107.19),(1.15,107.58)],
            [rect(67,81.4,131.3,55.2,7.5,16),rect(-47,81,73.5,53.5,8,14),circle(-113,83,20.7,80)])
        for x in [-139,139]:self.screw(x,167,106.78,.84)
        for x in [-127,127]:self.screw(x,49.74,107.58,.78)
        self.group_at('LCD','F','F')
        P('Instrument seal','seal',-14,155,151,51,8.15,104.78,107.34,1.15)
        P('Bright edge','metal',-14,155,148.1,48.4,6.9,107,108.05,.37)
        P('Display mask','dark',-14,155,147.2,47.52,6.39,107.72,108.45,.33)
        P('Active LCD','glass',-14,155,143,44,5,108.19,108.67,.2)
        P('Bonded display spacer','seal',-14,155,146.5,46.9,5.64,108.45,108.9,.14,12,
          [rect(-14,155,143.62,44.62,5.12,12)])
        self.group_at('Window','F')
        P('Smoked polycarbonate cover','clear',-14,155,145,46,5.26,108.9,110.18,.56)
        self.group_at('Power','F','F')
        for r,z,m in [(16.3,106.94,'seal'),(15.45,107.37,'metal'),(14.88,108.45,'dark'),
                      (13.03,109.72,'orange'),(10.88,110.1,'seal'),(10.21,111.23,'poly')]:
            D('Power actuator',m,-114,155,r,105.17,z,.54,17)
        self.group_at('Lamp','F','F')
        P('Lamp seat','seal',98.5,159,58,26.5,6,105.22,108.12,1.04)
        P('Lamp shoulder','silver',98.5,159,55,23.3,4.83,107.91,108.95,.49)
        P('Lamp reflector','skin',98.5,159,54,22.33,4.35,108.79,109.3,.21)
        for x in [82,93,104,115]:
            P('Diffusion cell','diffuser',x,159,10.34,18,3,109.08,110.77,.74,7)
            for d in np.linspace(-3.9,3.9,7):
                P('Optical flute','diffuser',x+d,159,.77,13.56,.375,110.4,111.06,.27,3)
        self.group_at('Front','F','F')
        for x,y in [(79,136),(-15,116),(107,116)]:
            P('Tact switch seat','seal',x,y,19,8.7,4,104.31,106.98,.75,7)
            P('Tact switch','poly',x,y,17.4,7.12,3.34,106.98,107.94,.81,8)
        for x,m in [(-31,'green'),(91,'tray')]:
            D('LED mount','seal',x,116,2.26,104.34,105.24,.32,6)
            D('Light pipe',m,x,116,1.41,105.06,105.83,.265,7)
        self.group_at('Cap','F','F')
        for r,z,m in [(19.6,106.81,'seal'),(18.54,108.12,'bolt'),(17.81,111.26,'rubber'),(15.71,111.83,'grip')]:
            D('Tethered 12 V seal',m,-113,83,r,104.38,z,.78,18)
        P('Rubber hinge','rubber',-113,101,18,6,2.82,104.53,109.28,1.49)
        P('Pull tab','rubber',-113,65,16,9,3,107,111.47,1.25)
        for z in (63,65,67):P('Knurl','rubber',-113,z,11,1,.46,111.2,111.87,.26,3)
        self.group_at('USB','F','F')
        P('Sealed USB panel','seal',-47,81,72,52,7,104.43,106,.65)
        P('Port bezel','cartridge',-47,81,70,50,6,105.53,106.78,.49)
        for x in (-63,-31):
            for z,w,h,r in [(94,10.1,4.33,2.12),(73.5,14,6.22,1.07)]:
                P('Socket interior','liner',x,z,w+5.3,h+5.32,r+2,106.49,107.38,.39,8)
                P('Shield','metal',x,z,w+1.67,h+1.67,r+.67,107.17,109.1,.31,8,[rect(x,z,w,h,r,8)])
                usb=z<80
                P('Insulating tongue','orange' if usb else 'poly',x,z+.8*usb,w-1.91,1.85 if usb else 1.2,.41,107.29,108.67,.3,4)
                if usb:
                    for side in [-4.3,-1.6,1.6,4.3]:
                        P('Gold spring','gold',x+side,z-.35,.87,.56,.16,107.24,108.34,.1,3)
        for x in [33,101]:
            self.group_at('AC'+str(x),'F','F')
            P('Outlet gasket','seal',x,81.4,61,54,7,104.4,107.11,1.04)
            P('Insulating seat','liner',x,81.4,57,50,6.2,106.81,107.73,.4)
            holes=[rect(x,92.34,5.25,9.16,.58,8)]+[rect(x+t,70.12,8.33,5.31,.7,8) for t in (-11.12,11.12)]
            P('Mains socket','poly',x,81.4,58.1,51.1,6.5,107.24,111.26,1.43,12,holes)
            for t in (-11.12,11.12):P('Safety shutter','dark',x+t,70.12,7.93,4.91,.63,107.73,108.55,.4,4)
            for t in (-2,2):P('Line contact','bolt',x+t,92.34,.76,6.8,.19,107.73,108.29,.14,4)
    def vents(self):
        P=self.pad;D=self.disc
        for axis in ('L','R'):
            ventilate(self,axis,grille(139,80,12))
            if axis=='R':
                self.group_at('Inlet',axis,axis)
                q=np.array([[-56,56],[-24,56],[-24,73],[-30,79],[-50,79],[-56,73]],float)
                P('Inlet well','liner',-40,67,44,31,4.1,174.1,175.23,.58)
                P('Inlet frame','poly',-40,67,42,29,4,175.23,181.28,1.1,10,[q])
                for x,z in [(-47,64),(-40,71),(-33,64)]:P('AC blade','metal',x,z,2.23,4.6,.55,175.23,180.68,.49,5)
                P('Solar flap','rubber',28,67,62,29,5,174.1,180.81,1.78)
                for x in [47,49,51]:P('Lift grip','grip',x,67,1.15,18,.55,180.81,181.27,.25,3)
        self.group_at('Back','B','B')
        P('Service seal','seal',0,115,304,147,13,98.22,102.01,1.81)
        P('Backplate','slate',0,115,300,143,12,101.7,104.68,1.21)
        for x in (-138,0,138):
            for z in (56,174):self.screw(x,z,104.68,1.12)
        P('Data plate','poly',0,114,151,80,4,104.49,105.07,.26,4)
        for s in (-1,1):
            for j in range(5):P('Cooling rib','slate',s*(89+j*11),115,5.6,93,2.71,104.39,109.3,1.88,6)
    def make(self,out):
        self.skin();self.handle();self.console();self.vents()
        pts=[];norm=[];faces=[];desc=[];uv=[]
        for group,name,m,axis,chart,p,f,n in self.data:
            desc.append((group,name,m,axis,chart,len(p),len(f)))
            pts.append(p);norm.append(n);faces.append(f)
            uv.append(atlas(p@arr(chart).T,chart) if chart else np.zeros((len(p),2)))
        np.savez_compressed(out/'Master.npz',desc=json.dumps(desc),fin=json.dumps(FIN),pairs=json.dumps(self.patches),
            pos=np.vstack(pts).astype('f'),face=np.vstack(faces),norm=np.vstack(norm).astype('f'),uv=np.vstack(uv).astype('f'))
        (out/'Optics.json').write_text(json.dumps(optical(),indent=2))
        print(len(desc),'parts',sum(map(len,faces)),'transfer triangles',sum(map(len,self.patches)),'authored quads')
