# Standar Rig Karakter Kartun Detail, Ekspresi Adaptif Gaya & Multi-Shot (v2.5)

Dokumen ini disusun berdasarkan **hasil bedah nyata `JuneYaooo/rea-video`** terhadap video referensi `Bunker nuklir, bikinnya gimana?` (`720×1280`, 30 fps, `158.80 s`) dan standar animasi film kartun 3D modern.

---

## 1. Benchmark Terukur dari Video Referensi (`rea-video`)

| Metrik | Video Referensi (*Bunker Nuklir*) | Standar Minimum `/explainer-3d` v2.5 |
|---|---|---|
| Total shot | **41 shot** (`158.80 s`) | **28–42 shot** per ~150 s |
| Durasi rata-rata shot | **3,87 detik** (median **3,33 s**) | **3,0–5,5 detik** rata-rata |
| Shot cepat (≤ 2 s) | **14 shot** (34%) | ≥ 20% untuk *cut* reaksi & *reveal* |
| Shot sedang (2–4 s) | **14 shot** (34%) | ~35–45% |
| Shot > 7 s | Hanya **6 shot** (15%) | Maks 15% (khusus *establish* / *outro*) |
| Kepadatan SFX | **71 hit** (~1 hit tiap **2,2 s**) | ≥ 1 hit tiap **2,5–3,5 s** (*cut whoosh*, *pop*, *foley* aksi) |
| Chunk Subtitle | **143 chunk** (1–2 baris pendek) | Pendek, jelas, tanpa baris yatim 1 kata |
| Ekspresi Karakter | **Wajah kartun detail** (sclera, pupil, kilau mata, kelopak menutup `> <` saat takut, alis miring, mulut terbuka/senyum, pipi merona, siku & lutut menekuk) | **WAJIB** ekspresi kartun detail + adaptif gaya prompt! |

---

## 2. Standar Wajah Kartun Detail (Setara Film Animasi Kartun 3D)

**LARANGAN:** Jangan pernah membuat kepala karakter dari bola polos, mata tanpa kilau/kelopak, alis kotak kaku tipis, atau lengan/kaki berupa 1 balok lurus!

### A. Anatomi Wajah Kartun Lengkap (`smooth(45)` pada wajah kecuali diminta lain)
1. **Base Kepala & Profil Kartun:** kepala sedikit lonjong dengan pipi/rahang halus, telinga L/R, hidung kecil proporsional, rambut/poni/topi/helm berlapis, dan **pipi merona (`*_blush_l/r`, *matte* peach-pink lembut, opacity ~0.45)**.
2. **Mata Kartun Hidup (Wajib 4 Lapisan!):**
   - `*_eye_l`, `*_eye_r`: bola mata putih (*sclera*).
   - `*_pupil_l`, `*_pupil_r`: iris berwarna + pupil gelap (geser `x/y` di Three.js untuk melirik ke objek/lawan bicara).
   - **`*_catch_l`, `*_catch_r` (*Eye Catchlight* — WAJIB!):** bola putih mengkilap kecil (`r ≈ 0.35 × pupil`, di sudut kanan-atas tiap pupil) agar mata terlihat hidup seperti film kartun!
   - **`*_lid_top_l/r`, `*_lid_bot_l/r` (Kelopak Mata Atas & Bawah):** separuh bola/topi warna kulit yang ber-pivot di pusat bola mata sehingga bisa:
     - terbuka lebar (`rotX = -0.75`) saat antusias/kaget,
     - setengah turun (`rotX = -0.22`) saat curiga/serius/lelah,
     - menutup rapat (`rotX = +0.05` & bawah `-0.05`) untuk berkedip alami atau merem takut/menahan sakit (`> <`)!
3. **Alis Kartun Berlekuk (`*_brow_l/r`):**
   - Bentuk meruncing/melengkung (*tapered* atau *loft*, bukan balok persegi datar!), pivot di tengah alis untuk 6 emosi: `neutral`, `happy`, `curious`, `worried`, `angry`, `shock`.
