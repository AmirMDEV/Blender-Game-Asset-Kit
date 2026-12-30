"""Offline Babylon.js/WebGL2 instancing smoke test on a single static, identity GLB mesh."""
import argparse
from pathlib import Path
import hashlib
import json
import math
import statistics
from playwright.sync_api import sync_playwright

JS = """
async ({count, seconds}) => {
  const B = BABYLON, canvas = document.querySelector("canvas");
  const engine = new B.Engine(canvas, true, {preserveDrawingBuffer:false, stencil:true});
  if (engine.webGLVersion !== 2) throw Error('WebGL 2 required');
  const scene = new B.Scene(engine);
  scene.useRightHandedSystem = true;
  scene.clearColor = new B.Color4(.07,.095,.135,1);
  const camera = new B.ArcRotateCamera('orbit', 1.12, 1.16, 2, B.Vector3.Zero(),scene);
  camera.minZ = .01;
  const sky = new B.HemisphericLight('sky',new B.Vector3(.2,1,.4),scene);
  sky.intensity = 1.25;
  const sun = new B.DirectionalLight('key',new B.Vector3(-.6,-1,-1),scene);
  sun.intensity = 2.8;
  const imported = await B.SceneLoader.ImportMeshAsync('', '/', 'fixture.glb', scene);
  const meshes = imported.meshes.filter(m=>m.getTotalVertices()>0);
  if(meshes.length!==1 || imported.skeletons.length || imported.animationGroups.length)
    throw Error('Expected a single rigid mesh');
  const mesh = meshes[0];
  const world = mesh.computeWorldMatrix(true);
  if(!world.equalsWithEpsilon(B.Matrix.Identity(),1e-5)) throw Error('Apply transforms on the export copy');
  const bb = mesh.getBoundingInfo().boundingBox;
  const dims = bb.extendSizeWorld.scale(2);
  const rows = Math.max(1,Math.round(Math.sqrt(count/1.7))), cols = Math.ceil(count/rows);
  const step = Math.max(dims.x,dims.y,dims.z)*1.26;
  const dist = Math.max(rows,cols/1.5)*step*1.44;
  const center = bb.centerWorld.clone();
  const instances=[mesh];
  for(let i=1;i<count;i++) instances.push(mesh.createInstance('copy'+i));
  for(let i=0;i<count;i++)
    instances[i].position.set((i%cols-(cols-1)/2)*step-center.x,
      ((rows-1)/2-Math.floor(i/cols))*step-center.y,-center.z);
  camera.radius=dist;
  camera.beta=1.45;
  camera.maxZ=dist*10;
  camera.minZ=dist/100;
  await scene.whenReadyAsync();
  const frames=[], start=performance.now();
  let last, first, minActive=Infinity, minIndices=Infinity;
  await new Promise((resolve,reject)=>{
    const timeout=setTimeout(()=>reject(Error('No complete visible run')),seconds*3000+15000);
    function draw(t){
      try{
        if(document.hidden || engine._gl.isContextLost()) throw Error('Lost visibility or GL context');
        camera.alpha = 1.29+.16*Math.sin((t-start)/1400);
        scene.render();
        if(t-start>=2000){
          minActive=Math.min(minActive,scene.getActiveMeshes().length);
          minIndices=Math.min(minIndices,scene.getActiveIndices());
          if(last!==undefined) frames.push(t-last);
          else first=t;
          last=t;
          if(t-first>=seconds*1000){clearTimeout(timeout);resolve();return}
        }
        requestAnimationFrame(draw);
      }catch(e){clearTimeout(timeout);reject(e)}
    }
    requestAnimationFrame(draw);
  });
  if(minActive<count || minIndices<mesh.getTotalIndices()*count) throw Error('Expected instances were culled or empty');
  return {engine:B.Engine.Version, gpu:engine.getGlInfo(), api:'WebGL2',
          resolution:[engine.getRenderWidth(),engine.getRenderHeight()],warmupSeconds:2,
          dimensionsXYZ:dims.asArray(),vertices:mesh.getTotalVertices(),triangles:mesh.getTotalIndices()/3,
          count,minActive,minIndices,frame_ms:frames};
}
"""

def summary(ms):
    if not ms or any(type(x) not in (float,int) or not math.isfinite(x) or x<=0 for x in ms):
        raise ValueError("Expected finite positive frame intervals in ms")
    ordered = sorted(ms)
    result = {f'p{p}_ms':round(ordered[math.ceil(len(ms)*p/100)-1],3) for p in (50,95,99)}
    result.update(mean_fps=round(1000/statistics.mean(ms),2),worst_ms=round(max(ms),3),
                  over_1_5_periods=sum(t>25 for t in ms),samples=len(ms))
    return result

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("file",type=Path)
    p.add_argument("--browser",required=True,type=Path)
    p.add_argument("--deps",required=True,type=Path,help="directory containing node_modules")
    p.add_argument("--out",required=True,type=Path)
    p.add_argument("--count",default=40,type=int)
    p.add_argument("--seconds",default=15,type=int)
    args=p.parse_args()
    if not (1<=args.count<=1024 and 2<=args.seconds<=600):
        p.error("count 1..1024, seconds 2..600")
    code = args.deps / "node_modules"
    data = args.file.read_bytes()
    if data[:4]!=b'glTF':
        p.error("Expected a self-contained GLB")
    assets = {"/":("text/html",b'<style>body{margin:0}</style><canvas width=1280 height=720></canvas><script src="/engine.js"></script><script src="/loader.js"></script>'),
              "/engine.js":("text/javascript",(code/"babylonjs/babylon.js").read_bytes()),
              "/loader.js":("text/javascript",(code/"babylonjs-loaders/babylon.glTFFileLoader.min.js").read_bytes()),
              "/fixture.glb":("model/gltf-binary",data)}
    host='http://127.0.0.1'
    def serve(route):
        key=route.request.url.removeprefix(host)
        if key not in assets or route.request.url!=host+key:
            return route.abort()
        mime,body=assets[key]
        route.fulfill(content_type=mime,body=body)
    args.out.mkdir(parents=True,exist_ok=False)
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=str(args.browser.resolve(strict=True)),headless=True,
                                   args=['--enable-gpu'],chromium_sandbox=True)
        page=browser.new_page(viewport={"width":1280,"height":720},service_workers="block")
        errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.route("**/*",serve)
        page.goto(host+'/')
        report=page.evaluate(JS,dict(count=args.count,seconds=args.seconds))
        page.screenshot(path=str(args.out/'instances.png'))
        report.update(browser=args.browser.name,version=browser.version,file=args.file.name,
                      sha256=hashlib.sha256(data).hexdigest(),scope="headless desktop requestAnimationFrame smoke only")
        browser.close()
    if errors:
        raise RuntimeError(errors)
    report["summary"]=summary(report['frame_ms'])
    (args.out/"capture.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    print(json.dumps({k:v for k,v in report.items() if k!='frame_ms'}))

if __name__=="__main__":
    main()
