async () => {
  const B = BABYLON, V = B.Vector3;
  const canvas = document.querySelector("canvas");
  const engine = new B.Engine(canvas, true, {stencil:true}, true);
  engine.setHardwareScalingLevel(1 / devicePixelRatio);
  engine.resize(true);
  const gl = canvas.getContext('webgl2');
  if (!gl || engine.webGLVersion !== 2) throw Error("WebGL2 unavailable");
  const scene = new B.Scene(engine);
  scene.useRightHandedSystem = true;
  scene.clearColor = new B.Color4(.14,.16,.19,1);
  const camera = new B.ArcRotateCamera("orbit",1.04,1.26,2,V.Zero(),scene);
  camera.fov = .56;
  await new Promise((resolve,reject) => {
    const timer = setTimeout(() => reject(Error("Environment setup timed out")), 25000);
    scene.environmentTexture = new B.HDRCubeTexture("/studio.hdr",scene,64,false,true,false,true,
      () => {clearTimeout(timer);resolve()}, msg => reject(Error(msg)));
  });
  scene.environmentIntensity = .83;
  const key = new B.DirectionalLight("key",new V(.74,-1,-.91),scene);
  key.intensity = 3.1;
  const fill = new B.DirectionalLight("rim",new V(.67,-.53,.92),scene);
  fill.intensity = 1.3;
  fill.diffuse = new B.Color3(.82,.91,1);
  const t0 = performance.now();
  const imported = await B.SceneLoader.ImportMeshAsync("", "/", "fixture.glb", scene);
  const importMs = performance.now()-t0;
  const meshes = imported.meshes.filter(m => m.getTotalVertices()>0);
  if (meshes.length !== 1 || imported.skeletons.length || imported.animationGroups.length)
    throw Error("Expected one static mesh");
  const mesh = meshes[0];
  if (!mesh.getTotalIndices() || !mesh.material || !mesh.material.getActiveTextures().length)
    throw Error("Expected indexed textured geometry");
  if (!mesh.computeWorldMatrix(true).equalsWithEpsilon(B.Matrix.Identity(),1e-5))
    throw Error("Apply transforms on the export copy");
  const bounds = mesh.getBoundingInfo().boundingBox;
  const dims = bounds.extendSizeWorld.scale(2), center = bounds.centerWorld.clone();
  const scale = Math.max(dims.x,dims.y,dims.z);
  const foot = new V(-center.x,-bounds.minimumWorld.y,-center.z);
  mesh.position.copyFrom(foot);
  const ground = B.MeshBuilder.CreateGround("stage",{width:scale*500,height:scale*500},scene);
  ground.material = new B.PBRMaterial("slate",scene);
  ground.material.albedoColor = new B.Color3(.037,.048,.069);
  ground.material.roughness = .83;
  ground.material.metallic = .04;
  ground.receiveShadows = true;
  mesh.receiveShadows = true;
  const shadow = new B.ShadowGenerator(1024,key);
  shadow.usePercentageCloserFiltering = true;
  shadow.filteringQuality = B.ShadowGenerator.QUALITY_MEDIUM;
  shadow.bias = .0003;
  shadow.normalBias = scale*.002;
  shadow.addShadowCaster(mesh);
  const aspect = canvas.width/canvas.height;
  const halfFov = Math.tan(camera.fov/2);
  const distance = .54*Math.max((dims.y+.34*scale)/halfFov,1.65*scale/(halfFov*aspect))+.44*scale;
  camera.setTarget(new V(0,dims.y*.49,0));
  camera.alpha = 1.05;
  camera.beta = 1.195;
  camera.radius = distance;
  camera.minZ = scale*.02;
  camera.maxZ = scale*200;
  key.position = key.direction.scale(-scale*50);
  key.shadowMinZ = scale;
  key.shadowMaxZ = scale*125;
  function draw() {
    engine.beginFrame();
    scene.render();
    engine.endFrame();
  }
  async function settle() {
    await scene.whenReadyAsync();
    for (let i=0;i<5;i++) {
      await new Promise(requestAnimationFrame);
      draw();
    }
  }
  await settle();
  if (!scene.environmentTexture.isReady()) throw Error("Studio lighting failed to load");
  window.runProbe = async ({count,seconds}) => {
    const instances = [mesh];
    if (count>1) {
      const rows = Math.max(1,Math.round(Math.sqrt(count/aspect)));
      const cols = Math.ceil(count/rows);
      const gapX = Math.max(dims.x,dims.z)*1.19, gapZ = Math.max(dims.z+dims.y*1.3,scale)*1.18;
      camera.beta = .78;
      camera.alpha = Math.PI/2;
      const wide = cols*gapX, deep = rows*gapZ;
      camera.radius = .59*Math.max((wide+.12*deep)/(halfFov*aspect),
        (deep*Math.cos(camera.beta)+dims.y)/halfFov) + .47*deep;
      for (let i=1;i<count;i++) {
        const instance = mesh.createInstance("copy"+i);
        instances.push(instance);
        shadow.addShadowCaster(instance);
      }
      instances.forEach((m,i) => m.position.copyFrom(foot).addInPlace(
        new V((i%cols-(cols-1)*.5)*gapX,0,(Math.floor(i/cols)-(rows-1)*.5)*gapZ)));
    }
    await settle();
    const sceneStats = new B.SceneInstrumentation(scene);
    // Read asynchronous WebGL timer queries only if the driver exposes non-disjoint data.
    const ext = gl.getExtension("EXT_disjoint_timer_query_webgl2");
    const pending = [], gpuTimes = [], frames = [], cpuTimes = [];
    let disjoint=false;
    function collect() {
      if (!ext || disjoint) return;
      if (gl.getParameter(ext.GPU_DISJOINT_EXT)) {
        disjoint = true;
        gpuTimes.length = 0;
        return;
      }
      while (pending.length && gl.getQueryParameter(pending[0],gl.QUERY_RESULT_AVAILABLE)) {
        const q = pending.shift();
        const ns = gl.getQueryParameter(q,gl.QUERY_RESULT);
        gl.deleteQuery(q);
        if (ns>0) gpuTimes.push(ns/1e6);
      }
    }
    const alpha = camera.alpha, start = performance.now();
    let last, first, minActive=Infinity, minIndices=Infinity, minDraws=Infinity, maxDraws=0;
    const expected = new Set(instances);
    let minActiveProps=Infinity;
    await new Promise((resolve,reject) => {
      const timeout = setTimeout(() => reject(Error("Animation stalled")), seconds*3000+20000);
      function frame(now) {
        try {
          if (document.hidden || gl.isContextLost()) throw Error("Lost visibility or context");
          const timing = last!==undefined;
          const t = now-start;
          camera.alpha = alpha + (count===1 ? .24 : .067)*Math.sin(t/1700);
          const query = timing && ext && !disjoint && pending.length<10 ? gl.createQuery() : null;
          if (query) gl.beginQuery(ext.TIME_ELAPSED_EXT,query);
          const begin = performance.now();
          draw();
          const cpu = performance.now()-begin;
          if (query) {gl.endQuery(ext.TIME_ELAPSED_EXT); pending.push(query)}
          collect();
          if (t>=2500) {
            const active = scene.getActiveMeshes();
            let props=0;
            for(let i=0;i<active.length;i++) if(expected.has(active.data[i])) props++;
            minActiveProps = Math.min(minActiveProps,props);
            minActive = Math.min(minActive,active.length);
            minIndices = Math.min(minIndices,scene.getActiveIndices());
            const calls = sceneStats.drawCallsCounter.current;
            minDraws = Math.min(minDraws,calls);
            maxDraws = Math.max(maxDraws,calls);
            if (timing) {
              frames.push(now-last);
              if (cpu>0) cpuTimes.push(cpu);
            } else first=now;
            last=now;
            if (now-first>=seconds*1000) {clearTimeout(timeout);resolve();return}
          }
          requestAnimationFrame(frame);
        } catch (e) {clearTimeout(timeout);reject(e)}
      }
      requestAnimationFrame(frame);
    });
    for (let i=0;i<8 && pending.length && !disjoint;i++) {
      await new Promise(requestAnimationFrame);
      collect();
    }
    for (const query of pending) gl.deleteQuery(query);
    if (minActiveProps!==count || minIndices<mesh.getTotalIndices()*count+ground.getTotalIndices()
        || !(minDraws>0)) throw Error("Expected an active stage, all copies and nonzero draw calls");
    return {engine:B.Engine.Version, gpu:engine.getGlInfo(), api:"WebGL2",
      resolution:[gl.drawingBufferWidth,gl.drawingBufferHeight],warmupSeconds:2.5,
      count,minActive,minActiveProps,minIndices,minDraws,maxDraws,dimensionsXYZ:dims.asArray(),
      basePassPropTriangles:mesh.getTotalIndices()*count/3,
      counterScope:"Babylon active indices and draws include the ground and shadow pass",
      vertices:mesh.getTotalVertices(),triangles:mesh.getTotalIndices()/3,
      scene:"Original procedural HDR environment, opaque floor, two directional lights, 1024 PCF shadow",
      msaaSamples:gl.getParameter(gl.SAMPLES), shadowMapWidth:shadow.getShadowMap().getSize().width,
      importFromMemoryMs:importMs,frame_ms:frames,cpu_submit_ms:cpuTimes,
      cpuScope:"JS render submission elapsed time, excludes zero-resolution samples",
      gpu_ms:gpuTimes,gpuScope:!ext ? "Timer extension unavailable" :
        disjoint ? "Disjoint timer data discarded" :
        gpuTimes.length ? "Asynchronous EXT_disjoint_timer_query_webgl2 samples" : "No valid GPU samples"};
  };
}
