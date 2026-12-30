"""Fit a lower curved triangle mesh over the original projected footprint.

Every new vertex is an existing 3D point. Lock complete rims, including hole
boundaries. On a common projection, the gap between two piecewise linear height
fields reaches its maximum at a source vertex or a crossing of their edges.
"""
import numpy as np
import shapely
from scipy.spatial import Delaunay, QhullError

if __package__:
    from .relief import unit, tangent_field
    from .surface_relief import boundary, clusters
else:
    from relief import unit, tangent_field
    from surface_relief import boundary, clusters


def cross(a,b):
    return a[...,0]*b[...,1]-a[...,1]*b[...,0]


def edges(tri):
    e=np.column_stack((tri.ravel(),np.roll(tri,-1,axis=1).ravel()))
    return np.unique(np.sort(e,axis=1),axis=0)


def crossings(xy,h,high,low):
    """Worst gap at proper edge intersections. Endpoints are checked separately."""
    a,b=edges(high),edges(low)
    left,right=xy[a],xy[b]
    tree=shapely.STRtree(shapely.linestrings(right))
    worst=0.
    for start in range(0,len(left),512):
        i,j=tree.query(shapely.linestrings(left[start:start+512]))
        i+=start
        d=left[i,1]-left[i,0]
        e=right[j,1]-right[j,0]
        base=right[j,0]-left[i,0]
        det=cross(d,e)
        mask=det!=0
        t=cross(base[mask],e[mask])/det[mask]
        u=cross(base[mask],d[mask])/det[mask]
        cut=(t>0)&(t<1)&(u>0)&(u<1)
        if not cut.any():continue
        def sample(pair,s):
            x,y=h[pair].T
            return x+(y-x)*s[cut]
        gap=sample(a[i[mask][cut]],t)-sample(b[j[mask][cut]],u)
        worst=max(worst,float(np.max(abs(gap))))
    return worst


def refine(xy,h,high,rim,area,budget):
    """Seed the rim. Add the worst source point in each failing triangle."""
    selected=np.zeros(len(h),bool)
    selected[np.array(sorted(rim)).ravel()]=True
    error_limit=budget
    for _ in range(24):
        ids=np.flatnonzero(selected)
        if len(ids)>=len(h):break
        mesh=Delaunay(xy[ids])
        faces=ids[mesh.simplices]
        centers=xy[faces].mean(axis=1)
        inside=shapely.contains_xy(area,*centers.T)
        # Rigid transforms leave round-off on straight rim edges. Qhull can
        # triangulate those points into zero-width slivers at the border.
        a,b,c=xy[faces].transpose(1,0,2)
        inside &= cross(b-a,c-a)>np.ptp(xy,axis=0).max()**2 * 1e-12
        low=faces[inside]
        if not len(low) or len(low)>=len(high):break
        if boundary(low)!=rim:
            # Restore one ring of adjacent faces by the original constrained
            # edges. Never accept a convex hull that covers a slot or notch.
            unlock=np.unique(high[selected[high].any(axis=1)])
            if selected[unlock].all():break
            selected[unlock]=True
            continue
        remaining=np.flatnonzero(~selected)
        at=mesh.find_simplex(xy[remaining],tol=1e-10)
        if (at<0).any() or not inside[at].all():break
        transform=mesh.transform[at]
        st=np.einsum('nij,nj->ni',transform[:,:2],xy[remaining]-transform[:,2])
        weights=np.column_stack((st,1-st.sum(axis=1)))
        error=abs((weights*h[faces[at]]).sum(axis=1)-h[remaining])
        if not np.isfinite(error).all():break
        bad=np.flatnonzero(error>error_limit)
        if len(bad):
            ranked=bad[np.argsort(-error[bad],kind='stable')]
            _,first=np.unique(at[ranked],return_index=True)
            selected[remaining[ranked[first]]]=True
            continue
        gap=max(float(error.max()),crossings(xy,h,high,low))
        if gap<=budget:
            return low,gap
        # A saddle can agree at every original vertex yet use the wrong
        # diagonal. Tighten the fit, or keep the original if it cannot pass.
        if error.max()<1e-12:break
        error_limit=min(error_limit*.5,float(error.max())*.95)
    return None


