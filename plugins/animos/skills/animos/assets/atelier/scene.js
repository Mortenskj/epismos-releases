import * as THREE from './vendor/three.module.js';

const palettes = { natural: '#ae8361', smoked: '#654532' };
const viewpoints = {
  front: { angle: 0.20, elevation: 0.14, target: [0.06, 1.40, 0], height: 3.45 },
  side: { angle: 1.14, elevation: 0.17, target: [0.04, 1.38, 0], height: 3.45 },
  detail: { angle: -0.33, elevation: 0.11, target: [0.15, 2.02, 0], height: 2.05 }
};

function makeGrain() {
  const width = 256, height = 512;
  const canvas = Object.assign(document.createElement('canvas'), { width, height });
  const context = canvas.getContext('2d');
  const pixels = context.createImageData(width, height);
  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) {
      const u = x / width * Math.PI * 2, v = y / height * Math.PI * 2;
      const wave = u * 31 + 1.1 * Math.sin(v + 2 * u) + 0.2 * Math.sin(3 * v - 5 * u);
      const fine = Math.sin(97 * u + 0.7 * Math.cos(2 * v)) * 2;
      const pore = Math.max(0, Math.cos(wave)) ** 11;
      const value = Math.round(233 - 17 * pore + 5 * Math.sin(3 * u + Math.sin(v)) + fine);
      const offset = 4 * (y * width + x);
      pixels.data.set([value, value, value, 255], offset);
    }
  }
  context.putImageData(pixels, 0, 0);
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.wrapS = texture.wrapT = THREE.RepeatWrapping;
  return texture;
}

function makeArm() {
  // A continuous rounded rectangular section. Grain follows the centreline around the bend.
  const path = new THREE.CurvePath();
  const p = (x, y) => new THREE.Vector2(x, y);
  path.add(new THREE.LineCurve(p(-0.48, 0.23), p(-0.48, 2.19)));
  path.add(new THREE.CubicBezierCurve(p(-0.48, 2.19), p(-0.48, 2.70), p(-0.29, 2.86), p(0.12, 2.86)));
  path.add(new THREE.LineCurve(p(0.12, 2.86), p(0.50, 2.86)));
  const profile = [], stepCount = 84;
  const halfWidth = 0.103, halfDepth = 0.105, radius = 0.020;
  for (let corner = 0; corner < 4; corner++) {
    const a0 = corner * Math.PI / 2;
    const cx = (corner === 0 || corner === 3 ? 1 : -1) * (halfWidth - radius);
    const cz = (corner < 2 ? 1 : -1) * (halfDepth - radius);
    for (let k = 0; k <= 4; k++) {
      const angle = a0 + k / 4 * Math.PI / 2;
      profile.push([cx + Math.cos(angle) * radius, cz + Math.sin(angle) * radius]);
    }
  }
  const count = profile.length, positions = [], uvs = [], indices = [];
  for (let row = 0; row <= stepCount; row++) {
    const t = row / stepCount;
    const center = path.getPoint(t), direction = path.getTangent(t);
    for (let col = 0; col <= count; col++) {
      const [n, z] = profile[col % count];
      positions.push(center.x - direction.y * n, center.y + direction.x * n, z);
      uvs.push(col / count, t);
      if (col < count && row < stepCount) {
        const i = row * (count + 1) + col;
        indices.push(i, i + 1, i + count + 1, i + 1, i + count + 2, i + count + 1);
      }
    }
  }
  // Duplicate the end ring so the end-grain has a flat normal at the open tip.
  const tip = path.getPoint(1), capStart = positions.length / 3;
  positions.push(tip.x, tip.y, 0); uvs.push(0.5, 0.5);
  for (const [a, z] of profile) {
    positions.push(tip.x, tip.y + a, z);
    uvs.push((a + halfWidth) / (2 * halfWidth), (z + halfDepth) / (2 * halfDepth));
  }
  for (let i = 0; i < count; i++) indices.push(capStart, capStart + 1 + i, capStart + 1 + ((i + 1) % count));
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  geometry.setAttribute('uv', new THREE.Float32BufferAttribute(uvs, 2));
  geometry.setIndex(indices); geometry.computeVertexNormals();
  return geometry;
}

