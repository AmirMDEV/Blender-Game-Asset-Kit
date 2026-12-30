"""Build offline orbit data, GitHub meshes and UV plots from the local inspection manifest."""
import base64, hashlib, io, json, struct, sys, zlib
from pathlib import Path
import numpy as np
from PIL import Image
import cv2

def read_mesh(path):
    data=path.read_bytes()
    assert data[:4]==b'glTF'
    end=20+struct.unpack_from('<I',data,12)[0]
    doc=json.loads(data[20:end])
    assert len(doc['meshes'])==len(doc['nodes'])==1
    assert not set(doc['nodes'][0]).intersection({'matrix','rotation','translation','scale'})
    assert len(doc['meshes'][0]['primitives'])==1
    mesh=doc['meshes'][0]['primitives'][0]
    assert mesh.get('mode',4)==4
    def view(index):
        info=doc['bufferViews'][index]
        start=end+8+info.get('byteOffset',0)
        return memoryview(data)[start:start+info['byteLength']]
    def attr(index):
        a=doc['accessors'][index]
        dim={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
        dtype=np.dtype({5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']])
        step=doc['bufferViews'][a['bufferView']].get('byteStride',dim*dtype.itemsize)
        return np.ndarray((a['count'],dim),dtype,view(a['bufferView']),a.get('byteOffset',0),strides=(step,dtype.itemsize))
    return data,doc,mesh,attr,view


def glb(path):
    data,doc,mesh,attr,view=read_mesh(path)
    def xyz(key):
        x=attr(mesh['attributes'][key])
        return x[:,[0,2,1]]*np.array([1,-1,1],np.float32)
    v=xyz('POSITION')
    n=xyz('NORMAL')
    uv=attr(mesh['attributes']['TEXCOORD_0'])
    f=attr(mesh['indices']).reshape(-1,3).astype(np.int32)
    tex=doc['materials'][mesh['material']]['pbrMetallicRoughness']['baseColorTexture']['index']
    image=doc['images'][doc['textures'][tex]['source']]
    im=Image.open(io.BytesIO(view(image['bufferView']))).convert('RGB')
    return v,f,n,uv,im,hashlib.sha256(data).hexdigest()


def audit(path,level,digest):
    for parent in [path.parent.parent,path.parent.parent/'QA',path.parent]:
        for name in (f'LOD{level}-uv.json',f'LOD{level}.json'):
            src=parent/name
            if not src.exists():continue
            d=json.loads(src.read_bytes())
            if d.get('sha256')!=digest:continue
            uv,top=d['uv'],d['topology']
            return dict(overlap=uv['overlap']['positiveAreaPairs'],gutter=uv['minGutterPx'],
                        hard=top['hardWithoutUVSplit'],islands=uv['islands'],
                        thin=d['triangles']['belowQuality'],stretch=d['stretch']['overLimit'],
                        verdict=d['verdict'],errors=list(d.get('errors',{})),warnings=list(d.get('review',{})),target=d['thresholds'].get('px_per_m'),
                        tolerance=d['thresholds'].get('density_tolerance'),margin=d['thresholds'].get('gutter_px'))
    return None


def measures(v,f,triuv,texsize):
    p=v[f].astype(float)
    uv=triuv.astype(float)
    area=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)
    a,b=uv[:,1]-uv[:,0],uv[:,2]-uv[:,0]
    tex=np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])
    result=dict(triangles=len(f),collapsed=int((tex<=1e-14).sum()),outside=int(((uv< -1e-6)|(uv>1.000001)).any((1,2)).sum()))
    if texsize:
        valid=(area>1e-16)&(tex>1e-14)
        d=np.sqrt(np.prod(texsize)*tex[valid]/area[valid])
        if d.size:
            ix=d.argsort()
            w=np.cumsum(area[valid][ix])
            result.update(resolution=texsize,density=np.interp(np.array([.05,.50,.95])*w[-1],w,d[ix]).round(2).tolist())
    return result


