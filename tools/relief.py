"""Transfer selected detail patches to tangent space without touching the source."""
from pathlib import Path
import io, json, struct, hashlib, argparse
import cv2
import numpy as np
from numba import njit
from PIL import Image
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.ndimage import gaussian_filter1d
if __package__:
    from .inspection import read_mesh
else:
    from inspection import read_mesh


def surface_tools():
    if __package__:
        from . import surface_relief
    else:
        import surface_relief
    return surface_relief

def unit(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-20)


def components(v,f):
    points,inverse=np.unique(v,axis=0,return_inverse=True)
    tri=inverse.reshape(-1)[f]
    edges=np.vstack([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]])
    _,labels=connected_components(coo_matrix((np.ones(len(edges)),tuple(edges.T)),shape=(len(points),)*2),directed=False)
    return points,tri,labels[tri[:,0]]


def locate(v,f,fraction=1.):
    """Require a complete rectangular ring lattice. Do not reduce holes, free ends or silhouettes."""
    points,tri,groups=components(v,f)
    for group,count in enumerate(np.bincount(groups)):
        if count<900:continue
        ix=np.flatnonzero(groups==group)
        subset=tri[ix]
        ids=np.unique(subset)
        for axis in range(3):
            order=np.roll(np.arange(3),-axis)
            a=points[ids][:,order].astype(float)
            xs,ri,counts=np.unique(a[:,0],return_counts=True,return_inverse=True)
            if len(xs)<14 or counts.min()!=counts.max() or counts.min()<12:continue
            length=xs[-1]-xs[0]
            yz=a[:,1:]-(a[:,1:].min(0)+a[:,1:].max(0))/2
            angles=np.arctan2(yz[:,1],yz[:,0])
            rings=np.lexsort((angles,ri)).reshape(len(xs),-1)
            r,c=rings.shape
            if np.max(np.ptp(angles[rings],axis=0))>.002:continue
            rad=np.linalg.norm(yz[rings],axis=-1)
            if length<.35*rad.mean() or rad.min()<=1e-7:continue
            delta=rad[1:]-rad[:-1]
            if np.max(abs(delta))>.075*rad.mean():continue
            turns=(delta[1:]*delta[:-1]<0)
            if np.mean(turns)<.25 or np.max(np.abs(delta))<1e-5*rad.mean():continue
            lut=np.empty(len(points),int)
            lut[ids[rings]]=np.arange(r*c).reshape(r,c)
            grid=lut[subset]
            u,w=grid//c,grid%c
            caps=np.ptp(u,axis=1)==0
            if (caps & (u[:,0]!=0)&(u[:,0]!=r-1)).any():continue
            if caps.sum()!=2*(c-2) or (~caps).sum()!=2*(r-1)*c:continue
            if np.ptp(u,axis=1).max()!=1:continue
            u,w=u[~caps],w[~caps]
            w=np.where((np.ptp(w,axis=1)==c-1)[:,None]&(w==0),c,w)
            if not (np.ptp(w,axis=1)==1).all():continue
            centres=points[ids[rings]].astype(float)
            curves=centres.mean(0)
            steps=np.linalg.norm(np.roll(curves,-1,axis=0)-curves,axis=1)
            if min(steps)<=0:continue
            arc=np.r_[0,steps.cumsum()]
            # A ridge is eligible only when smoothing it changes the silhouette slightly.
            h=np.max(abs(rad-gaussian_filter1d(rad,1.55,axis=0)))
            if h>rad.mean()*.042:continue
            # A partial bake keeps relief on both rims when grazing shots still need parallax.
            if fraction<1:
                span=min(r-1,max(5,round((r-1)*fraction),min(round(26*fraction),r-1)))
                start=(r-1-span)//2
                end=start+span
                take=(u.min(1)>=start)&(u.max(1)<=end)
                u,w=u[take]-start,w[take]
                indices=ix[~caps][take]
                centres=centres[start:end+1]
                xs=xs[start:end+1]
                length=xs[-1]-xs[0]
            else:
                indices=ix[~caps]
            yield dict(part=int(group),axis=axis,indices=indices,grid=centres,
                       size=np.array([length,arc[-1]]),x=xs-xs[0],arc=arc,
                       src=np.stack([(xs-xs[0])[u],arc[w]],axis=-1),height=float(h))
            break