function makeShade() {
  // Each fold has a hard crease along its meridian and a continuous curved profile.
  const profile = [
    [0.116, -0.47], [0.22, -0.453], [0.38, -0.410], [0.51, -0.346],
    [0.606, -0.255], [0.660, -0.155], [0.669, -0.09], [0.644, -0.005],
    [0.568, 0.126], [0.467, 0.253], [0.336, 0.388], [0.224, 0.477], [0.134, 0.518]
  ];
  const facets = 96, positions = [], indices = [];
  for (let j = 0; j < facets; j++) {
    const offset = positions.length / 3;
    for (const [radius, y] of profile) {
      for (let edge = j; edge <= j + 1; edge++) {
        const angle = edge / facets * Math.PI * 2;
        const r = radius * (edge % 2 ? 0.952 : 1.0);
        positions.push(r * Math.cos(angle), y, r * Math.sin(angle));
      }
    }
    for (let i = 0; i + 1 < profile.length; i++) {
      const k = offset + i * 2;
      indices.push(k, k + 2, k + 1, k + 2, k + 3, k + 1);
    }
  }
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position',new THREE.Float32BufferAttribute(positions,3));
  geometry.setIndex(indices); geometry.computeVertexNormals(); return geometry;
}

function lathe(profile, material) {
  return new THREE.Mesh(new THREE.LatheGeometry(profile.map(([r,y]) => new THREE.Vector2(r,y)),96),material);
}

function contactPatch() {
  const canvas = Object.assign(document.createElement('canvas'), { width:256, height:256 });
  const ctx = canvas.getContext('2d');
  const g = ctx.createRadialGradient(128,128,0,128,128,126);
  [[0,'.74'],[.18,'.60'],[.45,'.31'],[.72,'.11'],[1,'0']].forEach(([p,a]) => g.addColorStop(p,'rgba(26,24,18,' + a + ')'));
  ctx.fillStyle = g; ctx.fillRect(0,0,256,256);
  const map = new THREE.CanvasTexture(canvas);
  map.colorSpace = THREE.SRGBColorSpace;
  return map;
}

function createModel(scene) {
  const grain = makeGrain();
  const wood = new THREE.MeshStandardMaterial({ color: palettes.natural, map: grain, roughness: 0.62, metalness: 0 });
  const paper = new THREE.MeshStandardMaterial({ color: '#f1dfbf', emissive: '#ffcf88', emissiveIntensity: 0.13, side: THREE.DoubleSide, roughness: 0.93 });
  const brass = new THREE.MeshStandardMaterial({ color:'#8a7040', metalness:0.58, roughness:0.39 });
  const cordMat = new THREE.MeshStandardMaterial({ color:'#322c23', roughness:0.84 });
  const base = lathe([[0.002,.031],[.399,.031],[.507,.049],[.550,.077],[.556,.095],[.553,.12],[.536,.151],[.498,.180],[.445,.198],[0.001,.198]], wood);
  base.scale.set(1.40,1,.86); base.position.x = -.25; scene.add(base);
  const foot = lathe([[.01,.012],[.435,.012],[.446,.02],[.446,.044],[.01,.046]],cordMat);
  foot.scale.copy(base.scale); foot.position.x = base.position.x; scene.add(foot);
  const socket = lathe([[.001,.196],[.146,.196],[.148,.204],[.145,.222],[.140,.228],[.001,.228]], brass);
  socket.position.x = -.48; scene.add(socket);
  const arm = new THREE.Mesh(makeArm(),wood); scene.add(arm);
  const shade = new THREE.Mesh(makeShade(),paper); shade.position.set(.48,1.90,0); scene.add(shade);
  const cord = new THREE.Mesh(new THREE.CylinderGeometry(.014,.014,.32,16),cordMat);
  cord.position.set(.48,2.59,0); scene.add(cord);
  const ferrule = lathe([[.005,0],[.124,0],[.13,.014],[.126,.03],[.056,.045],[.043,.069],[.043,.126],[.036,.14],[.005,.14]],brass);
  ferrule.position.set(.48,2.402,0); scene.add(ferrule);
  const button = lathe([[.001,0],[.052,0],[.055,.012],[.046,.024],[.001,.027]],brass);
  button.position.set(-.02,.197,.14); scene.add(button);
  const belly = lathe([[.001,.009],[.091,.009],[.112,.016],[.116,.027],[.11,.038],[.001,.038]],paper);
  belly.position.set(.48,1.405,0); scene.add(belly);
  const tailPath = new THREE.CatmullRomCurve3([
    new THREE.Vector3(-.72,.066,-.19), new THREE.Vector3(-.87,.033,-.28),
    new THREE.Vector3(-1.04,.018,-.45), new THREE.Vector3(-1.32,.018,-.57),
    new THREE.Vector3(-1.45,.017,-.74)]);
  scene.add(new THREE.Mesh(new THREE.TubeGeometry(tailPath,32,.010,8,false),cordMat));

  scene.traverse(o => { if (o.isMesh) o.castShadow = true; });
  const catcher = new THREE.Mesh(new THREE.PlaneGeometry(20,20), new THREE.ShadowMaterial({color:'#221e16',opacity:.12,depthWrite:false}));
  catcher.rotation.x = -Math.PI / 2; catcher.receiveShadow = true; scene.add(catcher);
  const shadow = new THREE.Mesh(new THREE.PlaneGeometry(3.08,1.65),new THREE.MeshBasicMaterial({
    map:contactPatch(), transparent:true, depthWrite:false, toneMapped:false
  }));
  shadow.rotation.x = -Math.PI / 2; shadow.position.set(-.29,.002,-.12); scene.add(shadow);
  return wood;
}