def stl(path,v,f):
    p=(v[f]*1000).astype('<f4')
    n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    lengths=np.linalg.norm(n,axis=1)
    keep=lengths>0
    assert keep.sum() and keep.sum()<199998
    rec=np.zeros(keep.sum(),dtype=[('n','<f4',3),('p','<f4',(3,3)),('attr','<u2')])
    rec['n']=n[keep]/lengths[keep,None]
    rec['p']=p[keep]
    path.write_bytes(b'Inspection copy in millimetres'.ljust(80,b' ')+struct.pack('<I',len(rec))+rec.tobytes())


def pack(a):
    # Delta-code each channel before DEFLATE. The viewer reconstructs columns offline.
    arr=np.asarray(a,dtype='<i4').reshape(-1,a.shape[-1]).T
    delta=np.diff(arr,axis=1,prepend=np.int32(0)).astype('<i4')
    stream=delta.reshape(-1).view('u1').reshape(-1,4).T.tobytes()
    return base64.b64encode(zlib.compress(stream,5)).decode('ascii')


def build(job,i,scratch,folder):
    key=job['id']
    dest=folder/key
    dest.mkdir(exist_ok=True,parents=True)
    ref=job['keys']
    item={}
    if ref:
        path=Path(job['files'][i])
        v,f,n,uv,im,sha=glb(path)
        triuv=uv[f]
        dims=im.size
        item.update(file=ref[i],sha256=sha,audit=audit(path,i,sha))
        im.thumbnail((1024,1024) if job['primary'] else (512,512),Image.Resampling.LANCZOS)
        pixels=io.BytesIO()
        im.save(pixels,format='WEBP',quality=90,method=3)
    else:
        with np.load(scratch/'previews'/f'{key}-{i}.npz') as source:
            v,f,triuv,c=(source[a] for a in ('v','f','uv','c'))
            item['sourceTriangles']=int(source['source'])
        triuv=triuv.copy()
        triuv[:,:,1]=1-triuv[:,:,1]
        dims=None
    assert all(np.isfinite(x).all() for x in [v,triuv])
    assert len(f)>0 and f.min()>=0 and f.max()<len(v)
    item.update(measures(v,f,triuv,dims))
    if job['primary'] and i==0:stl(dest/'orbit.stl',v,f)
    side=1024 if job['primary'] else 512
    canvas=np.zeros((side,side),np.uint8)
    points=np.rint(triuv*(side-1)).astype(np.int32)
    cv2.polylines(canvas,points,True,221,1,cv2.LINE_AA)
    bitmap=np.minimum(canvas.astype(np.uint16)+23,255).astype(np.uint8)
    Image.fromarray(bitmap).save(dest/f'{i}-uv.webp',quality=84,method=2)
    lo=v.min(axis=0)
    span=np.maximum(v.max(axis=0)-lo,1e-8)
    pos=np.rint((v-lo)/span*65535).astype(np.int32)
    row=dict(id=key,level=i,lo=lo.tolist(),span=span.tolist(),vertices=len(v),faces=len(f),v=pack(pos),f=pack(f))
    if ref:
        row.update(norm=pack(np.rint(n*511)),uv=pack(np.rint(uv*65535)),
                   pixels=base64.b64encode(pixels.getvalue()).decode('ascii'))
    else:
        row.update(colour=pack(np.rint(np.clip(c,0,1)**(1/2.2)*255)))
    (dest/f'{i}.js').write_text('window.showGeometry('+json.dumps(row,separators=(',',':'))+');',encoding='utf8')
    return item


def main(manifest):
    jobs=json.loads(manifest.read_bytes())
    folder=Path('docs/inspect')
    folder.mkdir(exist_ok=True)
    data={}
    for job in jobs:
        key=job['id']
        data[key]=[build(job,i,manifest.parent,folder) for i in range(3)]
        print(key,data[key][0]['triangles'],flush=True)
    (folder/'index.js').write_text('window.inspections='+json.dumps(data,separators=(',',':'))+';',encoding='utf8')


if __name__=='__main__':
    main(Path(sys.argv[1]))
