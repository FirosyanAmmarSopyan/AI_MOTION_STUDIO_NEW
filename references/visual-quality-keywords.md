# Kamus & Resep 18 Kata Kunci Kualitas Visual CGI (v4.2)

> **Cara Pakai:** User cukup menyebutkan **satu, beberapa, atau seluruh kata kunci** di bawah ini pada prompt `/explainer-3d`, atau mengetik pintasan **`full-cgi`** / **`ultra-render`** untuk mengaktifkan paket lengkap secara seimbang. Semua efek wajib **100% deterministik** (`f(t)`, *seeded noise* tanpa `Math.random()` bebas) dan aman untuk render CPU/SwiftShader.

---

## 1. Status Aktivasi Default vs On-Demand

- **Baseline Wajib v4.2 (Aktif Otomatis):** `Detailed Geometry`, `PBR Materials`, `Global Illumination`, `Ambient Occlusion`, `Directional Shadow`, `Emissive + Bloom`, `Color Grading`, `ACES Tone Mapping`.
- **Aktif Saat Disebut / Sesuai Adegan:** `Wet Reflections`, `Planar Reflection`, `Volumetric Light`, `Depth of Field`, `Procedural Noise` *(alias: `Procedural Noice`)*, `Bump Mapping`, `Roughness Map`, `Subsurface Scattering`, `Fresnel Rim`, `Distance Fog`.
- **Pintasan:** **`full-cgi`** atau **`ultra-render`** mengaktifkan seluruh 18 efek secara proporsional tanpa merusak kecepatan render atau keterbacaan aksi utama.

---

## 2. Tabel Lengkap 18 Kata Kunci Kualitas Visual

