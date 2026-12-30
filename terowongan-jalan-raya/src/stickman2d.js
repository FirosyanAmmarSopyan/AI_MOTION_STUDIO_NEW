// stickman2d.js — Ultra-Fluid 2D Expressive Stickman (True 2-Bone IK + Curved Quadratic Bézier + 45+ Acting Beats!)
import * as THREE from 'three';
import { clamp, lerp, back, spring } from '/core/lib.js';
import { W, H, T } from './timeline.js';

const INK = '#141820';

// === 2-BONE INVERSE KINEMATICS (Smoothly bends elbows & knees!) ===
function solveIK2D(rx, ry, tx, ty, l1, l2, bend = 1) {
  let dx = tx - rx, dy = ty - ry;
  let dist = Math.hypot(dx, dy);
  const maxD = Math.max(0.01, (l1 + l2) * 0.992);
  const minD = Math.abs(l1 - l2) + 0.01;
  if (dist > maxD) { dx = dx / dist * maxD; dy = dy / dist * maxD; dist = maxD; }
  if (dist < minD) { const a = Math.atan2(dy, dx); dx = Math.cos(a) * minD; dy = Math.sin(a) * minD; dist = minD; }
  const cosA = clamp((l1 * l1 + dist * dist - l2 * l2) / (2 * l1 * dist), -1, 1);
  const ang = Math.atan2(dy, dx) + bend * Math.acos(cosA);
  return {
    jx: rx + Math.cos(ang) * l1,
    jy: ry + Math.sin(ang) * l1,
    ex: rx + dx,
    ey: ry + dy,
  };
}

// Draw curved rubber-hose limb through IK joint!
function drawCurvedLimb(g, rx, ry, jx, jy, ex, ey, lw, color = INK, innerColor = null) {
  const path = () => {
    g.beginPath();
    g.moveTo(rx, ry);
    g.quadraticCurveTo(jx, jy, ex, ey);
  };
  g.lineCap = 'round';
  g.lineJoin = 'round';
  path();
  g.lineWidth = lw;
  g.strokeStyle = color;
  g.stroke();
  if (innerColor) {
    path();
    g.lineWidth = lw * 0.56;
    g.strokeStyle = innerColor;
    g.stroke();
  }
}

