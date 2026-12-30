// main.js — Poly 2D Cartoon 3D Explainer Engine (Sculta GLB + Lemo post.js + Multi-Shot + Kinetic Captions)
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RGBELoader } from 'three/addons/loaders/RGBELoader.js';
import { makePost } from '/core/three/post.js';
import { clamp, lerp, seg, ss, back, spring, mulberry, TAU } from '/core/lib.js';
import { W, H, DUR, SHOTS, T, VO } from './timeline.js';
import { drawOverlay, getTextsAt, CHUNKS, captionSfxEvents } from './overlay.js';
import { drawStickman2D } from './stickman2d.js';

const params = new URLSearchParams(location.search);
const NOSUB  = params.get('nosub') === '1';
const POSTER = params.get('poster') === '1';

const glCanvas = document.getElementById('gl');
const ovCanvas = document.getElementById('ov');
const ov = ovCanvas.getContext('2d');

const renderer = new THREE.WebGLRenderer({ canvas: glCanvas, antialias: true, preserveDrawingBuffer: true });
renderer.setSize(W, H, false);
renderer.setPixelRatio(1);
renderer.toneMapping = THREE.NeutralToneMapping;
renderer.toneMappingExposure = 1.06;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(40, W / H, 35, 90000);

// === SKY GRADIENT BACKGROUND (Dynamic Day <-> Subterranean Cutaway) ===
function makeGradTex(top, mid, bot) {
  const c = document.createElement('canvas'); c.width = 16; c.height = 512;
  const g = c.getContext('2d');
  const gr = g.createLinearGradient(0, 0, 0, 512);
  gr.addColorStop(0, top); gr.addColorStop(0.55, mid); gr.addColorStop(1, bot);
  g.fillStyle = gr; g.fillRect(0, 0, 16, 512);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  return t;
}
const SKY_DAY = makeGradTex('#4fa8f0', '#b8e2ff', '#fff4dc');
const SKY_SUB = makeGradTex('#1a283d', '#243652', '#101826');
scene.background = SKY_DAY;

// === LIGHTS (decay=0 mandatory for mm coordinates!) ===
const hemi = new THREE.HemisphereLight('#cde8ff', '#6b533b', 0.62);
scene.add(hemi);

const sun = new THREE.DirectionalLight('#fff5e0', 1.85);
sun.position.set(1100, 1950, 1500);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.near = 200; sun.shadow.camera.far = 6500;
const sc = 1350;
sun.shadow.camera.left = -sc; sun.shadow.camera.right = sc;
sun.shadow.camera.top = sc; sun.shadow.camera.bottom = -sc;
sun.shadow.bias = -0.0005;
scene.add(sun);

const rim = new THREE.DirectionalLight('#a8d8ff', 0.65);
rim.position.set(-1400, 900, -1100);
scene.add(rim);

// Soft warm face-fill light (brightens up on face close-ups!)
const faceFill = new THREE.PointLight('#fff0dc', 0.0, 950, 0);
scene.add(faceFill);

// Tunnel interior warm LED ceiling glow & sparks
const sparkLight = new THREE.PointLight('#ffaa33', 0.0, 700, 0);
scene.add(sparkLight);
const ledLight = new THREE.PointLight('#fff7dc', 0.0, 1400, 0);
ledLight.position.set(0, 380, 0);
scene.add(ledLight);

// Ground subtle platform under scenes
const groundMat = new THREE.MeshStandardMaterial({ color: '#d9c698', roughness: 0.94, flatShading: true });
const ground = new THREE.Mesh(new THREE.CylinderGeometry(2800, 3000, 60, 24), groundMat);
ground.position.set(0, -86, 0);
ground.receiveShadow = true;
scene.add(ground);

// === CARTOON INVERTED-HULL INK OUTLINE HELPER (Poly 2D Cartoon signature!) ===
const OUTLINE_MAT = new THREE.ShaderMaterial({
  uniforms: { uColor: { value: new THREE.Color('#161b26') }, uThick: { value: 2.4 } },
  vertexShader: `
    uniform float uThick;
    void main() {
      vec3 p = position + normalize(normal) * uThick;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.0);
    }`,
  fragmentShader: `
    uniform vec3 uColor;
    void main() { gl_FragColor = vec4(uColor, 1.0); }`,
  side: THREE.BackSide,
});
function addInkOutline(mesh, thick = 3.2) {
  if (!mesh?.geometry) return;
  const mat = thick === 3.4 ? OUTLINE_MAT : OUTLINE_MAT.clone();
  if (thick !== 3.4) mat.uniforms.uThick.value = thick;
  const ol = new THREE.Mesh(mesh.geometry, mat);
  ol.name = mesh.name + '_ol';
  ol.castShadow = false; ol.receiveShadow = false;
  mesh.add(ol);
}

// === LOAD HDRI + SCULTA GLB ===
const pmrem = new THREE.PMREMGenerator(renderer);
const hdr = await new RGBELoader().loadAsync('/core/assets/polyhaven/photo_studio_loft_hall_2k.hdr');
scene.environment = pmrem.fromEquirectangular(hdr).texture;
scene.environmentIntensity = 0.36;
hdr.dispose(); pmrem.dispose();