| # | Kata Kunci *(Alias)* | Implementasi Nyata (Sculta / Three.js / `post.js`) | Parameter & Guardrail Performa |
|---|---|---|---|
| 1 | **`Detailed Geometry`** | Sculta parametrik (`revolve`, `loft`, `extrude2d`, `pipe`, `gear`, `tube`, `arc_tube`, `radial`, `array`, `thread`, `bevel` sebelum `move()`). | Minimal **5–10 sub-geometri fungsional** per subsistem utama; nol *box/cylinder/oval* polos; cek `WT=ok NM=0 B=0`. |
| 2 | **`PBR Materials`** | `MeshStandardMaterial` / `MeshPhysicalMaterial` dengan pemisahan kelas fisik tegas (logam, kaca `clearcoat`/`transmission`, cat baja, karet, kulit/kain *matte*). | Angkat warna hitam pekat ke `#323842` agar tidak tenggelam (*anti crushed black*). |
| 3 | **`Global Illumination`** | HDRI studio (`RGBELoader` + `PMREMGenerator` → `scene.environment`) + `HemisphereLight` + *bounce fill* (`PointLight` `decay=0` / `RectAreaLight`) mengikuti warna lantai/dinding. | `environmentIntensity: 0.40–0.65`; di koordinat mm wajib `decay = 0`. |
| 4 | **`Wet Reflections`** | `MeshPhysicalMaterial` (`clearcoat: 1.0`, `clearcoatRoughness: 0.04–0.10`, `envMapIntensity: 1.5–1.9`) + masker genangan di `roughnessMap`. | Genangan air `roughness ≈ 0.05`, permukaan lembab `0.42–0.72` agar kontras kilapnya nyata. |
| 5 | **`Volumetric Light`** | Kerucut/pita *god-ray* (`ShaderMaterial` gradien vertikal + *soft edge Fresnel fade*, `AdditiveBlending`, `depthWrite: false`) + debu melayang deterministik. | Sembunyikan (`visible = false`) saat non-aktif agar GTAO tidak mencetak kotak gelap hantu. |
| 6 | **`Depth of Field`** | `post.dof` dari `core/three/post.js`. | `focus = cam.distanceTo(target)`, `aper: 2.2–3.5`, `maxCoc: 6–12` saat *macro close-up*, `0` saat *wide* agar teks & detail tetap tajam. |
| 7 | **`Emissive + Bloom`** | `material.emissive` + `emissiveIntensity: 1.7–2.6` + `post.bloom`. | `threshold: 1.55–1.80`, `strength: 0.22–0.35`, `radius: 0.45` agar hanya api/LED/Cherenkov/sonar yang berpendar (nol *white-out*). |
| 8 | **`Color Grading`** | `post.vig.uniforms` (`warm`, `contrast`, `sat`, `amt`) diatur per suasana adegan. | Siang/sukses: `warm: 0.12, sat: 1.08`; laut dalam/horor/malam: `warm: -0.06, contrast: 0.18, amt: 0.34`. |
| 9 | **`Procedural Noise`** *(`Procedural Noice`)* | *Seeded 2D fBm / Value Noise* (`mulberry32` + *smoothstep interpolation*) dicetak ke `THREE.CanvasTexture`. | **WAJIB ber-seed** (bukan `Math.random()`); gunakan `RepeatWrapping` untuk permukaan luas. |
| 10 | **`Bump Mapping`** | `material.bumpMap` dari tekstur *procedural noise* + `bumpScale` terkalibrasi. | Skala mm: `0.6–2.5` (beton/batu/kulit/besi cor); logam halus: `0.15–0.45`. |
| 11 | **`Roughness Map`** | `material.roughnessMap` dari *procedural noise* (0..255 memetakan kilap vs kusam). | Saat memakai `roughnessMap`, set `material.roughness = 1.0` agar rentang map bekerja penuh (misal serat logam, sidik jari, genangan basah). |
| 12 | **`Ambient Occlusion`** | `GTAOPass` di `core/three/post.js`. | `ao: true`, `aoRadius`: `60–140` (skala mm) / `0.25–0.5` (meter), `aoAmt: 0.65–0.85`. Wajib `visible = false` pada mesh `opacity <= 0.01`. |
| 13 | **`Directional Shadow`** | `DirectionalLight` + `THREE.PCFSoftShadowMap` (`2048–4096`). | Frustum shadow ketat membungkus subjek, `shadow.bias = -0.0004`, `shadow.normalBias = 0.02`. |
| 14 | **`Subsurface Scattering`** | *Wrap-diffuse + view-dependent back-scatter translucency* via `onBeforeCompile` (ringan di CPU) atau `MeshPhysicalMaterial` (`thickness`, `attenuationColor`, `sheen`). | Cocok untuk **kulit wajah kartun**, daun, lilin, atau plastik tipis agar tidak terlihat seperti kapur mati. |
| 15 | **`Planar Reflection`** | `Reflector` (`three/addons/objects/Reflector.js`) pada lantai basah, genangan, air tenang, atau meja studio. | Pakai `textureWidth: 512, textureHeight: 512` (jangan `2048`!) & lapisi kaca/lapisan *wet* semi-transparan di atasnya (`+0.5 mm`). |
| 16 | **`Fresnel Rim`** | Kilau tepi berbasis sudut pandang `pow(1.0 - clamp(abs(dot(N, V)), 0.0, 1.0), p)` via `onBeforeCompile` + lampu *rim* dingin. | Memisahkan siluet objek/karakter dari latar gelap, laut dalam, atau adegan horor tanpa merusak warna dasar. |
| 17 | **`Distance Fog`** | `new THREE.FogExp2(hex, density)` atau `new THREE.Fog(hex, near, far)`. | Samakan warna fog dengan gradien cakrawala/laut; untuk skala mm gunakan `density ≈ 0.00018–0.00055`. |
| 18 | **`ACES Tone Mapping`** | `renderer.toneMapping = THREE.ACESFilmicToneMapping`, `toneMappingExposure = 0.96–1.08`. | Karena ACES sedikit menurunkan saturasi highlight sangat terang, beri `post.vig.uniforms.sat.value = 1.06–1.12`. *(Pakai `NeutralToneMapping` hanya bila `STYLE.md` seperti `glass-product` secara tegas mewajibkannya.)* |

---

## 3. Kode Resep Siap Pakai (100% Deterministik & SwiftShader-Safe)

