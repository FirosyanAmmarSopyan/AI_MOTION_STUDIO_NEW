# Panduan Gaya Visual, Three.js, Efek Proses Internal & Overlay

> **WAJIB BACA (v4.2 — Katalog Gaya Lemo, `post.js` & 18 Kata Kunci Kualitas Visual):** Jangan membatasi diri pada *shading* Three.js polos! Baca **[lemo-styles-catalog.md](./lemo-styles-catalog.md)** untuk memilih & menggabungkan 100+ gaya resmi Lemo-Opuscar (`teardown`, `precise-mechanism`, `lowpoly-island`, `glass-product`, `security-xray`, `hologram-hud`, `isometric-picture-book`, `white-model`, `assembly-line-diagram`, dll.) serta **[visual-quality-keywords.md](./visual-quality-keywords.md)** untuk resep siap pakai 18 kata kunci CGI (`Detailed Geometry`, `PBR Materials`, `Global Illumination`, `Wet Reflections`, `Volumetric Light`, `Depth of Field`, `Emissive + Bloom`, `Color Grading`, `Procedural Noise`, `Bump Mapping`, `Roughness Map`, `Ambient Occlusion`, `Directional Shadow`, `Subsurface Scattering`, `Planar Reflection`, `Fresnel Rim`, `Distance Fog`, `ACES Tone Mapping`).

## 1. Arsitektur Halaman (`index.html` + `src/`)

Semua halaman Lemo memakai `importmap` menuju `node_modules` pustaka (jangan pernah pakai `../..`):
```html
<script type="importmap">
{"imports":{"three":"/node_modules/three/build/three.module.js","three/addons/":"/node_modules/three/examples/jsm/"}}
</script>
```
Kontrak global wajib agar `still.mjs`, `video.mjs`, `events.mjs`, dan `readcheck.mjs` bekerja:
- `window.DUR`: total durasi video (detik)
- `window.render(t)`: deterministik penuh (tanpa `Date.now()`, tanpa `Math.random()` tanpa seed, tanpa state dari frame sebelumnya)
- `window.EV`: array event suara `[{t, type, ...}]` untuk `mix.py`
- `window.TEXTS()`: array teks yang sedang tampil penuh `[{id, text, x0, y0, x1, y1}]` untuk `readcheck.mjs`
- `window.READY = true`: diset setelah GLB, HDRI, dan `await document.fonts.ready` selesai.

## 2. Preset Pencahayaan & Material Menurut Gaya

### A. Gaya `exploded-teardown` (Mekanik / Produk / Hardware)
- **Latar:** gradien radial grafit gelap `#34363a → #232528 → #0d0e10`.
- **HDRI:** `/core/assets/polyhaven/photo_studio_loft_hall_2k.hdr` (`environmentIntensity: 0.42–0.45`).
- **Lampu:** `DirectionalLight` hangat (`#fff1e2`, `1.35–1.45`, `shadowMap 4096`), `RectAreaLight` rim dingin (`#dfe9ff`, `4.6`), `RectAreaLight` atas (`#ffffff`, `0.55`), `HemisphereLight` (`0.20`).
- **Post (`core/three/post.js`):** `ssaa: 2`, `ao: true`, `bloom.threshold = 1.75–1.95` (tinggi agar pantulan logam tidak bocor putih, hanya percikan/api yang *bloom*!).
- **Anti *Crushed Black*:** Material hitam/plastik gelap wajib di-lerp ~30% ke `#42464c` agar tidak lenyap di latar grafit.
- **Tipografi & Aksen:** `Inter` + `JetBrains Mono` (OFL, taruh di `fonts/`), putih hangat `#f1efe9`, satu warna aksen `#ff6b3d` untuk indeks dua digit (`01`–`11`), garis dimensi, dan titik penanda rasio.