const gltf = await new GLTFLoader().loadAsync('assets/scene.glb');
const parts = {};
const meshes = [];
gltf.scene.traverse(obj => {
  if (obj.isMesh && obj.name) meshes.push(obj);
});
for (const obj of meshes) {
  // Scale Sculta glTF meters -> Three.js mm (x1000)
  obj.geometry.scale(1000, 1000, 1000);
  obj.position.multiplyScalar(1000);
  obj.castShadow = true;
  obj.receiveShadow = true;
  if (obj.material) {
    // Differentiate crisp PBR vs matte cartoon
    const nm = obj.name;
    if (nm.includes('glass')) {
      obj.material = new THREE.MeshPhysicalMaterial({
        color: '#7cd4ff', roughness: 0.08, metalness: 0.05, transmission: 0.80,
        thickness: 12, ior: 1.48, transparent: true, opacity: 0.65, side: THREE.DoubleSide
      });
      obj.castShadow = false;
    } else if (nm.includes('mtn_') || nm.includes('sand_') || nm.includes('soil_') || nm.includes('tree_') || nm.includes('hair')) {
      obj.material.flatShading = true;
      obj.material.needsUpdate = true;
    } else if (nm.includes('head') || nm.includes('eye') || nm.includes('pupil') || nm.includes('lid_') || nm.includes('blush')) {
      obj.material.flatShading = false;
      obj.material.needsUpdate = true;
    }
    if (nm.includes('catch')) {
      obj.material.emissive = new THREE.Color('#ffffff');
      obj.material.emissiveIntensity = 1.4;
    }
    if (nm.includes('evac_sign')) {
      obj.material.emissive = new THREE.Color('#22f582');
      obj.material.emissiveIntensity = 2.0;
    }
    if (nm.includes('chrome_rod') || nm.includes('disc_cutters')) {
      obj.material.metalness = 0.94; obj.material.roughness = 0.16;
    }
  }
  parts[obj.name] = obj;
  scene.add(obj);
}
scene.updateMatrixWorld(true);

// Helper: re-parent flat GLB node under a parent pivot keeping exact world transform!
function attach(child, parent) {
  if (!child || !parent) return;
  parent.updateMatrixWorld(true);
  child.updateMatrixWorld(true);
  parent.attach(child);
}

// === BUILD CHARACTER RIG HIERARCHY ===
const charRoot = new THREE.Group();
scene.add(charRoot);
const rig = {
  root: charRoot,
  torso: parts.char_torso,
  vest: parts.char_vest,
  vestStripe: parts.char_vest_stripe,
  head: parts.char_head,
  hair: parts.char_hair,
  helmet: parts.char_helmet,
  eyeL: parts.char_eye_l, eyeR: parts.char_eye_r,
  pupilL: parts.char_pupil_l, pupilR: parts.char_pupil_r,
  catchL: parts.char_catch_l, catchR: parts.char_catch_r,
  lidTopL: parts.char_lid_top_l, lidTopR: parts.char_lid_top_r,
  lidBotL: parts.char_lid_bot_l, lidBotR: parts.char_lid_bot_r,
  browL: parts.char_brow_l, browR: parts.char_brow_r,
  blushL: parts.char_blush_l, blushR: parts.char_blush_r,
  mouthSmile: parts.char_mouth_smile,
  mouthFrown: parts.char_mouth_frown,
  mouthShock: parts.char_mouth_shock,
  mouthTalk: parts.char_mouth_talk,
  teeth: parts.char_teeth, tongue: parts.char_tongue,
  sweatDrop: parts.char_sweat_drop,
  uarmL: parts.char_uarm_l, farmL: parts.char_farm_l,
  uarmR: parts.char_uarm_r, farmR: parts.char_farm_r,
  thighL: parts.char_thigh_l, shinL: parts.char_shin_l,
  thighR: parts.char_thigh_r, shinR: parts.char_shin_r,
  seed: 0.7,
};

// Re-parent properly
attach(rig.torso, charRoot);
attach(rig.thighL, charRoot); attach(rig.thighR, charRoot);
attach(rig.shinL, rig.thighL); attach(rig.shinR, rig.thighR);
attach(rig.vest, rig.torso); attach(rig.vestStripe, rig.torso);
attach(rig.head, rig.torso);
attach(rig.uarmL, rig.torso); attach(rig.uarmR, rig.torso);
attach(rig.farmL, rig.uarmL); attach(rig.farmR, rig.uarmR);
for (const k of ['hair','helmet','eyeL','eyeR','pupilL','pupilR','catchL','catchR','lidTopL','lidTopR','lidBotL','lidBotR','browL','browR','blushL','blushR','mouthSmile','mouthFrown','mouthShock','mouthTalk','teeth','tongue','sweatDrop']) {
  attach(rig[k], rig.head);
}
// Save base coords for face animations
for (const k of ['pupilL','pupilR','catchL','catchR','browL','browR','sweatDrop']) {
  if (rig[k]) {
    rig[k].userData.bx = rig[k].position.x;
    rig[k].userData.by = rig[k].position.y;
  }
}
// Prevent eyelid/pupil/catchlight z-fighting & clipping in Three.js!
for (const k of ['lidTopL','lidTopR','lidBotL','lidBotR']) {
  if (rig[k]) {
    rig[k].scale.set(1.12, 1.18, 1.14);
  }
}
for (const k of ['pupilL','pupilR']) {
  if (rig[k]) rig[k].position.z += 4.2;
}
for (const k of ['catchL','catchR']) {
  if (rig[k]) rig[k].position.z += 5.4;
}
if (rig.teeth) rig.teeth.position.z += 1.5;
if (rig.tongue) rig.tongue.position.z += 1.5;
if (rig.blushL) rig.blushL.position.z += 2.0;
if (rig.blushR) rig.blushR.position.z += 2.0;

// Parent handheld props to right forearm hand
const propShovel = parts.prop_shovel;
const propBucket = parts.prop_bucket;
const propPickaxe = parts.prop_pickaxe;
const propTablet = parts.prop_tablet;
for (const p of [propShovel, propBucket, propPickaxe, propTablet]) {
  if (!p) continue;
  rig.farmR.add(p);
  p.position.set(0, -68, 22);
  p.rotation.set(0.35, 0, -0.15);
  p.visible = false;
  addInkOutline(p, 2.2);
}
if (propBucket) { propBucket.rotation.set(0.6, 0, 0); propBucket.position.set(6, -64, 42); }
if (propTablet) { propTablet.rotation.set(-0.5, 0, 0); propTablet.position.set(0, -64, 34); }

// Add clean cartoon ink outlines to key solid silhouettes (Poly 2D Cartoon look!)
for (const k of ['char_torso','char_head','char_helmet','char_uarm_l','char_uarm_r','char_farm_l','char_farm_r','char_thigh_l','char_thigh_r','char_shin_l','char_shin_r','char_vest']) {
  if (parts[k]) addInkOutline(parts[k], 2.2);
}
for (const k of ['timber_rib_1','timber_rib_2','timber_rib_3','timber_rib_4','tbm_cutterhead','tbm_shield_back','tbm_erector_arm','tbm_screw_auger','tun_jetfan_housing','tun_jetfan_rotor','tun_portal','tun_keystone','car_a','car_b']) {
  if (parts[k]) addInkOutline(parts[k], 3.2);
}

