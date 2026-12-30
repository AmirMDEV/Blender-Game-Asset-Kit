/* Offline inspection. Only the selected model and LOD enter GPU memory. */
'use strict';
(function(){
const $=id=>document.getElementById(id);
const canvas=$('orbit'), atlas=$('uv'), stage=$('stage'), root='docs/inspect/';
const mode=()=>stage.dataset.mode;
let job, lod=0, version=0, active, gl, program, buffer, texture, total=0;
let yaw=.54, pitch=.33, zoom=1, panX=0, panY=0, magnify=1, spin=false, edges=false, frame=0;
const clamp=(x,a,b)=>Math.min(b,Math.max(a,x));
const vertex=`#version 300 es
layout(location=0) in vec3 position;
layout(location=1) in vec3 normal;
layout(location=2) in vec3 colour;
uniform mat3 rotation;
uniform vec2 scale;
out vec3 N;
out vec3 C;
out vec3 bary;
void main(){
  vec3 p=rotation*position;
  N=rotation*normal; C=colour;
  bary=vec3(gl_VertexID%3==0,gl_VertexID%3==1,gl_VertexID%3==2);
  gl_Position=vec4(p.xy*scale,-p.z*.46,1.);
}`;
const fragment=`#version 300 es
precision highp float;
in vec3 N;
in vec3 C;
in vec3 bary;
uniform sampler2D paint;
uniform bool textured;
uniform bool edges;
out vec4 outColour;
void main(){
  vec3 n=normalize(N);
  vec3 base=textured?texture(paint,C.xy).rgb:C;
  vec3 light=normalize(vec3(-.54,.78,.65));
  float key=max(0.,dot(n,light));
  float fill=max(0.,dot(n,normalize(vec3(.85,.42,.25))));
  float rim=pow(1.-abs(n.z),3.);
  float reflection=pow(max(0.,dot(n,normalize(light+vec3(0,0,1)))),36.);
  vec3 shaded=base*(.58+.49*key+.19*fill+.08*n.y)+vec3(.06,.07,.08)*rim+.105*reflection;
  if(edges){
    vec3 d=smoothstep(vec3(0.),fwidth(bary)*.82,bary);
    shaded=mix(vec3(.86),shaded*.52,min(d.x,min(d.y,d.z)));
  }
  outColour=vec4(shaded,1.);
}`;

function init(){
  gl=canvas.getContext('webgl2',{alpha:false,antialias:true});
  if(!gl)throw Error('3D needs WebGL 2. The UV map and still views are available.');
  const compile=(type,src)=>{
    const s=gl.createShader(type);gl.shaderSource(s,src);gl.compileShader(s);
    if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));
    gl.attachShader(program,s);gl.deleteShader(s);
  };
  program=gl.createProgram();
  compile(gl.VERTEX_SHADER,vertex);compile(gl.FRAGMENT_SHADER,fragment);gl.linkProgram(program);
  if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));
  gl.useProgram(program);
  buffer=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,buffer);
  for(let i=0;i<3;i++){
    gl.enableVertexAttribArray(i);
    gl.vertexAttribPointer(i,3,gl.FLOAT,false,36,i*12);
  }
  texture=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,texture);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
  gl.enable(gl.DEPTH_TEST);gl.clearColor(.145,.145,.145,1);
}

function render(){
  if(mode()==='uv'){
    const max=(magnify-1)*atlas.clientHeight/2;
    panX=clamp(panX,-max,max);panY=clamp(panY,-max,max);
    atlas.style.transform='translate('+panX+'px,'+panY+'px) scale('+magnify+')';
  }
  if(!gl||mode()!=='orbit')return;
  const px=Math.min(devicePixelRatio,2);
  const w=Math.max(1,Math.round(canvas.clientWidth*px)), h=Math.max(1,Math.round(canvas.clientHeight*px));
  if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h}
  gl.viewport(0,0,w,h);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
  if(!total)return;
  const c=Math.cos(yaw),s=Math.sin(yaw),a=Math.cos(pitch),b=Math.sin(pitch);
  const uniform=k=>gl.getUniformLocation(program,k);
  gl.uniformMatrix3fv(uniform('rotation'),false,[c,-s*b,s*a,s,c*b,-c*a,0,a,b]);
  gl.uniform2f(uniform('scale'),zoom*h/w,zoom);
  gl.uniform1i(uniform('edges'),edges);
  gl.drawArrays(gl.TRIANGLES,0,total);
}

async function unpack(code,count,cols){
  const b=Uint8Array.from(atob(code),c=>c.charCodeAt(0));
  const stream=new Blob([b]).stream().pipeThrough(new DecompressionStream('deflate'));
  const a=new Uint8Array(await new Response(stream).arrayBuffer());
  const length=count*cols,result=new Int32Array(length);
  if(a.length!==length*4)throw Error('Incomplete model data');
  for(let c=0;c<cols;c++){
    let sum=0;
    for(let i=0;i<count;i++){
      const t=c*count+i;
      sum+=a[t]|a[t+length]<<8|a[t+length*2]<<16|a[t+length*3]<<24;
      result[i*cols+c]=sum;
    }
  }
  return result;
}

