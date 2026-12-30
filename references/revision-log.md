# Revision Log & Memori Self-Tuning `/explainer-3d`

> **Aturan Wajib Self-Tuning Berkelanjutan:** Setiap kali user memberikan kritik atau masukan revisi pada hasil video, agen **WAJIB** mencatat ringkasannya di sini (Masalah → Akar Masalah → Aturan Baru) lalu menerapkan aturan tersebut ke file referensi terkait agar setiap generasi video berikutnya semakin matang dan tidak mengulang kesalahan yang sama.

---

## v1.1 — Dari Proyek *Mesin Motor* (Exploded Teardown)
- **Kritik User:** Terlalu sering menyebut *"Masalah satu, masalah dua..."*; proses internal (percikan busi, pengaturan katup, noken, penyaluran tenaga ke roda) tertutup dinding blok/mesin.
- **Akar Masalah:** Struktur naskah kaku & cangkang luar diekspor sebagai 1 mesh utuh.
- **Aturan Baru yang Ditambahkan:**
  - Larangan penomoran kaku; gunakan alur sebab–akibat percakapan dengan keberhasilan nyata di tiap langkah (`references/narrative-playbook.md`).
  - Wajib belah cangkang/dinding depan (`_back` / `_front`) untuk *cutaway* 100% terlihat (`references/sculta-3d-cutaway-guide.md`).
  - Wajib visualisasikan setiap proses tak kasat mata (api, listrik, aliran udara, panas, rasio gigi) secara deterministik di Three.js (`references/styles-and-threejs-guide.md`).

---

## v2.0 — Dari *Rumah Hantu Darmo* v1 + Bedah `JuneYaooo/rea-video`
- **Kritik User:** Karakter manusia terlalu kaku, tidak punya wajah, kurang detail, dan ritme video terlalu lambat dibanding referensi *Bunker nuklir, bikinnya gimana?*.
- **Akar Masalah:** Kepala dibuat dari *icosphere* polos, lengan/kaki 1 batang lurus, dan kamera hanya 1 spline lambat (~13–15 s per ide).
- **Aturan Baru yang Ditambahkan:**
  - Tambah **Tahap 0 (`rea-video`)** untuk membedah video referensi secara terukur (`41 shot`, avg `3.87 s`, `71 SFX`, `143 chunk`).
  - Wajib rig karakter berwajah + sendi 2-ruas (bahu→siku, pinggul→lutut).
  - Ganti spline tunggal dengan **`SHOTS[]` multi-shot dinamis** (3–5 s/shot) + wajib inspeksi *close-up* wajah sebelum render penuh.

---

## v2.5 — Kalibrasi Suara & Standar Wajah Kartun
- **Kritik User:** Pastikan ekspresi wajah sedetail film kartun sesuai gaya di prompt, dan pakai suara voiceover gratis mirip video referensi *Bunker nuklir*.
- **Akar Masalah:** Wajah masih butuh kedalaman ekspresi (*catchlight*, kelopak mata, gigi/lidah) dan `edge-tts` default (`+4%, -2Hz`, `108.6 Hz`) terdengar terlalu rendah/lambat dibanding referensi (`127–139 Hz`).
- **Aturan Baru yang Ditambahkan:**
  - Standar wajah kartun 4-lapisan mata (*sclera + pupil + catchlight + eyelid top/bot*), alis berlekuk, 4 state mulut (+ gigi & lidah + *lip-sync*), *cheek blush*, *sweat drop*, dan tabel adaptasi gaya otomatis (`references/character-rig-and-animation.md`).
  - Preset gratis **`bunker-energetic`** (`id-ID-ArdiNeural`, `--rate "+15%" --pitch "+10Hz"`, `median F0 = 129.7 Hz`) + prosodi dinamis per-baris + **Vocal Presence EQ Chain** (`references/audio-render-windows.md`).

---

## v3.0 — Revisi Animasi Luwes (Anti Idle Slop), FX + Sound Design Padat, & Kinetic Captions
- **Kritik User:**
  1. Setiap masukan revisi harus selalu ditambahkan ke skill agar makin lama makin ter-tuning.
  2. Animasi objek/karakter masih terlalu kaku seperti robot karena selalu memakai *idle slop* (goyang sinus monoton) alih-alih gerak kartun luwes.
  3. Efek animasi visual dan suara harus lebih kaya/padat.
  4. Jangan tampilkan caption langsung banyak (paragraf panjang); lebih baik sedikit-sedikit dan beranimasi seperti video referensi.