### B. Gaya `lowpoly-cutaway` (Diorama / Bunker / Kapal Selam / Karakter Orang)
- **Latar:** gradien langit siang/sore (misal `#7db8e8 → #cfe4f5` atau dramatis `#4b5563 → #1f2937` saat adegan ledakan/bencana/bawah laut).
- **Lampu + HDRI (Wajib v4.0):** `DirectionalLight` matahari hangat (`#fff4dc`, `1.7–1.9`, bayangan lembut) + `HemisphereLight` langit-tanah (`#b8dcff`, `#5c4632`, `0.55–0.65`) + lampu praktis di dalam ruangan (`PointLight` dengan `decay = 0` di skala mm) + **HDRI lembut (`/core/assets/polyhaven/photo_studio_loft_hall_2k.hdr`, `environmentIntensity: 0.35–0.45`)** agar logam mesin, kaca periskop, dan *chamfer* tetap berkilau realistis!
- **Post-Processing (`core/three/post.js` — Wajib v4.2):** gunakan `makePost(renderer, scene, camera, W, H, { ssaa: 2, ao: true, aoRadius: 120, aoAmt: 0.72 })` dengan `THREE.ACESFilmicToneMapping`, `bloom.threshold = 1.65`, dan `dof.maxCoc = 0` (wide) / `6..12` (macro *close-up* mekanisme). GTAO wajib untuk menggambar garis celah antar komponen *low-poly* & rongga *cutaway*!
- **Diferensiasi Material PBR:** Jangan jadikan semua objek plastik datar! Pisahkan secara tegas: **logam mesin/cermin/transduser** (`metalness: 0.85–1.0, roughness: 0.03–0.34`), **kaca lensa/tangki/radome** (`MeshPhysicalMaterial`, `transmission: 0.80–0.92, ior: 1.48`), **baja dicat** (`metalness: 0.30–0.55, roughness: 0.38–0.52`), dan **tanah/beton/baju/kulit** (`metalness: 0.0–0.08, roughness: 0.68–0.88`).
- **Subtitle gaya pendek/vertikal (`1080×1920`):** bila membuat rasio vertikal `9:16`, sesuaikan `<canvas>` dan `renderer.setSize(1080, 1920)` dari awal, lalu lewatkan `--size 1080x1920` ke semua perintah `still.mjs`, `video.mjs`, dan `readcheck.mjs`.

### C. Gaya Lemo Lain & Mode *Multi-Style Hybrid Cutaway* (v4.0)
- Sebelum memakai gaya Lemo lain (`precise-mechanism`, `glass-product`, `security-xray`, `hologram-hud`, `isometric-picture-book`, `white-model`, `assembly-line-diagram`, `brick-toy`, `tilt-shift`, dll.), **selalu baca `%USERPROFILE%\lemo-opuscar\styles\<slug>\STYLE.md`**.
- **Rekomendasi *Hybrid*:** Pakai `lowpoly-island` / `isometric-picture-book` untuk cerita karakter & dunia luar, lalu aktifkan teknik bedah Lemo saat masuk ke subsistem rumit:
  - *Exploded Teardown Cutaway* (`teardown`) — cangkang `_front` bergeser terbuka & komponen melayang sepanjang sumbu rakitan.
  - *Color-Coded Focus* (`precise-mechanism`) — subsistem yang sedang dijelaskan menyala dalam aksen, bagian lain meredup netral.
  - *Glass / X-Ray Reveal* (`glass-product` / `security-xray`) — cangkang luar memudar menjadi kaca transparan untuk memperlihatkan bola transduser sonar atau aliran pipa tersembunyi.