// === CONTINUOUS FLUID CHOREOGRAPHY (48+ ACTING BEATS across 103s — ZERO robotic idle!) ===
// Coordinates are normalized relative to stickman height h=1.0 (origin (0,0) = ground between feet, -Y is UP)
// face: 'happy'|'excited'|'curious'|'worried'|'shock'|'effort'|'cough'|'wink'
const BEATS = [
  // v01: Hop in & energetic sand digging (0..6.95)
  { t: 0.00,  hipY: -0.34, hipX: -0.05, lean: 0.04, headTilt: -0.05, sq: -0.08, lh: [-0.20,-0.46], rh: [0.22,-0.50], lf: [-0.09,0], rf: [0.09,0], face: 'happy', gx: 0.4, gy: 0.1, prop: 'shovel' },
  { t: 0.45,  hipY: -0.46, hipX:  0.00, lean: -0.06,headTilt:  0.04, sq:  0.10, lh: [-0.22,-0.56], rh: [0.24,-0.62], lf: [-0.11,-0.08], rf: [0.10,-0.06], face: 'excited', gx: 0.5, gy: 0.0, prop: 'shovel' },
  { t: 1.05,  hipY: -0.39, hipX:  0.02, lean:  0.08,headTilt:  0.02, sq: -0.05, lh: [-0.10,-0.42], rh: [0.24,-0.46], lf: [-0.10,0], rf: [0.10,0], face: 'happy', gx: 0.5, gy: 0.15, prop: 'shovel' },
  { t: 2.35,  hipY: -0.34, hipX:  0.05, lean:  0.22,headTilt:  0.12, sq: -0.04, lh: [0.08,-0.36],  rh: [0.26,-0.28], lf: [-0.12,0], rf: [0.12,0], face: 'happy', gx: 0.7, gy: 0.45, prop: 'shovel' },
  { t: 3.00,  hipY: -0.41, hipX: -0.03, lean: -0.08,headTilt: -0.10, sq:  0.05, lh: [-0.14,-0.50], rh: [0.22,-0.60], lf: [-0.10,0], rf: [0.11,0], face: 'excited', gx: 0.6, gy: 0.1, prop: 'shovel' },
  { t: 3.70,  hipY: -0.32, hipX:  0.06, lean:  0.25,headTilt:  0.14, sq: -0.06, lh: [0.10,-0.34],  rh: [0.29,-0.25], lf: [-0.13,0], rf: [0.12,0], face: 'effort', gx: 0.7, gy: 0.5, prop: 'shovel' },
  { t: 4.40,  hipY: -0.42, hipX: -0.04, lean: -0.10,headTilt: -0.08, sq:  0.06, lh: [-0.15,-0.52], rh: [0.20,-0.64], lf: [-0.10,0], rf: [0.11,0], face: 'happy', gx: 0.4, gy: -0.1, prop: 'shovel' },
  { t: 5.15,  hipY: -0.33, hipX:  0.05, lean:  0.24,headTilt:  0.12, sq: -0.05, lh: [0.09,-0.35],  rh: [0.28,-0.26], lf: [-0.13,0], rf: [0.12,0], face: 'happy', gx: 0.7, gy: 0.45, prop: 'shovel' },
  { t: 5.95,  hipY: -0.41, hipX: -0.01, lean:  0.04,headTilt:  0.00, sq:  0.04, lh: [-0.16,-0.48], rh: [0.24,-0.58], lf: [-0.10,0], rf: [0.10,0], face: 'excited', gx: 0.5, gy: 0.0, prop: 'shovel' },

  // v02: Notice crack -> DRAMATIC JUMP-BACK SHOCK RECOIL (6.95..11.65)
  { t: 7.00,  hipY: -0.36, hipX:  0.06, lean:  0.20,headTilt:  0.16, sq: -0.02, lh: [-0.12,-0.42], rh: [0.26,-0.50], lf: [-0.11,0], rf: [0.12,0], face: 'curious', gx: 0.7, gy: -0.4, prop: 'shovel', icon: '?' },
  { t: 8.15,  hipY: -0.50, hipX: -0.10, lean: -0.26,headTilt: -0.22, sq:  0.14, lh: [-0.28,-0.80], rh: [0.24,-0.82], lf: [-0.18,-0.12], rf: [0.14,-0.14], face: 'shock', gx: 0.4, gy: -0.3, sweat: 1, icon: '!' },
  { t: 8.65,  hipY: -0.34, hipX: -0.08, lean: -0.18,headTilt: -0.14, sq: -0.10, lh: [-0.24,-0.74], rh: [0.22,-0.76], lf: [-0.14,0], rf: [0.10,0], face: 'shock', gx: 0.2, gy: -0.1, sweat: 1, icon: '!' },
  { t: 9.75,  hipY: -0.38, hipX: -0.04, lean: -0.10,headTilt:  0.10, sq: -0.03, lh: [-0.18,-0.66], rh: [0.18,-0.68], lf: [-0.11,0], rf: [0.11,0], face: 'worried', gx: 0.3, gy: 0.1, sweat: 1 },
  { t: 10.60, hipY: -0.39, hipX:  0.00, lean:  0.05,headTilt: -0.08, sq:  0.00, lh: [-0.22,-0.52], rh: [0.16,-0.72], lf: [-0.10,0], rf: [0.10,0], face: 'worried', gx: 0.5, gy: 0.2, sweat: 0.7 },

  // v03: Lightbulb idea -> Pour water -> Proud -> Press crack -> Worried! (11.65..20.80)
  { t: 11.75, hipY: -0.44, hipX:  0.00, lean: -0.06,headTilt: -0.10, sq:  0.07, lh: [-0.20,-0.46], rh: [0.24,-0.78], lf: [-0.10,0], rf: [0.10,0], face: 'excited', gx: 0.3, gy: -0.2, icon: 'idea' },
  { t: 12.60, hipY: -0.38, hipX:  0.04, lean:  0.14,headTilt:  0.08, sq: -0.02, lh: [0.06,-0.46],  rh: [0.28,-0.58], lf: [-0.11,0], rf: [0.12,0], face: 'happy', gx: 0.7, gy: 0.2, prop: 'bucket' },
  { t: 13.70, hipY: -0.36, hipX:  0.06, lean:  0.18,headTilt:  0.12, sq: -0.03, lh: [0.08,-0.44],  rh: [0.30,-0.56], lf: [-0.12,0], rf: [0.13,0], face: 'excited', gx: 0.8, gy: 0.3, prop: 'bucket' },
  { t: 15.10, hipY: -0.45, hipX:  0.00, lean: -0.05,headTilt: -0.04, sq:  0.09, lh: [-0.26,-0.76], rh: [0.26,-0.76], lf: [-0.12,-0.06], rf: [0.12,-0.06], face: 'happy', gx: 0.1, gy: -0.1 },
  { t: 16.50, hipY: -0.36, hipX:  0.05, lean:  0.22,headTilt:  0.14, sq: -0.04, lh: [0.02,-0.44],  rh: [0.28,-0.40], lf: [-0.12,0], rf: [0.12,0], face: 'curious', gx: 0.6, gy: 0.3 },
  { t: 17.85, hipY: -0.47, hipX: -0.09, lean: -0.24,headTilt: -0.20, sq:  0.12, lh: [-0.26,-0.76], rh: [0.24,-0.78], lf: [-0.16,-0.09], rf: [0.14,-0.09], face: 'shock', gx: 0.3, gy: -0.2, sweat: 1, icon: '!' },
  { t: 19.20, hipY: -0.36, hipX: -0.02, lean: -0.08,headTilt:  0.14, sq: -0.04, lh: [-0.20,-0.50], rh: [0.10,-0.74], lf: [-0.11,0], rf: [0.10,0], face: 'worried', gx: 0.2, gy: 0.1, sweat: 0.9 },

  // v04: Timber Arch Support & Pointing at Force Arrows (20.80..27.85)
  { t: 20.90, hipY: -0.35, hipX: -0.04, lean:  0.18,headTilt:  0.06, sq: -0.06, lh: [0.04,-0.56],  rh: [0.24,-0.58], lf: [-0.13,0], rf: [0.13,0], face: 'effort', gx: 0.5, gy: -0.2 },
  { t: 22.30, hipY: -0.42, hipX:  0.02, lean: -0.06,headTilt: -0.08, sq:  0.06, lh: [-0.16,-0.48], rh: [0.30,-0.76], lf: [-0.10,0], rf: [0.12,0], face: 'happy', gx: 0.7, gy: -0.4, icon: 'idea' },
  { t: 24.10, hipY: -0.39, hipX:  0.04, lean:  0.08,headTilt: -0.10, sq:  0.00, lh: [-0.18,-0.46], rh: [0.34,-0.68], lf: [-0.11,0], rf: [0.12,0], face: 'excited', gx: 0.8, gy: -0.3 },
  { t: 26.00, hipY: -0.41, hipX: -0.02, lean: -0.04,headTilt:  0.04, sq:  0.02, lh: [-0.24,-0.54], rh: [0.24,-0.70], lf: [-0.10,0], rf: [0.10,0], face: 'happy', gx: 0.5, gy: -0.1 },

  // v05: Transform Engineer -> Giant Mountain -> Pickaxe Windup & Bounce Fail! (27.85..35.85)
  { t: 28.00, hipY: -0.47, hipX:  0.00, lean: -0.12,headTilt: -0.22, sq:  0.11, lh: [-0.24,-0.52], rh: [0.24,-0.54], lf: [-0.11,-0.05], rf: [0.11,-0.05], face: 'curious', gx: -0.5, gy: -0.6, icon: '?' },
  { t: 29.80, hipY: -0.37, hipX:  0.04, lean:  0.10,headTilt: -0.16, sq: -0.03, lh: [-0.20,-0.48], rh: [0.22,-0.62], lf: [-0.11,0], rf: [0.12,0], face: 'effort', gx: -0.6, gy: -0.2, prop: 'pickaxe' },
  { t: 31.45, hipY: -0.42, hipX:  0.06, lean: -0.24,headTilt: -0.16, sq:  0.07, lh: [0.06,-0.72],  rh: [0.22,-0.88], lf: [-0.14,0], rf: [0.14,0], face: 'effort', gx: -0.7, gy: -0.2, prop: 'pickaxe' },
  { t: 32.15, hipY: -0.31, hipX: -0.08, lean:  0.30,headTilt:  0.22, sq: -0.10, lh: [-0.18,-0.42], rh: [-0.30,-0.44],lf: [-0.15,0], rf: [0.12,0], face: 'effort', gx: -0.8, gy: 0.2, prop: 'pickaxe', icon: 'spark' },
  { t: 32.65, hipY: -0.43, hipX:  0.05, lean: -0.20,headTilt: -0.14, sq:  0.08, lh: [-0.22,-0.58], rh: [0.20,-0.72], lf: [-0.12,-0.04], rf: [0.12,0], face: 'shock', gx: -0.4, gy: 0.0, sweat: 1, prop: 'pickaxe', icon: 'spark' },
  { t: 34.05, hipY: -0.37, hipX:  0.00, lean:  0.06,headTilt:  0.14, sq: -0.04, lh: [-0.18,-0.46], rh: [0.08,-0.76], lf: [-0.10,0], rf: [0.10,0], face: 'worried', gx: 0.0, gy: 0.2, sweat: 1, prop: 'pickaxe' },

  // v06: TBM Hero Reveal (35.85..41.35)
  { t: 36.00, hipY: -0.46, hipX: -0.02, lean: -0.12,headTilt: -0.10, sq:  0.10, lh: [-0.22,-0.52], rh: [0.30,-0.78], lf: [-0.11,-0.04], rf: [0.11,0], face: 'excited', gx: 0.8, gy: -0.2, prop: 'tablet', icon: 'idea' },
  { t: 38.50, hipY: -0.38, hipX:  0.04, lean:  0.10,headTilt: -0.06, sq: -0.02, lh: [-0.10,-0.46], rh: [0.32,-0.62], lf: [-0.11,0], rf: [0.12,0], face: 'excited', gx: 0.9, gy: -0.1, prop: 'tablet' },

  // v07: 8 Hydraulic Thrust Jacks (41.35..48.15)
  { t: 41.45, hipY: -0.34, hipX:  0.06, lean:  0.22,headTilt:  0.06, sq: -0.06, lh: [0.08,-0.52],  rh: [0.32,-0.50], lf: [-0.14,0], rf: [0.14,0], face: 'effort', gx: 0.9, gy: 0.0, prop: 'tablet' },
  { t: 44.80, hipY: -0.41, hipX:  0.00, lean: -0.04,headTilt: -0.06, sq:  0.04, lh: [-0.16,-0.50], rh: [0.30,-0.72], lf: [-0.10,0], rf: [0.11,0], face: 'happy', gx: 0.8, gy: -0.2, prop: 'tablet' },

  // v08: Screw Auger & Conveyor Belt (48.15..54.25)
  { t: 48.25, hipY: -0.37, hipX:  0.05, lean:  0.14,headTilt:  0.08, sq: -0.03, lh: [-0.10,-0.44], rh: [0.33,-0.54], lf: [-0.12,0], rf: [0.12,0], face: 'curious', gx: 0.8, gy: 0.25, prop: 'tablet' },
  { t: 51.20, hipY: -0.40, hipX: -0.03, lean: -0.06,headTilt: -0.05, sq:  0.03, lh: [-0.20,-0.52], rh: [0.28,-0.68], lf: [-0.11,0], rf: [0.11,0], face: 'happy', gx: 0.7, gy: 0.0, prop: 'tablet' },

  // v09: Precast Concrete Ring + Keystone Snap! (54.25..61.95)
  { t: 54.40, hipY: -0.38, hipX:  0.02, lean:  0.08,headTilt: -0.14, sq: -0.02, lh: [-0.12,-0.52], rh: [0.28,-0.78], lf: [-0.11,0], rf: [0.11,0], face: 'curious', gx: 0.7, gy: -0.5, prop: 'tablet' },
  { t: 59.30, hipY: -0.48, hipX:  0.00, lean: -0.08,headTilt: -0.08, sq:  0.12, lh: [-0.26,-0.80], rh: [0.28,-0.82], lf: [-0.12,-0.08], rf: [0.12,-0.08], face: 'excited', gx: 0.5, gy: -0.4, icon: '!' },
  { t: 60.40, hipY: -0.38, hipX:  0.00, lean:  0.02,headTilt:  0.00, sq: -0.04, lh: [-0.22,-0.54], rh: [0.28,-0.70], lf: [-0.10,0], rf: [0.10,0], face: 'happy', gx: 0.6, gy: -0.1 },

  // v10: Waterproofing Membrane & Drainage (61.95..69.15)
  { t: 62.10, hipY: -0.36, hipX: -0.04, lean: -0.10,headTilt:  0.12, sq: -0.04, lh: [-0.18,-0.72], rh: [0.18,-0.74], lf: [-0.11,0], rf: [0.11,0], face: 'worried', gx: 0.4, gy: -0.6, sweat: 0.8 },
  { t: 65.50, hipY: -0.39, hipX:  0.05, lean:  0.16,headTilt:  0.08, sq:  0.00, lh: [-0.12,-0.46], rh: [0.33,-0.44], lf: [-0.12,0], rf: [0.12,0], face: 'happy', gx: 0.8, gy: 0.4 },

  // v11: Jet Fan Smoke -> Pull Lever -> Fresh Wind! (69.15..76.45)
  { t: 69.30, hipY: -0.36, hipX: -0.05, lean: -0.12,headTilt:  0.12, sq: -0.04, lh: [-0.20,-0.48], rh: [0.14,-0.62], lf: [-0.11,0], rf: [0.10,0], face: 'cough', gx: 0.5, gy: 0.0, sweat: 0.7 },
  { t: 71.10, hipY: -0.40, hipX:  0.05, lean:  0.16,headTilt: -0.08, sq:  0.03, lh: [-0.16,-0.50], rh: [0.30,-0.76], lf: [-0.11,0], rf: [0.12,0], face: 'effort', gx: 0.7, gy: -0.3, prop: 'lever' },
  { t: 72.30, hipY: -0.36, hipX: -0.06, lean: -0.18,headTilt: -0.10, sq:  0.05, lh: [-0.26,-0.60], rh: [0.24,-0.62], lf: [-0.13,0], rf: [0.12,0], face: 'excited', gx: 0.8, gy: -0.2, icon: 'wind' },

  // v12: Highway Deck, Lighting & Evac Door Thumbs-Up (76.45..84.50)
  { t: 76.70, hipY: -0.40, hipX:  0.02, lean:  0.06,headTilt: -0.14, sq:  0.02, lh: [-0.18,-0.48], rh: [0.26,-0.74], lf: [-0.12,-0.04], rf: [0.12,0], face: 'happy', gx: 0.6, gy: -0.5 },
  { t: 79.90, hipY: -0.38, hipX:  0.04, lean:  0.06,headTilt: -0.04, sq:  0.00, lh: [-0.16,-0.50], rh: [0.30,-0.58], lf: [-0.10,0], rf: [0.11,0], face: 'excited', gx: 0.7, gy: -0.1 },
  { t: 82.65, hipY: -0.41, hipX:  0.00, lean: -0.04,headTilt:  0.06, sq:  0.04, lh: [-0.20,-0.48], rh: [0.22,-0.68], lf: [-0.10,0], rf: [0.10,0], face: 'wink', gx: 0.0, gy: 0.0 },

  // v13–v14: Grand Highway Portal Wave & Joyful CTA! (84.50..103.00)
  { t: 84.60, hipY: -0.44, hipX:  0.00, lean: -0.06,headTilt: -0.08, sq:  0.08, lh: [-0.24,-0.70], rh: [0.28,-0.84], lf: [-0.11,-0.05], rf: [0.11,-0.04], face: 'excited', gx: 0.2, gy: -0.1 },
  { t: 88.80, hipY: -0.39, hipX:  0.03, lean:  0.04,headTilt:  0.06, sq:  0.02, lh: [-0.22,-0.50], rh: [0.28,-0.82], lf: [-0.10,0], rf: [0.11,0], face: 'happy', gx: 0.0, gy: 0.0 },
  { t: 93.60, hipY: -0.41, hipX:  0.00, lean: -0.04,headTilt:  0.06, sq:  0.04, lh: [-0.22,-0.52], rh: [0.26,-0.82], lf: [-0.10,0], rf: [0.10,0], face: 'happy', gx: 0.0, gy: 0.0 },
  { t: 95.60, hipY: -0.44, hipX:  0.00, lean:  0.04,headTilt: -0.06, sq:  0.06, lh: [-0.22,-0.54], rh: [0.30,-0.84], lf: [-0.10,0], rf: [0.10,0], face: 'wink', gx: 0.0, gy: 0.0 },
  { t: 98.50, hipY: -0.39, hipX:  0.00, lean: -0.02,headTilt:  0.04, sq:  0.00, lh: [-0.20,-0.50], rh: [0.26,-0.80], lf: [-0.10,0], rf: [0.10,0], face: 'happy', gx: 0.0, gy: 0.0 },
];

