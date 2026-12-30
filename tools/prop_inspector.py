"""Offline UV inspector for surface_audit reports generated with --include-faces."""
import argparse, json, html
from pathlib import Path
from surface_audit import load

PAGE="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Surface inspection</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#13191c;color:#f4f3ee;font:16px/1.45 system-ui}
main{margin:0 auto;padding:3vw;max-width:1360px;display:grid;gap:3vw;grid-template-columns:minmax(245px,1fr) minmax(0,2.5fr)}
section{align-self:start}h1{font-size:26px;letter-spacing:-.7px;margin:1em 0 .1em}h2{font-size:17px}
p,output{color:#adc1c6}small{color:#86e2cd;letter-spacing:2px}
button{background:#223037;border:0;border-radius:6px;padding:12px;color:#f3f3f3;font:inherit;cursor:pointer;margin:0 5px 6px 0}
[aria-pressed=true]{background:#99ead6;color:#102522}canvas{width:100%;background:#0b0f12;border:1px solid #374147}
dt{font-size:13px;color:#adc1c6}dd{font-size:22px;margin:0 0 .7em;font-variant-numeric:tabular-nums}
@media(max-width:760px){main{display:flex;flex-direction:column}dl{display:grid;grid-template-columns:1fr 1fr}section{width:100%}}
</style><main><section><small>UV0 / EXPORTED MESH</small><h1>Surface inspection</h1>
<p id="title"></p><nav id="nav"></nav><dl id="stats"></dl>
<h2>Triangle quality</h2><p>Amber marks long, thin triangles with a shape score below 0.1. Red marks density or stretch outside tolerance. Other triangles are teal.</p>
<output id="info">Select a face for its measurements.</output></section>
<canvas width="2048" height="2048" aria-label="Texture coordinates and triangle quality"></canvas></main>
<script>
const levels=DATA,el=id=>document.getElementById(id),canvas=document.querySelector('canvas'),ctx=canvas.getContext('2d');
let active=0,paths=[];
function show(i){
 active=i;const d=levels[i];el('title').textContent=d.name;
 document.querySelectorAll('button').forEach((b,j)=>b.setAttribute('aria-pressed',String(i===j)));
 el('info').textContent='Select a face for its measurements.';
 el('stats').innerHTML=Object.entries(d.stats).map(([k,v])=>'<div><dt>'+k+'</dt><dd>'+v+'</dd></div>').join('');
 ctx.clearRect(0,0,2048,2048);ctx.lineWidth=1.25;ctx.strokeStyle='#0f242a';
 paths=d.faces.map(([xy,p,s,q,fail])=>{
  let t=new Path2D();for(let j=0;j<6;j+=2)t.lineTo(xy[j]*2048,xy[j+1]*2048);t.closePath();
  ctx.fillStyle=fail?'#fd5e59':q<.1?'#ffae52':'#62cabb';ctx.fill(t);ctx.stroke(t);return t;
 });
}
levels.forEach((d,i)=>{let b=document.createElement('button');b.textContent='LOD '+i;b.onclick=()=>show(i);el('nav').append(b)});
canvas.addEventListener('click',e=>{
 const r=canvas.getBoundingClientRect(),k=paths.findIndex(t=>ctx.isPointInPath(t,(e.clientX-r.x)*2048/r.width,(e.clientY-r.y)*2048/r.height));
 if(k<0)return;const [xy,d,s,q]=levels[active].faces[k];show(active);ctx.fillStyle='#fff';ctx.fill(paths[k]);
 el('info').textContent='Face '+k+' · '+d.toFixed(4)+' px/m · stretch '+s.toFixed(6)+' · quality '+q.toFixed(3);
});show(0)
</script></html>"""
def build(root):
    levels=[]
    for i in range(3):
        r=json.loads((root/f'QA/LOD{i}.json').read_text())
        _,uv,_,_,tri,_,digest=load(root/'Game'/r['file'])
        if r['sha256']!=digest:raise ValueError('Stale UV report')
        f=r['faces'];target=r['density']['targetPxPerMetre'];density=r['density']['pxPerMetre']
        data=[]
        for j,t in enumerate(tri):
            d=f['pxPerMetre'][j];s=f['stretch'][j]
            if d is None or s is None:raise ValueError('Invalid face')
            fail=abs(d/target-1)>r['thresholds']['density_tolerance'] or s>r['thresholds']['max_stretch']
            data.append([uv[t].astype(float).round(7).ravel().tolist(),d,s,f['quality'][j],fail])
        levels.append(dict(name=r['file'],faces=data,stats={
            'Triangles':len(tri),'Base colour in px/m':f"{density['min']:.2f} – {density['max']:.2f}",
            'Max stretch':r['stretch']['ratio']['max'],'Overlapping pairs':r['uv']['overlap']['positiveAreaPairs'],
            'Hard breaks without UV seam':r['topology']['hardWithoutUVSplit'],
            'UV islands':r['uv']['islands'],'Thin triangles':r['triangles']['belowQuality']}))
    out=root/'QA/Surface.html'
    with out.open('x',encoding='utf-8') as f:f.write(PAGE.replace('DATA',json.dumps(levels,separators=(',',':')).replace('<',r'\u003c')))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('root',type=Path)
    build(p.parse_args().root)
