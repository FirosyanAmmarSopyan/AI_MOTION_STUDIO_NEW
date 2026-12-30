import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RGBELoader } from 'three/addons/loaders/RGBELoader.js';
import { makePost } from '/core/three/post.js';
import { seg, clamp, ss } from '/core/lib.js';
import { DUR, VO, STAGE_LABELS, evalShot } from './timeline.js';
import { buildCaptionChunks, captionSfxEvents, drawOverlay } from './overlay.js';

const W = 1080, H = 1920;
const canvas = document.getElementById('gl');
const ov = document.getElementById('ov');
const ovCtx = ov.getContext('2d');

const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance' });
renderer.setSize(W, H, false);
renderer.setPixelRatio(1);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.08;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;

const scene = new THREE.Scene();

// Rich twilight-blue night sky gradient (inspired by HOWCOME night scenes 1:28-1:37)
{
  const skyC = document.createElement('canvas');
  skyC.width = 16; skyC.height = 256;
  const sctx = skyC.getContext('2d');
  const gr = sctx.createLinearGradient(0, 0, 0, 256);
  gr.addColorStop(0.0, '#0d1e33');
  gr.addColorStop(0.55, '#193245');
  gr.addColorStop(1.0, '#234042');
  sctx.fillStyle = gr;
  sctx.fillRect(0, 0, 16, 256);
  const skyTex = new THREE.CanvasTexture(skyC);
  skyTex.colorSpace = THREE.SRGBColorSpace;
  scene.background = skyTex;
}
scene.fog = new THREE.FogExp2(0x182f3c, 0.000072);

const camera = new THREE.PerspectiveCamera(44, W / H, 80, 60000);

// Smooth Painted PBR Textures (wood grain, mossy stone, fabric weave, mud road)
function makeWoodTexture() {
  const c = document.createElement('canvas');
  c.width = 256; c.height = 256;
  const ctx = c.getContext('2d');
  ctx.fillStyle = '#523421';
  ctx.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 42; i++) {
    ctx.fillStyle = i % 2 === 0 ? 'rgba(32,18,10,0.28)' : 'rgba(110,74,46,0.18)';
    ctx.fillRect(0, i * 6, 256, 3);
  }
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  return tex;
}

function makeGrassTexture() {
  const c = document.createElement('canvas');
  c.width = 256; c.height = 256;
  const ctx = c.getContext('2d');
  ctx.fillStyle = '#2b4730';
  ctx.fillRect(0, 0, 256, 256);
  const patches = [
    [40, 50, 70, '#345739'], [170, 110, 85, '#223a26'],
    [90, 190, 75, '#3b613f'], [210, 210, 65, '#243d28']
  ];
  for (const [x, y, r, col] of patches) {
    const g = ctx.createRadialGradient(x, y, 5, x, y, r);
    g.addColorStop(0, col);
    g.addColorStop(1, 'rgba(43,71,48,0)');
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, 256, 256);
  }
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(14, 10);
  return tex;
}

function makeRoadTexture() {
  const c = document.createElement('canvas');
  c.width = 512; c.height = 512;
  const ctx = c.getContext('2d');
  const gr = ctx.createLinearGradient(0, 0, 0, 512);
  gr.addColorStop(0.0, '#2c4730');
  gr.addColorStop(0.14, '#473626');
  gr.addColorStop(0.32, '#57422f');
  gr.addColorStop(0.50, '#4a3827');
  gr.addColorStop(0.68, '#57422f');
  gr.addColorStop(0.86, '#473626');
  gr.addColorStop(1.0, '#2c4730');
  ctx.fillStyle = gr;
  ctx.fillRect(0, 0, 512, 512);
  ctx.fillStyle = 'rgba(28, 20, 14, 0.32)';
  ctx.fillRect(0, 155, 512, 24);
  ctx.fillRect(0, 332, 512, 24);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(12, 1);
  return tex;
}

const woodTex = makeWoodTexture();
const grassTex = makeGrassTexture();
const roadTex = makeRoadTexture();