### A. Procedural Noise → `bumpMap` & `roughnessMap` Deterministik
```js
function mulberry32(a) {
  return () => {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export function makeProceduralMaps(seed = 42, kind = 'concrete', size = 256) {
  const rng = mulberry32(seed);
  const grid = Float32Array.from({ length: 64 * 64 }, () => rng());
  const sample = (x, y) => {
    const xi = ((Math.floor(x) % 64) + 64) % 64, yi = ((Math.floor(y) % 64) + 64) % 64;
    const x1 = (xi + 1) % 64, y1 = (yi + 1) % 64;
    const fx = x - Math.floor(x), fy = y - Math.floor(y);
    const sx = fx * fx * (3 - 2 * fx), sy = fy * fy * (3 - 2 * fy);
    const a = grid[yi * 64 + xi], b = grid[yi * 64 + x1];
    const c = grid[y1 * 64 + xi], d = grid[y1 * 64 + x1];
    return (a + (b - a) * sx) + ((c + (d - c) * sx) - (a + (b - a) * sx)) * sy;
  };
  const fbm = (u, v, freq = 6) => {
    let val = 0, amp = 0.5, f = freq;
    for (let o = 0; o < 4; o++) { val += sample(u * f, v * f) * amp; f *= 2; amp *= 0.5; }
    return val;
  };

  const bCv = document.createElement('canvas'), rCv = document.createElement('canvas');
  bCv.width = rCv.width = size; bCv.height = rCv.height = size;
  const bCtx = bCv.getContext('2d'), rCtx = rCv.getContext('2d');
  const bImg = bCtx.createImageData(size, size), rImg = rCtx.createImageData(size, size);

  for (let y = 0; y < size; y++) {
    for (let x = 0; x < size; x++) {
      const u = x / size, v = y / size;
      let n = fbm(u, v, kind === 'metal_brushed' ? 2 : 7);
      if (kind === 'metal_brushed') n = fbm(u * 0.25, v * 5.0, 8);
      const bVal = Math.round(Math.max(0, Math.min(255, n * 255)));
      let rNorm = 0.72 + (n - 0.5) * 0.35;
      if (kind === 'metal_brushed') rNorm = 0.24 + (n - 0.5) * 0.22;
      if (kind === 'wet_asphalt') rNorm = n > 0.54 ? 0.05 : 0.58 + (n - 0.3) * 0.30; // puddle mask!
      if (kind === 'organic_skin') rNorm = 0.62 + (n - 0.5) * 0.16;
      const rVal = Math.round(Math.max(0, Math.min(255, rNorm * 255)));
      const idx = (y * size + x) * 4;
      bImg.data[idx] = bImg.data[idx + 1] = bImg.data[idx + 2] = bVal; bImg.data[idx + 3] = 255;
      rImg.data[idx] = rImg.data[idx + 1] = rImg.data[idx + 2] = rVal; rImg.data[idx + 3] = 255;
    }
  }
  bCtx.putImageData(bImg, 0, 0); rCtx.putImageData(rImg, 0, 0);
  const bumpMap = new THREE.CanvasTexture(bCv), roughnessMap = new THREE.CanvasTexture(rCv);
  bumpMap.wrapS = bumpMap.wrapT = roughnessMap.wrapS = roughnessMap.wrapT = THREE.RepeatWrapping;
  return { bumpMap, roughnessMap };
}
```