4. **Mulut Kartun Multi-State + Lip-Sync (Minimal 4 State *Swappable*!):**
   - `*_mouth_smile`: lengkung senyum hangat (saat berhasil/ramah).
   - `*_mouth_frown`: lengkung khawatir/sedih/tegang (saat masalah muncul).
   - `*_mouth_shock`: oval O/D terbuka lengkap dengan **baris gigi atas putih (`*_teeth`) + lidah merah muda (`*_tongue`)** di bagian dalam!
   - `*_mouth_talk`: oval kecil yang diskalakan `scale.y` mengikuti amplitudo suara WAV / kurva bicara deterministik (`talkAmp`) saat karakter berbicara atau berteriak.
5. **Reaksi Kartun 3D Opsional (*Spring Pop-In*):**
   - **`*_sweat_drop`:** tetesan air mata biru mengkilap di pelipis saat panik/kepanasan/terkejut.
   - **Ikon `?` / `!` melayang** di atas kepala saat curiga/kaget (dengan *scale spring*!).
   - **Garis gerak (*speed lines*)** saat karakter berlari kencang atau benda jatuh cepat.

### B. Anatomi 2-Ruas Ber-pivot (Anti Batang Kaku!)
- **Torso berlapis:** kemeja/jaket + kerah + sabuk/saku/celemek, pivot pinggang (*breathing*, *lean*, *counter-twist*).
- **Lengan 2 ruas:** `*_uarm_l/r` (pivot bahu) → `*_farm_l/r` + telapak tangan (pivot siku!).
- **Kaki 2 ruas:** `*_thigh_l/r` (pivot pinggul) → `*_shin_l/r` + sepatu bersol (pivot lutut!).
- **Makhluk / Hantu / Hewan:** wajib fitur ekspresif khas (mata bercahaya + catchlight, mulut menganga bergigi/gelap, atau rahang bawah `*_jaw` terpisah untuk mengaum).

---

## 3. Tabel Adaptasi Gaya Karakter Sesuai Prompt User

Sesuaikan proporsi, material, dan tingkat *cartooniness* **otomatis mengikuti gaya yang ditulis user di prompt**:

| Gaya Prompt | Proporsi Kepala : Tubuh | Shading & Material | Ciri Ekspresi Wajah Khas |
|---|---|---|---|
| **`cartoon-pixar` / `bunker-3d`** (Cerah / Explainer) | `1 : 3.5` (kepala ekspresif besar) | `smooth(45)`, warna hangat jenuh, `roughness 0.55–0.70` | *Catchlight* terang, *cheek blush* jelas, gigi & lidah terlihat saat kaget/senyum, *sweat drop* & reaksi komik. |
| **`lowpoly-stylized`** (Low-Poly Modern) | `1 : 4.0` | Dunia/rambut/baju `flat()`, **wajah tetap `smooth(45)`** | Tetap pakai *catchlight*, kelopak, alis berlekuk, & mulut multi-state agar ekspresi tetap tajam saat *close-up*! |
| **`horror-cartoon`** (Horor Kartun / Misteri) | `1 : 4.0` | Kontras tinggi, *rim light* dingin + *faceFill* hangat lembut saat *close-up* | Mata sedikit lebih besar, kelopak melebar penuh saat ketakutan, *sweat drop*, rahang/mulut O kaget dramatis. |
| **`chibi-isometric`** (Imut / Isometrik) | `1 : 2.5` | Warna pastel bersih, `roughness 0.60–0.78`, bentuk membulat gempal | Mata oval besar dengan **double catchlight**, pipi merona tebal, tangan/kaki pendek gempal ber-pivot. |
| **`exploded-teardown`** (Dengan operator bila ada) | `1 : 5.0` (stylized realistis ringan) | Matte teknis bersih (`roughness 0.65–0.80`) | Tetap beri mata + pupil + alis + mulut rapi tanpa efek komik berlebihan. |

---

## 4. Resep Implementasi Three.js (`setCartoonFace`)

Gunakan helper deterministik ini agar **6 emosi kartun + *auto-blink* + *gaze* + *lip-sync* + *sweat drop*** konsisten di seluruh karakter:

```js
export function setCartoonFace(rig, t, opts = {}) {
  const { emotion = 'neutral', gazeX = 0, gazeY = 0, talkAmp = 0, sweat = 0 } = opts;
  const blink = emotion !== 'shock' && emotion !== 'fear' && ((t + rig.seed) % 3.4) < 0.12;

  // 1. Kelopak mata atas/bawah
  const lidMap = {
    neutral: [-0.62, 0.62],
    happy:   [-0.55, 0.35],
    curious: [-0.30, 0.55],
    worried: [-0.42, 0.45],
    angry:   [-0.18, 0.52],
    shock:   [-0.92, 0.85],
    fear:    [-0.10, 0.12], // menyipit / merem rapat > <
  };
  const [lt, lb] = blink ? [0.06, -0.06] : (lidMap[emotion] || lidMap.neutral);
  if (rig.lidTopL) rig.lidTopL.rotation.x = lt;
  if (rig.lidTopR) rig.lidTopR.rotation.x = lt;
  if (rig.lidBotL) rig.lidBotL.rotation.x = lb;
  if (rig.lidBotR) rig.lidBotR.rotation.x = lb;

  // 2. Mata, pupil & catchlight mengikuti arah pandang
  const eyeScale = (emotion === 'shock') ? 1.24 : 1.0;
  for (const e of [rig.eyeL, rig.eyeR]) if (e) e.scale.setScalar(eyeScale);
  for (const p of [rig.pupilL, rig.pupilR]) {
    if (!p) continue;
    p.position.x = p.userData.bx + gazeX;
    p.position.y = p.userData.by + gazeY;
  }
  for (const c of [rig.catchL, rig.catchR]) {
    if (!c) continue;
    c.visible = !blink && emotion !== 'fear';
    c.position.x = c.userData.bx + gazeX * 0.9;
    c.position.y = c.userData.by + gazeY * 0.9;
  }

  // 3. Alis berlekuk (translasi Y + rotasi Z)
  const browMap = {
    neutral: [0, 0, 0, 0],
    happy:   [1.6, 0.08, 1.6, -0.08],
    curious: [2.2, 0.16, -0.8, 0.10],
    worried: [2.0, 0.30, 2.0, -0.30],
    angry:   [-1.8, -0.32, -1.8, 0.32],
    shock:   [4.2, 0.28, 4.2, -0.28],
    fear:    [1.8, 0.36, 1.8, -0.36],
  };
  const [yl, rl, yr, rr] = browMap[emotion] || browMap.neutral;
  if (rig.browL) { rig.browL.position.y = rig.browL.userData.by + yl; rig.browL.rotation.z = rl; }
  if (rig.browR) { rig.browR.position.y = rig.browR.userData.by + yr; rig.browR.rotation.z = rr; }

  // 4. Mulut multi-state + lip-sync (talkAmp: 0..1)
  const talking = talkAmp > 0.08;
  const showShock = emotion === 'shock' || emotion === 'fear';
  const showSmile = !talking && !showShock && (emotion === 'happy' || emotion === 'neutral');
  const showFrown = !talking && !showShock && !showSmile;
  if (rig.mouthSmile) rig.mouthSmile.visible = showSmile;
  if (rig.mouthFrown) rig.mouthFrown.visible = showFrown;
  if (rig.mouthShock) rig.mouthShock.visible = showShock;
  if (rig.mouthTalk) {
    rig.mouthTalk.visible = talking && !showShock;
    rig.mouthTalk.scale.y = 0.25 + talkAmp * 1.35;
  }

  // 5. Reaksi kartun sweat drop (pop-in pegas)
  if (rig.sweatDrop) {
    rig.sweatDrop.visible = sweat > 0.01;
    rig.sweatDrop.scale.setScalar(sweat);
    rig.sweatDrop.position.y = rig.sweatDrop.userData.by - (t * 14 % 10) * sweat;
  }
}
```

---

## 5. Animasi Kartun Luwes — LARANGAN "Idle Slop" Robotik! (v3.0)

> **LARANGAN KERAS:** Jangan pernah membuat karakter diam hanya bergoyang metronomik `Math.sin(t * 2.4)` (*idle slop* robotik)! Gerakan kartun yang hidup punya **niat (*acting beat*), transisi cepat (*snappy*), *overshoot*, *squash & stretch*, dan jeda (*hold*)**.

