"""Create closed low cages and metric nets. Millimetres until Blender entry."""
from pathlib import Path
from math import ceil,pi
import json,sys
import numpy as np
import shapely
from rectpack import newPacker,MaxRectsBssf,SORT_AREA,SORT_LSIDE
from mechanics import guard_profile
from assembly import arr,rect,circle,portal,face_outline,grille,offset

def unit(x):
    return x/np.linalg.norm(x,axis=-1,keepdims=True)

def pack(charts,size):
    """No independent rescaling. Positive determinant 90 degree rotations only."""
    spans=np.array([np.ptp(c,axis=0) for c in charts])
    def attempt(scale,sort):
        p=newPacker(pack_algo=MaxRectsBssf,sort_algo=sort)
        p.add_bin(size,size)
        for i,(w,h) in enumerate(np.ceil(spans*scale).astype(int)+18):
            p.add_rect(int(w),int(h),i)
        p.pack()
        return p.rect_list()
    lo,hi=0.,size/np.sqrt(np.prod(spans,1).sum())
    for _ in range(9):
        mid=(lo+hi)/2
        for order in [SORT_AREA,SORT_LSIDE]:
            r=attempt(mid,order)
            if len(r)==len(charts):
                lo=mid;fit=r;break
        else:hi=mid
    scale=np.floor(lo*1000)/1000
    for _,x,y,w,h,i in fit:
        uv=charts[i]*scale
        if w!=ceil(spans[i,0]*lo)+18:uv=uv[:,::-1]*[1,-1]
        charts[i]=(uv-uv.min(0)+[x+9,y+9])/size
    return int(round(scale*1000))