### B. Fresnel Rim + Subsurface Scattering Ringan (`onBeforeCompile`)
```js
export function applyFresnelAndSSS(mat, opts = {}) {
  const { rimColor = '#7dd3fc', rimPower = 3.0, rimStrength = 0.45, sssColor = '#ff7b54', sssStrength = 0.0 } = opts;
  mat.onBeforeCompile = shader => {
    shader.uniforms.uRimCol = { value: new THREE.Color(rimColor) };
    shader.uniforms.uRimPow = { value: rimPower };
    shader.uniforms.uRimStr = { value: rimStrength };
    shader.uniforms.uSssCol = { value: new THREE.Color(sssColor) };
    shader.uniforms.uSssStr = { value: sssStrength };
    shader.fragmentShader =
      `uniform vec3 uRimCol, uSssCol; uniform float uRimPow, uRimStr, uSssStr;\n` +
      shader.fragmentShader.replace(
        '#include <dithering_fragment>',
        `
        vec3 nrm = normalize(vNormal);
        vec3 vw  = normalize(vViewPosition);
        float fres = pow(1.0 - clamp(abs(dot(nrm, vw)), 0.0, 1.0), uRimPow);
        gl_FragColor.rgb += uRimCol * fres * uRimStr;
        if (uSssStr > 0.001) {
          float backWrap = pow(clamp(dot(-vw, normalize(vec3(0.4, 0.7, 0.5))), 0.0, 1.0), 2.5);
          gl_FragColor.rgb += uSssCol * backWrap * uSssStr;
        }
        #include <dithering_fragment>`
      );
  };
  mat.needsUpdate = true;
}
```

### C. Volumetric Light Shaft (Halus & Tanpa Kotak GTAO)
```js
export function makeVolumetricShaft({ rTop = 28, rBot = 180, height = 520, color = '#bae6fd', opacity = 0.22 } = {}) {
  const geo = new THREE.CylinderGeometry(rTop, rBot, height, 24, 1, true);
  const mat = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending,
    uniforms: { uCol: { value: new THREE.Color(color) }, uOp: { value: opacity } },
    vertexShader: `varying vec2 vUv; varying vec3 vN; varying vec3 vV;
      void main(){ vUv = uv; vN = normalize(normalMatrix * normal); vec4 mv = modelViewMatrix * vec4(position,1.); vV = -mv.xyz; gl_Position = projectionMatrix * mv; }`,
    fragmentShader: `varying vec2 vUv; varying vec3 vN; varying vec3 vV; uniform vec3 uCol; uniform float uOp;
      void main(){
        float vert = smoothstep(0.0, 0.35, vUv.y) * smoothstep(1.0, 0.78, vUv.y);
        float edge = pow(clamp(abs(dot(normalize(vN), normalize(vV))), 0.0, 1.0), 1.6);
        gl_FragColor = vec4(uCol, vert * edge * uOp);
      }`
  });
  return new THREE.Mesh(geo, mat);
}
```

### D. Wet Planar Reflection Floor (`Reflector` 512px + Lapisan Clearcoat)
```js
import { Reflector } from 'three/addons/objects/Reflector.js';

export function makeWetPlanarFloor(w, h, yPos, wetMaps) {
  const grp = new THREE.Group();
  const mirror = new Reflector(new THREE.PlaneGeometry(w, h), {
    clipBias: 0.003, textureWidth: 512, textureHeight: 512, color: 0x3b4858
  });
  mirror.rotation.x = -Math.PI / 2;
  mirror.position.y = yPos;
  grp.add(mirror);

  const wetOverlay = new THREE.Mesh(
    new THREE.PlaneGeometry(w, h),
    new THREE.MeshPhysicalMaterial({
      color: '#1e293b', transparent: true, opacity: 0.62, roughness: 1.0,
      roughnessMap: wetMaps.roughnessMap, bumpMap: wetMaps.bumpMap, bumpScale: 0.8,
      clearcoat: 1.0, clearcoatRoughness: 0.05, envMapIntensity: 1.6
    })
  );
  wetOverlay.rotation.x = -Math.PI / 2;
  wetOverlay.position.y = yPos + 0.6;
  wetOverlay.receiveShadow = true;
  grp.add(wetOverlay);
  return grp;
}
```

### E. ACES Tone Mapping + Distance Fog + Color Grading (`post.js`)
```js
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.04;
scene.fog = new THREE.FogExp2('#0c2440', 0.00028); // selaraskan dengan warna cakrawala/laut!

// Di post.vig.uniforms (Color Grading):
post.vig.uniforms.amt.value = 0.28;
post.vig.uniforms.warm.value = 0.08;
post.vig.uniforms.contrast.value = 0.14;
post.vig.uniforms.sat.value = 1.10;
```

---

## 4. Peringatan Performa (Render CPU/SwiftShader)
- Jangan memakai `Reflector` > `512×512` pada video 2.000+ frame; `512×512` yang tertutup lapisan `wetOverlay` sudah terlihat sangat realistis dan jauh lebih cepat.
- Jangan mengaktifkan `transmission: 1` pada 10+ mesh sekaligus; untuk jendela/genangan/kaca *cutaway* yang banyak, kombinasikan `clearcoat: 1.0`, `opacity`, `envMapIntensity: 1.8`, dan `depthWrite: false`.
- Selalu set `visible = false` pada *volumetric light* atau partikel ber-`opacity === 0` agar GTAO tidak mencetak bayangan kotak.
