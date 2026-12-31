/* Offline inspection. The GPU holds only the displayed mesh or comparison pair. */
'use strict';
(function(){
const $=id=>document.getElementById(id);
const canvas=$('orbit'), atlas=$('uv'), stage=$('stage'), split=$('split'), root='docs/inspect/';
const mode=()=>stage.dataset.mode;
const clamp=(x,a,b)=>Math.min(b,Math.max(a,x));
const pressed=(el,on)=>el.setAttribute('aria-pressed',String(on));
const meshes=new Map();
let job, lod=0, version=0, gl, program, uniforms, active=[], comparing=false, wireSplit=false, cut=50;
let yaw=.54, pitch=.33, zoom=1, panX=0, panY=0, magnify=1, spin=false, edges=false, normals=true, frame=0;
let map='uv';
const vertex=`#version 300 es
layout(location=0) in vec3 position;
layout(location=1) in vec3 normal;
layout(location=2) in vec3 colour;
layout(location=3) in vec4 tangent;
uniform mat3 rotation;
uniform vec3 centre;
uniform float gain;
uniform vec2 scale;
out vec3 N, C, P, bary;
out vec4 T;
void main(){
  P=rotation*((position-centre)*gain);
  N=rotation*normal;
  T=vec4(rotation*tangent.xyz,tangent.w);
  C=colour;
  bary=vec3(gl_VertexID%3==0,gl_VertexID%3==1,gl_VertexID%3==2);
  gl_Position=vec4(P.xy*scale,-P.z*.46,1.-P.z/5.);
}`;
const fragment=`#version 300 es
precision highp float;
in vec3 N, C, P, bary;
in vec4 T;
uniform sampler2D paint, orm, normalMap, emission;
uniform bool textured, edges, useNormal, useAO;
uniform float normalScale;
uniform vec2 factors;
out vec4 outColour;
const float PI=3.14159265;
vec3 fresnel(vec3 f0,float cosine){
  return f0+(1.-f0)*pow(1.-clamp(cosine,0.,1.),5.);
}

// Cook-Torrance BRDF with GGX distribution and height-correlated Smith visibility.
vec3 direct(vec3 n,vec3 v,vec3 l,vec3 f0,vec3 diffuse,float rough){
  vec3 h=normalize(v+l);
  float nl=max(dot(n,l),0.),nv=max(dot(n,v),.001),nh=max(dot(n,h),0.);
  float a2=rough*rough*rough*rough;
  float d=nh*nh*(a2-1.)+1.;
  float D=a2/(PI*d*d);
  float visibility=.5/max(nl*sqrt(nv*nv*(1.-a2)+a2)+nv*sqrt(nl*nl*(1.-a2)+a2),.0001);
  vec3 F=fresnel(f0,dot(v,h));
  return ((1.-F)*diffuse/PI+F*D*visibility)*nl;
}

// An analytic studio environment. Broaden the reflected panels with roughness
// while reducing their peak radiance in proportion to the enlarged footprint.
float panel(vec3 ray,vec3 axis,vec2 size,float blur){
  vec3 right=normalize(cross(vec3(0,1,0),axis));
  float facing=dot(ray,axis);
  vec2 uv=abs(vec2(dot(ray,right),dot(ray,cross(axis,right))))/max(.001,facing);
  vec2 extent=sqrt(size*size+blur*blur);
  vec2 box=1.-smoothstep(extent-blur,extent+blur,uv);
  return box.x*box.y*size.x*size.y/(extent.x*extent.y)*smoothstep(0.,.3,facing);
}
vec3 studio(vec3 r,float rough){
  float blur=.015+rough*rough*1.7;
  vec3 wall=mix(vec3(.12,.11,.10),vec3(.52,.57,.65),smoothstep(-.25,.9,r.y));
  wall*=1.-.72*exp(-abs(r.y+.12)/(.07+blur));
  wall+=vec3(6.8,6.5,6.)*panel(r,normalize(vec3(-.85,.75,.6)),vec2(.52,.32),blur);
  wall+=vec3(4.2,4.6,5.2)*panel(r,normalize(vec3(.88,.22,-.54)),vec2(.14,.92),blur);
  wall+=vec3(3.7)*panel(r,normalize(vec3(.1,1.,-.7)),vec2(.98,.24),blur);
  wall+=vec3(1.4)*panel(r,normalize(vec3(-.65,-.09,-1.)),vec2(.23,.78),blur);
  return wall;
}
vec3 material(vec3 n){
  vec3 v=normalize(vec3(0.,0.,5.)-P);
  if(useNormal){
    vec3 t=T.xyz-n*dot(n,T.xyz);
    vec3 detail=texture(normalMap,C.xy).xyz*2.-1.;
    if(dot(t,t)>.0001){
      t=normalize(t);
      vec3 b=cross(n,t)*sign(T.w);
      n=normalize(mat3(t,b,n)*vec3(detail.xy*normalScale,detail.z));
    }
  }
  vec3 base=texture(paint,C.xy).rgb;
  vec3 packedMap=texture(orm,C.xy).rgb;
  float ao=useAO?packedMap.r:1.;
  float rough=clamp(packedMap.g*factors.x,.065,1.);
  float metal=clamp(packedMap.b*factors.y,0.,1.);
  vec3 f0=mix(vec3(.04),base,metal);
  vec3 diffuse=base*(1.-metal);
  vec3 lit=vec3(2.8,2.65,2.45)*direct(n,v,normalize(vec3(-.62,.81,.67)),f0,diffuse,rough);
  lit+=vec3(.64,.74,.89)*direct(n,v,normalize(vec3(.9,.23,.54)),f0,diffuse,rough);
  lit+=vec3(1.55,1.62,1.75)*direct(n,v,normalize(vec3(.32,.65,-.94)),f0,diffuse,rough);
  float grazing=pow(1.-clamp(dot(n,v),0.,1.),5.);
  vec3 F=mix(f0,max(vec3(1.-rough),f0),grazing);
  vec3 irradiance=mix(vec3(.20,.19,.18),vec3(.61,.66,.74),.5+.5*n.y);
  vec3 reflected=studio(reflect(-v,n),rough);
  lit+=ao*((1.-F)*diffuse*irradiance+F*reflected*(1.-.42*rough));
  lit+=texture(emission,C.xy).rgb;
  // A soft shoulder keeps bright metal highlights visible above diffuse white.
  float peak=max(lit.r,max(lit.g,lit.b));
  if(peak>.55)lit*=(1.-.45*.45/(peak-.1))/peak;
  return mix(12.92*lit,1.055*pow(lit,vec3(1./2.4))-.055,step(vec3(.0031308),lit));
}
void main(){
  vec3 n=normalize(N);
  vec3 shaded;
  if(textured)shaded=material(n);
  else{
    float key=max(0.,dot(n,normalize(vec3(-.54,.78,.65))));
    float fill=max(0.,dot(n,normalize(vec3(.85,.42,.25))));
    shaded=C*(.58+.49*key+.19*fill+.08*n.y);
  }
  if(edges){
    vec3 d=smoothstep(vec3(0.),fwidth(bary)*.74,bary);
    float line=1.-min(d.x,min(d.y,d.z));
    shaded=mix(shaded*.91,vec3(.94),line*.62);
  }
  outColour=vec4(shaded,1.);
}`;

function init(){
  gl=canvas.getContext('webgl2',{alpha:false,antialias:true});
  if(!gl)throw Error('3D needs WebGL 2. Maps and still views are available.');
  const compile=(type,src)=>{
    const s=gl.createShader(type);gl.shaderSource(s,src);gl.compileShader(s);
    if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));
    gl.attachShader(program,s);gl.deleteShader(s);
  };
  program=gl.createProgram();
  compile(gl.VERTEX_SHADER,vertex);compile(gl.FRAGMENT_SHADER,fragment);gl.linkProgram(program);
  if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));
  gl.useProgram(program);
  uniforms={};
  for(let i=0;i<gl.getProgramParameter(program,gl.ACTIVE_UNIFORMS);i++){
    const name=gl.getActiveUniform(program,i).name;
    uniforms[name]=gl.getUniformLocation(program,name);
  }
  ['paint','orm','normalMap','emission'].forEach((name,unit)=>gl.uniform1i(uniforms[name],unit));
  gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL,gl.NONE);
  gl.enable(gl.DEPTH_TEST);gl.clearColor(.145,.145,.145,1);
}

