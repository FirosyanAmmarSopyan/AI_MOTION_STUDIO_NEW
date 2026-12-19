# Katalog Gaya Lemo-Opuscar & Pipeline Rendering `post.js` (v4.0)

> **Aturan Wajib:** Pustaka Lemo-Opuscar di `%USERPROFILE%\lemo-opuscar\styles\` memiliki **100+ gaya film lengkap dengan `STYLE.md`**. Jangan pernah hanya memakai *shading* Three.js polos! Sebelum membangun proyek, **WAJIB baca `%USERPROFILE%\lemo-opuscar\styles\<slug>\STYLE.md`** untuk gaya yang dipilih (dan gaya sekunder bila mode *hybrid*), lalu adopsi palet, tata cahaya, karakter material, *camera grammar*, *native moves*, dan *pitfalls*-nya.
>
> *(Catatan Windows: jangan pernah memodifikasi file di dalam `%USERPROFILE%\lemo-opuscar\core\` maupun `styles\`.)*

---

## 1. Matriks Gaya 3D & Explainer Lemo-Opuscar

Pilih gaya utama sesuai topik atau permintaan user. Jika user menyebut *"low poly"*, tetap padukan kerapian faceted dengan detail mekanisme Sculta & pipeline `post.js` (GTAO + HDRI logam/kaca)!

### A. Mekanik, Cutaway & Teknis 3D
| Slug `styles/<slug>` | Nama Gaya | Kapan Paling Cocok | Ciri Visual & Teknis Utama | Sinergi dengan Sculta |
|---|---|---|---|---|
| **`teardown`** | *Exploded Teardown* | Mesin, gadget, kendaraan, kapal selam teknis, produk hardware | Grafit gelap `#34363a → #0d0e10`, PBR + HDRI studio, aksen oranye `#ff6b3d`, SSAA 2× + GTAO + DoF + Bloom, *wave lift*, *dive between layers*, garis dimensi perspektif. | Ideal untuk belahan `_back`/`_front` + sumbu *explode* nyata & `bevel` penangkap cahaya. |
| **`precise-mechanism`** | *Color-Coded Mechanism* | Menjelaskan aliran gaya, katup, gearbox, hidrolik, sistem fluida | Latar putih hangat `#F3F0EA`, cel 2-tone + outline warna sendiri, **warna = peran sistem** (energi `#E6B94F`, transmisi `#79B09F`, kendali `#8A97D4`, aksen aktif `#E8472A`), *hatched section cut*, *true slow motion* kontak gigi. | Gunakan `gear()`, `extrude2d()`, tanpa *bevel* berlebih, animasi rasio gigi 100% akurat. |
| **`glass-product`** | *Glass Product Render* | Optik, periskop, sensor, baterai, sistem fluida bersih, produk futuristik | Studio hitam *dark-field*, *strip-light sweeps* via PMREM, kaca bening (`transmission: 1`, `dispersion`) + *frosted glass* + logam satin + pulsa cahaya internal (*comet pulses*). | Cangkang luar Sculta dibuat kaca bening, isi internal *opaque* logam agar *transmission* tajam. |
| **`security-xray`** | *Security X-ray* | Melihat isi tanpa membuka benda (kargo, struktur dalam, sonar/pipa tersembunyi) | Dual-energy X-ray berdasarkan densitas (organik oranye, kaca/campuran hijau, logam biru, pekat hitam), *scan curtain*, filter material, rotasi 3D CT. | Semua solid Sculta wajib tertutup rapat (*watertight*) agar ketebalan X-ray bebas *fleck*. |
| **`hologram-hud`** | *Sci-fi Hologram HUD* | Blueprint masa depan, spesifikasi kapal/pesawat/robot, *lock-on* subsistem | Wireframe CAD bercahaya di atas pad proyektor, *scan plane*, *target lock box*, *local explode*, angka bergulir, *loupe* 2 skala. | Geometri *revolve/loft/tube* Sculta langsung terbaca sebagai topologi CAD akurat. |
| **`white-model`** | *Projection-Mapped Model* | Arsitektur, tata kota, bunker, fasilitas energi, simulasi dampak | Model putih matte (`#F3F3F1`) di atas plinth gelap, data/lapisan diproyeksikan sebagai cahaya satu per satu (*sun clock*, *rising level*). | Bagus untuk perbandingan skala atau menjelaskan lapisan tanah/struktur bertingkat. |
| **`assembly-line-diagram`** | *Assembly-Line Diagram* | Proses industri, pengolahan air/oksigen, pabrik, sistem tubuh | Penampang *cutaway* datar dengan pipa berwarna (warna = legenda), plakat bernomor, pekerja mini sebagai skala. | Bisa dijadikan segmen 2D/elevasi selingan untuk merangkum jalur pipa/fluida kompleks. |
| **`blueprint`** / **`instruction-manual`** | *Blueprint / Manual* | Langkah perakitan berurutan, dimensi rekayasa, arsip teknik | Garis vektor presisi, label bernomor, grid teknis. | Cocok untuk pembuka konsep/sketsa awal sebelum berubah menjadi 3D penuh. |
| **`circuit-board`** / **`thermal-camera`** / **`lidar-survey`** | *Visualisasi Spesialis* | Elektronik, manajemen panas, pemetaan bawah laut/gua/bunker | Visualisasi jejak tembaga PCB, peta suhu, atau *point cloud* pemindaian. | Dipakai sebagai *overlay* atau segmen khusus untuk menjelaskan sensor/panas. |