- **Akar Masalah:**
  - Karakter masih mengandalkan `Math.sin(t * 2.4)` konstan tanpa *acting beats*, *squash & stretch*, atau *follow-through* tertunda.
  - Subtitle memakai kotak paragraf besar 3 baris (15–25 kata sekaligus) alih-alih micro-chunk 3–5 kata dinamis.
  - Kepadatan FX visual & SFX masih jauh di bawah referensi (`18–40` hit vs `50–71` hit pada *Bunker nuklir*).
- **Aturan Baru yang Ditambahkan:**
  - **Self-Tuning Loop** di `SKILL.md` (wajib update `revision-log.md` setiap ada revisi user).
  - **Anti Idle Slop** di `references/character-rig-and-animation.md`: `ACTING_BEATS[]`, *snappy spring overshoot & settle*, *volume-preserving squash & stretch*, dan *phase-delayed follow-through* (`0.08–0.14 s`).
  - **Kinetic Short-Chunk Captions** di `references/kinetic-captions-guide.md`: wajib **3–5 kata per chunk** (`0.9–1.8 s`), `strokeText` tajam tanpa kotak paragraf gelap berat, *type-on/pop*, dan *highlight pill* berwarna + SFX `pop`/`ding`.
  - **FX Visual & Sound Design Padat** di `references/styles-and-threejs-guide.md` & `references/audio-render-windows.md`: *dust puffs*, *impact rings*, *speed lines*, *spring pop-in*, dan **≥ 1 SFX tiap 2–2.5 detik**.

---

## v4.0 — Dari Proyek *Kapal Selam* (Realisme Mekanisme Sculta, Cutaway/Teardown Nyata, & Integrasi Katalog Gaya Lemo-Opuscar)
- **Kritik User:**
  1. Ballast tank tidak terlihat dan mekanismenya tidak seperti nyata.
  2. Kemudi & sirip selam tidak terlihat seperti mekanisme kemudi sungguhan.
  3. Cutaway dan *exploded teardown* kurang dalam dan kurang memperlihatkan cara kerja internal.
  4. Periskop kurang nyata (terlalu sederhana, tanpa optik cermin & detail lensa/gagang).
  5. Kubah sonar hanya terlihat seperti oval polos, padahal aslinya punya susunan transduser di dalam radome.
  6. Objek pembuat oksigen dan objek lainnya masih kurang realistis/detail.
  7. Harus lebih maksimal memanfaatkan kemampuan Sculta dan macam-macam gaya visual Lemo-Opuscar.
- **Akar Masalah:**
  - Subsistem mekanis dimodelkan secara pintas dengan 1–2 primitif polos (`box`/`cyl`/`sphere` oval) tanpa memanfaatkan `revolve`, `loft`, `extrude2d`, `pipe`, `gear`, `tube`, `arc_tube`, `radial`, `array`, `shell`, dan `bevel` di Sculta.
  - Animasi *cutaway* terlalu jauh dari kamera dan tidak menggerakkan komponen fungsional di dalamnya (air, katup, aktuator hidraulik, pantulan sinar 45°, pulsa transduser, gelembung elektrolisis).
  - Adegan Three.js melewati pipeline `core/three/post.js` (SSAA 2× + GTAO + DoF + Bloom selektif), HDRI studio, dan keragaman `STYLE.md` di pustaka Lemo-Opuscar.
- **Aturan Baru yang Ditambahkan:**
  - Buat **[references/sculta-real-mechanisms.md](./sculta-real-mechanisms.md)**: Larangan keras *placeholder primitive* (wajib 5–10 sub-komponen fungsional per subsistem utama), pustaka sintaks parametrik Sculta, 6 blueprint mekanisme nyata (tangki fluida/ballast, kemudi airfoil+aktuator, optik periskop 2 cermin 45°, kubah sonar cutaway + bola transduser `radial`, sel elektrolisis O2 + CO2 scrubber, mesin/reaktor/turbin/gearbox), standar *dual cutaway + exploded teardown*, dan gerbang inspeksi *close-up* tiap subsistem di Tahap 3 & Tahap 5.
  - Buat **[references/lemo-styles-catalog.md](./lemo-styles-catalog.md)**: Matriks katalog gaya 3D & hybrid Lemo-Opuscar (`teardown`, `precise-mechanism`, `lowpoly-island`, `glass-product`, `security-xray`, `hologram-hud`, `isometric-picture-book`, `white-model`, `assembly-line-diagram`, `brick-toy`, `tilt-shift`, `cel-anime-80s`, `scifi-toon`, `dark-documentary`), aturan wajib membaca `STYLE.md` sebelum mulai, strategi *Multi-Style Hybrid* (narasi stylized + *cutaway/teardown* teknis), dan resep wajib `core/three/post.js` + HDRI.
  - Perbarui `SKILL.md`, `references/sculta-3d-cutaway-guide.md`, dan `references/styles-and-threejs-guide.md` dengan gerbang **Anti-Toy / Mechanism Close-Up Verification** di Tahap 3 & Tahap 5.