// Ground & Village Road (Soft PBR, zero white-noise sand grains!)
const ground = new THREE.Mesh(
  new THREE.PlaneGeometry(45000, 24000),
  new THREE.MeshStandardMaterial({ map: grassTex, roughness: 0.88, metalness: 0.02 })
);
ground.rotation.x = -Math.PI / 2;
ground.receiveShadow = true;
scene.add(ground);

const road = new THREE.Mesh(
  new THREE.PlaneGeometry(42000, 3400),
  new THREE.MeshStandardMaterial({ map: roadTex, roughness: 0.62, metalness: 0.05 })
);
road.rotation.x = -Math.PI / 2;
road.position.y = 4;
road.receiveShadow = true;
scene.add(road);

// Procedural Instancing: Soft stylized grass tufts & rounded river/roadside stones
{
  const grassGeo = new THREE.ConeGeometry(65, 165, 6);
  grassGeo.translate(0, 82, 0);
  const grassInst = new THREE.InstancedMesh(
    grassGeo,
    new THREE.MeshStandardMaterial({ color: 0x345938, roughness: 0.85 }),
    260
  );
  const stoneGeo = new THREE.DodecahedronGeometry(95, 1);
  stoneGeo.scale(1.3, 0.65, 1.0);
  const stoneInst = new THREE.InstancedMesh(
    stoneGeo,
    new THREE.MeshStandardMaterial({ color: 0x5c665f, roughness: 0.85 }),
    90
  );
  const dummy = new THREE.Object3D();
  let s = 98765;
  const rnd = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };
  for (let i = 0; i < 260; i++) {
    const side = i % 2 === 0 ? 1 : -1;
    dummy.position.set(-9000 + rnd() * 21000, 0, side * (1750 + rnd() * 3800));
    dummy.rotation.set((rnd() - 0.5) * 0.25, rnd() * Math.PI * 2, (rnd() - 0.5) * 0.25);
    const sc = 0.7 + rnd() * 1.1;
    dummy.scale.set(sc, sc, sc);
    dummy.updateMatrix();
    grassInst.setMatrixAt(i, dummy.matrix);
  }
  for (let i = 0; i < 90; i++) {
    const side = i % 2 === 0 ? 1 : -1;
    dummy.position.set(-8000 + rnd() * 19500, 20, side * (1550 + rnd() * 1200));
    dummy.rotation.set(rnd(), rnd() * Math.PI * 2, rnd());
    const sc = 0.5 + rnd() * 0.9;
    dummy.scale.set(sc, sc, sc);
    dummy.updateMatrix();
    stoneInst.setMatrixAt(i, dummy.matrix);
  }
  grassInst.receiveShadow = true;
  stoneInst.castShadow = true;
  stoneInst.receiveShadow = true;
  scene.add(grassInst);
  scene.add(stoneInst);
}

// Bright Full Moon in Night Sky (like 1:28 in reference!)
const moonDisc = new THREE.Mesh(
  new THREE.SphereGeometry(900, 24, 16),
  new THREE.MeshBasicMaterial({ color: 0xfff8e6, fog: false })
);
moonDisc.position.set(14000, 8200, -14000);
scene.add(moonDisc);

// Lighting: Crisp HOWCOME-style night illumination (clear, atmospheric, never pitch-black!)
const hemiLight = new THREE.HemisphereLight(0x618cb8, 0x2c4030, 0.95);
scene.add(hemiLight);

const moonLight = new THREE.DirectionalLight(0xc2dcf5, 2.15);
moonLight.position.set(-4500, 9200, 5500);
moonLight.castShadow = true;
moonLight.shadow.mapSize.set(2048, 2048);
moonLight.shadow.camera.near = 500;
moonLight.shadow.camera.far = 26000;
moonLight.shadow.camera.left = -12000;
moonLight.shadow.camera.right = 12000;
moonLight.shadow.camera.top = 7000;
moonLight.shadow.camera.bottom = -7000;
moonLight.shadow.bias = -0.0005;
scene.add(moonLight);