### 5 Prinsip Wajib Animasi Kartun Luwes Deterministik `f(t)`

1. **Pose-to-Pose Acting Beats (`ACTING_BEATS[]`):**
   Setiap **2–4 detik** saat karakter tampil di layar, wajib berikan **niat akting nyata**: mencondongkan badan penasaran, menunjuk objek, menggaruk kepala, mengelap keringat di dahi, memindahkan tumpuan berat (*weight shift* pinggul kiri↔kanan), menoleh cepat (*eye dart* duluan → kepala menyusul), atau tersentak mundur!
2. **Snappy Cartoon Timing (Overshoot + Crisp Hold):**
   Perpindahan pose dilakukan cepat (**`0,18–0,34 detik`**) memakai `back(u, 1.9)` atau `spring(dt, k=12, z=0.42)`, lalu **tahan mantap** di pose tujuan (bukan mengambang sinusoidal terus-menerus!).
3. **Volume-Preserving Squash & Stretch (`squashScale`):**
   Setiap lompatan, kaget, mendarat, atau pop-in properti wajib menjaga volume:
   ```js
   export function squashScale(mesh, s) {
     // s > 0: memanjang vertikal (jump/pop); s < 0: gepeng (landing/anticipation)
     const sy = Math.max(0.55, 1 + s);
     const sxz = 1 / Math.sqrt(sy);
     mesh.scale.set(sxz, sy, sxz);
   }
   ```
4. **Phase-Delayed Follow-Through / Overlap (Rantai Gerak Tertunda):**
   Jangan gerakkan seluruh bagian tubuh di milidetik yang sama! Beri jeda deterministik (`t - delay`) agar gerakan terasa luwes seperti kartun:
   - `torso` bergerak di waktu **`t`**
   - `head` menyusul di **`t - 0.08`**
   - `hair / hat / apron` menyusul di **`t - 0.14`**
   - `upperArm` di **`t`** → `forearm / hand` menyusul di **`t - 0.10`**
   - `thigh` di **`t`** → `shin / shoe` menyusul di **`t - 0.09`**
5. **Walk / Run Cycle & Antisipasi Kaget:**
   - *Hip bob* sinkron langkah (`abs(sin(phase)) * (run ? 9 : 4.5)`), *squash* tipis `-0.06` tepat saat kaki menginjak tanah, *stretch* `+0.06` saat melayang, *forward lean*, **lutut & siku menekuk tajam**.
   - **Antisipasi sebelum aksi besar:** *squat* kecil / tarik bahu kebelakang `0.15 s` sebelum melompat, menunjuk, atau lari!
   - **Reaksi kaget (*startled recoil*):** `emotion: 'shock'`, `sweat: 1`, `squashScale(torso, 0.14)` lalu settle `-0.08 → 0`, kedua siku naik melindungi wajah, *eye dart* duluan lalu kepala & badan mundur.

### Helper `poseAt(t, beats)` (Ganti Loop Sinus Idle!)
```js
// beats = [{ t: 0.0, headY: 0, torsoX: 0, armL: -0.1, armR: -0.1, shiftX: 0, sq: 0 }, ...]
export function poseAt(t, beats, trans = 0.28) {
  let prev = beats[0], next = beats[0];
  for (let i = 0; i < beats.length; i++) {
    if (beats[i].t <= t) { prev = beats[Math.max(0, i - 1)]; next = beats[i]; }
  }
  const u = Math.min(1, Math.max(0, (t - next.t) / trans));
  const k = back(u, 1.85); // snappy cartoon overshoot -> crisp settle!
  const out = {};
  for (const key of Object.keys(next)) {
    if (key === 't') continue;
    const a = prev[key] ?? 0, b = next[key] ?? 0;
    out[key] = a + (b - a) * k;
  }
  return out;
}
// Contoh follow-through:
// const pBody = poseAt(t, ACTING_BEATS);
// const pHead = poseAt(t - 0.08, ACTING_BEATS);
// const pArms = poseAt(t - 0.10, ACTING_BEATS);
```