---

## v4.1 — Layar & Narasi Bersih dari Teks Alat/Disclaimer + Penutup CTA Channel
- **Kritik User:**
  1. Kurangi/hilangkan teks *"Model Ilustrasi 3D"*, *"Sculta"*, maupun *"Lemo"* — nama alat perancangan video tidak boleh ditampilkan berupa teks di layar.
  2. Di akhir video, jangan mengucapkan kalimat *"bentuk dan ukuran dalam video ini adalah model ilustrasi 3D"*.
  3. Penutup video cukup mengajak **follow dan cek konten lainnya di channel ini**.
- **Akar Masalah:** Aturan lama di `SKILL.md` dan `narrative-playbook.md` mewajibkan pencantuman *"Model ilustrasi"* di kartu judul dan kalimat penutup, serta template *end card* menampilkan kredit alat produksi (*Sculta + Lemo-Opuscar*).
- **Aturan Baru yang Ditambahkan:**
  - **Layar & Narasi Bersih (v4.1):** **DILARANG** menampilkan teks *"Model Ilustrasi 3D"*, *"Sculta"*, *"Lemo"*, *"Lemo-Opuscar"*, *"Three.js"*, *"LemoLab"*, maupun *"Opus 5.5"* pada kartu judul, badge, poster, thumbnail, *end card*, maupun di naskah suara `lines.json`. Catatan teknis & status ilustrasi cukup disimpan di **`FACTS.md`** dan **`CREDITS`**.
  - **Penutup CTA Channel:** Tutup narasi dan *end card* secara hangat & singkat dengan ajakan **follow dan cek konten lainnya di channel ini** (`narrative-playbook.md` Bagian 5, `styles-and-threejs-guide.md` Bagian 4).
  - **Perluas Grep Check Tahap 8:** Periksa `src/`, `lines.json`, dan `index.html` agar bersih dari `LemoLab`, `Opus 5.5`, `Sculta`, `Lemo-Opuscar`, dan `Model Ilustrasi`.

---

## v4.2 — Kamus 18 Kata Kunci Kualitas Visual CGI (`visual-quality-keywords.md`)
- **Permintaan User:** Menambahkan 18 kata kunci kualitas visual agar bisa dipanggil langsung saat membuat video (`Detailed Geometry`, `PBR Materials`, `Global Illumination`, `Wet Reflections`, `Volumetric Light`, `Depth of Field`, `Emissive + Bloom`, `Color Grading`, `Procedural Noise` / `Procedural Noice`, `Bump Mapping`, `Roughness Map`, `Ambient Occlusion`, `Directional Shadow`, `Subsurface Scattering`, `Planar Reflection`, `Fresnel Rim`, `Distance Fog`, `ACES Tone Mapping`).
- **Perubahan yang Ditambahkan:**
  - Buat **[references/visual-quality-keywords.md](./visual-quality-keywords.md)** berisi tabel pemetaan 18 kata kunci + pintasan `full-cgi` / `ultra-render`, serta resep kode deterministik (`makeProceduralMaps`, `applyFresnelAndSSS`, `makeVolumetricShaft`, `makeWetPlanarFloor` berbasis `Reflector` 512px, dan setup `ACESFilmicToneMapping` + `FogExp2` + `Color Grading`).
  - Integrasikan referensi & pengecekan kata kunci visual ke `SKILL.md` (Tabel Directives, Tahap 4, Tahap 5), `styles-and-threejs-guide.md`, dan `README.md`.

---

