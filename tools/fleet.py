"""Offline comparison of mixed, textured, rigid exports. No screen-space culling credit."""
import argparse, hashlib, json
from pathlib import Path
from playwright.sync_api import sync_playwright
from runtime_probe import studio, asset_data
from web_smoke import summary


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('destination',type=Path)
    p.add_argument('games',type=Path,nargs='+')
    p.add_argument('--browser',type=Path,required=True)
    p.add_argument('--deps',type=Path,required=True)
    p.add_argument('--seconds',type=int,default=30)
    args=p.parse_args()
    if len(args.games)!=10 or not 2<=args.seconds<=120:p.error('Expected 10 distinct props and 2–120 seconds')
    dest=args.destination
    dest.mkdir(parents=True,exist_ok=False)
    modules=args.deps/'node_modules'
    host='http://127.0.0.1'
    routes={'/':('text/html',b'<style>body{margin:0}canvas{display:block;width:100vw;height:100vh}</style><canvas></canvas><script src="/main.js"></script><script src="/load.js"></script>'),
            '/main.js':('text/javascript',(modules/'babylonjs/babylon.js').read_bytes()),
            '/load.js':('text/javascript',(modules/'babylonjs-loaders/babylon.glTFFileLoader.min.js').read_bytes()),
            '/studio.hdr':('image/vnd.radiance',studio())}

    def serve(route):
        url=route.request.url
        name=url.removeprefix(host)
        if url!=host+name or name not in routes:return route.abort()
        mime,data=routes[name]
        route.fulfill(content_type=mime,body=data)
    script=Path(__file__).with_suffix('.js').read_text(encoding='utf8')
    results=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=str(args.browser.resolve(strict=True)),
                                    headless=True,args=['--enable-gpu'],chromium_sandbox=True)
        for level in range(3):
            keys=[]
            for index,game in enumerate(args.games):
                raw=asset_data(game/f'LOD{level}.glb')
                keys.append(hashlib.sha256(raw).hexdigest())
                routes[f'/{index}.glb']=('model/gltf-binary',raw)
            if len(set(keys))!=10:raise ValueError('Repeated model')
            page=browser.new_page(viewport=dict(width=1280,height=720),device_scale_factor=1,service_workers='block')
            page.route('**/*',serve)
            errors=[]
            page.on('pageerror',lambda exc:errors.append(str(exc)))
            page.goto(host+'/')
            stats=page.evaluate('s => Promise.race([('+script+')(s),new Promise((_,r)=>setTimeout(()=>r(Error("Timeout")), (s+90)*1000))])',args.seconds)
            page.screenshot(path=str(dest/f'LOD{level}.png'))
            page.close()
            if errors or stats['minActive']<40 or sum(stats['frame_ms'])<args.seconds*1000-.01:
                raise RuntimeError(str(errors[:2])+' incomplete fleet')
            stats.update(browser=browser.version,level=level,sha256=keys,summary=summary(stats['frame_ms']))
            (dest/f'LOD{level}.json').write_text(json.dumps(stats),encoding='utf8')
            results.append({k:v for k,v in stats.items() if k!='frame_ms'})
            print(level,stats['summary'],flush=True)
        browser.close()
    (dest/'Summary.json').write_text(json.dumps(results,indent=2),encoding='utf8')


if __name__=='__main__':
    main()