### D. Standar Rendering Sinematik & Tekstur Prosedural (v4.2)
Terapkan teknik berikut secara deterministik agar hasil akhir kaya detail namun tetap cepat di *headless render*:
- **Tone Mapping & Color Grading:** Gunakan `renderer.toneMapping = THREE.ACESFilmicToneMapping` (`toneMappingExposure: 1.0–1.1`) serta penyesuaian kontras/saturasi ringan di `post.js` (`Color Grading`) tanpa mengorbankan keterbacaan label/caption.
- **Global Illumination (Aproksimasi) & Pencahayaan:** Padukan **HDRI** (`scene.environment`) + **`HemisphereLight`** (*sky/ground bounce*) + **GTAO (`Ambient Occlusion`)** + **`Directional Shadow`** (`PCFSoftShadowMap`, `shadowMap 2048–4096`).
- **Emissive Bloom & Depth of Field:** Gunakan `bloom.threshold` tinggi (`1.65–1.95`) agar hanya percikan/api/emissive yang berpendar, dan `dof.maxCoc` pada *close-up* mekanisme/wajah.
- **PBR Textures & Procedural Noise (`Roughness Map` + `Bump Mapping`):** Buat tekstur prosedural deterministik yang **halus/terinterpolasi** (hindari *per-pixel white noise* dengan `bumpScale` tinggi karena menimbulkan artefak seperti butiran pasir mengambang di jalanan!).
- **Detailed Geometry & Procedural Instancing:** Pertahankan geometri detail dari Sculta, dan gunakan `THREE.InstancedMesh` untuk elemen berulang (baut, paku keling, ubin, batu, vegetasi, partikel).
- **Subsurface Scattering & Fresnel Rim:** Gunakan `MeshPhysicalMaterial` (`thickness`, `attenuationColor`, `transmission`, `sheen`/`clearcoat`) untuk kulit, daun, atau plastik tipis, serta rim light / Fresnel untuk memisahkan siluet objek dari latar.
- **Distance Fog, Volumetric Light & Planar Reflections (Selektif):**
  - Tambahkan `THREE.Fog` / `THREE.FogExp2` untuk kedalaman atmosfer luar ruangan/bawah laut.
  - Gunakan *light cone* transparan (`AdditiveBlending`) untuk `Volumetric Light` (*god rays* senter/periskop/jendela).
  - Gunakan `Reflector` (`three/addons/objects/Reflector.js`) untuk `Planar Reflections` **hanya** pada permukaan air tenang atau lantai mengkilap agar performa render tetap terjaga.

### E. Standar Gaya `howcome-3d` di Blender (v5.0 — WAJIB!)
Saat membangun adegan dengan **Blender (`BLENDER_EEVEE` / `CYCLES`)** untuk meniru gaya video referensi `HOWCOME`:
1. **Karakter Lengkap & Ekspresif (DILARANG silinder tanpa wajah/tangan!):**
   - Wajib memiliki **torso berkerah + lengan 2-ruas (`uarm` → `farm` + tangan) + kaki 2-ruas (`thigh` → `shin` + kaki/sandal jepit)**, kepala halus dengan **mata putih + pupil + alis ber-pivot + hidung + mulut ekspresif (`smile/frown/shock`)**, serta pakaian khas (topi jerami, kaos berkerah, celana pendek, atau hijab/sarung).
   - Wajib memiliki **pose akting dinamis** per babak (jongkok bekerja di tepi air, menoleh curiga, mulut terbuka kaget, mengacungkan dua jempol *thumbs-up*).
2. **Air Realistis Bebas Artefak Pasir:**
   - **DILARANG** memakai `Transmission Weight` tinggi + `Noise` frekuensi tinggi (`Scale > 2`) di EEVEE karena menimbulkan bintik pasir!
   - Gunakan `Alpha = 0.68–0.78`, `Roughness = 0.04`, riak gelombang halus (`Scale = 1.0–1.4`, `Bump Strength = 0.025`), batu kali dasar terlihat jelas, serta busa/partikel aliran putih lembut.
3. **Mesin, Pompa, Generator & Filter Detail (Anti-Kotak!):**
   - **DILARANG** membuat pompa, generator, atau bak filter hanya dari 1–3 `cube()`/`cylinder()` polos!
   - Setiap mesin wajib memiliki: **bodi utama bersirip pendingin (`array`)**, **flensa sambungan berbaut (`radial`)**, **siku pipa melengkung (`torus` 90°)**, **roda katup/keran berjari-jari**, **penampang *cutaway* dengan komponen bergerak di dalam** (impeler/katup/piringan besi), serta **media filter berupa tumpukan butiran batu/arang/bola bio diskret**.