function poseAt(t, trans = 0.28) {
  let idx = 0;
  for (let i = 0; i < BEATS.length; i++) {
    if (BEATS[i].t <= t) idx = i;
  }
  const prev = BEATS[Math.max(0, idx - 1)];
  const next = BEATS[idx];
  const u = clamp((t - next.t) / trans);
  const k = back(u, 1.85); // snappy overshoot -> crisp hold!
  const mix = (a, b) => a + (b - a) * k;
  const mix2 = (a, b) => [mix(a[0], b[0]), mix(a[1], b[1])];
  return {
    hipY: mix(prev.hipY, next.hipY),
    hipX: mix(prev.hipX, next.hipX),
    lean: mix(prev.lean, next.lean),
    headTilt: mix(prev.headTilt, next.headTilt),
    sq: mix(prev.sq, next.sq),
    lh: mix2(prev.lh, next.lh),
    rh: mix2(prev.rh, next.rh),
    lf: mix2(prev.lf, next.lf),
    rf: mix2(prev.rf, next.rf),
    face: next.face,
    gx: mix(prev.gx || 0, next.gx || 0),
    gy: mix(prev.gy || 0, next.gy || 0),
    sweat: next.sweat || 0,
    prop: next.prop || null,
    icon: next.icon || null,
  };
}