// Group stage subsets
const grpSand = new THREE.Group();
const grpArch = new THREE.Group();
const grpTbm  = new THREE.Group();
const grpTun  = new THREE.Group();
const grpMtn  = new THREE.Group();
scene.add(grpSand, grpArch, grpTbm, grpTun, grpMtn);

for (const n of Object.keys(parts)) {
  if (n.startsWith('sand_')) grpSand.add(parts[n]);
  else if (n.startsWith('soil_') || n.startsWith('timber_')) grpArch.add(parts[n]);
  else if (n.startsWith('tbm_')) grpTbm.add(parts[n]);
  else if (n.startsWith('tun_')) grpTun.add(parts[n]);
  else if (n.startsWith('mtn_') || n.startsWith('tree_')) grpMtn.add(parts[n]);
}

// Re-parent car glass & wheels onto car_a / car_b!
attach(parts.car_a_glass, parts.car_a);
attach(parts.car_a_wheels, parts.car_a);
attach(parts.car_b_glass, parts.car_b);
attach(parts.car_b_wheels, parts.car_b);

// Also clone extra cars for busy highway finale!
const cars = [];
function addCarClone(src, laneZ, dir, phase, speed, bodyColor) {
  const c = src.clone(true);
  if (bodyColor) {
    c.traverse(o => { if (o.isMesh && o.name === src.name && o.material) { o.material = o.material.clone(); o.material.color.set(bodyColor); } });
  }
  // Headlights glow
  const hl = new THREE.Mesh(new THREE.BoxGeometry(8, 12, 58), new THREE.MeshBasicMaterial({ color: '#fff6b0' }));
  hl.position.set(dir > 0 ? 82 : -82, 22, 0);
  c.add(hl);
  scene.add(c);
  cars.push({ m: c, laneZ, dir, phase, speed });
}
parts.car_a.visible = false; parts.car_b.visible = false;
addCarClone(parts.car_a,  82,  1, 0.05, 0.22, '#ef4444');
addCarClone(parts.car_b,  82,  1, 0.55, 0.22, '#f59e0b');
addCarClone(parts.car_a, -82, -1, 0.25, 0.20, '#3b82f6');
addCarClone(parts.car_b, -82, -1, 0.72, 0.20, '#10b981');

// Attach tbm_disc_cutters onto tbm_cutterhead so all 18 spin together!
if (parts.tbm_disc_cutters && parts.tbm_cutterhead) {
  attach(parts.tbm_disc_cutters, parts.tbm_cutterhead);
}

// Tunnel LED ceiling light strips (sequentially light up in v12!)
const ledStrips = [];
for (let i = 0; i < 6; i++) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(92, 12, 28), new THREE.MeshStandardMaterial({ color: '#ffffff', emissive: '#fff4c8', emissiveIntensity: 0 }));
  m.position.set(-420 + i * 168, 492, -65);
  grpTun.add(m);
  ledStrips.push(m);
}

// Save original positions for clean deterministic resets
const sandRoofBaseY = parts.sand_mound_roof ? parts.sand_mound_roof.position.y : 280;
const mtnFrontBaseZ = parts.mtn_front ? parts.mtn_front.position.z : 0;
const mtnSnowFBaseZ = parts.mtn_snow_front ? parts.mtn_snow_front.position.z : 0;
const memBaseX = parts.tun_membrane ? parts.tun_membrane.position.x : 0;

// === DETERMINISTIC 3D FX POOLS ===
const rng = mulberry(42);

// 1. Dust / sand collapse grains & puffs
const sandGrains = [];
const grainGeo = new THREE.IcosahedronGeometry(14, 0);
const grainMat = new THREE.MeshStandardMaterial({ color: '#e6c57a', roughness: 0.92, flatShading: true });
for (let i = 0; i < 28; i++) {
  const m = new THREE.Mesh(grainGeo, grainMat);
  m.userData = { x: (rng() - 0.5) * 260, z: (rng() - 0.5) * 140, y0: 270 + rng() * 90, off: rng() * 0.9, s: 0.6 + rng() * 0.9 };
  m.visible = false;
  scene.add(m); sandGrains.push(m);
}

// 2. Water droplets (wet sand & groundwater seepage)
const waterDrops = [];
const dropGeo = new THREE.SphereGeometry(11, 8, 6);
const dropMat = new THREE.MeshStandardMaterial({ color: '#38bdf8', emissive: '#0284c7', emissiveIntensity: 0.4, roughness: 0.15 });
for (let i = 0; i < 24; i++) {
  const m = new THREE.Mesh(dropGeo, dropMat);
  m.userData = { x: (rng() - 0.5) * 440, z: -20 - rng() * 140, off: rng(), side: i % 2 === 0 ? 1 : -1 };
  m.visible = false;
  scene.add(m); waterDrops.push(m);
}

// 3. Arch force load arrows (orange glowing cones/bars curving left & right!)
const forceArrows = [];
const arrGeo = new THREE.ConeGeometry(22, 54, 6);
const arrMat = new THREE.MeshStandardMaterial({ color: '#ff6b3d', emissive: '#ff4500', emissiveIntensity: 1.8, roughness: 0.3 });
for (let i = 0; i < 12; i++) {
  const m = new THREE.Mesh(arrGeo, arrMat);
  m.visible = false;
  scene.add(m); forceArrows.push(m);
}

// 4. Crushed rock muck particles (flying off cutterhead, climbing screw auger, riding conveyor!)
const rockChips = [];
const rockGeo = new THREE.DodecahedronGeometry(16, 0);
const rockMat = new THREE.MeshStandardMaterial({ color: '#78716c', roughness: 0.92, flatShading: true });
for (let i = 0; i < 26; i++) {
  const m = new THREE.Mesh(rockGeo, rockMat);
  m.userData = { off: i / 26, r: 40 + rng() * 160, a: rng() * TAU };
  m.visible = false;
  scene.add(m); rockChips.push(m);
}

