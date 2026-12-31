"""Record the three README spins from the actual gallery at fixed orbit intervals."""
import os,base64,io,math
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image

def spin(browser, model):
    page=browser.new_page(viewport={'width':520,'height':920})
    page.add_init_script("""
      const get=HTMLCanvasElement.prototype.getContext;
      HTMLCanvasElement.prototype.getContext=function(type,options){
        if(type==='webgl2')return get.call(this,type,{...options,preserveDrawingBuffer:true});
        return get.call(this,type,options);
      };
    """)
    page.goto((Path.cwd()/'Gallery.html').as_uri()+'#'+model)
    page.add_style_tag(content='#stage{width:420px!important;height:384px!important}')
    page.click('[data-mode=orbit]')
    page.wait_for_function("id=>document.getElementById('orbit').dataset.state===id+'-0'",arg=model)
    page.evaluate("""()=>{
        window.requestAnimationFrame=fn=>{window.advance=fn;return 1};
        document.querySelector('#spin').click();
        window.start=performance.now();
    }""")
    frames=[]
    count=84
    for i in range(count):
        b64=page.evaluate("""t=>{
            window.advance(window.start+t);
            return document.getElementById('orbit').toDataURL().split(',')[1];
        }""",i*math.tau/count/.00055)
        frame=Image.open(io.BytesIO(base64.b64decode(b64))).convert('RGB')
        assert frame.size==(420,384)
        frames.append(frame)
    page.close()
    dest=Path('docs/inspect')/model/'spin.webp'
    frames[0].save(dest,format='WEBP',save_all=True,append_images=frames[1:],duration=84,loop=0,quality=85,method=4)
    with Image.open(dest) as im:
        assert im.n_frames==count
    print(model,dest.stat().st_size,flush=True)


if __name__=='__main__':
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.environ['RELAY_BROWSER'],headless=True)
        for name in ('relay-original','sol-02','morrow'):
            spin(browser,name)
        browser.close()