def lod(patch,quality):
    """Preserve the two physical rim loops and low frequency shape between them."""
    if patch.get('kind') in ('surface','curved'):
        return surface_tools().proxy(patch)
    g=patch['grid']
    r,c,_=g.shape
    key=np.unique(np.r_[0,1,np.linspace(1,r-2,max(2,round((r-2)*quality))).round().astype(int),r-2,r-1])
    mid=gaussian_filter1d(g,1.55,axis=0)[key]
    mid[:,:,patch['axis']]=g[key,:,patch['axis']]
    mid[[0,-1]]=g[[0,-1]]
    along=np.gradient(mid,patch['x'][key],axis=0)
    around=np.roll(mid,-1,axis=1)-np.roll(mid,1,axis=1)
    normal=unit(np.cross(around,along))
    tangent=unit(along)
    # Blender exports +U / -V on a top-origin glTF texture.
    tangent=np.concatenate([tangent,np.ones((*tangent.shape[:2],1))],axis=-1)
    u,w=np.meshgrid(patch['x'][key],patch['arc'],indexing='ij')
    uw=np.stack((u,w),-1)
    base=(np.arange(len(key)-1)[:,None]*(c+1)+np.arange(c)).ravel()
    f=(base[:,None]+np.array([0,1,c+2,0,c+2,c+1])).reshape(-1,3)
    def expand(a):return np.concatenate((a,a[:,:1]),1).reshape(-1,a.shape[-1])[f]
    dst=uw.reshape(-1,2)[f]
    return expand(mid),expand(normal),expand(tangent),dst


def layout(xyz,indices,uv):
    """Grow planar islands across compatible edges. Keep boundaries at UV and shading cuts."""
    tris=xyz[indices]
    flat=np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0])
    weights=np.linalg.norm(flat,axis=-1)
    face=unit(flat)
    if weights.min()<=1e-17:raise ValueError('Degenerate input')
    neighbors=[[] for _ in tris]
    edges={}
    for i,t in enumerate(indices.tolist()):
        for k,a in enumerate(t):
            b=t[(k+1)%3]
            other=edges.pop((b,a),None)
            if other is None:edges[a,b]=i
            else:neighbors[other].append(i);neighbors[i].append(other)
    assigned=np.zeros(len(tris),bool)
    for seed in np.argsort(-weights,kind='stable'):
        if assigned[seed]:continue
        stack=[seed]
        assigned[seed]=True
        faces=[]
        while stack:
            i=stack.pop()
            faces.append(i)
            for j in neighbors[i]:
                if not assigned[j] and face[j]@face[seed]>.956:
                    assigned[j]=True
                    stack.append(j)
        selected=np.array(faces)
        t=tris[selected]
        n=face[seed]
        axis=np.eye(3)[np.argmin(abs(n))]
        u=unit(np.cross(n,axis))
        v=unit(np.cross(n,u))
        pp=t@np.array([u,v]).T
        # Rotate thin arbitrary patches onto their long side.
        if len(faces)<=3:
            delta=t[0]-np.roll(t[0],1,axis=0)
            long=unit(delta[np.argmax(np.linalg.norm(delta,axis=1))])
            alt=t@np.array([long,unit(np.cross(n,long))]).T
            if np.prod(np.ptp(alt,axis=(0,1)))<np.prod(np.ptp(pp,axis=(0,1))):pp=alt
        pp-=pp.min((0,1))
        src=uv[indices[selected]]
        high=np.abs(np.linalg.det(src[:,1:]-src[:,:1])).sum()>.0006
        yield dict(faces=selected,proj=pp,size=pp.max((0,1)),weight=2.55 if high else 1.)


def pack_charts(charts,res):
    import rectpack
    for density in (1600,1350,1150,1000,875,750,625,510,420,350,300,250):
        bins=rectpack.newPacker(pack_algo=rectpack.GuillotineBssfSas,rotation=False,sort_algo=rectpack.SORT_LSIDE)
        dims=[]
        for i,t in enumerate(charts):
            size=t['size']*density*t.get('weight',1.)
            dims.append(size)
            bins.add_rect(*[int(np.ceil(x))+10 for x in size],rid=i)
        bins.add_bin(res,res)
        bins.pack()
        if len(bins.rect_list())==len(charts):
            for _,x,y,w,h,i in bins.rect_list():
                t=charts[i]
                t['offset']=np.array([x+5.,y+5.])
                t['pixels']=dims[i]
            return density
    raise ValueError('No safe chart layout. Preserve the source and allocate a larger atlas.')