class Cages:
    def __init__(self):
        self.verts=[];self.faces=[];self.normals=[];self.charts=[];self.mapping=[]
        self.groups=[];self.smooth=[];self.count=0
    def extrude(self,group,axis,outline,back,front,rows=1):
        q=np.array(outline);n=len(q);base=len(self.verts);rot=arr(axis)
        assert shapely.Polygon(q).exterior.is_ccw
        self.count+=1
        for z in np.linspace(back,front,rows+1):
            self.verts.extend(np.column_stack([q,np.full(n,z)])@rot)
        def add(f,norm,uv):
            self.faces.append(np.asarray(f)+base)
            self.groups.append(group)
            self.normals.append(np.broadcast_to(norm,(3,3))@rot)
            self.mapping.append((len(self.charts)-1,uv))
            self.smooth.append(self.count)
        idx={tuple(p):j for j,p in enumerate(q)}
        ts=[]
        for tri in shapely.constrained_delaunay_triangles(shapely.Polygon(q)).geoms:
            t=[idx[tuple(p)] for p in list(tri.exterior.coords)[:3]]
            if not tri.exterior.is_ccw:t.reverse()
            ts.append(t)
        for s,off in [(-1,0),(1,n*rows)]:
            self.charts.append(q*[s,1])
            for tri in ts:
                t=tri[::s]
                add(np.array(t)+off,[0,0,s],t)
            self.count+=1
        edges=np.roll(q,-1,axis=0)-q
        lengths=np.linalg.norm(edges,axis=1)
        side=unit(np.column_stack([edges[:,1],-edges[:,0],np.zeros(n)]))
        past=np.roll(side,1,axis=0)
        hard=np.sum(past*side,1)<np.cos(np.deg2rad(51))
        # At a straight-to-arc tangent keep the entire straight face planar.
        vn=side+past
        longer=lengths>np.roll(lengths,1)*2
        shorter=lengths*2<np.roll(lengths,1)
        vn[longer]=side[longer];vn[shorter]=past[shorter]
        vn[hard]=side[hard];vn=unit(vn)
        start=np.flatnonzero(hard)
        start=int(start[0]) if len(start) else 0
        links=[]
        for k in range(n):
            i=(k+start)%n
            if k==0 or hard[i] or dist+lengths[i]>440:
                if hard[i]:self.count+=1
                dist=0;links=[]
                self.charts.append(links)
                links.extend([(0,v) for v in np.linspace(0,front-back,rows+1)])
            j=(i+1)%n
            dist+=lengths[i]
            a=len(links)-rows-1;b=len(links)
            links.extend([(dist,v) for v in np.linspace(0,front-back,rows+1)])
            l=vn[i];r=side[i] if hard[j] else vn[j]
            for step in range(rows):
                u=step*n+i;v=step*n+j
                add([u,v,v+n],[l,r,r],[a+step,b+step,b+step+1])
                add([u,v+n,u+n],[l,r,l],[a+step,b+step+1,a+step+1])
    def guard(self, group, s, t, angles, lod):
        """Sweep the bumper into its wider toe. Develop each strip by triangle lengths."""
        levels=[
          [(14.6,30.15),(21,33.9),(34,34.45),(44,33.31),(56,30.6),(72,29.12),
           (148,29.12),(173,31.28),(188,33.35),(207,33.33),(211.6,31.48),(212.92,29.1)],
          [(15,31),(26,34.25),(43,33.6),(74,29.37),(149,29.37),(189,33.4),(211,32.3)],
          [(17,32.6),(36,34),(83,29.75),(148,29.75),(194,33.3),(211,32.5)]
        ][lod]
        start=len(self.verts)
        sections=[]
        for z,r in levels:
            q=np.vstack([guard_profile(s,t,r,angles),guard_profile(s,t,18,angles[::-1])])
            val=np.column_stack([q,np.full(len(q),z)])
            sections.append(val)
            self.verts.extend(val)
        rings=np.array(sections)
        n=len(q)
        def emit(f,normal,uv):
            self.faces.append(np.asarray(f)+start)
            self.normals.append(np.broadcast_to(normal,(3,3)))
            self.groups.append(group)
            self.mapping.append((len(self.charts)-1,list(uv)))
            self.smooth.append(self.count)
        for j,sign in [(0,-1),(len(rings)-1,1)]:
            self.count+=1
            q=rings[j,:,:2]
            self.charts.append(q*[sign,1])
            index={tuple(x):k for k,x in enumerate(q)}
            for tri in shapely.constrained_delaunay_triangles(shapely.Polygon(q)).geoms:
                f=[index[tuple(x)] for x in list(tri.exterior.coords)[:3]]
                if tri.exterior.is_ccw!=(sign>0):f.reverse()
                emit(np.array(f)+j*n,[0,0,sign],f)
        # The two mould seams at the ends of the wrap must be sharp. The
        # outer and inner surfaces get their own continuous corner normals.
        du=np.roll(rings,-1,axis=1)-rings
        dz=np.gradient(rings,axis=0)
        hard={0,n//2-1,n//2,n-1}
        def normal(i,j,seg):
            u=unit(du[i,seg]) if j in hard else unit(du[i,j])+unit(du[i,j-1])
            return unit(np.cross(u,dz[i,j]))
        def extend(u,v,a,b,c):
            e=unit(v-u)
            arm=np.dot(c-a,unit(b-a))
            height=np.sqrt(max(0,np.dot(c-a,c-a)-arm*arm))
            return u+arm*e+height*np.array([-e[1],e[0]])
        for j in range(n):
            if j in hard:self.count+=1
            k=(j+1)%n
            chart=[np.zeros(2),np.array([np.linalg.norm(du[0,j]),0.])]
            self.charts.append(chart)
            for i in range(len(rings)-1):
                a,b,c,d=rings[i,j],rings[i,k],rings[i+1,k],rings[i+1,j]
                u,v=chart[-2:]
                w=extend(u,v,a,b,c)
                h=extend(u,w,a,c,d)
                chart.extend([h,w])
                l=i*n+j;r=i*n+k
                aa=normal(i,j,j);bb=normal(i,k,j);cc=normal(i+1,k,j);dd=normal(i+1,j,j)
                emit([l,r,r+n],[aa,bb,cc],[2*i,2*i+1,2*i+3])
                emit([l,r+n,l+n],[aa,cc,dd],[2*i,2*i+3,2*i+2])
    def pierced(self,group,axis,outline,back,front):
        """A pierced guard with continuous side-wall nets and flat end charts."""
        from mechanics import openings
        rot=arr(axis)
        start=len(self.verts)
        loops=[outline]
        for slot in openings():
            center=slot.mean(0)
            direction=unit(slot[0]-slot[-1])
            across=direction[[1,0]]*[1,-1]
            frame=np.stack([across,direction])
            radius=1.79
            reach=np.ptp((slot-center)@direction)/2-radius
            arc=np.linspace(0,pi,6)
            top=np.stack([radius*np.cos(arc),reach+radius*np.sin(arc)],axis=1)
            loops.append(np.vstack([top,-top])@frame+center)
        points=np.vstack(loops)
        n=len(points)
        for z in (back,front):
            self.verts.extend(np.column_stack([points,np.full(n,z)])@rot)
        def emit(indices,norm,uv):
            self.faces.append(np.asarray(indices)+start)
            self.normals.append(np.broadcast_to(norm,(3,3))@rot)
            self.groups.append(group)
            self.mapping.append((len(self.charts)-1,list(uv)))
            self.smooth.append(self.count)
        index={tuple(x):i for i,x in enumerate(points)}
        poly=shapely.Polygon(outline,loops[1:])
        if not poly.is_valid:raise ValueError('Invalid grille '+shapely.is_valid_reason(poly))
        faces=[]
        for tri in shapely.constrained_delaunay_triangles(poly).geoms:
            f=[index[tuple(x)] for x in list(tri.exterior.coords)[:3]]
            faces.append(f if tri.exterior.is_ccw else f[::-1])
        for sign,base in ((-1,0),(1,n)):
            self.count+=1
            self.charts.append(points*[sign,1])
            for face in faces:
                t=face[::sign]
                emit(np.array(t)+base,[0,0,sign],t)
        off=0
        for j,q in enumerate(loops):
            self.count+=1
            sign=-1 if j else 1
            d=np.roll(q,-1,axis=0)-q
            side=unit(np.column_stack([d[:,1],-d[:,0],np.zeros(len(q))]))
            vn=sign*unit(side+np.roll(side,1,axis=0))
            chart=[(0,0),(0,front-back)]
            self.charts.append(chart)
            length=0
            for k,width in enumerate(np.linalg.norm(d,axis=1)):
                length+=width
                chart.extend([(sign*length,0),(sign*length,front-back)])
                h=(k+1)%len(q)
                u,v=off+k,off+h
                a,b=vn[k],vn[h]
                for f,nor,uv in [([u,v,v+n],[a,b,b],[0,2,3]),([u,v+n,u+n],[a,b,a],[0,3,1])]:
                    emit(f[::sign],nor[::sign],2*k+np.array(uv[::sign]))
            off+=len(q)
    def rolled(self,group,w,h,r,levels,n,cx=0,cy=0,axis='T'):
        # Rounded rectangles with fixed corner centres. Straight strips
        # unfold by slant distance. Corner frusta develop as annular fans.
        base=len(self.verts);N=4*(n+1)
        outline=[rect(0,0,w-2*d,h-2*d,r-d,n) for d,z in levels]
        for q,(_,z) in zip(outline,levels):
            self.verts.extend(np.column_stack([q+[cx,cy],np.full(N,z)])@arr(axis))
        self.count+=1
        def tri(k,idx,uv):
            self.groups.append(group);self.mapping.append((len(self.charts)-1,uv))
            self.faces.append(np.asarray(idx)+base)
            self.normals.append(np.asarray(k)@arr(axis));self.smooth.append(self.count)
        slope=unit(np.diff(np.asarray(levels),axis=0)[:,::-1])
        for s,i in [(-1,0),(1,len(levels)-1)]:
            q=outline[i]
            self.charts.append(q*[s,1]);index={tuple(a):j for j,a in enumerate(q)}
            for t in shapely.constrained_delaunay_triangles(shapely.Polygon(q)).geoms:
                f=[index[tuple(a)] for a in list(t.exterior.coords)[:3]]
                if t.exterior.is_ccw!=(s>0):f.reverse()
                tri([[0,0,s]]*3,np.array(f)+i*N,f)
            self.count+=1
        normal=unit(np.vstack([slope[0],slope[1:]+slope[:-1],slope[-1]]))
        theta=np.concatenate([np.linspace(a,a+pi/2,n+1) for a in np.arange(4)*pi/2])
        def pair(i,a,b,uv):
            def V(j,k):return [np.cos(theta[k])*normal[j,0],np.sin(theta[k])*normal[j,0],normal[j,1]]
            idx=[j*N+k for j,k in [(i,a),(i,b),(i+1,b),(i+1,a)]]
            vec=[V(i,a),V(i,b),V(i+1,b),V(i+1,a)]
            for face in [[0,1,2],[0,2,3]]:
                tri([vec[j] for j in face],[idx[j] for j in face],[uv[j] for j in face])
        lengths=np.linalg.norm(np.diff(levels,axis=0),axis=1)
        for corner in range(4):
            first=corner*(n+1);a=first+n;b=(a+1)%N
            width=np.linalg.norm(outline[0][b]-outline[0][a])
            self.charts.append(np.array([[u,v] for v in np.r_[0,np.cumsum(lengths)] for u in [0,width]]))
            for i,L in enumerate(lengths):pair(i,a,b,np.array([0,1,3,2])+2*i)
            for i,L in enumerate(lengths):
                c0,c1=2*(r-np.array(levels)[i:i+2,0])*np.sin(pi/(4*n))
                if c0==c1:
                    chart=np.array([[j*c0,v] for v in [0,L] for j in range(n+1)])
                else:
                    angle=2*np.arcsin((c1-c0)/(2*L))
                    arc=np.arange(n+1)*angle
                    chart=np.vstack([c/(2*np.sin(angle/2))*np.column_stack((np.sin(arc),np.cos(arc))) for c in (c0,c1)])
                self.charts.append(chart)
                for j in range(n):pair(i,first+j,first+j+1,np.array([0,1,n+2,n+1])+j)
    def lip(self,outline,group='Lip',axis='F',width=5.35,back=105.74,depth=4.17):
        # One hollow return around the instrument tub. Give each of the
        # two walls its own arc-length net. The end faces are annuli.
        rot=arr(axis);start=len(self.verts);n=len(outline)
        loops=[outline,offset(outline,width)]
        for z in [back,back+depth]:
            for q in loops:self.verts.extend(np.column_stack([q,np.full(n,z)])@rot)
        def face(indices,norm,uv):
            self.faces.append(np.asarray(indices)+start);self.normals.append(np.broadcast_to(norm,(3,3))@rot)
            self.groups.append(group);self.mapping.append((len(self.charts)-1,list(uv)));self.smooth.append(self.count)
        for s,base in [(-1,0),(1,2*n)]:
            self.count+=1;self.charts.append(np.vstack(loops)*[s,1])
            for i in range(n):
                j=(i+1)%n
                for ix in ([i,j,n+j],[i,n+j,n+i]):
                    t=ix[::s];face(np.array(t)+base,[0,0,s],t)
        for side,q in enumerate(loops):
            first_chart=len(self.charts)
            self.count+=1
            d=np.roll(q,-1,axis=0)-q
            norm=unit(np.column_stack([d[:,1],-d[:,0],np.zeros(n)]))
            vn=unit(norm+np.roll(norm,1,axis=0))*(1-2*side)
            for i,length in enumerate(np.linalg.norm(d,axis=1)):
                if i==0 or dist+length>430:
                    dist=0;chart=[(0,0),(0,depth)];self.charts.append(chart)
                k=len(chart)-2;dist+=length;chart.extend([(dist,0),(dist,depth)])
                j=(i+1)%n;u=i+side*n;v=j+side*n;l=vn[i];r=vn[j]
                order=1-2*side
                for f,nor,uv in [([u,v,v+2*n],[l,r,r],[0,2,3]),([u,v+2*n,u+2*n],[l,r,l],[0,3,1])]:
                    face(f[::order],nor[::order],k+np.array(uv[::order]))
            if side:
                for a in range(first_chart,len(self.charts)):
                    self.charts[a]=np.array(self.charts[a])*[-1,1]
    def finish(self,root,lod):
        out=root/'Retopology'
        charts=[np.asarray(x) for x in self.charts]
        d=pack(charts,2048)
        uv=np.array([charts[c][t] for c,t in self.mapping],'f')
        p=np.asarray(self.verts,'f');f=np.asarray(self.faces,'i');norm=np.asarray(self.normals,'f')
        c=np.array([i for i,t in self.mapping]);edges={};sharp=[];seams=[]
        for i,t in enumerate(f):
            for b in range(3):
                a=b-1;k=tuple(sorted((int(t[a]),int(t[b]))))
                if k not in edges:
                    edges[k]=(i,a,b);continue
                j,r,s=edges.pop(k)
                assert t[a]==f[j,s] and t[b]==f[j,r]
                cut=not np.array_equal(uv[i,[a,b]],uv[j,[s,r]])
                split=not np.allclose(norm[i,[a,b]],norm[j,[s,r]],atol=1e-5)
                assert cut or not split
                assert split==(self.smooth[i]!=self.smooth[j])
                if cut:seams.append(k)
                if split:sharp.append(k)
        assert not edges
        x,y,z=p[f].astype(float).transpose(1,0,2)
        u,v,w=uv.astype(float).transpose(1,0,2)
        area=np.linalg.norm(np.cross(y-x,z-x),axis=1)*.5
        pix=np.linalg.det(np.stack([v-u,w-u],1))*2048**2*.5
        if np.any(pix<=0):raise ValueError(('Fold',np.array(self.groups)[pix<=0][:6]))
        dev=float(np.max(np.abs(np.sqrt(pix/area)*1000/d-1)))
        assert dev<.001 and np.min(pix)>0
        np.savez_compressed(out/f'Relay04_LOD{lod}.npz',pos=p,face=f,norm=norm,uv=uv,
            density=d,sharp=sharp,seams=seams,group=self.groups,smooth=self.smooth,chart=c)
        report=dict(lod=lod,triangles=len(f),islands=len(charts),groups=len(set(self.smooth)),
            seams=len(seams),hard=len(sharp),texelsPerMetre=d*[2,.5,.25][lod],
            maxRelativeError=dev,coverage=float(pix.sum()/2048**2),
            sizeXYZm=(np.ptp(p,0)/1000).tolist(),boundsCentreXYZm=((p.min(0)+p.max(0))/2000).tolist())
        print(report,flush=True)
        return report

def build(root,lod):
    c=Cages();E=c.extrude
    n=[7,4,2][lod];m=[4,2,1][lod]
    def P(g,axis,x,y,w,h,r,z1,z2,s=m,rows=1):
        E(g,axis,rect(x,y,w,h,r,s),z1,z2,rows)
    P('Housing','T',0,0,342,199,24,37.1,192.1,n,[4,2,1][lod])
    c.rolled('Sole',353,212,24,[(9,7.6),(0,20),(0,36.22)],n)
    P('Seal','T',0,0,346,202,22,192.17,197.41,n)
    c.rolled('Hood',349,207,23,[(1.1,197.05),(0,199.94),(0,213.43),(1.61,219.35),(4.16,222.31),(9.7,224.77)],n)
    P('Deck','T',0,0,159.6,143.6,17.2,224,226.56,m)
    if lod==0:
        for sy in [-1,1]:
            for sx in [-1,1]:E('CoverBolt','T',circle(144*sx,76*sy,3.34,12),224.48,225.76)
            for j in range(4):
                E('Flute','T',np.array([[-57,-1],[57,-1],[57,1],[-57,1]])+[0,sy*(49+5.36*j)],226.32,227.16)
    for s in [-1,1]:
        P('Foot','T',s*120,0,75,177,12,0,8.8,m)
        c.rolled('Seat '+str(s),67,99,25,[(0,224),(1,226.57),(5.91,229.77),(8.4,237.8),(10.55,242.91)],m+1,s*122.7)
        if lod==0:
            for t in [-1,1]:E('SeatBolt','T',circle(120*s,48*t,4.41,16),226.7,232.18)
        P('Gasket '+str(s),'T',s*126,0,42,57,15,242.5,247.78,m)
        for t in [-1,1]:
            a={(1,1):0,(-1,1):pi/2,(-1,-1):pi,(1,-1):1.5*pi}[s,t]
            angles=np.linspace(a+.216,a+pi/2-.216,n+1)
            c.guard(f'Guard {s} {t}',s,t,angles,lod)
    E('Bridge','F',portal(258,72.32,39,26,n+2,247.78),-20.46,20.46)
    for s in [-1,1]:E('Pin','F',circle(s*121,262,9.94,4*m+6),19.58,24.36)
    grip=[(.1,-80),(.14,-75),(1.77,-60),(1.35,-40),(.14,-15),(.14,15),(1.35,40),(1.77,60),(.14,75),(.1,80)] if lod==0 else [(.1,-80),(1.2,-57),(0,0),(1.2,57),(.1,80)]
    c.rolled('Sleeve',50.7,38.5,11.8,grip,n,0,307.35,'R')
    E('Front','F',offset(face_outline(m),1.2),98.25,105.16 if lod==0 else 106.86)
    if lod==0:
        from assembly import fillet
        dash=fillet([(-149,134),(-139,123),(-80,123),(-73,120),(59,120),(66,123),(134,123),
                  (149,138),(149,168),(132,186),(-132,186),(-149,168)],2)
        skirt=fillet([(-141,107),(-134,112),(134,112),(142,104),(142,62),(130,45),(-128,45),(-141,63)],2,.22)
        E('Dash','F',dash,103.82,106.78)
        E('Skirt','F',skirt,104.22,107.58)
        for x,y in [(79,136),(-15,116),(107,116)]:
            P('Switch','F',x,y,18.32,7.62,3.7,104.36,107.75,2)
        for x in (82,93,104,115):
            P('Lens','F',x,159,10.25,17.83,2.84,108.73,110.92,2)
    c.lip(offset(face_outline(m),-.3),width=5.25,back=104.36,depth=5.65)
    P('Badge','F',0,210.97,117.6,18.9,4.1,102.76,105.06,m)
    if lod!=2:
        P('LCD','F',-14,155,148.2,48.6,7.1,104.85,108.65,m)
        E('Power','F',circle(-114,155,15.5,4*n),104.89,110.65)
        P('Lamp','F',98.5,159,57,26,5,104.8,109.27 if lod==0 else 110.19)
        E('Cap','F',circle(-113,83,19,4*n),104.71,111.81)
        P('USB','F',-47,81,71,51,7,104.79,108.03 if lod==0 else 107.22)
        for x in [33,101]:P('AC'+str(x),'F',x,81.4,59,52,6,104.83,111.25)
    for side in 'LR':
        P('Wall'+side,side,0,115,136,152,10,171,174.1,m)
        opening=grille(139,80,m)
        if lod==0:
            c.pierced('Duct'+side,side,offset(opening,4.22),174.12,180.08)
        else:
            E('Duct'+side,side,offset(opening,4.05),174.1,180.08)
        c.lip(offset(opening,-2.21),'Rim'+side,side,5.92,174.1,7.1)
    if lod!=2:
        P('Inlet','R',-40,67,42,29,4,174.1,181.27)
        P('Solar','R',28,67,62,29,5,174.1,180.81)
    P('Back','B',0,115,303,146,13,98.39,104.72,n)
    return c.finish(root,lod)