// === PROJECT 3D WORLD ANCHOR -> SCREEN PIXELS ===
function projectPt(camera, wx, wy, wz) {
  const v = new THREE.Vector3(wx, wy, wz).project(camera);
  return { x: (v.x * 0.5 + 0.5) * W, y: (-v.y * 0.5 + 0.5) * H, z: v.z };
}

// === CRYSTAL-CLEAR 2D CARTOON FACE ===
function drawFace2D(g, t, R, face, gx, gy, sweat, isEngineer, hatTilt) {
  const blink = !['shock','effort','wink'].includes(face) && ((t + 0.6) % 3.2) < 0.13;

  // Big clean cream-white head with bold ink outline
  g.fillStyle = '#fff5e8';
  g.strokeStyle = INK;
  g.lineWidth = Math.max(4.5, R * 0.11);
  g.beginPath();
  g.arc(0, 0, R, 0, Math.PI * 2);
  g.fill();
  g.stroke();

  // Rosy cheek blush
  g.fillStyle = 'rgba(255, 118, 118, 0.45)';
  g.beginPath(); g.ellipse(-R * 0.52, R * 0.18, R * 0.17, R * 0.10, 0, 0, Math.PI * 2); g.fill();
  g.beginPath(); g.ellipse( R * 0.52, R * 0.18, R * 0.17, R * 0.10, 0, 0, Math.PI * 2); g.fill();

  // Eyes
  const exOff = R * 0.32, eyOff = -R * 0.08;
  const erX = R * 0.19, erY = face === 'shock' ? R * 0.25 : R * 0.21;
  g.lineCap = 'round'; g.lineJoin = 'round';
  [-1, 1].forEach(side => {
    const ex = side * exOff, ey = eyOff;
    if (face === 'wink' && side === 1) {
      g.strokeStyle = INK; g.lineWidth = Math.max(3.5, R * 0.09);
      g.beginPath(); g.arc(ex, ey + R * 0.04, R * 0.14, Math.PI * 1.15, Math.PI * 1.85); g.stroke();
    } else if (face === 'effort') {
      // Comic wincing > < eyes!
      g.strokeStyle = INK; g.lineWidth = Math.max(3.5, R * 0.09);
      const s = side * R * 0.13;
      g.beginPath(); g.moveTo(ex - s, ey - R * 0.10); g.lineTo(ex + s * 0.4, ey); g.lineTo(ex - s, ey + R * 0.10); g.stroke();
    } else if (blink) {
      g.strokeStyle = INK; g.lineWidth = Math.max(3.5, R * 0.08);
      g.beginPath(); g.moveTo(ex - erX * 0.85, ey); g.lineTo(ex + erX * 0.85, ey); g.stroke();
    } else if (face === 'happy' || face === 'excited') {
      g.fillStyle = '#ffffff'; g.strokeStyle = INK; g.lineWidth = Math.max(3, R * 0.065);
      g.beginPath(); g.ellipse(ex, ey, erX, erY, 0, 0, Math.PI * 2); g.fill(); g.stroke();
      const px = ex + gx * R * 0.065, py = ey + gy * R * 0.055;
      g.fillStyle = INK; g.beginPath(); g.arc(px, py, R * (face === 'excited' ? 0.105 : 0.095), 0, Math.PI * 2); g.fill();
      g.fillStyle = '#ffffff'; g.beginPath(); g.arc(px + R * 0.036, py - R * 0.038, R * 0.038, 0, Math.PI * 2); g.fill();
    } else {
      g.fillStyle = '#ffffff'; g.strokeStyle = INK; g.lineWidth = Math.max(3, R * 0.065);
      g.beginPath(); g.ellipse(ex, ey, erX, erY, 0, 0, Math.PI * 2); g.fill(); g.stroke();
      const pr = face === 'shock' ? R * 0.068 : R * 0.088;
      const px = ex + gx * R * 0.07, py = ey + gy * R * 0.055;
      g.fillStyle = INK; g.beginPath(); g.arc(px, py, pr, 0, Math.PI * 2); g.fill();
      g.fillStyle = '#ffffff'; g.beginPath(); g.arc(px + R * 0.028, py - R * 0.030, R * 0.028, 0, Math.PI * 2); g.fill();
    }
  });

  // Curved Bézier Eyebrows
  g.strokeStyle = INK;
  g.lineWidth = Math.max(3.5, R * 0.085);
  [-1, 1].forEach(side => {
    const bx = side * exOff;
    let y1 = -R * 0.34, y2 = -R * 0.38, y3 = -R * 0.34;
    if (face === 'shock') { y1 = -R * 0.48; y2 = -R * 0.56; y3 = -R * 0.48; }
    else if (face === 'worried' || face === 'cough') { y1 = side === -1 ? -R * 0.30 : -R * 0.44; y2 = -R * 0.40; y3 = side === -1 ? -R * 0.44 : -R * 0.30; }
    else if (face === 'effort') { y1 = side === -1 ? -R * 0.34 : -R * 0.22; y2 = -R * 0.26; y3 = side === -1 ? -R * 0.22 : -R * 0.34; }
    else if (face === 'curious' && side === 1) { y1 -= R * 0.10; y2 -= R * 0.14; y3 -= R * 0.06; }
    else if (face === 'excited') { y1 -= R * 0.06; y2 -= R * 0.12; y3 -= R * 0.06; }
    g.beginPath();
    g.moveTo(bx - R * 0.17, y1);
    g.quadraticCurveTo(bx, y2, bx + R * 0.17, y3);
    g.stroke();
  });

  // Mouths (Super expressive!)
  const my = R * 0.34;
  if (face === 'shock') {
    g.fillStyle = '#3b0c12'; g.strokeStyle = INK; g.lineWidth = Math.max(3, R * 0.065);
    g.beginPath(); g.ellipse(0, my + R * 0.06, R * 0.25, R * 0.30, 0, 0, Math.PI * 2); g.fill(); g.stroke();
    // Upper teeth
    g.fillStyle = '#ffffff';
    g.beginPath(); g.roundRect(-R * 0.16, my - R * 0.20, R * 0.32, R * 0.11, R * 0.04); g.fill();
    // Pink tongue
    g.fillStyle = '#fb7185';
    g.beginPath(); g.ellipse(0, my + R * 0.23, R * 0.16, R * 0.09, 0, 0, Math.PI * 2); g.fill();
  } else if (face === 'excited') {
    g.fillStyle = '#3b0c12'; g.strokeStyle = INK; g.lineWidth = Math.max(3, R * 0.065);
    g.beginPath(); g.arc(0, my - R * 0.04, R * 0.27, 0.08, Math.PI - 0.08); g.closePath(); g.fill(); g.stroke();
    g.fillStyle = '#ffffff';
    g.fillRect(-R * 0.20, my - R * 0.04, R * 0.40, R * 0.08);
    g.fillStyle = '#fb7185';
    g.beginPath(); g.ellipse(0, my + R * 0.14, R * 0.14, R * 0.07, 0, 0, Math.PI * 2); g.fill();
  } else if (face === 'worried') {
    g.strokeStyle = INK; g.lineWidth = Math.max(3.5, R * 0.08);
    g.beginPath();
    g.moveTo(-R * 0.24, my + R * 0.08);
    g.quadraticCurveTo(-R * 0.12, my - R * 0.04, 0, my + R * 0.08);
    g.quadraticCurveTo( R * 0.12, my + R * 0.16, R * 0.24, my + R * 0.04);
    g.stroke();
  } else if (face === 'cough') {
    g.fillStyle = '#3b0c12'; g.strokeStyle = INK; g.lineWidth = Math.max(3, R * 0.065);
    g.beginPath(); g.ellipse(0, my + R * 0.06, R * 0.18, R * 0.14, 0, 0, Math.PI * 2); g.fill(); g.stroke();
  } else if (face === 'effort') {
    g.fillStyle = '#ffffff'; g.strokeStyle = INK; g.lineWidth = Math.max(3, R * 0.065);
    g.beginPath(); g.roundRect(-R * 0.22, my - R * 0.06, R * 0.44, R * 0.18, R * 0.07); g.fill(); g.stroke();
    g.beginPath(); g.moveTo(-R * 0.20, my + R * 0.03); g.lineTo(R * 0.20, my + R * 0.03); g.stroke();
  } else if (face === 'curious') {
    g.strokeStyle = INK; g.lineWidth = Math.max(3.5, R * 0.08);
    g.beginPath(); g.moveTo(-R * 0.16, my + R * 0.06); g.quadraticCurveTo(0, my + R * 0.08, R * 0.18, my - R * 0.02); g.stroke();
  } else {
    // Happy / wink warm smile!
    g.strokeStyle = INK; g.lineWidth = Math.max(3.8, R * 0.09);
    g.beginPath(); g.arc(0, my - R * 0.10, R * 0.28, 0.30, Math.PI - 0.30); g.stroke();
  }

  // Sweat drop
  if (sweat > 0.05) {
    const sy = -R * 0.40 + ((t * R * 1.4) % (R * 0.35));
    g.save();
    g.translate(R * 0.88, sy);
    g.scale(sweat, sweat);
    g.fillStyle = '#38bdf8'; g.strokeStyle = INK; g.lineWidth = Math.max(2.5, R * 0.05);
    g.beginPath();
    g.moveTo(0, -R * 0.22);
    g.quadraticCurveTo(R * 0.16, R * 0.04, 0, R * 0.14);
    g.quadraticCurveTo(-R * 0.16, R * 0.04, 0, -R * 0.22);
    g.fill(); g.stroke();
    g.restore();
  }

  // Hair tuft (kid phase) OR Yellow Ribbed Safety Hard Hat (engineer phase!) — delayed follow-through!
  g.save();
  g.rotate(hatTilt);
  if (!isEngineer) {
    g.fillStyle = '#3b2418'; g.strokeStyle = INK; g.lineWidth = Math.max(3.5, R * 0.08);
    g.beginPath();
    g.moveTo(-R * 0.34, -R * 0.88);
    g.lineTo(-R * 0.24, -R * 1.28);
    g.lineTo(0, -R * 0.96);
    g.lineTo(R * 0.18, -R * 1.32);
    g.lineTo(R * 0.34, -R * 0.90);
    g.closePath();
    g.fill(); g.stroke();
  } else {
    // Yellow safety hard hat with brim + top rib!
    g.fillStyle = '#facc15'; g.strokeStyle = INK; g.lineWidth = Math.max(4, R * 0.09);
    g.beginPath();
    g.arc(0, -R * 0.36, R * 1.08, Math.PI, 0);
    g.closePath();
    g.fill(); g.stroke();
    // Top rib
    g.fillStyle = '#fde047';
    g.beginPath(); g.roundRect(-R * 0.18, -R * 1.48, R * 0.36, R * 0.42, R * 0.12); g.fill(); g.stroke();
    // Wide brim
    g.fillStyle = '#eab308';
    g.beginPath(); g.roundRect(-R * 1.26, -R * 0.44, R * 2.52, R * 0.20, R * 0.10); g.fill(); g.stroke();
  }
  g.restore();
}

