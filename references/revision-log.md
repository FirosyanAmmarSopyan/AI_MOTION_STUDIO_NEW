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
