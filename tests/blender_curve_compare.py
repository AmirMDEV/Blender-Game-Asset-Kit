"""Matched target and close-up checks for tests/blender_curve_fixture.py only."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import struct
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from inspection import read_mesh
import pbr_compare as pbr


def flatten(path):
    """Change only the normal PNG. Keep the candidate's exact GLB mesh bytes."""
    _,doc,m,_,view=read_mesh(path)
    ref=doc['materials'][m['material']]['normalTexture']['index']
    slot=doc['images'][doc['textures'][ref]['source']]['bufferView']
    size=Image.open(io.BytesIO(view(slot))).size
    out=io.BytesIO()
    Image.new('RGB',size,(128,128,255)).save(out,format='PNG')
    raw=bytearray()
    for idx,b in enumerate(doc['bufferViews']):
        data=out.getvalue() if idx==slot else view(idx)
        raw.extend(bytes(-len(raw)%4))
        b.update(byteOffset=len(raw),byteLength=len(data))
        raw.extend(data)
    doc['buffers'][0]['byteLength']=len(raw)
    raw.extend(bytes(-len(raw)%4))
    desc=json.dumps(doc,separators=(',',':')).encode()
    desc+=b' '*(-len(desc)%4)
    return (struct.pack('<4sIII4s',b'glTF',2,28+len(desc)+len(raw),len(desc),b'JSON')
            +desc+struct.pack('<I4s',len(raw),b'BIN\0')+raw)


def cameras(macro,span):
    def shot(title,eye,grazing=False):
        return dict(name=title,eye=eye,height=pbr.SIZE,kind='macro' if macro else 'whole',
                    center=[.024,0,0] if macro else [0,0,0],
                    width=.028 if macro else span*pbr.SIZE/180,
                    key=[-.98,-.16,-.14] if grazing else [.74,-1,-.91],
                    intensity=4.6 if grazing else 3.1)
    if macro:
        return [shot('Outer section',[0,0,1]),shot('Grazing light',[.86,.22,1],True)]
    return [shot('Front',[0,0,1]),shot('Three-quarter',[.62,.35,1]),shot('Rear',[0,0,-1])]


def sheet(frames,rows,macro):
    side=480 if macro else pbr.SIZE
    image=Image.new('RGB',(3*side+32,48+(side+36)*len(rows)),'#17191b')
    draw=ImageDraw.Draw(image)
    font=ImageFont.load_default(16)
    for col,title in enumerate(('Original','Baked','Reduced, normals flat')):
        x=8+col*(side+8)
        draw.text((x,10),title,'white',font)
        for i,row in enumerate(rows):
            y=40+i*(side+36)
            if col==0:
                m=row['original_vs_optimized']
                text=f"{row['camera']['name']}    SSIM {m['ssim']:.5f}    Silhouette IoU {m['silhouette_iou']:.5f}"
                draw.text((x,y),text,'#ddd',font)
            src=Image.fromarray(frames[('original','optimized','flat')[col]][i])
            panel=Image.new('RGB',src.size,'#424c58')
            panel.paste(src,mask=src.getchannel('A'))
            image.paste(panel.resize((side,side),Image.Resampling.LANCZOS),(x,y+26))
    return image


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('delivery',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--browser',type=Path,default=os.getenv('RELAY_BROWSER'))
    parser.add_argument('--deps',type=Path,default=os.getenv('RELAY_DEPS','.'))
    args=parser.parse_args()
    if not args.browser or args.output.exists():parser.error('Use a browser and a fresh destination')
    game=args.delivery/'Game'
    near,mid=game/'LOD0.glb',game/'LOD1.glb'
    files=dict(original=near.read_bytes(),optimized=mid.read_bytes(),flat=flatten(mid))
    hashes={k:hashlib.sha256(v).hexdigest() for k,v in files.items()}
    levels=json.loads((args.delivery/'Delivery.json').read_bytes())['levels']
    if [levels[i]['sha256'] for i in (0,1)]!=[hashes['original'],hashes['optimized']]:
        raise ValueError('Stale delivery')
    control=pbr.validate_control(files['optimized'],files['flat'])
    _,_,mesh,attr,_=read_mesh(near)
    span=float(np.ptp(attr(mesh['attributes']['POSITION']),axis=0).max())
    args.output.mkdir(parents=True)
    passed=True
    for label,size in [('target',224),('macro',1024)]:
        pbr.SIZE=size
        views=cameras(label=='macro',span)
        frames,record=pbr.render(args,dict(files,repeat=files['original']),views)
        calibration=frames.pop('repeat')
        if not all(np.array_equal(a,b) for a,b in zip(calibration,frames['original'],strict=True)):
            raise ValueError('Renderer calibration failed')
        rows=pbr.compare(frames,views)
        record.update(control=control,sha256=hashes,limits=pbr.LIMITS,calibrated=True,
                      width=size,views=rows,passed=all(r['passed'] for r in rows))
        passed &= record['passed']
        (args.output/(label+'.json')).write_text(json.dumps(record,indent=2,allow_nan=False))
        sheet(frames,rows,label=='macro').save(args.output/(label+'.webp'),lossless=True)
        for row in rows:
            print(row['camera']['name'],row['passed'],row['original_vs_optimized'],
                  'flat SSIM',row['original_vs_flat']['ssim'])
    return 0 if passed else 1


if __name__=='__main__':
    raise SystemExit(main())