function failed(e){
  $('caption').textContent=e.message||'Could not load 3D. Unzip the whole gallery first.';
  canvas.dataset.state='error';stop();
}
window.showGeometry=async d=>{
  if(job.id!==d.id||lod!==d.level||mode()!=='orbit')return;
  const token=version;
  const image=new Image();
  if(d.uv)image.src='data:image/webp;base64,'+d.pixels;
  try{
    const [v,f,n,uv,col]=await Promise.all([unpack(d.v,d.vertices,3),unpack(d.f,d.faces,3),
      d.norm&&unpack(d.norm,d.vertices,3),d.uv&&unpack(d.uv,d.vertices,2),
      d.colour&&unpack(d.colour,d.faces,3),d.uv&&image.decode()]);
    if(token!==version)return;
    if(!gl)init();
    const pos=new Float32Array(v.length), stride=new Float32Array(f.length*9);
    let radius=0;
    for(let i=0;i<v.length;i+=3){
      for(let k=0;k<3;k++)pos[i+k]=(v[i+k]/65535-.5)*d.span[k];
      radius=Math.max(radius,Math.hypot(pos[i],pos[i+1],pos[i+2]));
    }
    const gain=.94/Math.max(radius,1e-9);
    for(let j=0;j<f.length;j+=3){
      let nx,ny,nz;
      if(!n){
        const a=f[j]*3,b=f[j+1]*3,c=f[j+2]*3;
        const x=pos[b]-pos[a],y=pos[b+1]-pos[a+1],z=pos[b+2]-pos[a+2];
        const u=pos[c]-pos[a],v=pos[c+1]-pos[a+1],w=pos[c+2]-pos[a+2];
        nx=y*w-z*v;ny=z*u-x*w;nz=x*v-y*u;
        const size=Math.hypot(nx,ny,nz)||1;nx/=size;ny/=size;nz/=size;
      }
      for(let k=j;k<j+3;k++){
        const t=f[k]*3,h=k*9;
        for(let r=0;r<3;r++)stride[h+r]=pos[t+r]*gain;
        stride[h+3]=n?n[t]:nx;stride[h+4]=n?n[t+1]:ny;stride[h+5]=n?n[t+2]:nz;
        if(uv){
          stride[h+6]=uv[f[k]*2]/65535;stride[h+7]=uv[f[k]*2+1]/65535;
        }else for(let r=0;r<3;r++)stride[h+6+r]=col[j+r]/255;
      }
    }
    gl.bufferData(gl.ARRAY_BUFFER,stride,gl.STATIC_DRAW);
    if(uv)gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,gl.RGB,gl.UNSIGNED_BYTE,image);
    else gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,1,1,0,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array([255,255,255,255]));
    gl.generateMipmap(gl.TEXTURE_2D);
    gl.uniform1i(gl.getUniformLocation(program,'textured'),!!uv);
    total=f.length;render();
    canvas.dataset.state=d.id+'-'+d.level;
    $('caption').textContent='Drag to rotate. Scroll to zoom.';
  }catch(e){if(token===version)failed(e)}
};
function stop(){
  cancelAnimationFrame(frame);spin=false;$('spin').textContent='Spin';$('spin').setAttribute('aria-pressed','false');
}
function reset(){
  stop();pitch=.33;yaw=job.id==='sol-02'?-.48:.54;zoom=1;panX=panY=0;magnify=1;render();
}
$('spin').onclick=()=>{
  if(spin)return stop();
  spin=true;$('spin').textContent='Pause';$('spin').setAttribute('aria-pressed','true');
  let then=performance.now();
  function move(now){
    if(!spin)return;
    yaw+=(now-then)*.00055;then=now;render();frame=requestAnimationFrame(move);
  }
  frame=requestAnimationFrame(move);
};
$('edges').onclick=()=>{edges=!edges;$('edges').setAttribute('aria-pressed',String(edges));render()};
$('reset').onclick=reset;
function resize(factor){
  if(mode()==='uv')magnify=clamp(magnify*factor,1,8);
  else zoom=clamp(zoom*factor,.45,5);
  render();
}
$('less').onclick=()=>resize(.8);$('more').onclick=()=>resize(1.25);
function drag(x,y){
  if(mode()==='uv'){panX+=x;panY+=y}
  else {yaw-=x*.011;pitch=clamp(pitch+y*.011,-1.56,1.56)}
  render();
}
for(const el of [canvas,atlas]){
  let px,py;
  el.onpointerdown=e=>{stop();el.setPointerCapture(e.pointerId);px=e.clientX;py=e.clientY};
  el.onpointermove=e=>{
    if(!el.hasPointerCapture(e.pointerId))return;
    drag(e.clientX-px,e.clientY-py);px=e.clientX;py=e.clientY;
  };
  el.onwheel=e=>{e.preventDefault();resize(e.deltaY>0?.89:1.13)};
  el.ondblclick=reset;
  el.onkeydown=e=>{
    const d={ArrowLeft:[-18,0],ArrowRight:[18,0],ArrowUp:[0,-18],ArrowDown:[0,18]}[e.key];
    if(d){stop();drag(...d)}
    else if(e.key==='Home')reset();
    else if(e.key==='+'||e.key==='=')resize(1.25);
    else if(e.key==='-')resize(.8);
    else return;
    e.preventDefault();
  };
}
new ResizeObserver(render).observe(stage);
canvas.onwebglcontextlost=e=>{e.preventDefault();stop();gl=null;total=0};
canvas.onwebglcontextrestored=()=>window.inspectModel(job,false);
function metrics(r){
  const list=$('metrics');list.replaceChildren();
  function add(title,text){
    const k=document.createElement('dt'),v=document.createElement('dd');
    k.textContent=title;v.textContent=text;list.append(k,v);
  }
  const n=x=>Number(x).toLocaleString('en-GB',{maximumFractionDigits:2});
  const a=r.audit;
  $('origin').textContent=r.file?(a?'Game export · UV audit · '+a.verdict:'Game export · partial checks only'):'Gallery preview only · automatic UV unwrap. No game export.';
  add('Triangles',n(r.triangles));
  if(r.resolution)add('Texture',r.resolution.join(' × '));
  add('Texel density',r.density?n(r.density[1])+' px/m':'No texture');
  if(r.density)add('Middle 90% by area',n(r.density[0])+' – '+n(r.density[2])+' px/m');
  if(a?.target)add('Target',n(a.target)+' px/m ± '+n(100*a.tolerance)+'%');
  add('Collapsed UV faces',n(r.collapsed));add('Faces outside map',n(r.outside));
  if(a){
    add('UV islands',n(a.islands));add('Overlapping pairs',n(a.overlap));
    if(a.gutter!=null)add('Smallest gap',n(a.gutter)+' px · aim '+n(a.margin)+' px');
    add('Hard edges missing a UV cut',n(a.hard));
    add('Stretched faces',n(a.stretch));add('Thin triangles',n(a.thin));
    const names={normalBreakWithoutUVSeam:'Hard edge without UV cut',opposingNormals:'Reversed normals',uvOverlap:'Overlapping UVs',poorTriangles:'Thin triangles',noTexelCentre:'Islands missing pixel centres',coplanarIndexSplit:'Split vertices on flat faces',coplanarNormalBreak:'Shading breaks on flat faces',tangentAlignment:'Tangent alignment'};
    if(a.errors?.length)add('Failed',a.errors.map(s=>names[s]||s).join(', '));
    if(a.warnings.length)add('Review',a.warnings.map(s=>names[s]||s).join(', '));
  }else add('Overlap, gaps and hard edges','No verified report');
  if(lod && r.triangles>=window.inspections[job.id][lod-1].triangles)add('LOD warning','No triangle reduction');
}
window.inspectModel=(item,changed)=>{
  if(!item)return;
  job=item;const token=++version;
  if(active)active.remove();
  total=0;
  if(changed){canvas.dataset.state='idle';reset()}
  const orbit=mode()==='orbit',uv=mode()==='uv',data=window.inspections[job.id][lod];
  if(!orbit)stop();
  for(const button of document.querySelectorAll('[data-lod]'))button.setAttribute('aria-pressed',String((orbit||uv)&&+button.dataset.lod===lod));
  $('tools').hidden=!(orbit||uv);$('spin').hidden=$('edges').hidden=!orbit;
  $('glb').hidden=!data.file;
  if(data.file)$('glb').href=address('blob',data.file);
  $('info').textContent=orbit||uv?('LOD '+lod+' · '+data.triangles.toLocaleString('en-GB')+' triangles · '+(data.file?(uv?'Game UVs':'Game mesh · preview lighting'):'Preview only · auto unwrap')):'';
  $('qa').querySelector('summary').textContent='Mesh and UV checks · LOD '+lod;
  metrics(data);
  if(uv){
    atlas.src=root+job.id+'/'+lod+'-uv.webp';render();
    $('caption').textContent='UV layout · Zoom in and drag to inspect the seams.';
  }else if(orbit){
    render();canvas.dataset.state='loading';$('caption').textContent='Loading 3D…';
    active=document.createElement('script');
    active.src=root+job.id+'/'+lod+'.js';
    active.onerror=()=>{if(token===version)failed(new Error('Missing mesh. Unzip the full gallery.'))};
    document.head.append(active);
  }
};
for(const btn of document.querySelectorAll('[data-lod]'))btn.onclick=()=>{
  lod=+btn.dataset.lod;
  if(mode()!=='orbit'&&mode()!=='uv')document.querySelector('button[data-mode="orbit"]').click();
  else window.inspectModel(job,false);
};
})();