### Kamera Multi-Shot (`SHOTS[]`) & Camera Shake
- Ganti 1 spline lambat dengan **30–40 shot dinamis** (rata-rata **3–5 detik per shot**), gabungkan *hard cut*, *whip push-in*, *low-angle*, *over-the-shoulder*, dan **wajib minimal 3–5 *close-up* wajah karakter** dengan *faceFill* lembut agar *catchlight*, kelopak, alis, dan mulut kartun terbaca 100% tajam.
- *Camera Shake:* `(sin(t*53)*0.6 + sin(t*31)*0.4) * amp * exp(-dt * 4.5)` saat petir, auman, lampu padam, atau benturan.

---

## 6. Mode Karakter 2D Stickman Ekspresif (Kurva Bézier + 2-Bone IK + Wajah Kartun Jelas — v4.2)

Ketika user meminta gaya **2D stickman**, **poly 2D cartoon**, atau merasa karakter silinder 3D terlalu kaku seperti robot, ganti rig 3D dengan modul **`src/stickman2d.js`** yang digambar di atas `<canvas id="ov">` (di belakang subtitle kinetik & judul):

1. **Lengan, Kaki & Tulang Belakang Kurva (*Rubber-Hose* + 2-Bone IK):**
   - Hitung posisi siku/lutut memakai `solveIK2D(root, target, l1, l2, bendDir)` lalu gambar dengan **`quadraticCurveTo`** berujung bulat (`lineCap = 'round'`, *outline* tinta gelap `#141820` + aksen warna lengan/baju opsional).
   - **Tulang belakang melengkung dinamis:** membungkuk saat menggali/mendorong, melengkung ke belakang saat *anticipation* atau *shock recoil*, dan condong menahan angin.
   - **Dilarang keras** menggambar garis lurus kaku seperti robot atau hanya bergoyang sinus di tempat!
2. **Wajah Kartun Vektor Besar & Super Jelas (`drawFace2D`):**
   - Kepala bulat besar krem-putih (`#fff5e8`) ber-*outline* tinta tebal agar mimik terbaca tajam baik di *wide shot* maupun *close-up*.
   - **7 Ekspresi Jelas:** `happy` (`^ ^` / senyum lebar), `excited` (mata berbinar + cengir gigi), `curious` (alis miring sebelah + melirik objek + `?`), `worried` (alis naik dalam + mulut bergelombang + keringat), `shock` (mata melebar + mulut O gelap bergigi & lidah + `!`), `effort` (mata menyipit `> <` menahan dorongan/pukulan), `cough` (pipi/mulut terbatuk kipas asap).
   - **Auto-blink** alami setiap `~3,2 s`, *gaze tracking* ke arah mesin aktif, *cheek blush*, *sweat drop*, dan ikon reaksi komik (`!`, `?`, `💡`, bintang benturan).
3. **Koreografi `ACTING_BEATS[]` Rapat (≥ 1 Aksi Baru tiap 1,2–2,5 s):**
   - Wajib pakai **transisi cepat `back(u, 1.85)`**, *squash & stretch* menjaga volume, *weight shift* pinggul/lutut, **dan *follow-through* tertunda** (`head t-0.07`, `hat/hair t-0.11`, `hands t-0.08`).
   - Pada shot *wide/medium/face close-up*, proyeksikan koordinat dunia 3D `(cx, 0, cz)` lewat `camera` Three.js sehingga ukuran stickman proporsional dengan lingkungan 3D; pada shot *interior cutaway* yang rapat, tampilkan sebagai *presenter* pekerja 2D di sisi kiri-bawah (`x ≈ 215`, di atas zona caption) yang menunjuk & bereaksi ke arah mekanisme tengah!
4. **Verifikasi *Motion Strip* 4 Frame Berurutan:**
   - Sebelum render video penuh, wajib render minimal 2 *strip* berisi 4 frame berurutan (`Δt = 0.25 s`, misal aksi menggali & aksi tersentak kaget) lalu inspeksi dengan `read_file` untuk membuktikan gerakan benar-benar luwes antar frame!
