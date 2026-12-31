"""After cover_mesh.py, capture static model headers from the gallery itself."""
import base64
import json
import os
import sys
from pathlib import Path
import cv2
import numpy as np
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def social(browser):
    page=browser.new_page(viewport={'width':1280,'height':640})
    page.goto((ROOT/'Gallery.html').as_uri())
    page.set_content("""<!doctype html><style>
      body{margin:0;background:#191919;color:white;display:flex;align-items:center;
        font-family:'Segoe UI',sans-serif}
      section{flex:1;padding-left:55px}
      h1{font-size:65px;line-height:1.09;letter-spacing:-2px;margin:59px 0 32px}
      p{font-size:32px;line-height:1.3;color:#ddd;margin:0}
      small,strong{font-size:26px;color:#eee}strong{display:block;margin-top:68px}
      img{width:724px;height:640px}
    </style><section><small>By Amir Mansaray</small>
      <h1>Blender<br>Game Asset Kit</h1>
      <p>From a prompt to a<br>game-ready prop.</p>
      <strong>followamir.com</strong></section>
      <img alt="Astra Relay wireframe, mesh, normals and final" src="docs/gallery/relay-original/cover.webp">""")
    page.locator('img').evaluate('i=>i.decode()')
    page.screenshot(path=ROOT/'docs/media/social.jpg',quality=94)
    page.close()


def layout():
    """Space the dividers by visible model area, including thin upright props."""
    result = {}
    previews = {}
    for path in sorted((ROOT/'docs/gallery').glob('*/normal.webp')):
        report = json.loads((path.parent/'header.json').read_bytes())
        if report['level']=='header':
            previews[path.parent.name]=report['triangles']
        pixels = cv2.imread(str(path))
        h,w = pixels.shape[:2]
        y,x = np.where(pixels.max(axis=2)>90)
        if not len(x):
            raise ValueError(path)
        a,b,c = np.percentile(x*100/w+23*(y/h-.5),[23,45,66])
        b = min(81,max(19,b))
        result[path.parent.name] = [round(float(t)*2)/2 for t in
             (max(12,min(a,b-7)), b, min(88,max(c,b+7)))]
    (ROOT/'docs/gallery/cuts.js').write_text('window.headerCuts='+json.dumps(result)+';\n'+
        'window.headerPreviews='+json.dumps(previews)+';\n',encoding='utf8')


def capture():
    layout()
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.getenv('RELAY_BROWSER'), headless=True)
        page = browser.new_page(viewport={'width': 1280, 'height': 960}, reduced_motion='reduce')
        page.goto((ROOT / 'Gallery.html').as_uri())
        page.add_style_tag(content='#stage {position:fixed;inset:0 auto auto 0;margin:0;z-index:100} #cuts span{display:none}')
        cdp = page.context.new_cdp_session(page)
        for model in page.evaluate('galleryData.map(row=>row.id)'):
            if len(sys.argv)>1 and model not in sys.argv[1:]:
                continue
            size = page.evaluate("""async key=>{
              choose(galleryData.find(row=>row.id===key),false);
              await Promise.all(['wire','grey','viewNormal','final'].map(id=>by(id).decode()));
              const w=by('final').naturalWidth,h=by('final').naturalHeight;
              stage.style.width=w+'px';stage.style.height=h+'px';
              return {width:w,height:h};
            }""",model)
            folder = ROOT/'docs/gallery'/model
            image = cdp.send('Page.captureScreenshot',dict(format='webp',quality=94,
                             clip=dict(x=0,y=0,scale=1,**size)))
            (folder/'cover.webp').write_bytes(base64.b64decode(image['data']))
            if model == 'relay-original':
                page.locator('#stage').screenshot(path=folder/'cover.png')
            print(model,flush=True)
        if len(sys.argv)==1 or 'relay-original' in sys.argv:
            social(browser)
        browser.close()


if __name__ == '__main__':
    capture()