const rimLight = new THREE.DirectionalLight(0x7cd4c0, 0.95);
rimLight.position.set(5500, 3800, -6500);
scene.add(rimLight);

// Practical PointLights (warm golden oil lamps)
const roadLampLight = new THREE.PointLight(0xffa442, 2.6, 4600, 0);
roadLampLight.position.set(-4060, 2040, 1800);
scene.add(roadLampLight);

const andongLanternLight = new THREE.PointLight(0xff9e38, 2.8, 3800, 0);
scene.add(andongLanternLight);

// Subtle Volumetric Light Cones
const coneMat = new THREE.MeshBasicMaterial({
  color: 0xffb258,
  transparent: true,
  opacity: 0.045,
  blending: THREE.AdditiveBlending,
  depthWrite: false,
  side: THREE.DoubleSide
});
const roadLampCone = new THREE.Mesh(new THREE.ConeGeometry(900, 2100, 18, 1, true), coneMat);
roadLampCone.position.set(-4060, 1020, 1800);
scene.add(roadLampCone);

// Subtle Mist / Firefly Particles
const mistGroup = new THREE.Group();
const mistGeo = new THREE.SphereGeometry(24, 8, 6);
const mistMat = new THREE.MeshBasicMaterial({ color: 0xb8e6d8, transparent: true, opacity: 0.25 });
const mistParticles = [];
for (let i = 0; i < 42; i++) {
  const m = new THREE.Mesh(mistGeo, mistMat);
  m.userData = {
    x0: -6500 + (i * 397) % 17000,
    y0: 160 + (i * 173) % 1500,
    z0: -2600 + ((i * 613) % 5200),
    sp: 0.4 + (i % 5) * 0.18,
    ph: i * 0.7
  };
  mistGroup.add(m);
  mistParticles.push(m);
}
scene.add(mistGroup);

// Load HDRI & GLB (Soft PBR Materials!)
const pmrem = new THREE.PMREMGenerator(renderer);
const hdr = await new RGBELoader().loadAsync('/core/assets/polyhaven/photo_studio_loft_hall_2k.hdr');
scene.environment = pmrem.fromEquirectangular(hdr).texture;
scene.environmentIntensity = 0.42;
hdr.dispose();
pmrem.dispose();

const gltf = await new GLTFLoader().loadAsync('./assets/scene.glb');
const model = gltf.scene;
model.scale.setScalar(1000);
model.traverse(o => {
  if (o.isMesh) {
    o.castShadow = true;
    o.receiveShadow = true;
    if (o.material) {
      o.material = o.material.clone();
      if (o.material.name === 'wood_old' || o.material.name === 'wood_carved') {
        o.material.map = woodTex;
        o.material.roughness = 0.72;
      } else if (o.material.name === 'kafan' || o.material.name === 'hero_skin') {
        o.material.roughness = 0.65;
      } else if (o.material.name === 'stone_moss') {
        o.material.roughness = 0.85;
      }
    }
  }
});
scene.add(model);

const parts = {};
model.traverse(o => { if (o.name) parts[o.name] = o; });

const andongRig = new THREE.Group();
andongRig.scale.setScalar(1000);
scene.add(andongRig);
for (const n of [
  'andong_chassis', 'andong_canopy_back', 'andong_curtain_front',
  'andong_wheel_bl', 'andong_wheel_br', 'andong_wheel_fl', 'andong_wheel_fr',
  'andong_lantern', 'kusir_body', 'kusir_head',
  'pocong_1_body', 'pocong_1_knot', 'pocong_2_body', 'pocong_2_knot',
  'horse_body', 'horse_head', 'horse_leg_fl', 'horse_leg_fr', 'horse_leg_bl', 'horse_leg_br'
]) {
  if (parts[n]) andongRig.add(parts[n]);
}