function render(){
  const percent=Math.round((mode()==='uv'?magnify:zoom)*100)+'%';
  if($('zoom').value!==percent)$('zoom').value=percent;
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
  if(!active.length)return;
  const c=Math.cos(yaw),s=Math.sin(yaw),a=Math.cos(pitch),b=Math.sin(pitch);
  const u=uniforms, reference=active[0];
  gl.uniformMatrix3fv(u.rotation,false,[c,-s*b,s*a,s,c*b,-c*a,0,a,b]);
  gl.uniform2f(u.scale,zoom*h/w,zoom);
  gl.uniform1i(u.edges,edges);
  gl.uniform3fv(u.centre,reference.centre);
  gl.uniform1f(u.gain,reference.gain);
  // Reuse a single VAO and material on both sides for normal-map comparisons.
  const pair=wireSplit||active.length===2;
  const x=pair?Math.round(w*cut/100):w;
  gl.enable(gl.SCISSOR_TEST);
  for(let i=0;i<(pair?2:1);i++){
    const m=wireSplit?reference:active[i];
    if(pair&&(i?x===w:x===0))continue;
    gl.scissor(i?x:0,0,i?w-x:x,h);
    gl.bindVertexArray(m.vao);
    m.textures.forEach((tex,j)=>{
      gl.activeTexture(gl.TEXTURE0+j);gl.bindTexture(gl.TEXTURE_2D,tex);
    });
    gl.uniform1i(u.textured,m.textured);
    gl.uniform1i(u.useNormal,(wireSplit?i===1:normals)&&m.hasNormal);
    gl.uniform1i(u.useAO,m.ao);
    gl.uniform1f(u.normalScale,m.scale);
    gl.uniform2fv(u.factors,m.factor);
    gl.drawArrays(gl.TRIANGLES,0,m.total);
  }
  gl.disable(gl.SCISSOR_TEST);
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

// A classic script may load a sibling file from file://. Associate responses
// with their requesting script so rapid model or level changes cannot mix data.
window.showGeometry=window.showPBR=data=>{document.currentScript.payload=data};
function read(key,level,suffix){
  return new Promise((resolve,reject)=>{
    const script=document.createElement('script');
    script.src=root+key+'/'+level+suffix+'.js';
    script.onload=script.onerror=()=>{
      const data=script.payload;
      script.remove();
      if(data?.id===key&&data.level===level)resolve(data);
      else reject(Error('Missing '+(suffix?'material':'mesh')+'. Unzip the full gallery.'));
    };
    document.head.append(script);
  });
}
async function image(src){
  if(!src)return null;
  const img=new Image();img.src='data:image/webp;base64,'+src;
  await img.decode();
  return img;
}
function texture(img,srgb){
  const tex=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,tex);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
  if(img)gl.texImage2D(gl.TEXTURE_2D,0,srgb?gl.SRGB8_ALPHA8:gl.RGBA8,gl.RGBA,gl.UNSIGNED_BYTE,img);
  else gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,1,1,0,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array(4));
  gl.generateMipmap(gl.TEXTURE_2D);
  return tex;
}
function dropUnused(keys){
  for(const [key,m] of meshes){
    if(keys.includes(key))continue;
    gl.deleteVertexArray(m.vao);gl.deleteBuffer(m.buffer);
    for(const tex of m.textures)gl.deleteTexture(tex);
    meshes.delete(key);
  }
}
async function load(key,level,game,token){
  const id=key+'-'+level;
  if(meshes.has(id))return meshes.get(id);
  const [d,p]=await Promise.all([read(key,level,''),game?read(key,level,'-pbr'):{}]);
  if(token!==version)return;
  const [v,f,n,uv,col,t,base,orm,normal,emission]=await Promise.all([
    unpack(d.v,d.vertices,3),unpack(d.f,d.faces,3),d.norm&&unpack(d.norm,d.vertices,3),
    d.uv&&unpack(d.uv,d.vertices,2),d.colour&&unpack(d.colour,d.faces,3),
    p.tangent&&unpack(p.tangent,d.vertices,4),image(d.pixels),image(p.orm),image(p.normal),image(p.emissive)
  ]);
  if(token!==version)return;
  const centre=d.lo.map((x,i)=>x+.5*d.span[i]);
  const pos=new Float32Array(v.length), stride=new Float32Array(f.length*13);
  let radius=0;
  for(let i=0;i<v.length;i+=3){
    for(let k=0;k<3;k++)pos[i+k]=d.lo[k]+v[i+k]/65535*d.span[k];
    radius=Math.max(radius,Math.hypot(pos[i]-centre[0],pos[i+1]-centre[1],pos[i+2]-centre[2]));
  }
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
      const src=f[k]*3,h=k*13;
      for(let r=0;r<3;r++)stride[h+r]=pos[src+r];
      stride[h+3]=n?n[src]:nx;stride[h+4]=n?n[src+1]:ny;stride[h+5]=n?n[src+2]:nz;
      if(uv){
        stride[h+6]=uv[f[k]*2]/65535;stride[h+7]=uv[f[k]*2+1]/65535;
        if(t)for(let r=0;r<4;r++)stride[h+9+r]=t[f[k]*4+r]/511;
      }else for(let r=0;r<3;r++)stride[h+6+r]=col[j+r]/255;
    }
  }
  const vao=gl.createVertexArray(),buffer=gl.createBuffer();
  gl.bindVertexArray(vao);gl.bindBuffer(gl.ARRAY_BUFFER,buffer);
  gl.bufferData(gl.ARRAY_BUFFER,stride,gl.STATIC_DRAW);
  for(let i=0;i<4;i++){
    gl.enableVertexAttribArray(i);
    gl.vertexAttribPointer(i,i===3?4:3,gl.FLOAT,false,52,i*12);
  }
  const textures=[texture(base,true),texture(orm,false),texture(normal,false),texture(emission,true)];
  const mesh={vao,buffer,textures,total:f.length,centre,gain:.97/Math.max(radius,1e-9),
    textured:!!uv,hasNormal:!!(normal&&t),ao:!!p.ao,scale:p.scale??1,factor:p.factor||[1,1]};
  meshes.set(id,mesh);
  return mesh;
}
function failed(e){
  $('caption').textContent=e.message||'Could not load 3D. Unzip the whole gallery first.';
  split.hidden=$('sides').hidden=true;
  canvas.dataset.state='error';stop();
}
function setSplit(value){
  cut=clamp(Math.round(value),0,100);
  split.setAttribute('aria-valuenow',cut);
  split.setAttribute('aria-valuetext',cut+'% '+$('before').textContent+', '+(100-cut)+'% '+$('after').textContent);
  split.style.setProperty('--split',cut+'%');
  const x=stage.clientWidth*cut/100;
  split.style.setProperty('--line-x',(x-clamp(x,22,stage.clientWidth-22)+22)+'px');
  render();
}
split.onpointerdown=e=>{split.setPointerCapture(e.pointerId);e.preventDefault()};
split.onpointermove=e=>{
  if(!split.hasPointerCapture(e.pointerId))return;
  const r=stage.getBoundingClientRect();setSplit((e.clientX-r.left)/r.width*100);
};
split.onkeydown=e=>{
  const target={ArrowLeft:cut-2,ArrowRight:cut+2,ArrowUp:cut+2,ArrowDown:cut-2,Home:0,End:100}[e.key];
  if(target!==undefined){e.preventDefault();setSplit(target)}
};
function stop(){
  cancelAnimationFrame(frame);spin=false;$('spin').textContent='Spin';$('spin').setAttribute('aria-pressed','false');
}
window.setInspectionCamera=(azimuth,elevation,distance=1)=>{
  stop();yaw=azimuth;pitch=clamp(elevation,-1.56,1.56);zoom=clamp(distance,.45,5);render();
};
function reset(){
  panX=panY=0;magnify=1;
  if(mode()==='orbit'&&(comparing||wireSplit))setSplit(50);
  window.setInspectionCamera(job.id==='sol-02'?-.48:.54,.33);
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
$('edges').onclick=()=>{edges=!edges;wireSplit=false;displayMode('orbit')};
$('normals').onclick=()=>{normals=!normals;pressed($('normals'),normals);render()};
function wireView(view){
  stop();
  comparing=false;edges=true;wireSplit=view==='split';normals=view!=='off';cut=50;
  displayMode('orbit');
}
$('wireOff').onclick=()=>wireView('off');
$('wireOn').onclick=()=>wireView('on');
$('wireSplit').onclick=()=>wireView('split');
function revealStage(){
  // Keep the result in sight on short screens when tools wrap below the viewer.
  const box=stage.getBoundingClientRect();
  if(box.bottom<box.height/2||box.top>innerHeight-box.height/2)stage.scrollIntoView({block:'nearest'});
}
$('reset').onclick=()=>{reset();revealStage()};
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
new ResizeObserver(()=>setSplit(cut)).observe(stage);
canvas.addEventListener('webglcontextlost',e=>{
  e.preventDefault();++version;gl=null;meshes.clear();active=[];
  if(mode()==='orbit')failed(Error('3D paused. Waiting for WebGL to restart.'));
});
canvas.addEventListener('webglcontextrestored',()=>window.inspectModel(job,false));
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
  if(lod>0 && lod<3 && r.triangles>=window.inspections[job.id][lod-1].triangles)add('LOD warning','No triangle reduction');
}
const record=level=>level===3?window.optimized?.[job.id]:window.inspections[job.id][level];
const label=level=>level===3?'Optimised LOD 0':'LOD '+level;
const count=n=>n.toLocaleString('en-GB');
const titles={uv:'UV layout',normal:'Normal',metallic:'Metallic',roughness:'Roughness'};
const mapButtons=[...document.querySelectorAll('#maps button')];
function showWireGrid(allowed){
  const grid=$('wireGrid');
  grid.hidden=!(allowed&&job.primary&&record(0).hasNormal);
  if(grid.hidden)return;
  if(grid.dataset.job!==job.id){
    grid.replaceChildren();
    grid.dataset.job=job.id;
    const pair=!!record(3)?.hasNormal;
    grid.classList.toggle('pair',pair);
    for(const level of pair?[3,0]:[0]){
      const mesh=level===3?'Optimised':pair?'Original':'LOD 0';
      const group=document.createElement('div'),title=document.createElement('p');
      title.id='wireTitle'+level;
      title.textContent=mesh+' · '+count(record(level).triangles)+' triangles';
      group.setAttribute('role','group');group.setAttribute('aria-labelledby',title.id);
      group.append(title);grid.append(group);
      for(const state of ['off','on']){
        const btn=document.createElement('button'),img=new Image();
        btn.dataset.level=level;btn.dataset.normal=state;
        img.alt='';img.dataset.uiMeaning='media';
        img.src=root+job.id+'/'+level+'-wire-'+state+'.webp';
        btn.append(img,'Normal map '+state);
        btn.title=title.textContent+' · Normal map '+state;
        btn.onclick=()=>{lod=level;wireView(state);stage.scrollIntoView({block:'nearest'})};
        group.append(btn);
      }
    }
  }
  for(const btn of grid.querySelectorAll('button'))pressed(btn,mode()==='orbit'&&!comparing&&!wireSplit&&
    +btn.dataset.level===lod&&(btn.dataset.normal==='on')===normals);
}
function showMaps(data,uv){
  const path=root+job.id+'/'+lod+'-';
  if(!data.file||(map==='normal'&&!data.hasNormal))map='uv';
  $('maps').hidden=!data.file;
  if(data.file){
    $('unmapped').hidden=!!data.hasNormal;
    for(const btn of mapButtons){
      const key=btn.dataset.map,img=btn.querySelector('img');
      btn.disabled=img.hidden=key==='normal'&&!data.hasNormal;
      if(!img.hidden)img.src=path+key+'.webp';
      pressed(btn,uv&&key===map);
    }
  }
  if(uv){
    atlas.alt=titles[map]+'. Scroll or use plus and minus to zoom, then drag to pan.';
    atlas.src=path+map+'.webp';
    $('caption').textContent=titles[map]+' · Zoom in and drag to inspect.';
    render();
  }
}
async function show3D(levels,token){
  canvas.dataset.state='loading';$('caption').textContent='Loading 3D…';
  try{
    if(!gl)init();
    render();
    const loaded=await Promise.all(levels.map(level=>load(job.id,level,!!record(level).file,token)));
    if(token!==version)return;
    active=loaded;
    split.hidden=$('sides').hidden=!(comparing||wireSplit);
    setSplit(cut);
    canvas.dataset.state=job.id+'-'+lod;
    $('caption').textContent=wireSplit?'Same triangles. Drag the line to isolate the normal map.':
      comparing?'Drag the line to compare. Drag the model to rotate.':'Drag to rotate. Scroll to zoom.';
  }catch(e){if(token===version)failed(e)}
}
window.inspectModel=(item,changed,selectedMap=map)=>{
  if(!item)return;
  job=item;map=selectedMap;const token=++version;
  active=[];split.hidden=$('sides').hidden=true;
  if(lod===3&&!record(3)){lod=0;comparing=false}
  if(changed){canvas.dataset.state='idle';reset()}
  const orbit=mode()==='orbit',uv=mode()==='uv',data=record(lod),game=!!data.file;
  if(!data.hasNormal)wireSplit=false;
  const compare=orbit&&comparing,levels=compare?[0,lod]:[lod];
  dropUnused(orbit?levels.map(i=>job.id+'-'+i):[]);
  if(!orbit)stop();
  for(const button of document.querySelectorAll('[data-lod]'))pressed(button,(orbit||uv)&&+button.dataset.lod===lod);
  $('optimized').hidden=!record(3);
  pressed($('optimized'),(orbit||uv)&&lod===3);
  pressed($('compare'),compare);
  $('wireViews').hidden=!data.hasNormal;
  pressed($('wireOn'),orbit&&edges&&!wireSplit&&normals);
  pressed($('wireOff'),orbit&&edges&&!wireSplit&&!normals);
  pressed($('wireSplit'),orbit&&wireSplit);
  pressed($('edges'),edges);
  pressed($('normals'),normals);
  $('pbrLabel').hidden=$('mapsLabel').hidden=!game;
  $('tools').hidden=!(orbit||uv);
  $('shading').hidden=$('spin').hidden=$('edges').hidden=!orbit;
  $('normals').hidden=!orbit||edges||!levels.some(i=>record(i).hasNormal);
  $('glb').hidden=!game;
  if(game)$('glb').href=data.url||address('blob',data.file);
  const type=game?(uv?'Game UVs':edges?'Game wireframe':'PBR studio'):'Draft · automatic UVs · no PBR maps';
  let info=label(lod)+' · '+count(data.triangles)+' triangles · '+type;
  split.setAttribute('aria-label',wireSplit?'Show more without the normal map':'Show more of the original model');
  if(orbit&&wireSplit){
    $('before').textContent='Normal map off';
    $('after').textContent='Normal map on';
  }
  if(compare){
    const original=record(0).triangles;
    const delta=(data.triangles/original-1)*100;
    $('before').textContent=lod===3?'Original':'LOD 0';
    $('after').textContent=lod===3?'Optimised':label(lod);
    info=count(original)+' → '+count(data.triangles)+' triangles ('+(delta>0?'+':'')+delta.toFixed(1)+'%) · '+type;
  }
  $('info').textContent=orbit||uv?info:'';
  $('qa').querySelector('summary').textContent='Mesh and UV checks · '+label(lod);
  metrics(data);
  $('maps').hidden=true;
  showWireGrid(mode()==='wire'||(orbit&&edges&&(lod===0||lod===3)));
  if(orbit||uv)showMaps(data,uv);
  if(orbit)show3D(levels,token);
  if(!changed&&(orbit||uv))revealStage();
};
for(const btn of document.querySelectorAll('[data-lod]'))btn.onclick=()=>{
  lod=+btn.dataset.lod;
  if(!lod)comparing=false;
  displayMode(mode()==='uv'?'uv':'orbit');
};
$('compare').onclick=()=>{
  wireSplit=false;
  comparing=!(mode()==='orbit'&&comparing);
  if(!lod)lod=1;
  cut=50;
  displayMode('orbit');
};
$('optimized').onclick=()=>{
  lod=3;wireSplit=false;comparing=true;cut=50;displayMode('orbit');
};
for(const btn of mapButtons)btn.onclick=()=>{
  displayMode('uv',btn.dataset.map);
  stage.scrollIntoView({block:'nearest'});
};
})();