def free_rectangles(charts,res,used,density):
    for patch in sorted(charts,key=lambda c:-np.prod(c['size'])):
        dims=patch['size']*density
        w,h=np.ceil(dims).astype(int)+18
        if max(w,h)>=res:return False
        integral=cv2.integral(used)
        occupancy=integral[h:,w:]+integral[:-h,:-w]-integral[h:,:-w]-integral[:-h,w:]
        y,x=np.unravel_index(occupancy.argmin(),occupancy.shape)
        if occupancy[y,x]:return False
        used[y:y+h,x:x+w]=1
        patch.update(offset=np.array([x+9.,y+9.]),pixels=dims)
    return True


def allocate_patches(patches,res,mask,density):
    # Split a long strip at a ring edge before considering a destructive atlas repack.
    for amount in [1,2,4,8,16]:
        charts=[]
        for patch in patches:
            if patch.get('kind') in ('surface','curved'):
                charts.append(patch)
                continue
            arc=patch['arc']
            boundaries=np.linspace(0,len(arc)-1,min(amount,len(arc)-1)+1).round().astype(int)
            patch['tiles']=[]
            for a,b in zip(boundaries,boundaries[1:]):
                rect=dict(size=np.array([patch['size'][0],arc[b]-arc[a]]),begin=arc[a],end=arc[b])
                charts.append(rect)
                patch['tiles'].append(rect)
        if free_rectangles(charts,res,mask.copy(),density):return True
    return False


def chart_positions(patch,params):
    if 'tiles' not in patch:
        return patch['offset']+params*(patch['pixels']/patch['size'])
    dst=np.empty_like(params)
    y=params[:,:,1].mean(1)
    for tile in patch['tiles']:
        sel=(y>=tile['begin'])&(y<tile['end'])
        dst[sel]=(params[sel]-[0,tile['begin']])*(tile['pixels']/tile['size'])+tile['offset']
    return dst


def coverage(tri,res):
    mask=np.zeros((res,res),np.uint8)
    for t in (tri*res).astype(np.int32):cv2.fillConvexPoly(mask,t,1)
    return mask


def raster(tri,res):
    return raster_kernel(tri.astype(np.float64),res)


@njit(cache=False)
def raster_kernel(tri,res):
    # Face index and barycentrics at texel centres. No rays can hit a neighboring component.
    ids=np.full((res,res),-1,np.int32)
    weights=np.empty((res,res,3),np.float32)
    for i in range(len(tri)):
        a,b,c=tri[i]
        d=b-a
        e=c-a
        det=d[0]*e[1]-d[1]*e[0]
        if abs(det)<1e-12:continue
        for y in range(max(0,int(min(a[1],b[1],c[1]))),min(res,int(max(a[1],b[1],c[1]))+1)):
            for x in range(max(0,int(min(a[0],b[0],c[0]))),min(res,int(max(a[0],b[0],c[0]))+1)):
                l=((x+.5-a[0])*e[1]-(y+.5-a[1])*e[0])/det
                m=(d[0]*(y+.5-a[1])-d[1]*(x+.5-a[0]))/det
                if min(l,m,1-l-m)>=-1e-6:
                    ids[y,x]=i
                    weights[y,x,0]=1-l-m
                    weights[y,x,1]=l
                    weights[y,x,2]=m
    return ids,weights


def tangent_field(pos,n,uv):
    ab,ac=pos[:,1]-pos[:,0],pos[:,2]-pos[:,0]
    s,t=uv[:,1]-uv[:,0],uv[:,2]-uv[:,0]
    det=s[:,0]*t[:,1]-s[:,1]*t[:,0]
    if np.any(abs(det)<1e-14):raise ValueError('Collapsed destination UV')
    sign=np.sign(det)
    axis=unit((ab*t[:,1:]-ac*s[:,1:])*sign[:,None])[:,None,:]
    tan=unit(axis-n*(axis*n).sum(-1,keepdims=True))
    # Average compatible corner frames, keeping both handedness and hard UV cuts.
    frame=np.concatenate([tan,np.broadcast_to(-sign[:,None,None],n.shape[:2]+(1,))],axis=-1)
    _,inverse=np.unique(np.concatenate([pos,n,uv,frame[:,:,3:]],axis=2).reshape(-1,9),axis=0,return_inverse=True)
    inverse=inverse.reshape(-1)
    sums=np.zeros((inverse.max()+1,3))
    np.add.at(sums,inverse,tan.reshape(-1,3))
    smooth=unit(sums[inverse]).reshape(tan.shape)
    if np.min((smooth*tan).sum(-1))<.90:raise ValueError('Incompatible tangent directions')
    frame[:,:,:3]=smooth
    return frame


