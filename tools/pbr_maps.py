"""Extract actual glTF channels, preserving handedness and linear data. All files stay local."""
from pathlib import Path
import base64,hashlib,json,io,sys
from PIL import Image
import numpy as np
if __package__:
    from .inspection import read_mesh,pack
else:
    from inspection import read_mesh,pack


def encoded(image,side):
    shrunk=image.copy()
    shrunk.thumbnail((side,side),Image.Resampling.BOX)
    stream=io.BytesIO()
    shrunk.save(stream,'WEBP',method=1,lossless=True)
    return base64.b64encode(stream.getvalue()).decode('ascii')


def preview(image,side,path):
    small=image.copy()
    small.thumbnail((side,side),Image.Resampling.BOX)
    small.save(path,'WEBP',quality=92,method=2)


def extract(src,folder,key,i,row,large):
    data,d,m,attr,view=read_mesh(src)
    if hashlib.sha256(data).hexdigest()!=row['sha256']:
        raise ValueError('Gallery hash mismatch '+key)
    material=d['materials'][m['material']]
    pbr=material['pbrMetallicRoughness']
    def texture(ref):
        assert ref.get('texCoord',0)==0
        image=d['images'][d['textures'][ref['index']]['source']]
        return Image.open(io.BytesIO(view(image['bufferView']))).convert('RGB')
    orm=texture(pbr['metallicRoughnessTexture'])
    ao=material.get('occlusionTexture')
    if ao and ao['index']!=pbr['metallicRoughnessTexture']['index']:
        orm=Image.merge('RGB',(texture(ao).getchannel(0),orm.getchannel(1),orm.getchannel(2)))
    side=([1024,512,256,1024] if large else [384,256,192])[i]
    thumb=512 if large and i in (0,3) else 256
    dest=folder/key
    dest.mkdir(parents=True,exist_ok=True)
    factor=[pbr.get('roughnessFactor',1.),pbr.get('metallicFactor',1.)]
    for channel,name,value in zip([1,2],['roughness','metallic'],factor):
        preview(orm.getchannel(channel).point(lambda x:x*value),thumb,dest/f'{i}-{name}.webp')
    ref=material.get('normalTexture')
    tangent=normal=emissive=None
    if ref:
        t=attr(m['attributes']['TANGENT'])
        assert np.all(np.isfinite(t)) and np.all(np.abs(t[:,3])==1)
        # Proper rotation from glTF Y up to Z up, preserving tangent.w.
        tangent=pack(np.rint(t[:,[0,2,1,3]]*[511,-511,511,511]))
        im=texture(ref)
        normal=encoded(im,side)
        preview(im,thumb,dest/f'{i}-normal.webp')
    if 'emissiveTexture' in material:
        assert material['emissiveFactor']==[1,1,1]
        emissive=encoded(texture(material['emissiveTexture']),side)
    payload=dict(id=key,level=i,orm=encoded(orm,side),normal=normal,tangent=tangent,
                 emissive=emissive,ao=bool(ao),factor=factor,scale=(ref or {}).get('scale',1.))
    (dest/f'{i}-pbr.js').write_text('window.showPBR('+json.dumps(payload,separators=(',',':'))+');',encoding='utf8')
    row['hasNormal']=bool(ref)


def main(root,diagnostics):
    folder=Path('docs/inspect')
    index=folder/'index.js'
    entries=json.loads(index.read_text('utf8').split('=',1)[1].strip().rstrip(';'))
    large={f.parent.name for f in folder.glob('*/orbit.stl')}
    def save():
        index.write_text('window.inspections='+json.dumps(entries,separators=(',',':'))+';',encoding='utf8')
    for key in sorted(entries,key=lambda k:(k not in ['relay-field','morrow','relay-03','sol-02','relay-01'],k not in large)):
        rows=entries[key]
        for i,row in enumerate(rows):
            if 'file' not in row:continue
            file=row['file']
            source=root/file if not file.startswith('Diagnostics/') else diagnostics/file[12:]
            extract(source,folder,key,i,row,key in large)
        if rows[0].get('file'):
            print(key,flush=True)
    save()


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]) if len(sys.argv)>2 else Path(sys.argv[1])/'Diagnostics')