// === HANDHELD 2D VECTOR PROPS ===
function drawProp2D(g, prop, hx, hy, h, t) {
  g.save();
  g.translate(hx, hy);
  g.strokeStyle = INK;
  g.lineCap = 'round'; g.lineJoin = 'round';
  const lw = Math.max(3, h * 0.015);
  if (prop === 'shovel') {
    const ang = 0.55 + Math.sin(t * 5.2) * 0.22;
    g.rotate(ang);
    g.lineWidth = h * 0.028; g.strokeStyle = '#9a3412';
    g.beginPath(); g.moveTo(0, -h * 0.24); g.lineTo(0, h * 0.20); g.stroke();
    g.fillStyle = '#ef4444'; g.strokeStyle = INK; g.lineWidth = lw;
    g.beginPath();
    g.moveTo(-h * 0.06, h * 0.18); g.lineTo(h * 0.06, h * 0.18);
    g.lineTo(h * 0.05, h * 0.31); g.lineTo(0, h * 0.35); g.lineTo(-h * 0.05, h * 0.31);
    g.closePath(); g.fill(); g.stroke();
  } else if (prop === 'bucket') {
    g.rotate(0.75 + Math.sin(t * 4) * 0.12);
    g.fillStyle = '#3b82f6'; g.lineWidth = lw;
    g.beginPath();
    g.moveTo(-h * 0.09, 0); g.lineTo(h * 0.09, 0);
    g.lineTo(h * 0.07, h * 0.16); g.lineTo(-h * 0.07, h * 0.16);
    g.closePath(); g.fill(); g.stroke();
  } else if (prop === 'pickaxe') {
    g.rotate(-0.6 + Math.sin(t * 6.5) * 0.25);
    g.lineWidth = h * 0.026; g.strokeStyle = '#92400e';
    g.beginPath(); g.moveTo(0, h * 0.18); g.lineTo(0, -h * 0.22); g.stroke();
    g.fillStyle = '#94a3b8'; g.strokeStyle = INK; g.lineWidth = lw;
    g.beginPath();
    g.moveTo(-h * 0.16, -h * 0.16); g.quadraticCurveTo(0, -h * 0.28, h * 0.16, -h * 0.16);
    g.quadraticCurveTo(0, -h * 0.20, -h * 0.16, -h * 0.16);
    g.closePath(); g.fill(); g.stroke();
  } else if (prop === 'tablet') {
    g.rotate(-0.25);
    g.fillStyle = '#1e293b'; g.strokeStyle = INK; g.lineWidth = lw;
    g.beginPath(); g.roundRect(-h * 0.09, -h * 0.07, h * 0.18, h * 0.12, h * 0.02); g.fill(); g.stroke();
    g.fillStyle = '#38bdf8';
    g.fillRect(-h * 0.068, -h * 0.05, h * 0.136, h * 0.08);
  }
  g.restore();
}