const heroRig = new THREE.Group();
scene.add(heroRig);
const heroInner = new THREE.Group();
heroInner.scale.setScalar(1000);
heroInner.position.set(0, 0, -2400);
heroRig.add(heroInner);
for (const n of [
  'hero_torso', 'hero_head', 'hero_eye_l', 'hero_eye_r', 'hero_pupil_l', 'hero_pupil_r',
  'hero_catch_l', 'hero_catch_r', 'hero_lid_top_l', 'hero_lid_top_r', 'hero_brow_l', 'hero_brow_r',
  'hero_mouth_frown', 'hero_mouth_shock', 'hero_uarm_l', 'hero_uarm_r', 'hero_farm_l', 'hero_farm_r',
  'hero_thigh_l', 'hero_thigh_r', 'hero_shin_l', 'hero_shin_r'
]) {
  if (parts[n]) heroInner.add(parts[n]);
}
// Parent lower limbs to upper limbs so knees/elbows stay attached during walk!
if (parts['hero_thigh_l'] && parts['hero_shin_l']) parts['hero_thigh_l'].attach(parts['hero_shin_l']);
if (parts['hero_thigh_r'] && parts['hero_shin_r']) parts['hero_thigh_r'].attach(parts['hero_shin_r']);
if (parts['hero_uarm_l'] && parts['hero_farm_l']) parts['hero_uarm_l'].attach(parts['hero_farm_l']);
if (parts['hero_uarm_r'] && parts['hero_farm_r']) parts['hero_uarm_r'].attach(parts['hero_farm_r']);

const bellGroup = new THREE.Group();
bellGroup.scale.setScalar(1000);
scene.add(bellGroup);
const bellMesh = parts['andong_bell'];
if (bellMesh) bellGroup.add(bellMesh);

// Post-Processing: SSAA 2x + GTAO + subtle Bloom, sharp focus (no blurry DoF!)
const post = makePost(renderer, scene, camera, W, H, { ssaa: 2, ao: true, aoRadius: 150, aoAmt: 0.68 });
post.bloom.threshold = 1.55;
post.bloom.strength = 0.45;
if (post.dof) post.dof.maxCoc = 0;

const CHUNKS = buildCaptionChunks(VO);
let lastTexts = [];

const EV = [];
EV.push({ t: 16.5, type: 'horse_hooves', dur: 12.5 });
EV.push({ t: 17.2, type: 'bell_ring' });
EV.push({ t: 24.0, type: 'bell_ring' });
EV.push({ t: 31.0, type: 'wood_creak' });
EV.push({ t: 35.0, type: 'lantern_creak' });
EV.push({ t: 39.8, type: 'curtain_rustle' });
EV.push({ t: 44.5, type: 'sting' });
EV.push({ t: 46.2, type: 'sub_drop' });
EV.push({ t: 56.0, type: 'knot_untie' });
EV.push({ t: 58.5, type: 'knot_untie' });
EV.push({ t: 62.5, type: 'horse_hooves', dur: 9.0 });
EV.push({ t: 65.0, type: 'bell_ring' });
EV.push({ t: 74.0, type: 'vanish_whoosh' });
EV.push({ t: 76.2, type: 'bell_drop' });
EV.push({ t: 81.8, type: 'sting' });
EV.push({ t: 82.4, type: 'horse_hooves', dur: 3.5 });
for (const ke of captionSfxEvents(CHUNKS)) EV.push(ke);

window.DUR = DUR;
window.EV = EV;
window.CHUNKS = CHUNKS;
window.TEXTS = () => lastTexts;

function setAndongOpacity(alpha) {
  andongRig.traverse(o => {
    if (o.isMesh && o.material) {
      o.material.transparent = alpha < 0.99;
      o.material.opacity = alpha;
    }
  });
}