## v4.2 — Dari Revisi *Terowongan Jalan Raya* (2D Stickman Ekspresif + Kurva Bézier 2-Bone IK + Anti Idle Robotik)
- **Kritik User:** Gerak karakter 3D masih terasa kaku seperti robot dengan terlalu banyak *idle* monoton; user meminta objek orang diubah menjadi **2D stickman** yang luwes namun **mimik wajah tetap sangat jelas terlihat**.
- **Akar Masalah:** Pose karakter terlalu jarang berubah dan masih bertumpu pada `Math.sin(t)` repetitif, tulang lengan/kaki berupa silinder kaku tanpa 2-bone IK maupun lengkungan *squash-stretch* tulang belakang, dan tidak ada inspeksi *motion strip* beberapa frame berurutan sebelum render penuh.
- **Aturan Baru yang Ditambahkan:**
  - **Mode Karakter 2D Stickman Ekspresif (`references/character-rig-and-animation.md` Bagian 6):** gunakan modul `src/stickman2d.js` (lengan/kaki & tulang belakang kurva **Quadratic Bézier** dengan **2-bone IK**, *squash & stretch*, *follow-through* tertunda `head t-0.07`, `hat/hair t-0.11`, `hands t-0.08`, properti 2D di tangan IK, dan **wajah kartun vektor besar super-jelas** — mata 4 lapisan + *blink* + `^ ^` + `> <`, alis Bézier, mulut multi-state + gigi/lidah, *blush*, *sweat drop*, ikon `?`/`!`/`💡`).
  - **Koreografi `ACTING_BEATS[]` Rapat (Anti Idle Robotik):** wajib **≥ 1 beat aksi baru tiap 1,2–2,5 detik** sepanjang video (hop, condong, menggali, tersentak mundur, mengelap keringat, menarik tuas, menunjuk, bersorak, melambai) — **bukan** pose diam bergoyang sinus!
  - **Inspeksi *Motion Strip* 4 Frame Berurutan:** sebelum render penuh, wajib buat *strip* 4 frame berurutan (misal menggali & tersentak kaget) untuk memverifikasi keluwesan sendi secara nyata.

---

## v4.3 — Dari *Andong Pocong* (Perbaikan Suara Jernih, Tekstur Jalan & Gaya Cel-Shaded)
- **Kritik User:**
  1. Suara dubbing terdengar seperti radio pecah dan tidak jelas sama sekali.
  2. Visual jalanan terlihat seperti butiran pasir mengambang.
  3. Ganti gaya 3D dari tampilan gelap-polos sebelumnya ke gaya lain yang lebih tajam & menarik.
- **Akar Masalah:**
  1. Fungsi `compress()` di `mix.py` melakukan *sample-by-sample waveshaping* (tanpa *envelope smoothing*), sehingga memotong puncak gelombang tiap sampel dan menimbulkan distorsi berat.
  2. `makeNoiseTexture` memakai *per-pixel white noise* dengan `bumpScale` besar dan `repeat` tinggi, menyebabkan *aliasing* seperti butiran pasir di permukaan jalan.
  3. Pencahayaan terlalu gelap tanpa *cel-shading* / *ink outline* membuat siluet & detail model sulit dibaca.
- **Aturan Baru yang Ditambahkan:**
  - **DILARANG** memakai *sample-by-sample waveshaping* untuk kompresi vokal; gunakan *envelope-smoothed RMS compressor* atau normalisasi bersih (`0.85`) + HP 80 Hz + `-ar 48000` di `ffmpeg`.
  - **DILARANG** memakai *per-pixel white noise* untuk `bumpMap`/`roughnessMap` jalanan; gunakan tekstur berinterpolasi halus (`CanvasTexture` dari grid rendah yang diperhalus) agar bebas bintik pasir.
  - Untuk cerita folklor/horor bergaya kuat, utamakan **Stylized Cel-Shaded 3D (`MeshToonMaterial` + *gradientMap* + *ink outline*)** atau gaya Lemo spesifik agar detail siluet dan suasana tetap tajam.

---

## v5.0 — Dari *Kolam Pancing* (Blender) vs Referensi `HOWCOME` (`XRyDzeUO6s0`)
- **Kritik User:**
  1. Orang/karakter masih jelek (postur, pergerakan, dan mimik wajah tidak tepat/tidak ada).
  2. Air terlihat seperti pasir dan tidak realistis.
  3. Mesin dan objek lain hanya kotak-kotak polos (misal bak filter & pompa kurang detail, seharusnya seperti generator/pompa berflensa, bersirip, berpipa belokan, dan bermedia nyata).
  4. Ubah skill agar **setiap video yang dibuat** hasilnya meniru gaya `HOWCOME` (`XRyDzeUO6s0`).