function drawComicIcon(g, icon, x, y, R, t) {
  if (!icon) return;
  g.save();
  g.translate(x, y);
  const pulse = 1.0 + 0.14 * Math.sin(t * 14);
  g.scale(pulse, pulse);
  g.font = `900 ${Math.round(R * 0.85)}px "Inter", sans-serif`;
  g.textAlign = 'center'; g.textBaseline = 'middle';
  g.lineWidth = Math.max(4, R * 0.16); g.strokeStyle = INK;
  if (icon === '!') {
    g.strokeText('!', 0, 0); g.fillStyle = '#ef4444'; g.fillText('!', 0, 0);
  } else if (icon === '?') {
    g.strokeText('?', 0, 0); g.fillStyle = '#facc15'; g.fillText('?', 0, 0);
  } else if (icon === 'idea') {
    g.fillStyle = '#fde047'; g.strokeStyle = INK; g.lineWidth = Math.max(3, R * 0.08);
    g.beginPath(); g.arc(0, -R * 0.06, R * 0.28, 0, Math.PI * 2); g.fill(); g.stroke();
    g.fillStyle = '#94a3b8'; g.fillRect(-R * 0.11, R * 0.18, R * 0.22, R * 0.14);
  } else if (icon === 'spark') {
    g.fillStyle = '#facc15';
    g.beginPath();
    for (let i = 0; i < 8; i++) {
      const a = i * Math.PI / 4 + t * 5;
      const rr = i % 2 === 0 ? R * 0.42 : R * 0.16;
      if (i === 0) g.moveTo(Math.cos(a) * rr, Math.sin(a) * rr);
      else g.lineTo(Math.cos(a) * rr, Math.sin(a) * rr);
    }
    g.closePath(); g.fill();
  }
  g.restore();
}