### B. Low-Poly, Diorama & Kartun 3D
| Slug `styles/<slug>` | Nama Gaya | Kapan Paling Cocok | Ciri Visual & Teknis Utama | Sinergi dengan Sculta |
|---|---|---|---|---|
| **`lowpoly-island`** | *Low-Poly Isometric Island* | Explainer seru dengan dunia mini, laut, tanah, bangunan & karakter | Geometri faceted rapi, **GTAO wajib** agar celah & sambungan berdimensi, sky gradient lembut, *arrival curves* (rise/drop/pop + *squash-stretch*). | Tetap pakai blueprint mekanisme nyata Sculta! *Low-poly* mengatur kerapian *facet*, bukan memangkas fungsi mesin. |
| **`isometric-picture-book`** | *Isometric People Scene* | Alur antrean, prosedur kerja kru, ruang kontrol, fasilitas publik | Cutaway atap/dinding terbuka seperti *paper flap*, 3-tone warna hangat, orang-orang sebagai diagram urutan. | Karakter & interior *cutaway* rapi tanpa dinding depan menghalangi pandangan. |
| **`brick-toy`** / **`tilt-shift`** / **`iso-infographic`** / **`memphis-diorama`** | *Diorama Mainan & Miniatur* | Perbandingan skala miniatur → sungguhan, kota/pabrik mini, topik ringan | Estetika miniatur taktil, DoF *tilt-shift*, blok bersih & cerah. | Sangat cocok untuk transisi **"dari miniatur ke ukuran nyata"**! |
| **`cel-anime-80s`** / **`scifi-toon`** / **`hd-2d`** / **`paper-popup`** | *Stylized Cartoon / Anime* | Cerita karakter ekspresif, petualangan, fiksi ilmiah, sejarah dramatis | Outline tegas, palet atmosferik, *lighting* dramatis. | Dipadukan dengan rig wajah kartun 4-lapisan & `ACTING_BEATS[]`. |

### C. Dokumenter & Editorial
- **`dark-documentary`**, **`satellite-briefing`**, **`map-explainer`**, **`visual-investigation`**, **`data-physical`** — gunakan bila topik memerlukan nuansa investigasi, lokasi nyata, kronologi, atau cerita horor/sejarah serius.

---

## 2. Strategi *Multi-Style Hybrid* (Kualitas Maksimal untuk Explainer Kompleks!)

Jangan mengunci seluruh video pada 1 tampilan datar dari awal sampai akhir. Kombinasikan **1 gaya utama** dengan **1–2 teknik bedah Lemo** saat menjelaskan mekanisme sulit:

1. **Low-Poly Diorama + Exploded Teardown Cutaway** *(paling ideal untuk topik seperti kapal selam, bunker, pesawat, kota)*:
   - Adegan luar & interaksi kru memakai kehangatan & kecerahan `lowpoly-island` (dengan karakter kartun ekspresif).
   - Saat membedah ballast tank / kemudi / periskop / sonar / pembuat oksigen, **cangkang luar bergeser terbuka (`teardown`)** dan pencahayaan + HDRI + GTAO menonjolkan logam, kaca `transmission`, dan komponen bergerak di dalamnya!
2. **Low-Poly + Color-Coded Mechanism Focus** (dari `precise-mechanism`):
   - Saat membahas satu sistem (misal pipa udara bertekanan atau jalur kemudi), **warnai sistem aktif dengan aksen terang** sementara bagian lain meredup netral agar mata penonton langsung mengunci alur sebab–akibat!