window.render = function(t) {
  const cam = evalShot(t);
  const shake = (t >= 44.5 && t <= 47.5) || (t >= 81.8 && t <= 86.0) ? 12 : 0;
  camera.position.set(
    cam.pos[0] + Math.sin(t * 23) * shake,
    cam.pos[1] + Math.cos(t * 19) * shake,
    cam.pos[2]
  );
  camera.lookAt(cam.tgt[0], cam.tgt[1], cam.tgt[2]);

  let andongX = -14500;
  if (t < 15.0) {
    andongX = -14500;
  } else if (t < 30.5) {
    andongX = -6200 + ss(seg(t, 15.0, 30.5)) * 6200;
  } else if (t < 61.5) {
    andongX = 0;
  } else if (t < 74.5) {
    andongX = ss(seg(t, 61.5, 74.5)) * 9600;
  } else if (t < 82.0) {
    andongX = 11000;
  } else {
    andongX = 4200;
  }
  andongRig.position.set(andongX, 0, 0);

  const vanishAlpha = (t >= 71.0 && t <= 76.0) ? 1 - ss(seg(t, 71.0, 74.5)) : (t > 76.0 && t < 81.8 ? 0 : 1);
  setAndongOpacity(vanishAlpha);
  andongRig.visible = vanishAlpha > 0.02;

  const wheelAngle = (andongX / 500) + (t >= 54.8 && t <= 61.5 ? seg(t, 54.8, 61.5) * Math.PI * 4 : 0);
  for (const wn of ['andong_wheel_bl', 'andong_wheel_br', 'andong_wheel_fl', 'andong_wheel_fr']) {
    if (parts[wn]) parts[wn].rotation.z = -wheelAngle;
  }

  const k1 = ss(seg(t, 55.5, 58.0));
  const k2 = ss(seg(t, 58.2, 60.8));
  if (parts['pocong_1_knot']) {
    parts['pocong_1_knot'].position.y = 1.9 + k1 * 0.48;
    parts['pocong_1_knot'].rotation.y = k1 * 2.4;
    parts['pocong_1_knot'].scale.setScalar(Math.max(0.01, 1 - k1 * 0.85));
  }
  if (parts['pocong_2_knot']) {
    parts['pocong_2_knot'].position.y = 1.9 + k2 * 0.48;
    parts['pocong_2_knot'].rotation.y = -k2 * 2.4;
    parts['pocong_2_knot'].scale.setScalar(Math.max(0.01, 1 - k2 * 0.85));
  }

  if (parts['andong_curtain_front']) {
    const cOpen = ss(seg(t, 39.2, 43.8));
    parts['andong_curtain_front'].rotation.x = -cOpen * 1.38;
  }

  if (parts['andong_lantern']) {
    const sway = Math.sin(t * 2.8) * (t >= 34.0 && t <= 40.0 ? 0.24 : 0.08);
    parts['andong_lantern'].rotation.z = sway;
  }
  andongLanternLight.position.set(andongX + 480, 1580, 590);
  andongLanternLight.intensity = vanishAlpha * (2.4 + 0.55 * Math.sin(t * 17.3) * Math.cos(t * 11.1));
  roadLampLight.intensity = 2.2 + 0.35 * Math.sin(t * 13.7);

  const isMoving = (t >= 15.0 && t <= 30.5) || (t >= 61.5 && t <= 74.5);
  const stride = isMoving ? Math.sin(t * 9.5) * 0.42 : Math.sin(t * 1.8) * 0.05;
  if (parts['horse_leg_fl']) parts['horse_leg_fl'].rotation.z = stride;
  if (parts['horse_leg_fr']) parts['horse_leg_fr'].rotation.z = -stride;
  if (parts['horse_leg_bl']) parts['horse_leg_bl'].rotation.z = -stride * 0.9;
  if (parts['horse_leg_br']) parts['horse_leg_br'].rotation.z = stride * 0.9;
  if (parts['horse_head']) parts['horse_head'].rotation.z = Math.sin(t * 2.4) * 0.06;

  if (bellMesh) {
    if (t < 74.0) {
      bellGroup.position.set(andongX, 0, 0);
      bellGroup.rotation.set(0, 0, Math.sin(t * 5.2) * 0.14);
    } else if (t < 76.2) {
      const drop = ss(seg(t, 74.0, 75.8));
      bellGroup.position.set(8450 - 480, -drop * 1240, 560 - 120);
      bellGroup.rotation.set(drop * 1.2, 0, drop * 0.6);
    } else {
      const pick = ss(seg(t, 79.5, 81.2));
      bellGroup.position.set(8450 - 480 - pick * 320, -1240 + pick * 920, 440 - pick * 240);
      bellGroup.rotation.set(1.2 * (1 - pick), 0, 0.6 * (1 - pick));
    }
  }

  let hx = -4800, hz = 1650, hyRot = -Math.PI * 0.5, walkPhase = 0;
  if (t < 10.5) {
    hx = -4800 + ss(seg(t, 2.0, 10.5)) * 1800;
    walkPhase = t * 5.2;
    hyRot = -Math.PI * 0.5;
  } else if (t < 15.0) {
    hx = -3000;
    hyRot = -Math.PI * 0.5 + ss(seg(t, 10.5, 12.0)) * 0.7;
  } else if (t < 39.0) {
    hx = -3000 + ss(seg(t, 18.0, 38.0)) * 2200;
    walkPhase = t * 4.4;
    hyRot = -Math.PI * 0.25;
  } else if (t < 44.5) {
    hx = -800 + ss(seg(t, 39.0, 43.0)) * 380;
    walkPhase = t * 3.8;
    hyRot = -0.15;
  } else if (t < 75.5) {
    hx = -420;
    hyRot = -0.15;
  } else if (t < 82.0) {
    hx = 7950;
    hz = 200;
    hyRot = -Math.PI * 0.5;
  } else {
    hx = 7950;
    hz = 200;
    hyRot = Math.PI * 0.5;
  }
  heroRig.position.set(hx, 0, hz);
  heroRig.rotation.y = hyRot;

  const isHeroWalk = (t < 10.5) || (t >= 18.0 && t < 43.0);
  const legSw = isHeroWalk ? Math.sin(walkPhase) * 0.45 : 0;
  if (parts['hero_thigh_l']) parts['hero_thigh_l'].rotation.x = legSw;
  if (parts['hero_thigh_r']) parts['hero_thigh_r'].rotation.x = -legSw;
  if (parts['hero_shin_l']) parts['hero_shin_l'].rotation.x = Math.max(0, -legSw * 0.8);
  if (parts['hero_shin_r']) parts['hero_shin_r'].rotation.x = Math.max(0, legSw * 0.8);
  if (parts['hero_uarm_l']) parts['hero_uarm_l'].rotation.x = -legSw * 0.65;
  if (parts['hero_uarm_r']) parts['hero_uarm_r'].rotation.x = legSw * 0.65;

  const isShock = (t >= 44.5 && t <= 53.0) || (t >= 81.8);
  if (parts['hero_mouth_shock']) parts['hero_mouth_shock'].visible = isShock;
  if (parts['hero_mouth_frown']) parts['hero_mouth_frown'].visible = !isShock;

  const blink = (t % 3.4) > 3.26 ? 1 : 0;
  if (parts['hero_lid_top_l']) parts['hero_lid_top_l'].rotation.x = blink ? -0.65 : (isShock ? 0.25 : -0.05);
  if (parts['hero_lid_top_r']) parts['hero_lid_top_r'].rotation.x = blink ? -0.65 : (isShock ? 0.25 : -0.05);

  for (const m of mistParticles) {
    const u = m.userData;
    m.position.set(u.x0 + Math.sin(t * u.sp + u.ph) * 260, u.y0 + Math.cos(t * 0.5 + u.ph) * 90, u.z0);
  }

  post.composer.render();
  lastTexts = drawOverlay(ovCtx, t, DUR, VO, CHUNKS, STAGE_LABELS, W, H);
};

await document.fonts.ready;
window.READY = true;
window.render(0);