4. **Subtitle Bersih `HOWCOME`:**
   - Gunakan teks putih tebal (`Inter` / `Arial Bold`, `50–54 px`) dengan bayangan lembut di sepertiga bawah-tengah (`2–4 kata` per chunk), **tanpa kotak gelap atau *pill* warna**.

## 3. Pustaka Efek Visual 3D Deterministik (Agar Proses Dalam Jelas Terlihat)

Setiap konsep fisika harus divisualisasikan dengan objek 3D sederhana yang bergerak deterministik terhadap `t`:

| Proses Fisika | Implementasi Three.js Deterministik |
|---|---|
| **Kebocoran gas / air** | 8–12 `SphereGeometry` bergerak keluar celah `u = (t * speed + i/N) % 1`, langsung padam (`opacity = 0`) saat komponen segel terpasang. |
| **Aliran udara / bensin / air** | `CatmullRomCurve3` sepanjang saluran/pipa + 14–20 partikel (`#38c6ff` untuk udara/bensin segar, `#c8b8a4` untuk asap/buang) dengan `pt = curve.getPoint(u)`. |
| **Aliran listrik & percikan busi** | `CubicBezierCurve3` mengikuti kabel + pulsa cyan-putih + **busur listrik bergerigi** (4 silinder tipis bersudut acak tetap + halo + `PointLight` berdenyut tajam). |
| **Ledakan / ruang bakar** | Dua bola konsentris (`#ff5c1a` luar + `#fff2b2` inti) yang mengembang selaras langkah dorong + `PointLight` oranye menerangi dinding *cutaway*. |
| **Panas & pendinginan** | Animasikan `material.emissive` merah-oranye (`#ff3b14`) pada blok/sirip, lalu sapu 10–12 batang angin cyan (`BoxGeometry` tipis) melewati sirip sambil menurunkan `emissiveIntensity → 0`. |
| **Rasio putaran / aliran torsi** | Pasang bola aksen oranye (`#ff6b3d`) langsung sebagai *child* pada gir/poros agar penonton bisa menghitung putaran, + pulsa oranye berjalan sepanjang jalur poros → kopling → girbok → roda. |
| **Gelombang kejut / radiasi** | Cincin ekspansi (`TorusGeometry` tipis) atau sinar kuning lurus yang memantul/berhenti saat menabrak dinding belokan/beton. |
| **Debu langkah kaki & benturan** | 4–6 `IcosahedronGeometry` matte yang meletus melebar & memudar tepat saat kaki menyentuh tanah atau properti mendarat (*impact puff*). |
| **Garis gerak (*Speed Lines*)** | 6–10 batang tipis semi-transparan di belakang karakter saat berlari kencang atau benda jatuh/melesat cepat. |
| **Pop-in properti kartun** | Munculkan komponen/objek baru dengan `spring(dt, k=11, z=0.42)` + *squash & stretch* + cincin *impact ring* tipis di pangkalnya! |
| **Badge kata kunci 3D melayang** | Teks besar singkat ber-outline tebal (`FALLOUT`, `BELOKAN`, `RANGKA BESI`) yang *pop-in* tepat di ruang kosong atas objek saat disebut narator. |
| **Level air tangki & ventilasi udara** | Mesh permukaan air 3D transparan di dalam rongga *cutaway* yang naik-turun sinkron dengan bukaan katup ventilasi atas + gelembung udara keluar atas / semburan udara bertekanan dari manifold bawah. |
| **Jalur sinar optik cermin 45° (*Z-ray*)** | Berkas sinar/laser tipis + titik pantul berkilau dari lensa luar → cermin atas 45° → turun poros *cutaway* → cermin bawah 45° → okuler mata kru. |
| **Gelombang sonar *ping* & *echo*** | Cincin akustik ekspansi 3D dari bola transduser (*emissive* berurutan) → memantul balik dengan warna berbeda saat menyentuh rintangan / tebing laut. |
| **Elektrolisis O2/H2 & *CO2 scrubber*** | Aliran gelembung O2 biru-cyan naik dari plat anoda menuju pipa kabin, H2 kuning-oranye keluar pipa buang, + kipas *blower* berputar menyedot partikel CO2 ke butiran *soda-lime*. |
| **Aliran hidrodinamika / aerodinamika kemudi** | Garis *streamlines* (`CatmullRomCurve3`) yang melengkung sinkron 1:1 dengan sudut bilah airfoil kemudi, langkah piston aktuator hidraulik, dan putaran roda kemudi kru. |