// 5. Exhaust smoke clouds (gray) & cyan fresh-air streamlines (jet fan!)
const smokePool = [];
const smokeGeo = new THREE.IcosahedronGeometry(34, 1);
const smokeMat = new THREE.MeshStandardMaterial({ color: '#64748b', roughness: 0.95, transparent: true, opacity: 0.72 });
for (let i = 0; i < 18; i++) {
  const m = new THREE.Mesh(smokeGeo, smokeMat);
  m.userData = { x: -340 + rng() * 720, y: 185 + rng() * 195, z: -80 + rng() * 150, off: rng() };
  m.visible = false;
  scene.add(m); smokePool.push(m);
}

const airStreaks = [];
const streakGeo = new THREE.BoxGeometry(90, 9, 9);
const streakMat = new THREE.MeshStandardMaterial({ color: '#38bdf8', emissive: '#00c8ff', emissiveIntensity: 2.0, transparent: true, opacity: 0.85 });
for (let i = 0; i < 14; i++) {
  const m = new THREE.Mesh(streakGeo, streakMat);
  m.userData = { y: 260 + (rng() - 0.5) * 180, z: -60 + rng() * 120, off: i / 14 };
  m.visible = false;
  scene.add(m); airStreaks.push(m);
}

// 6. Pickaxe sparks
const sparks = [];
const spkGeo = new THREE.OctahedronGeometry(10, 0);
const spkMat = new THREE.MeshStandardMaterial({ color: '#fde047', emissive: '#ffaa00', emissiveIntensity: 2.8 });
for (let i = 0; i < 10; i++) {
  const m = new THREE.Mesh(spkGeo, spkMat);
  m.userData = { a: rng() * TAU, v: 90 + rng() * 140 };
  m.visible = false;
  scene.add(m); sparks.push(m);
}

// === CARTOON FACE & ACTING HELPERS (Anti Idle Slop!) ===
function squashScale(mesh, s) {
  if (!mesh) return;
  const sy = Math.max(0.62, 1 + s);
  const sxz = 1 / Math.sqrt(sy);
  mesh.scale.set(sxz, sy, sxz);
}
function setCartoonFace(t, opts = {}) {
  const { emotion = 'neutral', gazeX = 0, gazeY = 0, talkAmp = 0, sweat = 0 } = opts;
  const blink = emotion !== 'shock' && emotion !== 'fear' && ((t + rig.seed) % 3.4) < 0.13;
  const lidMap = {
    neutral: [-0.62, 0.62], happy: [-0.54, 0.35], curious: [-0.30, 0.55],
    worried: [-0.40, 0.45], angry: [-0.18, 0.52], shock: [-0.95, 0.88], fear: [-0.10, 0.12],
  };
  const [lt, lb] = blink ? [0.08, -0.08] : (lidMap[emotion] || lidMap.neutral);
  if (rig.lidTopL) rig.lidTopL.rotation.x = lt;
  if (rig.lidTopR) rig.lidTopR.rotation.x = lt;
  if (rig.lidBotL) rig.lidBotL.rotation.x = lb;
  if (rig.lidBotR) rig.lidBotR.rotation.x = lb;

  const es = emotion === 'shock' ? 1.15 : 1.0;
  if (rig.eyeL) rig.eyeL.scale.setScalar(es);
  if (rig.eyeR) rig.eyeR.scale.setScalar(es);
  for (const p of [rig.pupilL, rig.pupilR]) {
    if (!p) continue;
    p.position.x = p.userData.bx + gazeX; p.position.y = p.userData.by + gazeY;
  }
  for (const c of [rig.catchL, rig.catchR]) {
    if (!c) continue;
    c.visible = !blink && emotion !== 'fear';
    c.position.x = c.userData.bx + gazeX * 0.85; c.position.y = c.userData.by + gazeY * 0.85;
  }
  const browMap = {
    neutral: [0, 0, 0, 0], happy: [2.2, 0.08, 2.2, -0.08], curious: [3.0, 0.18, -1.2, 0.12],
    worried: [2.4, 0.30, 2.4, -0.30], angry: [-2.2, -0.32, -2.2, 0.32], shock: [5.0, 0.28, 5.0, -0.28],
  };
  const [yl, rl, yr, rr] = browMap[emotion] || browMap.neutral;
  if (rig.browL) { rig.browL.position.y = rig.browL.userData.by + yl; rig.browL.rotation.z = rl; }
  if (rig.browR) { rig.browR.position.y = rig.browR.userData.by + yr; rig.browR.rotation.z = rr; }

  const talking = talkAmp > 0.1;
  const showShock = emotion === 'shock';
  const showSmile = !talking && !showShock && (emotion === 'happy' || emotion === 'neutral');
  const showFrown = !talking && !showShock && !showSmile;
  if (rig.mouthSmile) rig.mouthSmile.visible = showSmile;
  if (rig.mouthFrown) rig.mouthFrown.visible = showFrown;
  if (rig.mouthShock) rig.mouthShock.visible = showShock;
  if (rig.teeth) rig.teeth.visible = showShock;
  if (rig.tongue) rig.tongue.visible = showShock;
  if (rig.mouthTalk) { rig.mouthTalk.visible = talking && !showShock; rig.mouthTalk.scale.y = 0.3 + talkAmp * 1.3; }
  if (rig.sweatDrop) {
    rig.sweatDrop.visible = sweat > 0.02;
    rig.sweatDrop.scale.setScalar(sweat);
    rig.sweatDrop.position.y = rig.sweatDrop.userData.by - ((t * 14) % 10) * sweat;
  }
}

// === POST-PROCESSING (Lemo core/three/post.js: SSAA 2x + GTAO + DoF + Bloom!) ===
const post = makePost(renderer, scene, camera, W, H, {
  ssaa: 2,
  ao: true,
  aoRadius: 110,
  aoThickness: 1.0,
  aoScale: 2.2,
  aoAmt: 0.68,
});
post.bloom.strength = 0.22;
post.bloom.radius = 0.42;
post.bloom.threshold = 1.65;
post.vig.uniforms.amt.value = 0.18;

