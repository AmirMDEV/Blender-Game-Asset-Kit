async ({views, assets, size}) => {
  const B = BABYLON, V = B.Vector3;
  const canvas = document.querySelector("canvas");
  const engine = new B.Engine(canvas, true, {alpha:true, preserveDrawingBuffer:true});
  engine.setSize(size, size);
  const gl = canvas.getContext("webgl2");
  if (!gl || engine.webGLVersion !== 2 || !gl.getContextAttributes().alpha)
    throw Error("WebGL2 with alpha required");
  const scene = new B.Scene(engine);
  scene.useRightHandedSystem = true;
  scene.clearColor = new B.Color4(0, 0, 0, 0);
  const camera = new B.FreeCamera("fixed", V.Zero(), scene);
  camera.mode = B.Camera.ORTHOGRAPHIC_CAMERA;
  camera.minZ = .01;
  camera.maxZ = 2;
  await new Promise((resolve, reject) => {
    scene.environmentTexture = new B.HDRCubeTexture("/studio.hdr", scene, 64, false,
      true, false, true, resolve, msg => reject(Error(msg)));
  });
  scene.environmentIntensity = .83;
  const key = new B.DirectionalLight("key", new V(0, -1, 0), scene);
  const fill = new B.DirectionalLight("rim", new V(.67, -.53, .92), scene);
  fill.intensity = 1.3;
  fill.diffuse = new B.Color3(.82, .91, 1);

  const frames = {}, triangles = {};
  for (const id of assets) {
    const container = await B.SceneLoader.LoadAssetContainerAsync("/", id + ".glb", scene);
    container.addAllToScene();
    const meshes = container.meshes.filter(m => m.getTotalVertices());
    if (!meshes.length || meshes.some(m => !m.material?.bumpTexture || !m.getTotalIndices()))
      throw Error("Expected indexed geometry with normal maps in " + id);
    triangles[id] = meshes.reduce((n, m) => n + m.getTotalIndices(), 0) / 3;
    frames[id] = [];
    for (const view of views) {
      const target = V.FromArray(view.center);
      camera.maxZ=2*(view.distance || 1);
      camera.position.copyFrom(target.add(V.FromArray(view.eye).normalize().scale(view.distance || 1)));
      camera.setTarget(target);
      camera.orthoLeft = camera.orthoBottom = -view.width / 2;
      camera.orthoRight = camera.orthoTop = view.width / 2;
      key.direction = V.FromArray(view.key);
      key.intensity = view.intensity;
      await scene.whenReadyAsync();
      scene.render();
      if (gl.isContextLost() || !scene.environmentTexture.isReady() ||
          meshes.some(m => !m.material.bumpTexture.isReady() || !scene.isActiveMesh(m)))
        throw Error("Incomplete render in " + id + "/" + view.name);
      frames[id].push(canvas.toDataURL("image/png").split(",")[1]);
    }
    container.dispose();
  }
  const renderer = engine.getGlInfo().renderer;
  engine.dispose();
  return {frames, triangles, renderer, babylon:B.Engine.Version};
}
