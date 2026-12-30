"""Render front-page wire pairs from the offline gallery. Use RELAY_BROWSER."""
import argparse
import base64
import io
import os
from itertools import groupby

import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

if __package__:
    from .frontpage import ROOT,read
else:
    from frontpage import ROOT,read


def records():
    stats=read('docs/inspect/index.js')
    baked=read('docs/inspect/optimized.js')
    for row in read('docs/gallery/data.js'):
        key=row['id']
        base=stats[key][0]
        if not row['primary'] or not base.get('hasNormal'):
            continue
        yield key,0,base['triangles']
        if key in baked and baked[key]['hasNormal']:
            yield key,3,baked[key]['triangles']


def pair(browser,key,level,triangles):
    page=browser.new_page(viewport={'width':1200,'height':1150})
    try:
        page.add_init_script("""
          const original=HTMLCanvasElement.prototype.getContext;
          HTMLCanvasElement.prototype.getContext=function(type,options){
            if(type==='webgl2')return original.call(this,type,{...options,preserveDrawingBuffer:true});
            return original.call(this,type,options);
          };
          const draw=WebGL2RenderingContext.prototype.drawArrays;
          WebGL2RenderingContext.prototype.drawArrays=function(type,start,count){
            if(this.canvas.id==='orbit')window.vertices=count;
            return draw.call(this,type,start,count);
          };
        """)
        page.goto((ROOT/'Gallery.html').as_uri()+'#'+key)
        page.add_style_tag(content='#stage{width:1000px!important;height:950px!important}')
        if level==3:
            page.locator('#optimized').evaluate('b=>b.click()')
        images=[]
        for state in ['Off','On']:
            page.locator('#wire'+state).evaluate('b=>b.click()')
            page.wait_for_function("id=>document.getElementById('orbit').dataset.state===id",arg=f'{key}-{level}')
            # Verify the actual GL draw. The two captures must differ only by the normal sampler.
            shot=page.evaluate("""yaw=>{
                window.setInspectionCamera(yaw,.33,1);
                const canvas=document.getElementById('orbit'),gl=canvas.getContext('webgl2');
                const program=gl.getParameter(gl.CURRENT_PROGRAM);
                const uniform=name=>gl.getUniform(program,gl.getUniformLocation(program,name));
                return {image:canvas.toDataURL().split(',')[1], vertices:window.vertices,
                        wire:uniform('edges'),normal:uniform('useNormal'),textured:uniform('textured'),
                        viewport:Array.from(gl.getParameter(gl.SCISSOR_BOX))};
            }""",-.48 if key=='sol-02' else .54)
            frame=Image.open(io.BytesIO(base64.b64decode(shot.pop('image')))).convert('RGB')
            if shot!=dict(vertices=triangles*3,wire=True,normal=state=='On',textured=True,
                          viewport=[0,0,*frame.size]):
                raise ValueError(f'{key}-{level} {state} unexpected draw {shot}')
            images.append(frame)
        return images
    finally:
        page.close()


def crop(images):
    # Share the crop across both levels, preserving alignment of the reduced model.
    before=np.asarray(images[0])
    mask=np.zeros(before.shape[:2],bool)
    for image in images:
        frame=np.asarray(image)
        mask|=np.any(frame!=frame[0,0],axis=2)
    y,x=np.nonzero(mask)
    h,w=mask.shape
    if not (len(x) and x.min()>0 and y.min()>0 and x.max()<w-1 and y.max()<h-1):
        raise ValueError('Empty or clipped model')
    return max(0,x.min()-24),max(0,y.min()-24),min(w,x.max()+25),min(h,y.max()+25)


def save(key,level,images,bounds):
    before,after=map(np.asarray,images)
    changed=np.any(before!=after,axis=2).sum()
    if not changed:
        raise ValueError(f'{key}-{level} identical frames. Inspect the normal texture.')
    # Match the gallery aspect ratio without resampling the thin lines.
    # Lossless encoding preserves subtle shading differences.
    for state,frame in zip(('off','on'),images):
        path=ROOT/'docs/inspect'/key/f'{level}-wire-{state}.webp'
        image=frame.crop(bounds)
        panel=Image.new('RGB',(1074,950),frame.getpixel((0,0)))
        panel.paste(image,((panel.width-image.width)//2,(panel.height-image.height)//2))
        panel.save(path,format='WEBP',lossless=True,method=2)
    print(key,level,changed,'changed pixels',flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('ids',nargs='*',help='Optional gallery IDs. Defaults to every eligible primary asset.')
    args=parser.parse_args()
    jobs=list(records())
    unknown=set(args.ids)-{key for key,_,_ in jobs}
    if unknown:
        parser.error('No paired normal preview for '+', '.join(sorted(unknown)))
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.environ['RELAY_BROWSER'],headless=True)
        try:
            for key,group in groupby(jobs,key=lambda job:job[0]):
                if not args.ids or key in args.ids:
                    frames={i:pair(browser,key,i,n) for _,i,n in group}
                    bounds=crop([im for images in frames.values() for im in images])
                    for i,images in frames.items():
                        save(key,i,images,bounds)
        finally:
            browser.close()


if __name__=='__main__':
    main()