// === BUILD DENSE SFX EVENTS (≥ 55 hits for 103 s!) ===
const EV = [
  ...captionSfxEvents(CHUNKS, 2.0),
  { t: 0.25,  type: 'boing_pop' },
  { t: 2.80,  type: 'shovel_dig' },
  { t: 4.30,  type: 'shovel_dig' },
  { t: 5.70,  type: 'shovel_dig' },
  { t: 8.15,  type: 'sand_collapse' },
  { t: 8.65,  type: 'cut_whoosh' },
  { t: 10.20, type: 'cut_whoosh' },
  { t: 12.10, type: 'water_splash' },
  { t: 13.80, type: 'water_splash' },
  { t: 15.60, type: 'boing_pop' },
  { t: 17.85, type: 'sand_collapse' },
  { t: 19.25, type: 'cut_whoosh' },
  { t: 21.10, type: 'wood_clack' },
  { t: 22.10, type: 'wood_clack' },
  { t: 23.10, type: 'wood_clack' },
  { t: 24.40, type: 'boing_pop' },
  { t: 27.85, type: 'cut_whoosh' },
  { t: 31.40, type: 'boing_pop' },
  { t: 32.15, type: 'pickaxe_clink' },
  { t: 33.15, type: 'pickaxe_clink' },
  { t: 35.85, type: 'tbm_rumble' },
  { t: 38.45, type: 'cut_whoosh' },
  { t: 41.35, type: 'hydraulic_hiss' },
  { t: 44.80, type: 'tbm_rumble' },
  { t: 48.15, type: 'cut_whoosh' },
  { t: 51.20, type: 'boing_pop' },
  { t: 54.45, type: 'concrete_thud' },
  { t: 56.10, type: 'concrete_thud' },
  { t: 57.70, type: 'concrete_thud' },
  { t: 59.35, type: 'keystone_lock' },
  { t: 62.10, type: 'water_splash' },
  { t: 65.50, type: 'cut_whoosh' },
  { t: 69.35, type: 'fan_whoosh' },
  { t: 72.10, type: 'fan_whoosh' },
  { t: 76.60, type: 'boing_pop' },
  { t: 78.20, type: 'kw_pop' },
  { t: 79.90, type: 'cut_whoosh' },
  { t: 84.50, type: 'cut_whoosh' },
  { t: 86.20, type: 'car_pass' },
  { t: 89.40, type: 'car_pass' },
  { t: 93.55, type: 'boing_pop' },
  { t: 97.40, type: 'cut_whoosh' },
].sort((a, b) => a.t - b.t);

// Add subtle footstep hits during walking cues
for (let k = 0; k < 4; k++) EV.push({ t: +(28.5 + k * 0.45).toFixed(2), type: 'footstep', pan: 0.3 });
EV.sort((a, b) => a.t - b.t);

function evalShot(t) {
  const s = SHOTS.find(x => t >= x.t0 && t < x.t1) || SHOTS[SHOTS.length - 1];
  const u = ss(seg(t, s.t0, s.t1));
  return {
    pos: s.p0.map((v, i) => lerp(v, s.p1[i], u)),
    tgt: s.l0.map((v, i) => lerp(v, s.l1[i], u)),
    fov: s.fov || 40,
    faceFill: s.faceFill || 0.3,
  };
}