3. **Low-Poly + Glass / X-Ray Reveal** (dari `glass-product` / `security-xray`):
   - Untuk kubah sonar atau dinding yang terlalu padat, buat cangkang luar `_front` bertransisi mulus menjadi **kaca bening / radome transparan** sehingga susunan transduser, koil panas, atau aliran udara terlihat utuh tanpa memotong konteks bentuk luarnya!

---

## 3. Resep Wajib Pipeline `core/three/post.js` + HDRI + Tone Mapping

Semua proyek explainer 3D v4.0 **WAJIB** menggunakan `core/three/post.js` dari pustaka Lemo (jangan hanya `renderer.render(scene, camera)` polos yang membuat gambar terlihat datar dan plastik!):

```js
import { RGBELoader } from 'three/addons/loaders/RGBELoader.js';
import { makePost } from '/core/three/post.js';

// 1. Renderer & Tone Mapping (Neutral menjaga warna aksen tidak pudar seperti AgX!)
renderer.toneMapping = THREE.NeutralToneMapping;
renderer.toneMappingExposure = 1.05;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;

// 2. HDRI Studio untuk pantulan logam, kaca periskop, dan chamfer bezel
const pmrem = new THREE.PMREMGenerator(renderer);
const hdr = await new RGBELoader().loadAsync('/core/assets/polyhaven/photo_studio_loft_hall_2k.hdr');
scene.environment = pmrem.fromEquirectangular(hdr).texture;
scene.environmentIntensity = 0.42; // 0.35–0.50 untuk lowpoly; 0.45–0.65 untuk teardown
hdr.dispose();
pmrem.dispose();

// 3. Post-Processing Lemo (SSAA 2× + GTAO wajib + DoF + Bloom selektif + Vignette)
const post = makePost(renderer, scene, camera, W, H, {
  ssaa: 2,
  ao: true,
  aoRadius: 120,      // skala mm (×1000): 60..260; skala meter: 0.25..0.5
  aoThickness: 1.0,
  aoScale: 2.2,
  aoAmt: 0.72         // 0.65–0.85 untuk celah tajam di sambungan & cutaway
});
post.dof.focus = 1800;       // sesuaikan jarak kamera ke target di render(t)!
post.dof.aper = 2.4;
post.dof.maxCoc = 0;         // 0 pada wide shot; 6..12 pada close-up macro mekanisme!
post.bloom.strength = 0.22;
post.bloom.radius = 0.45;
post.bloom.threshold = 1.65; // tinggi agar hanya api/percikan/LED/sonar yang bloom!
post.vig.uniforms.amt.value = 0.26;

// Di dalam window.render(t):
post.composer.render();
```

### Diferensiasi Material Fisik (Tetap Wajib di Gaya *Low-Poly*!)
| Jenis Permukaan | `MeshStandardMaterial` / `MeshPhysicalMaterial` |
|---|---|
| **Logam mesin / poros / cermin / transduser** | `metalness: 0.85–0.98`, `roughness: 0.14–0.34` (cermin 45°: `metalness: 1.0, roughness: 0.03`) |
| **Kaca lensa / tabung elektrolisis / radome cutaway** | `MeshPhysicalMaterial({ transmission: 0.80–0.92, roughness: 0.05–0.12, ior: 1.48, thickness: 18, side: THREE.DoubleSide })` |
| **Cat lambung / baja dicat** | `metalness: 0.30–0.55`, `roughness: 0.38–0.52` |
| **Kulit / baju / tanah / beton / kayu** | `metalness: 0.0–0.08`, `roughness: 0.68–0.88` |
| **Karet / gasket / ban** | `metalness: 0.0`, `roughness: 0.82–0.92` *(angkat warna hitam ke `#353940` agar tidak tenggelam!)* |

### Jebakan Umum `post.js` & Cara Menghindarinya
1. **Banding GTAO di skala mm (`×1000`):** Atur `camera.near = 25..60` dan `camera.far = 80000..150000` (JANGAN biarkan `near = 0.01`!).
2. **Kotak hitam hantu pada partikel transparan:** GTAO menganggap objek transparan sebagai benda padat; **wajib set `obj.visible = false`** saat `opacity <= 0.01` (dan sembunyikan *sprite*/partikel kabut saat pass AO jika tampak mengganggu).
3. **Logam terlihat hitam polos:** Pastikan `scene.environment` sudah terisi HDRI **dan** tidak ada `decay = 2` pada `PointLight` berskala milimeter (`decay = 0` wajib untuk koordinat mm!).
4. **Pantulan *white-out* pada *bloom*:** Pertahankan `bloom.threshold ≥ 1.6` agar hanya sumber cahaya *emissive* (> 1.6) yang berpendar.
