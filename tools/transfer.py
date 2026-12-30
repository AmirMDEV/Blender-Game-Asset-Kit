"""Part-matched Embree transfer to actual Blender MikkTSpace frames, real local AO."""
import json,sys,time
from pathlib import Path
import cv2
from PIL import Image
from numba import njit
import numpy as np
from embreex import rtcore_scene
from embreex.mesh_construction import TriangleMesh
from tooling import arr

@njit
def raster(uv,size):
    f=np.full((size,size),-1,np.int32)
    w=np.zeros((size,size,3),np.float32)
    for i in range(len(uv)):
        (a,b),(c,d),(e,g)=uv[i]
        den=(d-g)*(a-e)+(e-c)*(b-g)
        for y in range(max(0,int(min(b,d,g))),min(size,int(max(b,d,g))+1)):
            for x in range(max(0,int(min(a,c,e))),min(size,int(max(a,c,e))+1)):
                u=((d-g)*(x+.5-e)+(e-c)*(y+.5-g))/den
                v=((g-b)*(x+.5-e)+(a-e)*(y+.5-g))/den
                if min(u,v,1-u-v)<-1e-7:continue
                f[y,x]=i;w[y,x,0]=u;w[y,x,1]=v;w[y,x,2]=1-u-v
    return f,w
def unit(x):
    return x/np.maximum(1e-8,np.linalg.norm(x,axis=-1,keepdims=True))
def dot(a,b):return np.einsum('ij,ij->i',a,b)
def mix(a,b):return np.einsum('ijk,ij->ik',a,b)
def new_scene(x):
    scene=rtcore_scene.EmbreeScene()
    mesh=TriangleMesh(scene,np.ascontiguousarray(x,dtype='f'))
    return scene,mesh
def sample(im,uv):
    x=uv[:,0]*im.shape[1]-.5;y=(1-uv[:,1])*im.shape[0]-.5
    return np.vstack([cv2.remap(im,x[i:i+30000,None],y[i:i+30000,None],cv2.INTER_LINEAR)[:,0] for i in range(0,len(x),30000)]).astype('f')
def trace_ao(scene,pos,n,rng,count):
    o=np.ascontiguousarray(pos+n*.052,'f')
    ref=np.zeros_like(n);ref[:,2]=1
    ref[abs(n[:,2])>.95]=[1,0,0]
    t=unit(np.cross(n,ref));b=np.cross(n,t)
    angle=rng.random((len(n),1),dtype='f')*(2*np.pi)
    occ=np.zeros(len(n),'f')
    for k in range(count):
        a=angle+2.39996323*k;r=np.sqrt((k+.5)/count)
        d=t*(r*np.cos(a))+b*(r*np.sin(a))+n*np.sqrt(1-r*r)
        distance=scene.run(o,np.ascontiguousarray(d,'f'),query='DISTANCE')
        occ+=np.maximum(0,1-distance/18)
    return 1-.84*occ/count