// === MAIN ENTRY POINT ===
export function drawStickman2D(g, t, camera, opts = {}) {
  const { poster = false } = opts;
  const tt = poster ? 89.5 : t;
  const isEngineer = tt >= T.mtnIntro;

  // Determine placement: 3D-projected on open scenes / close-ups, foreground worker on tight interior cutaway shots!
  const inInterior = tt >= 38.45 && tt < 82.65;
  let sx = 215, sy = 1445, hPx = 330, flipX = 1;

  if (!inInterior) {
    // Match 3D anchor coordinates used by SHOTS[] in timeline.js
    let wx = -320, wz = 190;
    if (tt >= T.archStart && tt < T.mtnIntro) { wx = -420; wz = 210; }
    else if (tt >= T.mtnIntro && tt < T.tbmReveal) { wx = 540; wz = 210; flipX = -1; }
    else if (tt >= T.tbmReveal && tt < 38.45) { wx = -460; wz = 320; }
    else if (tt >= T.finaleStart) { wx = 665; wz = 355; }

    const pFoot = projectPt(camera, wx, 0, wz);
    const pTop  = projectPt(camera, wx, 520, wz);
    sx = clamp(pFoot.x, 195, W - 195);
    sy = clamp(pFoot.y, 760, 1465);
    hPx = clamp(Math.abs(pFoot.y - pTop.y), 250, 740);
    // Keep hero cleanly centered on face close-up shots!
    if ((tt >= 8.65 && tt < 10.20) || (tt >= 19.25 && tt < 20.80) || (tt >= 34.05 && tt < 35.85) || (tt >= 82.65 && tt < 84.50) || (tt >= 93.50 && tt < 97.40)) {
      sx = W * 0.50;
      sy = 1455;
      hPx = 860;
    }
  } else {
    // Foreground worker presenter on lower-left edge (clear of center mechanism & bottom captions!)
    sx = 185;
    sy = 1405;
    hPx = 320;
    flipX = 1;
  }

  // Evaluate pose WITH DELAYED FOLLOW-THROUGH (head t-0.07, hat/hair t-0.11, hands t-0.08)!
  const pBody = poseAt(tt);
  const pHead = poseAt(tt - 0.07);
  const pHat  = poseAt(tt - 0.11);
  const pHand = poseAt(tt - 0.08);

  const syScale = Math.max(0.75, 1 + pBody.sq);
  const sxScale = 1 / Math.sqrt(syScale);
  const lw = Math.max(6.5, hPx * 0.042);

  g.save();
  g.translate(sx, sy);

  // Soft grounded shadow under feet
  g.fillStyle = 'rgba(12, 18, 28, 0.28)';
  g.beginPath(); g.ellipse(0, 4, hPx * 0.20, hPx * 0.036, 0, 0, Math.PI * 2); g.fill();

  g.scale(flipX * sxScale, syScale);

  // Key joint points (normalized * hPx)
  const hipX = pBody.hipX * hPx, hipY = pBody.hipY * hPx;
  const shX  = hipX + Math.sin(pBody.lean) * hPx * 0.28;
  const shY  = hipY - Math.cos(pBody.lean) * hPx * 0.28;
  const midX = lerp(hipX, shX, 0.5) - Math.sin(pBody.lean) * hPx * 0.03;
  const midY = lerp(hipY, shY, 0.5);

  const lfX = pBody.lf[0] * hPx, lfY = pBody.lf[1] * hPx;
  const rfX = pBody.rf[0] * hPx, rfY = pBody.rf[1] * hPx;
  const lhX = pHand.lh[0] * hPx, lhY = pHand.lh[1] * hPx;
  // Add organic hand wave & expressive alive micro-motion (never frozen!)
  const isWave = tt >= T.finaleStart;
  const waveDx = isWave ? Math.sin(tt * 8.5) * hPx * 0.065 : Math.sin(tt * 4.2) * hPx * 0.012;
  const waveDy = isWave ? Math.cos(tt * 8.5) * hPx * 0.030 : Math.cos(tt * 3.8) * hPx * 0.012;
  const rhX = pHand.rh[0] * hPx + waveDx, rhY = pHand.rh[1] * hPx + waveDy;

  const legL1 = hPx * 0.21, legL2 = hPx * 0.21;
  const armL1 = hPx * 0.17, armL2 = hPx * 0.17;

  // 1. Back leg (left) + sneaker
  const ikLL = solveIK2D(hipX - hPx * 0.03, hipY, lfX, lfY, legL1, legL2, -1);
  drawCurvedLimb(g, hipX - hPx * 0.03, hipY, ikLL.jx, ikLL.jy, ikLL.ex, ikLL.ey, lw, INK, '#2563eb');
  g.fillStyle = '#1e3a8a'; g.strokeStyle = INK; g.lineWidth = lw * 0.26;
  g.beginPath(); g.roundRect(ikLL.ex - hPx * 0.04, ikLL.ey - hPx * 0.015, hPx * 0.10, hPx * 0.038, hPx * 0.018); g.fill(); g.stroke();

  // 2. Front leg (right) + sneaker
  const ikRL = solveIK2D(hipX + hPx * 0.03, hipY, rfX, rfY, legL1, legL2, -1);
  drawCurvedLimb(g, hipX + hPx * 0.03, hipY, ikRL.jx, ikRL.jy, ikRL.ex, ikRL.ey, lw, INK, '#3b82f6');
  g.fillStyle = '#1e40af'; g.strokeStyle = INK; g.lineWidth = lw * 0.26;
  g.beginPath(); g.roundRect(ikRL.ex - hPx * 0.04, ikRL.ey - hPx * 0.015, hPx * 0.10, hPx * 0.038, hPx * 0.018); g.fill(); g.stroke();

  // 3. Back arm (left)
  const ikLA = solveIK2D(shX - hPx * 0.02, shY + hPx * 0.02, lhX, lhY, armL1, armL2, 1);
  drawCurvedLimb(g, shX - hPx * 0.02, shY + hPx * 0.02, ikLA.jx, ikLA.jy, ikLA.ex, ikLA.ey, lw * 0.88, INK, '#0891b2');
  g.fillStyle = '#fff5e8'; g.strokeStyle = INK; g.lineWidth = lw * 0.22;
  g.beginPath(); g.arc(ikLA.ex, ikLA.ey, hPx * 0.032, 0, Math.PI * 2); g.fill(); g.stroke();

  // 4. Curved flexible torso / spine + Safety Vest!
  const torsoCol = isEngineer ? '#f97316' : '#06b6d4';
  drawCurvedLimb(g, hipX, hipY, midX, midY, shX, shY, lw * 1.48, INK, torsoCol);
  if (isEngineer) {
    // Reflective lime safety vest stripes
    g.strokeStyle = '#d9f99d'; g.lineWidth = lw * 0.28;
    g.beginPath(); g.moveTo(midX - hPx * 0.035, midY - hPx * 0.03); g.lineTo(midX + hPx * 0.035, midY - hPx * 0.03); g.stroke();
    g.beginPath(); g.moveTo(midX - hPx * 0.035, midY + hPx * 0.04); g.lineTo(midX + hPx * 0.035, midY + hPx * 0.04); g.stroke();
  }

  // 5. Big Expressive 2D Cartoon Head (delayed follow-through!)
  const headR = hPx * 0.175;
  const headX = shX + Math.sin(pHead.lean) * (headR * 1.05);
  const headY = shY - Math.cos(pHead.lean) * (headR * 1.12);
  g.save();
  g.translate(headX, headY);
  // Keep face un-flipped horizontally so expressions & eyes always read clean!
  g.scale(flipX, 1);
  g.rotate(flipX * pHead.headTilt);
  drawFace2D(g, tt, headR, pBody.face, flipX * pBody.gx, pBody.gy, pBody.sweat, isEngineer, flipX * (pHat.headTilt - pHead.headTilt) * 1.6);
  drawComicIcon(g, pBody.icon, headR * 1.25, -headR * 1.05, headR, tt);
  g.restore();

  // 6. Front arm (right) + IK hand + handheld prop!
  const ikRA = solveIK2D(shX + hPx * 0.02, shY + hPx * 0.02, rhX, rhY, armL1, armL2, -1);
  if (pBody.prop) drawProp2D(g, pBody.prop, ikRA.ex, ikRA.ey, hPx, tt);
  drawCurvedLimb(g, shX + hPx * 0.02, shY + hPx * 0.02, ikRA.jx, ikRA.jy, ikRA.ex, ikRA.ey, lw * 0.88, INK, '#22d3ee');
  g.fillStyle = '#fff5e8'; g.strokeStyle = INK; g.lineWidth = lw * 0.22;
  g.beginPath(); g.arc(ikRA.ex, ikRA.ey, hPx * 0.032, 0, Math.PI * 2); g.fill(); g.stroke();

  // Wind streaks during jet fan!
  if (pBody.icon === 'wind') {
    g.strokeStyle = 'rgba(56, 189, 248, 0.85)'; g.lineWidth = Math.max(3, hPx * 0.016);
    for (let i = 0; i < 4; i++) {
      const yy = -hPx * (0.28 + i * 0.16);
      const xx = ((tt * 2.2 + i * 0.27) % 1) * hPx * 0.7 - hPx * 0.35;
      g.beginPath(); g.moveTo(xx, yy); g.lineTo(xx + hPx * 0.22, yy); g.stroke();
    }
  }

  g.restore();
}