def basis(n,t):
    n=unit(n)
    x=unit(t[:,:3]-n*(t[:,:3]*n).sum(1,keepdims=True))
    y=np.cross(n,x)*np.where(t[:,3:]>=0,1.,-1.)
    return np.stack([x,y,n],axis=1)


def transfer(maps,dest,old,triuv,n0,t0,n1,t1,lo,flats,repack):
    res=len(maps['normal'])
    source,ws=raster(old,res)
    target,wt=raster(triuv,res)
    valid=(source>=0)&(target>=0)
    if not np.any(valid):raise ValueError('Empty bake')
    holes=(target>=lo)&(source<0)
    if holes.any():raise ValueError('Incomplete surface transfer')
    ys,xs=np.nonzero(valid)
    clipped,details=0,0
    errors=[]
    for start in range(0,len(ys),100000):
        y,x=ys[start:start+100000],xs[start:start+100000]
        i,j=source[y,x],target[y,x]
        def interp(v,idx,weight):return np.einsum('bi,bij->bj',weight[y,x],v[idx])
        coords=interp(dest,i,ws).astype(np.float32)*res-.5
        for name,im in maps.items():
            if name=='normal':continue
            # Remap four samples in linear texture coordinates with clamped borders.
            flats[name][y,x]=sample(im,coords)
        src=unit(sample(maps['normal'],coords)/127.5-1)
        b0=basis(interp(n0,i,ws),interp(t0,i,ws))
        b1=basis(interp(n1,j,wt),interp(t1,j,wt))
        world=np.einsum('bi,bij->bj',src,b0)
        tangent=unit(np.einsum('bi,bji->bj',world,b1))
        clipped+=int(np.sum(tangent[:,2]<=0))
        # Retain valid upper-hemisphere vectors even at severely smoothed source corners.
        tangent[:,2]=np.maximum(tangent[:,2],.004)
        encoded=np.rint((unit(tangent)+1)*127.5).clip(0,255).astype(np.uint8)
        flats['normal'][y,x]=encoded
        grip=j>=lo
        details+=int(grip.sum())
        if grip.any():
            decoded=unit(encoded[grip]/127.5-1)
            restored=np.einsum('bi,bij->bj',decoded,b1[grip])
            errors.append(np.degrees(np.arccos(np.clip((restored*world[grip]).sum(1),-1,1))))
    valid8=valid.astype(np.uint8)
    distance,labels=cv2.distanceTransformWithLabels(1-valid8,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
    # Count faces that cannot receive a full pixel and retain this warning for review.
    missing=np.flatnonzero(np.bincount(target[valid],minlength=len(triuv))==0)
    grip_mask=(target>=lo)&valid
    border=(distance<=4.2)&~valid
    dest_idx=labels[border]-1
    for v in flats.values():v[border]=v[valid][dest_idx]
    grip_mask[border]=grip_mask[valid][dest_idx]
    if not errors:raise ValueError('No texels hit the detail')
    angles=np.concatenate(errors)
    if not np.isfinite(angles).all() or np.percentile(angles,99)>.75:
        raise ValueError('Tangent frame and source normal disagree')
    return grip_mask,dict(gripTexels=details,missingGripSamples=int(holes.sum()),
                       normalErrorDegreesP99=round(float(np.percentile(angles,99)),4),
                       correctedBackFacing=clipped,subpixelFaces=int(len(missing)))


def sample(im,coords):
    flat=coords.reshape(-1,1,2)
    # OpenCV limits each remap dimension to 32766.
    return np.vstack([cv2.remap(im,flat[i:i+28000],None,cv2.INTER_LINEAR,
                               borderMode=cv2.BORDER_REPLICATE)[:,0,:] for i in range(0,len(flat),28000)])


def read_maps(doc,m,view):
    material=doc['materials'][m['material']]
    pbr=material['pbrMetallicRoughness']
    refs={'base':pbr['baseColorTexture'],'orm':pbr['metallicRoughnessTexture'],'normal':material['normalTexture']}
    if material.get('emissiveTexture'):refs['light']=material['emissiveTexture']
    if material.get('occlusionTexture',refs['orm'])['index']!=refs['orm']['index']:
        raise ValueError('Separate occlusion image needs an additional transfer')
    if material.get('alphaMode','OPAQUE')!='OPAQUE' or refs['normal'].get('scale',1)!=1:
        raise ValueError('Expected opaque PBR with unit normal scale')
    images={}
    slots={}
    for name,ref in refs.items():
        if ref.get('texCoord',0)!=0 or ref.get('extensions'):raise ValueError('Use untransformed UV0')
        src=doc['images'][doc['textures'][ref['index']]['source']]
        slots[name]=src['bufferView']
        src['mimeType']='image/png'
        im=Image.open(io.BytesIO(view(slots[name])))
        images[name]=np.array(im.convert('RGB'))
    if any(v.shape[0]!=v.shape[1] for v in images.values()):
        raise ValueError('Requires square texture pages')
    sizes={name:len(im) for name,im in images.items()}
    size=max(sizes.values())
    for name,im in images.items():
        if len(im)!=size:
            images[name]=cv2.resize(im,(size,size),interpolation=cv2.INTER_LINEAR)
    return images,slots,sizes


def write_glb(path,doc,m,view,slots,maps,pos,n,uv,t):
    vert=np.concatenate([pos,n,uv,t],axis=2).reshape(-1,12).astype('<f4')
    if not np.isfinite(vert).all():raise ValueError('Nonfinite vertex')
    rows,inverse=np.unique(vert,axis=0,return_inverse=True)
    index=inverse.reshape(-1).astype('<u2' if len(rows)<=65535 else '<u4')
    buffer={}
    def put(id,arr):
        a=doc['accessors'][id]
        a['count']=len(arr)
        a['byteOffset']=0
        if 'min' in a or 'max' in a:
            a['min']=np.atleast_1d(arr.min(0)).tolist()
            a['max']=np.atleast_1d(arr.max(0)).tolist()
        slot=a['bufferView']
        if slot in buffer:raise ValueError('Interleaved accessors are not eligible')
        buffer[slot]=arr.tobytes()
        doc['bufferViews'][slot].pop('byteStride',None)
    doc['accessors'][m['indices']]['componentType']=5123 if index.itemsize==2 else 5125
    put(m['indices'],index)
    for name,arr in zip(['POSITION','NORMAL','TEXCOORD_0','TANGENT'],np.split(rows,[3,6,8],1)):
        put(m['attributes'][name],arr)
    for name,im in maps.items():
        stream=io.BytesIO()
        Image.fromarray(im).save(stream,format='PNG',compress_level=9)
        buffer[slots[name]]=stream.getvalue()
    raw=bytearray()
    for idx,b in enumerate(doc['bufferViews']):
        if idx not in buffer:raise ValueError('Unsupported extra vertex data')
        raw.extend(bytes(-len(raw)%4))
        b.update(byteOffset=len(raw),byteLength=len(buffer[idx]))
        raw.extend(buffer[idx])
    doc['buffers'][0]['byteLength']=len(raw)
    raw.extend(bytes(-len(raw)%4))
    desc=json.dumps(doc,separators=(',',':')).encode()
    desc+=b' '*(-len(desc)%4)
    data=struct.pack('<4sIII4s',b'glTF',2,28+len(desc)+len(raw),len(desc),b'JSON')+desc+struct.pack('<I4s',len(raw),b'BIN\0')+raw
    path.write_bytes(data)
    return dict(file=path.name,triangles=len(pos),vertices=len(rows),bytes=len(data),sha256=hashlib.sha256(data).hexdigest())


def part_labels(src,data,v,f):
    group_path=src.with_suffix('.groups.json')
    if not group_path.exists():
        return components(v,f)[2]
    original=json.loads(group_path.read_bytes())
    parts=np.asarray(original['groups'])
    if (original['sha256']!=hashlib.sha256(data).hexdigest() or parts.shape!=(len(f),)
            or parts.dtype.kind not in 'iu'):
        raise ValueError('Stale face groups')
    return parts


def opportunities(src,screen=1024,protected=()):
    """Score all regions and detect regular sweeps. Keep the two sets disjoint."""
    data,doc,m,attr,view=read_mesh(src)
    if set(m['attributes'])!={'POSITION','NORMAL','TANGENT','TEXCOORD_0'} or not (
            doc['materials'][m['material']].get('normalTexture')):
        raise ValueError('Use a tangented single-atlas PBR mesh with normals enabled')
    v=attr(m['attributes']['POSITION']).astype(float)
    f=attr(m['indices']).reshape(-1,3).astype(int)
    parts=part_labels(src,data,v,f)
    if set(protected)-set(parts.tolist()):
        raise ValueError('Unknown protected face group')
    patches,summary=surface_tools().scan(v,f,parts,screen,protected=protected)
    rings=[]
    for patch in locate(v,f):
        labels=np.unique(parts[patch['indices']])
        if len(labels)==1 and int(labels[0]) not in protected:
            patch['group']=int(labels[0])
            rings.append(patch)
    reserved=np.zeros(len(f),bool)
    for p in rings:reserved[p['indices']]=True
    patches=[p for p in patches if not reserved[p['indices']].any()]
    summary.update(sweeps=len(rings),protected=list(protected),
                   curvedCandidates=sum(p['kind']=='curved' for p in patches),
                   surfaceCandidates=len(patches),groupSource='sidecar' if
                   src.with_suffix('.groups.json').exists() else 'connected components')
    return patches, rings, summary


def bake(src,out,repack=False,quality=.09,control=False,fraction=1.,profile='native',
         surfaces=(),sweeps=None):
    data,doc,m,attr,view=read_mesh(src)
    if set(m['attributes'])!={'POSITION','NORMAL','TANGENT','TEXCOORD_0'}:
        raise ValueError('This optimisation requires a tangented single-atlas PBR mesh')
    v,n,t,uv=[attr(m['attributes'][name]).astype(float) for name in ('POSITION','NORMAL','TANGENT','TEXCOORD_0')]
    f=attr(m['indices']).reshape(-1,3).astype(int)
    patches=[] if sweeps==[] else [p for p in locate(v,f,fraction)
                                  if sweeps is None or p['part'] in sweeps]
    patches.extend(dict(p) for p in surfaces)
    if not patches:raise ValueError('No qualifying shallow relief. Keep the original mesh.')
    maps,slots,sizes=read_maps(doc,m,view)
    res=len(maps['normal'])
    keep=np.ones(len(f),bool)
    for patch in patches:
        if not keep[patch['indices']].all():raise ValueError('Overlapping selections')
        keep[patch['indices']]=False
        patch.setdefault('weight',3.9)
    parts=part_labels(src,data,v,f)
    base=f[keep]
    a=v[base]
    area=np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1)
    reference=base if len(base) else f
    if not len(base):
        face=v[reference]
        area=np.linalg.norm(np.cross(face[:,1]-face[:,0],face[:,2]-face[:,0]),axis=1)
    dens=res*np.sqrt(np.abs(np.linalg.det(uv[reference[:,1:]]-uv[reference[:,:1]]))/np.maximum(area,1e-16))
    target=float(np.median(dens))
    if not np.isfinite(target) or target<=0:raise ValueError('Invalid atlas density')
    repack=repack or (not surfaces and np.percentile(dens,95)>2*np.percentile(dens,5))
    if not repack:
        repack=not allocate_patches(patches,res,coverage(uv[base],res),target)
    p=[v[base]]
    ns=[n[base]]
    ts=[t[base]]
    us=[uv[base]]
    labels=[parts[keep]]
    parameter=[]
    source=[]
    if repack:
        for patch in patches:patch.pop('tiles',None)
        charts=list(layout(v,base,uv)) if len(base) else []
        target=pack_charts(charts+patches,res)
        for chart in charts:
            us[0][chart['faces']]=(chart['proj']*target*chart['weight']+chart['offset'])/res
        if len(base):
            ts[0]=tangent_field(p[0],ns[0],us[0])
            source.append(base)
            parameter.append(us[0]*res)
    results=[]
    for patch in patches:
        pos,norm,tan,proj=lod(patch,quality)
        scale=target*patch['weight'] if repack else target
        prev=patch['indices']
        label=np.unique(parts[prev])
        if len(label)!=1:raise ValueError('Mixed components')
        labels.append(np.full(len(pos),label[0]))
        p.append(pos)
        ns.append(norm)
        ts.append(tan)
        us.append(chart_positions(patch,proj)/res)
        parameter.append(chart_positions(patch,patch['src']))
        source.append(f[prev])
        results.append(dict(kind=patch.get('kind','sweep'),group=int(label[0]),before=len(prev),after=len(pos),reliefMM=round(patch['height']*1000,4),
                            pixelsPerMetre=round(float(scale)),tiles=len(patch.get('tiles',[patch]))))
        if patch.get('kind')=='curved':
            results[-1].pop('reliefMM')
            results[-1].update(surface_tools().describe(patch))
    inputs=np.vstack(source)
    pos,norm,uv_out,tan=map(np.vstack,(p,ns,us,ts))
    if repack:
        colors={name:np.full_like(im,[128,128,255] if name=='normal' else [0,0,0]) for name,im in maps.items()}
    else:
        colors={name:im.copy() for name,im in maps.items()}
    start=0 if repack else len(base)
    grip,report=transfer(maps,uv[inputs],np.vstack(parameter),uv_out[start:]*res,n[inputs],t[inputs],
                         norm[start:],tan[start:],len(base)-start,colors,repack)
    if surfaces:
        report['detailTexels']=report.pop('gripTexels')
        report['missingSamples']=report.pop('missingGripSamples')
    for key,size in sizes.items():
        if profile in ('detail','compact'):
            if key=='orm':
                # 6/6/6 precision, retained in standard lossless RGB8.
                colors[key]=np.rint(np.rint(colors[key].astype(float)*63/255)*255/63).astype(np.uint8)
            if profile=='compact' and key=='base':
                # Seven bits of colour in a standard RGB8 texture, with endpoints preserved.
                colors[key]=np.rint(np.rint(colors[key].astype(np.float32)*127/255)*255/127).astype(np.uint8)
            continue
        if size==res:continue
        restored=cv2.resize(colors[key],(size,size),interpolation=cv2.INTER_AREA)
        if key=='normal':
            normal=unit(restored.astype(np.float32)/127.5-1)
            restored=np.rint((normal+1)*127.5).clip(0,255).astype(np.uint8)
            grip=cv2.resize(grip.astype(np.uint8),(size,size),interpolation=cv2.INTER_NEAREST).astype(bool)
        colors[key]=restored
    out.mkdir(exist_ok=True,parents=True)
    level=write_glb(out/'LOD0.glb',doc,m,view,slots,colors,pos,norm,uv_out,tan)
    groups=dict(sha256=level['sha256'],groups=np.concatenate(labels).tolist())
    (out/'LOD0.groups.json').write_text(json.dumps(groups,separators=(',',':')))
    if control:
        colors['normal'][grip]=[128,128,255]
        write_glb(out/'Flat.glb',doc,m,view,slots,colors,pos,norm,uv_out,tan)
    return dict(source=dict(sha256=hashlib.sha256(data).hexdigest(),triangles=len(f),vertices=len(v),bytes=len(data)),
                reduced=level,transfer=report,grips=[p for p in results if p['kind']=='sweep'],
                surfaces=[p for p in results if p['kind']!='sweep'],repacked=bool(repack))


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('source',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--control',action='store_true')
    parser.add_argument('--screen-px',type=int,default=1024)
    parser.add_argument('--protect-groups',type=int,nargs='+',default=[])
    parser.add_argument('--repack',action='store_true')
    parser.add_argument('--quality',type=float,default=.09)
    parser.add_argument('--fraction',type=float,default=1.)
    parser.add_argument('--profile',choices=['native','detail','compact'],default='native')
    args=parser.parse_args()
    if not 0<args.quality<=.9 or not 0<args.fraction<=1 or args.output.exists():
        parser.error('Use a new output folder and a ring fraction in (0, 0.9]')
    patches,rings,scan=opportunities(args.source,args.screen_px,args.protect_groups)
    report=bake(args.source,args.output,args.repack,args.quality,args.control,args.fraction,args.profile,
                surfaces=patches,sweeps=[p['part'] for p in rings])
    report['scan']=scan
    (args.output/'Relief.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report))


if __name__=='__main__':main()