export function mount() {
  const canvas = document.querySelector('#scene'), frame = canvas.parentElement;
  const renderer = new THREE.WebGLRenderer({ canvas, antialias:true, alpha:true, powerPreference:'low-power' });
  renderer.setClearColor(0,0);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.0;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap;
  const scene = new THREE.Scene();
  const camera = new THREE.OrthographicCamera(-2,2,2,-2,.1,40);
  const wood = createModel(scene);
  scene.add(new THREE.HemisphereLight(0xffefd2, 0xc4a584, 1.11));
  function addLight(color, intensity, position) {
    const light = new THREE.DirectionalLight(color,intensity); light.position.set(...position); scene.add(light); return light;
  }
  const key = addLight(0xffe9cc, 3.10, [-2.5,6.0,3.0]);
  key.castShadow = true;
  key.shadow.mapSize.set(256,256);
  Object.assign(key.shadow.camera,{left:-3,right:3,top:3,bottom:-3,near:0.1,far:14});
  key.shadow.camera.updateProjectionMatrix();
  key.shadow.radius = 6;
  key.shadow.autoUpdate = false;
  key.shadow.needsUpdate = true;
  addLight(0xffeaca, 1.82, [2.0,3.2,-3.2]);
  addLight(0xd7e4e9, 0.46, [2.3,0.8,2.4]);

  const signal = new AbortController();
  const poster = document.querySelector('#poster'), fallback = document.querySelector('#fallback');
  const controls = [...document.querySelectorAll('.toolbar, .finishes')];
  const status = document.querySelector('#status');
  const viewButtons = [...document.querySelectorAll('[data-view]')], finishButtons = [...document.querySelectorAll('[data-finish]')];
  const initial = viewpoints.front;
  const state = { ...initial, view:'front', finish:'natural' };
  let nextFrame = 0, lost = false, destroyed = false, startX = null, lastX = null, pointerId = null;
  function draw() {
    nextFrame = 0;
    if (lost || destroyed || document.hidden) return;
    const { width, height } = frame.getBoundingClientRect();
    if (!(width && height)) return;
    const dpr = Math.min(devicePixelRatio || 1, 1.5, Math.sqrt(2200000 / (width * height)));
    if (renderer.getPixelRatio() !== dpr) renderer.setPixelRatio(dpr);
    const size = renderer.getSize(new THREE.Vector2());
    if (size.x !== Math.round(width) || size.y !== Math.round(height)) renderer.setSize(Math.round(width),Math.round(height),false);
    const aspect = width / height;
    const worldHeight = state.height / Math.min(1, aspect / 0.83);
    camera.top = worldHeight / 2; camera.bottom = -camera.top;
    camera.right = camera.top * aspect; camera.left = -camera.right; camera.updateProjectionMatrix();
    const center = new THREE.Vector3(...state.target);
    camera.position.set(center.x + 9*Math.sin(state.angle)*Math.cos(state.elevation),center.y+9*Math.sin(state.elevation),center.z+9*Math.cos(state.angle)*Math.cos(state.elevation));
    camera.lookAt(center); renderer.render(scene,camera);
    canvas.dataset.frames = String(Number(canvas.dataset.frames || 0) + 1);
    canvas.dataset.calls = String(renderer.info.render.drawCalls ?? renderer.info.render.calls);
    canvas.dataset.triangles = String(renderer.info.render.triangles);
  }
  function requestDraw() {
    if (!nextFrame && !lost && !destroyed && !document.hidden) nextFrame = requestAnimationFrame(draw);
  }
  function applyView(name) {
    Object.assign(state,viewpoints[name],{view:name});
    viewButtons.forEach(b => b.setAttribute('aria-pressed',String(b.dataset.view === name)));
    status.textContent = name[0].toUpperCase() + name.slice(1) + ' view.'; requestDraw();
  }
  function rotate(delta) {
    state.angle += delta; state.view = 'custom';
    viewButtons.forEach(b => b.setAttribute('aria-pressed','false'));
    requestDraw();
  }
  const on = (target,event,callback) => target.addEventListener(event,callback,{signal:signal.signal});
  viewButtons.forEach(b => on(b,'click',() => applyView(b.dataset.view)));
  finishButtons.forEach(b => on(b,'click',() => {
    state.finish = b.dataset.finish; wood.color.set(palettes[state.finish]);
    finishButtons.forEach(item => item.setAttribute('aria-pressed',String(item === b)));
    status.textContent = b.textContent.trim() + ' oak finish.'; requestDraw();
  }));
  on(canvas,'keydown',e => {
    if (e.key === 'Home') { e.preventDefault(); applyView('front'); }
    if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') {
      e.preventDefault(); rotate((e.key === 'ArrowLeft' ? -1 : 1) * Math.PI/12);
      const degrees = Math.round((state.angle - initial.angle)*180/Math.PI);
      status.textContent = 'Object rotated to ' + ((degrees % 360 + 360) % 360) + ' degrees.';
    }
  });
  on(canvas,'pointerdown',e => {
    if (!e.isPrimary || e.button !== 0) return;
    pointerId=e.pointerId; startX=lastX=e.clientX; canvas.setPointerCapture(e.pointerId);
  });
  on(canvas,'pointermove',e => {
    if (e.pointerId !== pointerId || startX === null || Math.abs(e.clientX - startX) < 2 && lastX === startX) return;
    rotate((lastX - e.clientX)*0.012); lastX=e.clientX;
  });
  const endDrag = e => { if (e.pointerId === pointerId) startX=lastX=pointerId=null; };
  on(canvas,'lostpointercapture',endDrag); on(canvas,'pointercancel',endDrag); on(canvas,'pointerup',endDrag);
  const observer = new ResizeObserver(requestDraw); observer.observe(frame);
  on(document,'visibilitychange',requestDraw);
  function showLive(live) {
    poster.hidden = live; canvas.hidden = !live; fallback.hidden = live;
    controls.forEach(e => { e.hidden = !live; });
  }
  on(canvas,'webglcontextlost',e => { e.preventDefault(); lost=true; showLive(false); status.textContent='3D view interrupted. Showing still image.'; });
  on(canvas,'webglcontextrestored',() => { lost=false; key.shadow.needsUpdate = true; showLive(true); requestDraw(); status.textContent='3D view restored.'; });
  function dispose() {
    if (destroyed) return;
    destroyed=true; cancelAnimationFrame(nextFrame); observer.disconnect(); signal.abort();
    const geometries=new Set(), materials=new Set(), textures=new Set();
    scene.traverse(o => {if(o.isMesh){geometries.add(o.geometry); materials.add(o.material); if(o.material.map) textures.add(o.material.map);}});
    geometries.forEach(g => g.dispose()); materials.forEach(m => m.dispose()); textures.forEach(t => t.dispose()); key.shadow.dispose(); renderer.dispose();
  }
  on(window,'pagehide',e => { if (!e.persisted) dispose(); }); on(window,'pageshow', requestDraw);
  showLive(true); draw();
  return dispose;
}
