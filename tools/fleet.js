async seconds => {
  const B=BABYLON, V=B.Vector3, canvas=document.querySelector('canvas');
  const engine=new B.Engine(canvas,true,{stencil:true},true);
  engine.resize(true);
  if(engine.webGLVersion!==2)throw Error('WebGL2 needed');
  const scene=new B.Scene(engine);
  scene.useRightHandedSystem=true;
  scene.clearColor=new B.Color4(.109,.13,.157,1);
  const camera=new B.FreeCamera('view',new V(0,0,12),scene);
  camera.setTarget(V.Zero());
  camera.mode=B.Camera.ORTHOGRAPHIC_CAMERA;
  camera.orthoLeft=-4.72; camera.orthoRight=4.72; camera.orthoBottom=-2.655; camera.orthoTop=2.655;
  await new Promise((resolve,reject)=>{scene.environmentTexture=new B.HDRCubeTexture('/studio.hdr',scene,64,false,true,false,true,resolve,reject)});
  scene.environmentIntensity=.9;
  const light=new B.DirectionalLight('key',new V(.52,-1,-1),scene);
  light.intensity=2.6;
  const meshes=[];
  let triangles=0;
  for(let i=0;i<10;i++){
    const data=await B.SceneLoader.ImportMeshAsync('','/',i+'.glb',scene);
    const parts=data.meshes.filter(m=>m.getTotalVertices()>0);
    if(parts.length!==1)throw Error('Unexpected part count');
    const m=parts[0];
    m.computeWorldMatrix(true);
    const bounds=m.getBoundingInfo().boundingBox;
    const centre=bounds.centerWorld.clone();
    const size=2*Math.max(...bounds.extendSizeWorld.asArray());
    const scale=.96/size;
    triangles+=m.getTotalIndices()/3*4;
    for(let j=0;j<4;j++){
      const slot=j*10+i;
      const prop=j?m.createInstance('copy'+slot):m;
      prop.parent=null;
      prop.rotationQuaternion=null;
      prop.scaling.setAll(scale);
      prop.setPivotPoint(centre);
      prop.position=new V((slot%8-3.5)*1.15,(2-Math.floor(slot/8))*1.02,0).subtract(centre);
      meshes.push(prop);
    }
  }
  await scene.whenReadyAsync();
  let start,prev,minActive=Infinity;
  const frame_ms=[];
  await new Promise((resolve,reject)=>{
    const render=now=>{
      try{
        if(start===undefined)start=now;
        meshes.forEach((m,i)=>{m.rotation.y=.62*Math.sin(now*.00073+i*.71); m.rotation.x=.22;});
        scene.render();
        if(now-start>2500){
          const active=scene.getActiveMeshes();
          let visible=0;
          for(let k=0;k<active.length;k++)if(meshes.includes(active.data[k]))visible++;
          minActive=Math.min(minActive,visible);
          if(prev!==undefined)frame_ms.push(now-prev);
          prev=now;
          if(started===undefined)started=now;
          if(now-started>=seconds*1000){resolve();return;}
        }
        requestAnimationFrame(render);
      }catch(e){reject(e)}
    };
    let started;
    requestAnimationFrame(render);
  });
  return {minActive,triangles,frame_ms,engine:B.Engine.Version,renderer:engine.getGlInfo().renderer,width:engine.getRenderWidth(),height:engine.getRenderHeight()};
}