def sources(root,lod,field=False):
    a=np.load(root/'Design/Master.npz');p,n,uv,faces=[a[k] for k in ['pos','norm','uv','face']]
    entries={};all_geom=[];i=j=0
    fin=json.loads(str(a['fin']))
    if field:
        from finish import PLANES,zone,palette
        fin=palette(fin)
    for group,name,mat,axis,chart,v,t in json.loads(str(a['desc'])):
        if field:projection=list(PLANES).index(zone(group,name))
        f=faces[j:j+t]+i;i+=v;j+=t
        if group=='Window':continue
        all_geom.append(p[f])
        if group=='Sole' and name in ('Silicone runner','Drain channel lip'):group='Foot'
        if group=='Inlet' and name in ('Solar flap','Lift grip'):group='Solar'
        if name in ('Perimeter labyrinth','Environmental seal'):group='Seal'
        if name=='Wraparound impact lip':group='Lip'
        if lod==0:
            if name in ('Tact switch seat','Tact switch'):group='Switch'
            if name in ('Diffusion cell','Optical flute'):group='Lens'
        if name in ('Air intake return','Duct weather strip'):group='Rim'+axis
        if lod==0 and group=='Deck':group='Flute' if name=='Grip flute' else ('Deck' if name in ('Storage well','Wireless pad') else 'CoverBolt')
        if lod==0 and group.startswith('Seat ') and name in ('Seat counterbore','Moulded counterbore','Pan washer','T20 drive'):group='SeatBolt'
        if group=='Hood' and chart=='K':group='Badge'
        if group=='Bridge' and name not in ('Tapered aluminium yoke','Keyed pivot cheek'):group='Pin'
        if group.startswith('Seat ') and name in ('Throat','Compression gasket'):
            group=group.replace('Seat','Gasket')
        if lod==2:
            if group in ['Power','Cap','USB','Lamp','AC33','AC101','LCD']:group='Front'
            if group in ['Inlet','Solar']:group='WallR'
        data=np.zeros((t,6 if field else 5),'f')
        data[:,0]=list(fin).index(mat);data[:,1]=bool(chart)
        if chart:data[:,2:5]=arr(chart)[2]
        if field:data[:,5]=projection
        entries.setdefault(group,[]).append((p[f],n[f],uv[f],data))
    # Runtime shells are opaque. Add a bake-only backing for rays that pass right
    # through the actual fan bores. It is excluded from geometry and from AO.
    from mechanics import FANS, HEIGHT, BORE, circle
    for side in ('L','R'):
        for x in FANS:
            rim=circle(x,HEIGHT,BORE+.06,100)
            xyz=np.column_stack([rim,np.full(len(rim),163.6)])@arr(side)
            center=np.tile(np.array([x,HEIGHT,163.6])@arr(side),(len(rim),1))
            tri=np.stack([center,xyz,np.roll(xyz,-1,axis=0)],axis=1).astype('f')
            meta=np.zeros((len(rim),6 if field else 5),'f')
            meta[:,0]=list(fin).index('liner')
            if field:meta[:,5]=list(PLANES).index(zone('Duct'+side,''))
            for k in ('Housing','Wall'+side,'Duct'+side):
                entries[k].append((tri,np.broadcast_to(arr(side)[2],tri.shape).astype('f'),
                                   np.zeros((len(rim),3,2),'f'),meta))
    if lod==0:
        entries['Dash']=entries['Front']
        entries['Skirt']=entries['Front']
    return {key:tuple(np.vstack(c) for c in zip(*values)) for key,values in entries.items()},fin,new_scene(np.vstack(all_geom))