## 4. Aturan Kamera Multi-Shot, Ekspresi, Label & `readcheck`

- **Sistem Kamera Multi-Shot (`SHOTS[]` — anti kaku!):** Untuk cerita naratif/horor/explainer dengan karakter, **hindari satu spline lambat panjang**. Gunakan daftar `SHOTS[]` berdurasi rata-rata **3–5 detik per shot** (lihat benchmark `rea-video` di [character-rig-and-animation.md](./character-rig-and-animation.md)):
  ```js
  function evalShot(t, shots) {
    const s = shots.find(x => t >= x.t0 && t < x.t1) || shots[shots.length - 1];
    const u = ss(seg(t, s.t0, s.t1));
    return {
      pos: s.p0.map((v, i) => v + (s.p1[i] - v) * u),
      tgt: s.l0.map((v, i) => v + (s.l1[i] - v) * u),
      faceFill: s.faceFill || 0
    };
  }
  ```
- **Wajib `track(keys)` dengan array 3D:** Saat memakai spline, selalu kirim `[[t, [x, y, z]], ...]` (bukan angka skalar!).
- **PointLight skala mm:** Pada Three.js r155+ dengan koordinat mm, gunakan **`decay = 0`** dan `distance` terukur agar cahaya praktis terlihat tajam.
- **View Offset untuk Label:** Saat menampilkan label di sisi kanan (`lx = 1420`), geser proyeksi kamera dengan `camera.setViewOffset(W, H, +120..210, 0, W, H)` sehingga objek pindah sedikit ke kiri dan kolom label kanan bersih dari tumpang tindih.
- **Label kanan-rata (`align: 'right'`):** Ukur lebar `name` dulu, lalu letakkan indeks aksen di `lx - w - 12` agar tidak menumpuk di atas huruf terakhir nama.
- **Dimensi perspektif:** Selalu beri kotak latar gelap (`rgba(14,15,17,0.82)`) di belakang teks angka DAN sub-labelnya agar terbaca tajam di atas logam terang.
- **Subtitle kinetik pendek (v3.0 — WAJIB!):** Jangan gunakan kotak paragraf panjang 3 baris! Ikuti resep lengkap di **[kinetic-captions-guide.md](./kinetic-captions-guide.md)**: **3–5 kata per chunk**, *type-on/pop*, `strokeText` tajam tanpa kotak berat, dan *highlight pill* berwarna pada kata aktif/kunci.
- **Judul, Poster & *End Card* Bersih (v4.1):** **JANGAN** pernah menampilkan teks *"Model Ilustrasi 3D"*, *"Sculta"*, *"Lemo"*, *"Lemo-Opuscar"*, *"Three.js"*, atau nama software/alat produksi lain pada kartu judul, *badge*, poster, *thumbnail*, maupun *end card*. Gunakan *end card* bersih yang hanya berisi judul topik + CTA singkat seperti *"Follow & Cek Konten Lainnya di Channel Ini"*.
- **Rumus `readcheck.mjs`:** Setiap teks di `window.TEXTS()` wajib tampil penuh minimal `jumlah_huruf_non_spasi / 15 + 1.5` detik. Buat teks label ringkas (`≤ 35` karakter) dan tampil minimal `4,0–5,5` detik; kartu judul minimal `4,5–5,0` detik.