// === MAIN DETERMINISTIC RENDER FUNCTION ===
function renderAt(t) {
  // Poster hero shot: show clean highway portal + proud engineer + cruising cars!
  const tt = POSTER ? 89.5 : clamp(t, 0, DUR);

  // Determine stage visibility
  const inSand = tt < T.archStart;
  const inArch = tt >= T.archStart && tt < T.mtnIntro;
  const inMtn  = tt >= T.mtnIntro;
  const inTbm  = tt >= T.tbmReveal && tt < T.waterStart;
  const inWater = tt >= T.waterStart && tt < T.fanStart;
  const inFan   = tt >= T.fanStart && tt < T.safetyStart;
  const inSafe  = tt >= T.safetyStart && tt < T.finaleStart;
  const inFin   = tt >= T.finaleStart;

  // Dynamic sky & mood
  const subMode = inTbm || inWater || inFan || inSafe;
  scene.background = subMode ? SKY_SUB : SKY_DAY;
  hemi.intensity = subMode ? 0.56 : 0.68;
  sun.intensity  = subMode ? 1.55 : 1.92;
  groundMat.color.set(inSand ? '#dfd0a2' : inArch ? '#7e6346' : subMode ? '#293445' : '#6f9c54');

  grpSand.visible = inSand;
  grpArch.visible = inArch;
  grpMtn.visible  = inMtn;
  grpTbm.visible  = inTbm;
  grpTun.visible  = tt >= T.ringStart;

  // Hide/show subparts cleanly per stage
  if (parts.sand_mound_front) parts.sand_mound_front.visible = false; // live cutaway open!
  if (parts.tbm_shield_front) parts.tbm_shield_front.visible = false; // live cutaway open!
  if (parts.mtn_front) {
    const closeU = inFin ? ss(seg(tt, T.finaleStart, T.finaleStart + 1.6)) : 0;
    parts.mtn_front.visible = (tt < T.tbmReveal) || (closeU > 0.01);
    parts.mtn_front.position.z = mtnFrontBaseZ + (1 - closeU) * 140;
    if (parts.mtn_snow_front) {
      parts.mtn_snow_front.visible = parts.mtn_front.visible;
      parts.mtn_snow_front.position.z = mtnSnowFBaseZ + (1 - closeU) * 140;
    }
  }
  // Reset props visibility
  if (propShovel) propShovel.visible = false;
  if (propBucket) propBucket.visible = false;
  if (propPickaxe) propPickaxe.visible = false;
  if (propTablet) propTablet.visible = false;

  // Hide FX pools by default (important for GTAO!)
  for (const p of [...sandGrains, ...waterDrops, ...forceArrows, ...rockChips, ...smokePool, ...airStreaks, ...sparks]) p.visible = false;
  for (const c of cars) c.m.visible = false;
  sparkLight.intensity = 0; ledLight.intensity = 0;

  // Character costume: kid/explorer before mtnIntro, engineer (helmet + vest!) from mtnIntro onward
  const isEngineer = tt >= T.mtnIntro;
  if (rig.helmet) rig.helmet.visible = isEngineer;
  if (rig.hair)   rig.hair.visible   = !isEngineer;
  if (rig.vest)   rig.vest.visible   = isEngineer;
  if (rig.vestStripe) rig.vestStripe.visible = isEngineer;

  // Default character pose
  let cx = -320, cy = 0, cz = 190, cry = 0.55;
  let emotion = 'happy', gazeX = 0, gazeY = 0, sweat = 0, talkAmp = 0;
  let armL = 0.15, armR = -0.15, farmL = -0.25, farmR = -0.25, legBob = 0, torsoX = 0, headY = 0, sq = 0;
  let shakeAmp = 0, shakeDt = 0;

  // --- STAGE 1: SAND MOUND (v01–v03) ---
  if (inSand) {
    if (parts.sand_mound_roof) {
      parts.sand_mound_roof.position.y = sandRoofBaseY;
      parts.sand_mound_roof.rotation.set(0, 0, 0);
    }
    if (parts.sand_mound_back) parts.sand_mound_back.material.color.set(tt >= T.sandWet ? '#c49d56' : '#eed085');

    if (tt < T.sandCollapse) {
      // Digging with shovel
      propShovel.visible = true;
      const dig = Math.sin(tt * 5.2);
      armR = -0.95 + dig * 0.42; farmR = -0.55 + dig * 0.35;
      torsoX = 0.18 + dig * 0.06; sq = dig * 0.04;
      emotion = 'happy'; gazeX = 2;
    } else if (tt < T.sandWet) {
      // Dry sand collapse!
      const cd = clamp((tt - T.sandCollapse) / 0.55);
      if (parts.sand_mound_roof) {
        parts.sand_mound_roof.position.y = sandRoofBaseY - 122 * Math.pow(cd, 2);
        parts.sand_mound_roof.rotation.z = -0.18 * cd;
      }
      sandGrains.forEach(g => {
        const u = clamp((tt - T.sandCollapse - g.userData.off * 0.25) / 1.1);
        g.visible = u > 0 && u < 1;
        g.position.set(g.userData.x, g.userData.y0 - u * u * 260, g.userData.z);
        g.rotation.set(u * 4, u * 3, 0);
        g.scale.setScalar(g.userData.s * (1 - u * 0.5));
      });
      emotion = 'shock'; sweat = 1.0; armL = -1.9; armR = -1.9; farmL = -0.8; farmR = -0.8;
      sq = 0.12 * Math.exp(-(tt - T.sandCollapse) * 5) - 0.08 * Math.exp(-(tt - T.sandCollapse - 0.15) * 4);
      shakeAmp = 24; shakeDt = Math.max(0, tt - T.sandCollapse);
    } else if (tt < T.sandCrush) {
      // Wet sand pouring + success!
      propBucket.visible = true;
      armR = -1.3; farmR = -0.5; torsoX = 0.2;
      emotion = tt > 15.0 ? 'happy' : 'curious';
      if (tt < 15.2) {
        waterDrops.forEach((d, i) => {
          const u = ((tt * 1.9 + d.userData.off) % 1);
          d.visible = true;
          d.position.set(lerp(-260, -20, u), lerp(290, 220, u) - u * u * 80, lerp(160, 0, u));
        });
      }
    } else {
      // Still collapses when pressed / dried!
      const cd = clamp((tt - T.sandCrush) / 0.5);
      if (parts.sand_mound_roof) {
        parts.sand_mound_roof.position.y = sandRoofBaseY - 125 * Math.pow(cd, 2);
        parts.sand_mound_roof.rotation.z = 0.16 * cd;
      }
      sandGrains.forEach(g => {
        const u = clamp((tt - T.sandCrush - g.userData.off * 0.2) / 0.9);
        g.visible = u > 0 && u < 1;
        g.position.set(g.userData.x, g.userData.y0 - u * u * 250, g.userData.z);
        g.scale.setScalar(g.userData.s);
      });
      emotion = 'worried'; sweat = 0.85; armL = -1.1; armR = -1.1;
      shakeAmp = 18; shakeDt = Math.max(0, tt - T.sandCrush);
    }
  }

  // --- STAGE 2: TIMBER ARCH SUPPORT & FORCE ARROWS (v04) ---
  if (inArch) {
    cx = -420; cz = 210; cry = 0.72; emotion = 'happy';
    ['timber_rib_1','timber_rib_2','timber_rib_3','timber_rib_4','timber_lagging'].forEach((k, i) => {
      if (!parts[k]) return;
      const dt = tt - (T.archStart + i * 0.55);
      parts[k].visible = dt >= 0;
      const s = dt >= 0 ? spring(dt, 11, 0.48) : 0;
      parts[k].position.y = (1 - s) * 180;
    });
    // Glowing orange force load arrows curving down -> sideways along arch (facing camera!)
    forceArrows.forEach((a, i) => {
      a.visible = tt >= T.archStart + 1.8;
      const side = i % 2 === 0 ? 1 : -1;
      const u = ((tt * 0.65 + (i >> 1) / 6) % 1);
      const ang = lerp(0.12, Math.PI * 0.50, u) * side;
      const R = 192;
      a.position.set(-100 + (i % 3) * 100, 175 + Math.cos(ang) * R, 28 + Math.sin(ang) * R);
      a.rotation.set(Math.PI + ang * 0.9, 0, 0);
    });
    armR = -1.25; headY = -0.15;
  }

  // --- STAGE 3: MOUNTAIN INTRO + PICKAXE FAIL (v05) ---
  if (tt >= T.mtnIntro && tt < T.tbmReveal) {
    cx = 540; cz = 210; cry = -0.85;
    propPickaxe.visible = true;
    const hitCycle = ((tt - T.mtnIntro) * 2.2) % 1;
    const swing = hitCycle < 0.35 ? -Math.sin(hitCycle / 0.35 * Math.PI) : 0;
    armR = -1.4 + swing * 1.1; farmR = -0.4;
    if (tt >= 31.8 && tt < 34.0) {
      emotion = 'worried'; sweat = 0.8;
      const spT = (tt - 32.15) % 1.0;
      if (spT >= 0 && spT < 0.35) {
        sparkLight.position.set(440, 240, 160);
        sparkLight.intensity = 2.8 * (1 - spT / 0.35);
        sparks.forEach(s => {
          s.visible = true;
          s.position.set(440 + Math.cos(s.userData.a) * spT * 180, 240 + Math.sin(s.userData.a) * spT * 180, 165);
          s.scale.setScalar(1 - spT * 2.4);
        });
      }
    } else if (tt >= 34.0) {
      emotion = 'curious'; sweat = 0.4;
    }
  }

  // --- STAGE 4: REAL TBM CUTAWAY (v06–v09) ---
  if (inTbm) {
    cx = -460; cz = 320; cry = 0.65;
    propTablet.visible = true; armR = -0.75; farmR = -0.8; emotion = 'happy';
    // Cutterhead & 18 disc cutters spin!
    if (parts.tbm_cutterhead) parts.tbm_cutterhead.rotation.x = tt * 2.4;
    // Hydraulic thrust rods stroke forward/back!
    const stroke = Math.sin(tt * 2.0) * 28;
    if (parts.tbm_thrust_rods) parts.tbm_thrust_rods.position.x = -150 + stroke;
    // Screw auger rotates!
    if (parts.tbm_screw_auger) parts.tbm_screw_auger.rotation.x = tt * 6.0;
    // Rock chips & conveyor muck particles
    rockChips.forEach(r => {
      r.visible = true;
      if (tt < T.tbmMuck) {
        const u = (tt * 1.4 + r.userData.off) % 1;
        r.position.set(290 + u * 65, 265 + Math.sin(r.userData.a) * r.userData.r * (1 - u * 0.3), Math.cos(r.userData.a) * r.userData.r);
      } else {
        const u = (tt * 0.65 + r.userData.off) % 1;
        // Ride backward along screw auger -> conveyor belt!
        r.position.set(lerp(210, -610, u), u < 0.45 ? lerp(110, 232, u / 0.45) : 258, (r.userData.off - 0.5) * 44);
      }
      r.rotation.set(tt * 3 + r.userData.off * 5, tt * 2, 0);
    });
    // Erector arm & Precast Concrete Ring Assembly (v09)
    const showRing = tt >= T.ringStart;
    if (parts.tun_ring_back) parts.tun_ring_back.visible = showRing;
    ['tun_seg_0','tun_seg_1','tun_seg_2','tun_seg_3','tun_seg_4','tun_keystone'].forEach((k, i) => {
      if (!parts[k]) return;
      parts[k].visible = showRing;
      if (showRing) {
        const dt = tt - (T.ringStart + i * 0.85);
        const s = dt >= 0 ? spring(dt, 10, 0.46) : 0;
        parts[k].scale.setScalar(0.01 + s * 0.99);
        parts[k].position.y = 265 + (1 - s) * (k === 'tun_keystone' ? 140 : -90);
      }
    });
    if (parts.tbm_erector_arm) {
      parts.tbm_erector_arm.rotation.x = showRing ? Math.sin((tt - T.ringStart) * 1.1) * 1.6 : 0;
    }
    if (parts.tun_keystone && showRing && tt > T.ringStart + 4.4) {
      const fl = Math.max(0, 1 - (tt - (T.ringStart + 4.4)) * 1.4);
      parts.tun_keystone.material.emissive.set('#22c55e');
      parts.tun_keystone.material.emissiveIntensity = fl * 1.6;
    }
  } else if (tt >= T.ringStart) {
    // Keep cutaway 100% OPEN in water/fan/safety: show ONLY tun_ring_back + tun_keystone so membrane, drains, jet fan & evac door are crystal clear!
    if (parts.tun_ring_back) parts.tun_ring_back.visible = true;
    ['tun_seg_0','tun_seg_1','tun_seg_2','tun_seg_3','tun_seg_4','tun_keystone'].forEach(k => {
      if (!parts[k]) return;
      parts[k].visible = inFin ? true : (k === 'tun_keystone');
      parts[k].scale.setScalar(1);
      parts[k].position.y = 265;
    });
  }

  // --- STAGE 5: WATERPROOFING MEMBRANE & DRAINAGE (v10) ---
  if (parts.tun_membrane) {
    parts.tun_membrane.visible = tt >= T.waterStart;
    const mu = clamp((tt - T.waterStart) / 1.4);
    parts.tun_membrane.position.x = memBaseX - (1 - ss(mu)) * 420;
  }
  if (parts.tun_drain_l) parts.tun_drain_l.visible = tt >= T.waterStart;
  if (parts.tun_drain_r) parts.tun_drain_r.visible = tt >= T.waterStart;
  if (inWater) {
    cx = -420; cz = 320; cry = 0.7; emotion = 'happy';
    waterDrops.forEach((d, i) => {
      const u = ((tt * 1.2 + d.userData.off) % 1);
      d.visible = true;
      if (i < 12) {
        // Seepage blocked by membrane -> falls along outside edge
        d.position.set(d.userData.x, lerp(560, 140, u), -210 - Math.sin(u * Math.PI) * 35);
      } else {
        // Flowing cleanly through drain pipe!
        d.position.set(lerp(-320, 320, u), 94, i % 2 === 0 ? -206 : 206);
      }
    });
  }

  // --- STAGE 6: JET FAN VENTILATION & SMOKE CLEARING (v11) ---
  if (parts.tun_jetfan_housing) parts.tun_jetfan_housing.visible = tt >= T.fanStart;
  if (parts.tun_jetfan_rotor) {
    parts.tun_jetfan_rotor.visible = tt >= T.fanStart;
    parts.tun_jetfan_rotor.rotation.x = tt >= T.fanStart + 1.1 ? tt * 22.0 : 0;
  }
  if (inFan) {
    cx = -410; cz = 300; cry = 0.7; emotion = 'happy';
    const fanOn = clamp((tt - (T.fanStart + 1.4)) / 3.2);
    smokePool.forEach(s => {
      const push = fanOn * 640 * ((tt * 0.4 + s.userData.off) % 1);
      s.visible = true;
      s.position.set(s.userData.x + push, s.userData.y, s.userData.z);
      s.scale.setScalar((1 - fanOn * 0.6) * (0.7 + 0.3 * Math.sin(tt * 3 + s.userData.off * 8)));
    });
    if (fanOn > 0.05) {
      airStreaks.forEach(st => {
        const u = (tt * 1.45 + st.userData.off) % 1;
        st.visible = true;
        st.position.set(lerp(-420, 560, u), st.userData.y, st.userData.z);
      });
    }
  }

  // --- STAGE 7 & FINALE: LIGHTING, EVAC DOOR, PORTAL & CRUISING CARS (v12–v14) ---
  if (parts.tun_road_deck) parts.tun_road_deck.visible = tt >= T.safetyStart;
  if (parts.tun_road_stripes) parts.tun_road_stripes.visible = tt >= T.safetyStart;
  if (parts.tun_evac_frame) parts.tun_evac_frame.visible = tt >= T.safetyStart;
  if (parts.tun_evac_door) parts.tun_evac_door.visible = tt >= T.safetyStart;
  if (parts.tun_evac_sign) parts.tun_evac_sign.visible = tt >= T.safetyStart;
  if (parts.tun_portal) parts.tun_portal.visible = tt >= T.safetyStart;
  if (parts.tun_portal_sign) parts.tun_portal_sign.visible = tt >= T.safetyStart;

  if (inSafe || inFin) {
    ledStrips.forEach((m, i) => {
      const on = clamp((tt - (T.safetyStart + i * 0.42)) / 0.35);
      m.material.emissiveIntensity = on * 2.2;
    });
    ledLight.intensity = 1.6;
  }
  if (inSafe) {
    cx = -320; cz = 190; cry = 0.6; emotion = 'happy'; armR = -1.6;
  }
  if (inFin) {
    // Hero Engineer proudly waving right OUTSIDE the modern highway tunnel portal wing wall!
    cx = 665; cz = 355; cry = 0.35; emotion = 'happy';
    const wave = Math.sin(tt * 8.0) * 0.32;
    armR = -2.35 + wave; farmR = -0.35 + wave * 0.5;
    sq = Math.sin(tt * 3.0) * 0.02;
    cars.forEach(c => {
      c.m.visible = true;
      const u = (tt * c.speed + c.phase) % 1;
      const x = c.dir > 0 ? lerp(-680, 980, u) : lerp(980, -680, u);
      c.m.position.set(x, 118, c.laneZ);
      c.m.rotation.y = c.dir > 0 ? 0 : Math.PI;
    });
  }

  // Apply Character Root & Joint Transforms (with delayed follow-through!)
  charRoot.position.set(cx, 0, cz);
  charRoot.rotation.y = cry;
  if (rig.torso) { rig.torso.rotation.x = torsoX; squashScale(rig.torso, sq); }
  if (rig.head)  { rig.head.rotation.y = headY + Math.sin(tt * 1.1) * 0.05; }
  if (rig.uarmL) rig.uarmL.rotation.x = armL;
  if (rig.uarmR) rig.uarmR.rotation.x = armR;
  if (rig.farmL) rig.farmL.rotation.x = farmL;
  if (rig.farmR) rig.farmR.rotation.x = farmR;
  if (rig.thighL) rig.thighL.rotation.x = legBob;
  if (rig.thighR) rig.thighR.rotation.x = -legBob;

  // Lip-sync pulse while VO speaks
  const speaking = VO.some(v => tt >= v.t0 && tt <= v.t1);
  if (speaking && emotion === 'neutral') talkAmp = 0.4 + 0.5 * Math.abs(Math.sin(tt * 16));
  setCartoonFace(tt, { emotion, gazeX, gazeY, talkAmp, sweat });

  // Evaluate Multi-Shot Camera + Optional Shake
  const sh = evalShot(tt);
  const shX = shakeAmp > 0 ? (Math.sin(tt * 53) * 0.6 + Math.sin(tt * 31) * 0.4) * shakeAmp * Math.exp(-shakeDt * 4.5) : 0;
  const shY = shakeAmp > 0 ? (Math.cos(tt * 47) * 0.6 + Math.sin(tt * 29) * 0.4) * shakeAmp * Math.exp(-shakeDt * 4.5) : 0;
  camera.fov = sh.fov;
  camera.updateProjectionMatrix();
  camera.position.set(sh.pos[0] + shX, sh.pos[1] + shY, sh.pos[2]);
  camera.lookAt(sh.tgt[0], sh.tgt[1], sh.tgt[2]);

  // Face fill light tracks character face on close-ups!
  faceFill.position.set(cx + 120, 420, cz + 290);
  faceFill.intensity = sh.faceFill * 0.85;

  // Update DoF focus distance dynamically
  const dist = camera.position.distanceTo(new THREE.Vector3(...sh.tgt));
  post.dof.focus = dist;
  post.dof.maxCoc = dist < 900 ? 6 : 0;

  // Hide stiff 3D cylinder character permanently — replaced by ultra-fluid 2D Expressive Stickman!
  charRoot.visible = false;

  post.composer.render();
  ov.clearRect(0, 0, W, H);
  drawStickman2D(ov, tt, camera, { poster: POSTER });
  drawOverlay(ov, tt, { nosub: NOSUB, poster: POSTER, skipClear: true });
}

await document.fonts.ready;
window.DUR = DUR;
window.EV = EV;
window.TEXTS = t => getTextsAt(t);
window.render = renderAt;
window.READY = true;
renderAt(POSTER ? 89.5 : 0);