def bake(root,lod):
    clock=time.monotonic()
    out=root/'Bakes';out.mkdir(exist_ok=True)
    report=out/f'L{lod}.json'
    if report.exists():raise ValueError('Fresh path required')
    mesh=np.load(root/f'Retopology/Relay04_LOD{lod}.npz')
    basis=np.load(root/f'Basis/LOD{lod}.npz')
    groups=mesh['group'];geo=mesh['pos'][mesh['face']]
    normal,tangent,hand=[basis[k] for k in ['normal','tangent','bitangent_sign']]
    field=(root/'Master/Lock.json').is_file()
    sourceset,fin,world=sources(root,lod,field)
    assert set(groups.tolist())==set(sourceset)
    colors=np.array([list(bytes.fromhex(v[0])) for v in fin.values()],'f')
    prop=np.array([v[1:] for v in fin.values()],'f')
    art=np.array(Image.open(root/'Design/Print.png'))
    if field:
        from probes import verify as check_maps
        from receiver import Transfer
        check_maps(root)
        transfer=Transfer(root,lod,fin)
    else:
        mask=np.array(Image.open(root/'Design/Contact.png'))
    rng=np.random.default_rng(723+lod)
    size=[4096,2048,1024][lod];samples=[8,12,16][lod]
    u=mesh['uv'].astype(float)*size;u[:,:,1]=size-u[:,:,1]
    face,weights=raster(u,size)
    valid=np.zeros_like(face,dtype=bool)
    maps={k:np.zeros((size,size,3),np.uint8) for k in ['Base','Normal','ORM','Emission']}
    depth=np.zeros((size,size),np.uint16)
    y,x=np.where(face>=0)
    unique,codes=np.unique(groups,return_inverse=True);codes=codes[face[y,x]]
    indices=codes.argsort(kind='stable')
    offset=0;stats={}
    for key,num in zip(unique,np.bincount(codes)):
        hp,hn,hu,hd=sourceset[key]
        proxy,buffer=new_scene(hp)
        primary=0
        for i in range(offset,offset+num,131072):
            ix=indices[i:min(offset+num,i+131072)]
            Y,X=y[ix],x[ix];fi=face[Y,X];w=weights[Y,X]
            pos=mix(geo[fi],w)
            N=unit(mix(normal[fi],w))
            T=mix(tangent[fi],w);T=unit(T-dot(T,N)[:,None]*N)
            B=np.cross(N,T)*np.sign(mix(hand[fi],w))
            ray=proxy.run(np.ascontiguousarray(pos+N*12,'f'),np.ascontiguousarray(-N,'f'),output=1)
            ok=(ray['primID']>=0)&(ray['tfar']<24)
            primary+=int(ok.sum())
            if not ok.any():continue
            X,Y,N,T,B=X[ok],Y[ok],N[ok],T[ok],B[ok]
            delta=12-ray['tfar'][ok]
            hit=pos[ok]+delta[:,None]*N
            idx=ray['primID'][ok];a,b=ray['u'][ok],ray['v'][ok]
            hw=np.column_stack([1-a-b,a,b])
            H=unit(mix(hn[idx],hw))
            H[dot(H,N)<-.02]=N[dot(H,N)<-.02]
            mat=hd[idx,0].astype('i')
            uv=mix(hu[idx],hw)
            ink=(hd[idx,1]>0)&(dot(H,hd[idx,2:5])>.65)
            vals=colors[mat].copy()
            rough,metal,grain=prop[mat].T.copy()
            emit=np.zeros_like(vals)
            glass=mat==list(fin).index('glass')
            light=mat==list(fin).index('green')
            emit[light]=vals[light]
            rgba=None
            if ink.any():
                rgba=sample(art,uv[ink])
                alpha=rgba[:,3:]/255
                vals[ink]=vals[ink]*(1-alpha)+rgba[:,:3]*alpha
                # Match the front lens and active black level in the
                # single-layer runtime display using a low emissive floor.
                emit[glass]=np.maximum(vals[glass]*1.12,[36,40,42])
                vals[glass]=np.maximum(vals[glass],[21,28,30])
                rough[glass]=.19
                if not field:
                    contact=(sample(mask,uv[ink])-128)/255
                    rough[ink]+=contact[:,1]*.64
                    vals[ink]+=contact[:,:1]*24
            shaded=H
            if field:
                vals=colors[mat].copy()
                shaded=unit(transfer.shade(hd[idx,5],hit,H,mat,vals,rough,metal,glass,light,ink,rgba))
            vals[mat==list(fin).index('skin')]*=1.085
            if not field:
                for m,ax,dist,loss in [('grip',0,74,-.21),('rail',2,130,.1),('slate',2,130,.065),('anodised',0,130,-.08)]:
                    k=mat==list(fin).index(m)
                    rough[k]+=loss*np.maximum(0,1-np.abs(hit[k,ax])/dist)
                rough+=rng.standard_normal(len(H),dtype='f')*grain*.036
            if key.startswith('Duct'):
                # The near guard has actual slot walls. A ray across one of these
                # walls may find the next slot's bevel. Suppress that false highlight.
                # On distant flat receivers use a filtered cavity response.
                well=np.clip((179-np.abs(hit[:,0]))/2,0,1)
                shaded=unit(.94*N+.06*shaded)
                if lod==0:
                    wall=np.abs(N[:,0])<.95
                    vals[wall]=colors[list(fin).index('rail')]*.52
                    rough[wall]=.78
                    metal[wall]=0
                else:
                    vals*=1-.79*well[:,None]
                    rough+=.30*well
                    metal[well>.5]=0
            if key.startswith('Wall'):
                from mechanics import FANS, HEIGHT, BORE
                radial=np.hypot(np.abs(hit[:,1])-abs(FANS[0]),hit[:,2]-HEIGHT)
                bore=(radial<BORE+.5)&(np.abs(N[:,0])>.95)
                vals[bore]=np.clip(vals[bore]*.43,4,26)
                shaded[bore]=N[bore]
                rough[bore]=.87
                metal[bore]=0
            if not field:
                dust=np.clip((24-hit[:,2])/24,0,1)
                vals+=dust[:,None]*np.float32([8,6,4])
                rough+=dust*.055
            ao=trace_ao(world[0],hit,H,rng,samples)
            ts=unit(np.column_stack([dot(shaded,T),dot(shaded,B),np.maximum(.12,dot(shaded,N))]))
            maps['Normal'][Y,X]=np.rint((ts+1)*127.5)
            maps['ORM'][Y,X]=np.clip(np.rint(np.column_stack([ao,rough,metal])*255),0,255)
            maps['Base'][Y,X]=np.clip(np.rint(vals),0,255)
            maps['Emission'][Y,X]=np.clip(np.rint(emit),0,255)
            depth[Y,X]=np.rint(32768+delta*2048)
            valid[Y,X]=True
        offset+=num
        stats[str(key)]=dict(samples=int(num),hits=primary)
        print(lod,key,round(primary/num,4),round(time.monotonic()-clock,1),flush=True)
    del weights,indices,codes,x,y
    # Fill high-cage misses from valid hits on the same island only.
    chart=mesh['chart'][face];chart[face<0]=-1
    repaired=int(np.count_nonzero((face>=0)&~valid))
    for i in np.unique(chart[(face>=0)&~valid]):
        lo=np.floor(u[mesh['chart']==i].min((0,1))).astype(int)
        hi=np.ceil(u[mesh['chart']==i].max((0,1))).astype(int)
        region=np.s_[lo[1]:hi[1],lo[0]:hi[0]]
        inside=chart[region]==i
        donor=valid[region]&inside
        if not donor.any():raise ValueError(('Empty island',i,groups[mesh['chart']==i][0]))
        _,lab=cv2.distanceTransformWithLabels((~donor).astype('uint8'),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
        to=inside&~donor
        for im in list(maps.values())+[depth]:im[region][to]=im[region][donor][lab[to]-1]
    # Extend by nearest island across the empty atlas. Mips stay independent
    # through the documented gutter distance, never across charts in UV0.
    _,lab=cv2.distanceTransformWithLabels((face<0).astype('uint8'),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
    for name,im in maps.items():
        im[face<0]=im[face>=0][lab[face<0]-1]
        edge=(4096 if name=='Base' else 2048) if lod==0 else (1024 if lod==1 else 512)
        if edge!=size:
            im=cv2.resize(im,(edge,edge),interpolation=cv2.INTER_AREA)
            if name=='Normal':
                im=np.rint(127.5*(1+unit(im.astype('f')-127.5))).astype('uint8')
        Image.fromarray(im).save(out/f'L{lod}_{name}.png',compress_level=4)
    Image.fromarray(depth).save(out/f'L{lod}_Depth.png')
    data=dict(lod=lod,raster=size,samples=int((face>=0).sum()),repairedInChart=repaired,
              primaryFraction=float(valid.sum()/(face>=0).sum()),aoRaysPerHit=samples,rayRangeMM=12,
              aoRangeMM=18,depth='16 bit, (code - 32768) / 2048 mm, zero outside',groups=stats)
    if field:
        data.update(surfaceSamples=transfer.reached,perturbed=transfer.gradient)
        if not transfer.gradient or set(transfer.reached)!=set(transfer.layers):raise ValueError(data['surfaceSamples'])
    report.write_text(json.dumps(data,indent=2));print(lod,data['primaryFraction'],flush=True)