- **Akar Masalah:**
  1. Skrip Blender membuat karakter dari 3 silinder + bola tanpa wajah, tanpa lengan/tangan/sandal, dan tanpa pose akting.
  2. `Transmission Weight = 0.68` + `Noise Scale = 6.0` di Blender EEVEE menimbulkan *screen-space refraction grain* seperti pasir pada air.
  3. Bak filter & pompa dimodelkan dengan `cube()` dan `cylinder()` polos tanpa flensa baut, sirip pendingin, siku pipa, roda katup, atau butiran media filter nyata.
- **Aturan Baru yang Ditambahkan (Standar Wajib `howcome-3d`):**
  - **Karakter `HOWCOME`:** Wajib pakai lengan 2-ruas + tangan, kaki 2-ruas + sandal jepit, wajah lengkap (mata putih, pupil, alis ber-pivot, hidung, mulut ekspresif `smile/frown/shock`), topi/hijab/sarung, dan **pose akting nyata** (jongkok bekerja, lap keringat, kaget mulut terbuka, *thumbs-up*).
  - **Air Realistis Bersih:** DILARANG memakai `Transmission` + *high-frequency noise* di EEVEE; gunakan `Alpha 0.68–0.78`, `Roughness 0.04`, *low-frequency wave normal* (`Scale 1.0–1.5`, `Strength 0.025`), dasar berbatu kali terlihat jelas, serta busa/aliran partikel putih.
  - **Mesin & Objek Detail (Anti-Kotak!):** Setiap pompa/generator/katup wajib punya sirip pendingin (`array`), flensa berbaut (`radial`), siku pipa 90°, roda katup, penampang *cutaway* dengan komponen dalam bergerak, dan media filter berupa butiran batu/arang/bio-ball diskret (bukan balok polos!).

---

## v5.1 — Dari *Pompa Hidram v2* (Kerimbunan Vegetasi Tropis, Akting Akhir Luwes & Kontras Cahaya)
- **Kritik User:**
  1. *Color grading*, refleksi pencahayaan, dan ketajaman bentuk struktur masih kurang menonjol/terlihat datar.
  2. Gerakan manusia kurang luwes dan di bagian terakhir hanya diam mematung seperti robot.
  3. Lingkungan sekitar terlalu sepi dan pohonnya sedikit—butuh tumbuhan tropis beragam yang sangat realistis.
- **Aturan Baru yang Ditambahkan:**
  - **Vegetasi Tropis Padat & Realistis (Shared-Mesh Instancing):** Wajib hadirkan variasi tanaman nyata—pelepah kelapa berdaun menyirip (*pinnate leaflets*), pohon pisang/keladi berdaun lebar melengkung berbatang semu, pakis (*ferns*) berbatang lengkung + helai menyirip ramping (bukan quad mengambang!), pohon rindang bercabang + kanopi subdiv-3 organik, 400+ rumpun rumput + bunga liar tepi tangga, bukit hutan latar, serta ***exclusion zone*** di sekitar alas mesin/pompa agar daun tidak menembus objek utama.
  - **Kontras Pencahayaan, Serat Kayu Alami & Refleksi Tajam:** Hindari ambient terlalu terang yang mencuci bayangan dan hindari `ShaderNodeTexWave` berdistorsi tinggi pada dinding kayu (menimbulkan pola zig-zag kartun—gunakan *stretched* `ShaderNodeTexNoise` untuk serat kayu asli + panel belakang solid anti celah!). Gunakan matahari kuat bersudut sempit (`angle ≤ 1.0°`) untuk bayangan dedaunan tajam, `AgX - High Contrast`, dan diferensiasi kilau (`Coat`/`Metallic`/`Roughness`) pada air, logam, batu basah, dan kayu.
  - **Anti-Patung & Komposisi Bersih di Semua Babak (Khususnya Penutup):** Karakter **DILARANG** diam kaku di adegan akhir; wajib lakukan aksi hidup (memegang cangkir kopi mengepul dengan **kompensasi rotasi prop** agar selalu tegak vertikal, melambai dengan lengan membuka ke samping agar tidak menutupi wajah, tersenyum hangat, jempol mantap, geser berat badan, kedip, dan *torso twist*) dengan framing teras/latar terbuka yang menampilkan hasil kerja sistem (keran mengalir di jendela).