def fit(points,tri,faces,normals,budget):
    idx,local=np.unique(tri[faces],return_inverse=True)
    high=local.reshape(-1,3)
    rim=boundary(high)
    if len(rim)<3 or len(rim)>=len(faces):return None
    outline=np.array(sorted(rim))
    if len(np.unique(outline))!=len(outline):return None
    xyz=points[idx].astype(float)
    local_xyz=xyz-xyz.mean(axis=0)
    a,b,c=local_xyz[high].transpose(1,0,2)
    z=unit(np.cross(b-a,c-a).sum(0))
    alignment=normals[faces]@z
    if alignment.min()<.53 or np.percentile(alignment,15)>.9985:return None
    # Keep the UV chart perpendicular to the area-weighted surface normal.
    plane=local_xyz-np.outer(local_xyz@z,z)
    u=unit(np.linalg.svd(plane,full_matrices=False)[2][0])
    u=unit(u-z*(u@z))
    v=np.cross(z,u)
    xy=np.column_stack([local_xyz@u,local_xyz@v])
    xy-=xy.min(axis=0)
    h=local_xyz@z
    if np.ptp(h)<1e-6 or len(np.unique(xy,axis=0))!=len(xy):return None
    shape=shapely.build_area(shapely.multilinestrings(xy[outline]))
    if shape.geom_type!='Polygon' or shape.is_empty or not shape.is_valid:return None
    a,b,c=xy[high].transpose(1,0,2)
    areas=cross(b-a,c-a)
    if (areas<=0).any() or not np.isclose(areas.sum()/2,shape.area,rtol=1e-7,atol=0.):
        return None
    result=refine(xy,h,high,rim,shape,budget)
    if not result:return None
    low,delta=result
    # Check the final face directions and reject extreme stretching.
    a,b,c=xyz[low].transpose(1,0,2)
    if (unit(np.cross(b-a,c-a))@z).min()<.52:return None
    return dict(kind='curved',indices=faces,src=xy[high],projected=xy[low],low=xyz[low],
                normal=z,tangent=u,size=xy.max(axis=0),holes=len(shape.interiors),weight=1.,
                height=delta,bend=float(np.ptp(h)),locked=len(rim))


def regions(points,tri,faces,normals,budget):
    """Break wrapped shells into disjoint normal cones if a single chart fails."""
    def attempt(which):
        if len(which)<32:return None
        try:
            return fit(points,tri,which,normals,budget)
        except (shapely.errors.GEOSException,QhullError,np.linalg.LinAlgError):
            return None
    whole=attempt(faces)
    if whole:
        yield whole
        return
    normal=normals[faces]
    axis=np.argmax(abs(normal),axis=1)
    labels=axis*2+(normal[np.arange(len(axis)),axis]<0)
    if len(np.unique(labels))==1:return
    for region in clusters(tri[faces],normal,labels):
        patch=attempt(faces[region])
        if patch:yield patch


def proxy(p):
    """Angle-weighted smooth normals on the fitted shell, with its own tangents."""
    pos=p['low']
    _,index=np.unique(pos.reshape(-1,3),axis=0,return_inverse=True)
    index=index.reshape(-1,3)
    a=unit(np.roll(pos,-1,axis=1)-pos)
    b=unit(np.roll(pos,1,axis=1)-pos)
    normal=unit(np.cross(a,b))
    angles=np.arccos(np.clip((a*b).sum(axis=-1),-1,1))
    accum=np.zeros((index.max()+1,3))
    np.add.at(accum,index,normal*angles[:,:,None])
    n=unit(accum[index])
    if ((n*normal).sum(axis=-1)<.5).any():raise ValueError('Folded receiver normals')
    return pos,n,tangent_field(pos,n,p['projected']),p['projected']
