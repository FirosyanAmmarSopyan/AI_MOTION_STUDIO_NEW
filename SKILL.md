---
name: explainer-3d
description: >-
  Studio produksi video explainer 3D lengkap "terima jadi" (MP4 1080p 24fps, narasi Bahasa Indonesia, subtitle tertanam + SRT, musik & foley ter-master -14 LUFS, poster & thumbnail) menggunakan Sculta (pemodelan 3D parametrik, mekanisme nyata & cutaway) + seluruh katalog gaya Lemo-Opuscar / Three.js (`teardown`, `precise-mechanism`, `lowpoly-island`, `glass-product`, `security-xray`, `hologram-hud`, `isometric-picture-book`, `white-model`, `assembly-line-diagram`, dll. dengan `core/three/post.js`). Gunakan skill ini setiap kali user meminta membuat video 3D penjelasan cara kerja / cara membuat sesuatu secara bertahap (dari satu benda/kosongan menjadi sistem utuh), menyebut "buatkan video 3D tentang ...", "pakai gaya exploded teardown / low poly / cutaway", "buatkan seperti video mesin / bunker nuklir", atau menyebut "explainer-3d", meskipun user hanya memberikan topik videonya saja. Seluruh komunikasi dengan user memakai Bahasa Indonesia.
---

# Explainer 3D Studio (Sculta + Lemo-Opuscar)

Skill ini mengubah **satu prompt topik dari user** menjadi **video explainer 3D lengkap terima jadi** (MP4 + poster + thumbnail + SRT + skrip + sumber 3D) dengan alur cerita sebab–akibat yang hidup, potongan *cutaway* yang menampakkan proses internal secara detail, narasi Bahasa Indonesia alami, dan kualitas audio-visual terverifikasi.

> **Prinsip Utama:** Jangan berhenti di rencana atau storyboard (kecuali user meminta tinjauan). User cukup memberi **topik** (dan opsional gaya/rasio layar), lalu agen langsung mengeksekusi dari riset → naskah → model 3D Sculta → suara TTS → animasi Three.js → audio mix → render MP4 → verifikasi akhir.
>
> **Aturan Self-Tuning Berkelanjutan (WAJIB):** Setiap kali user memberi masukan revisi terhadap hasil video, agen **WAJIB** mencatat kritik, akar masalah, dan aturan pencegahannya ke **[references/revision-log.md](./references/revision-log.md)** lalu memperbarui file referensi terkait agar kualitas skill terus meningkat di setiap proyek berikutnya.

---

## Pilihan Gaya Visual (Style Presets & Katalog Lemo-Opuscar v4.0)

Baca **[references/lemo-styles-catalog.md](./references/lemo-styles-catalog.md)** untuk katalog lengkap & strategi *Multi-Style Hybrid*. Pilih preset yang paling cocok dengan topik (atau permintaan user):

| Gaya | Kapan Dipakai | Rasio Default | Ciri Visual & Integrasi Lemo |
|---|---|---|---|
| **`howcome-3d` *(Blender EEVEE/Cycles)* — DEFAULT EXPLAINER** | Video edukasi cara kerja / cara membuat sesuatu bergaya *HOWCOME* (`XRyDzeUO6s0`) | `1080×1920` (9:16) atau `1920×1080` | Pencahayaan tropis/studio cerah & kontras (`AgX`), karakter *stylized* berwajah ekspresif + sendi lengkap + sandal + pose akting (*jongkok, kaget, thumbs-up*), mesin detail bersirip/flensa berbaut/katup *cutaway*, air bening bebas *noise* pasir, subtitle putih bersih di sepertiga bawah-tengah tanpa kotak. |
| **`exploded-teardown`** (`styles/teardown`) | Mesin motor, kamera, jam, roket, turbin, gadget, baterai | `1920×1080` (16:9) | Latar grafit gelap (`#34363a → #0d0e10`), PBR metal/plastik + HDRI studio, aksen `#ff6b3d`, SSAA 2× + GTAO + DoF + Bloom, belahan *cutaway* depan–belakang, label *leader* 3D, garis dimensi perspektif. |
| **`lowpoly-cutaway`** (`styles/lowpoly-island`) | Bunker, rumah tahan gempa, kapal selam, kota, survival, cerita dengan **karakter orang** | `1920×1080` atau `1080×1920` (9:16 bila Shorts/Reels) | Dunia *low-poly* bersih **+ wajib `post.js` (GTAO + HDRI logam/kaca!)**, mekanisme dalam **tetap autentik** (bukan kotak/oval polos!), karakter kartun ber-pivot ekspresif, efek partikel & teks sorotan energik. |
| **`precise-mechanism`** (`styles/precise-mechanism`) | Aliran gaya, gearbox, katup, hidrolik, sistem fluida | `1920×1080` (16:9) | Latar putih hangat `#F3F0EA`, cel 2-tone + outline warna sendiri, warna = peran sistem (energi, transmisi, kendali, aksen aktif), *hatched section cut*, *slow motion* titik kontak. |
| **`glass-product` / `security-xray` / `hologram-hud`** | Optik, sensor, sonar, struktur tersembunyi, spesifikasi futuristik | `1920×1080` (16:9) | Kaca `transmission`/`dispersion` studio hitam, X-ray warna densitas + *scan curtain*, atau wireframe CAD + *target lock* & *local explode*. |
| **Mode *Hybrid* & 100+ Gaya Lemo Lain** | Explainer kompleks (misal *low-poly* + *teardown cutaway* / *glass reveal*) | Ikuti `STYLE.md` | **WAJIB baca `%USERPROFILE%\lemo-opuscar\styles\<slug>\STYLE.md`** sebelum membangun proyek dan ikuti seluruh invarian gayanya (`white-model`, `assembly-line-diagram`, `isometric-picture-book`, `brick-toy`, `tilt-shift`, `cel-anime-80s`, `scifi-toon`, `dark-documentary`, dll.). |

## Kata Kunci Kualitas Visual (Visual Quality Directives — v4.2)

User dapat menambahkan salah satu/beberapa dari **18 kata kunci kualitas CGI** berikut (atau pintasan **`full-cgi`** / **`ultra-render`**) di prompt `/explainer-3d`. Semua resep teknis deterministik ada di **[references/visual-quality-keywords.md](./references/visual-quality-keywords.md)**:

- **Baseline otomatis v4.2:** `Detailed Geometry` · `PBR Materials` · `Global Illumination` · `Ambient Occlusion` · `Directional Shadow` · `Emissive + Bloom` · `Color Grading` · `ACES Tone Mapping`
- **Efek permukaan & atmosfer (aktif saat disebut / sesuai adegan):** `Wet Reflections` · `Planar Reflection` · `Volumetric Light` · `Depth of Field` · `Procedural Noise` *(`Procedural Noice`)* · `Bump Mapping` · `Roughness Map` · `Subsurface Scattering` · `Fresnel Rim` · `Distance Fog`

---

## Alur Kerja End-to-End (Tahap 0 Opsional + 8 Tahap Wajib)

Ikuti urutan ini secara disiplin agar minim *rework* dan tidak ada render panjang yang terbuang. Detail teknis tiap tahap ada di folder `references/`—baca file referensi terkait sebelum mengeksekusi tahap tersebut.

### Tahap 0 (Wajib Jika Ada Video Referensi) — Bedah Video Referensi dengan `rea-video`
Jika user menyertakan video referensi (misal contoh ritme, karakter, atau gaya visual):
- Jalankan `%USERPROFILE%\rea-video\.venv\Scripts\rea-video.exe decompose <ref.mp4> -o <out_dir> --lang en` (salin ke path ASCII jika nama file mengandung emoji/karakter khusus; pastikan `ffmpeg` ada di `PATH`).
- Baca `<out_dir>/VIDEO.md` + `breakdown.json`, lalu inspeksi 4–6 strip shot di `<out_dir>/shots/` dengan `read_file`.
- Catat benchmark nyata: **rata-rata durasi shot (~3–4 s)**, **jumlah cut cepat (≤ 2 s)**, **kepadatan SFX (~1 hit tiap 2–3 s)**, **proporsi wajah & sendi karakter**, serta **gaya chunk subtitle** — lalu jadikan standar proyek!

### Tahap 1 — Rancang Cerita Sebab–Akibat & Naskah (`TREATMENT.md`, `FACTS.md`, `lines.json`)
Baca **[references/narrative-playbook.md](./references/narrative-playbook.md)** sebelum menulis naskah.
- Buat folder proyek baru `<slug-topik>/` di workspace aktif (huruf kecil, tanda hubung, tanpa simbol `#` / `?`).
- Tulis **alurnya dengan rumus sebab–akibat alami**:
  > **Mulai dari 1 benda / kondisi paling sederhana → Coba jalankan → Muncul kegagalan fisik nyata (terlihat di layar!) → Tambah komponen solusi → Berhasil (terlihat bekerja!) → Muncul konsekuensi/kendala baru → Solusi berikutnya → … → Sistem utuh bekerja bersama → Penutup & rangkuman.**
- **LARANGAN KERAS:** Jangan pernah menarasikan dengan pola kaku seperti *"Masalah pertama... Masalah kedua... Masalah ketiga..."*. Gunakan bahasa percakapan Bahasa Indonesia yang luwes (*"Kalau kamu..."*, *"Tapi pas..."*, *"Makanya..."*, *"Berhasil! Eh, tapi..."*).
- **Layar & Narasi Bersih dari Teks Alat/Disclaimer (v4.1 — WAJIB!):** **JANGAN** menampilkan *"Model Ilustrasi 3D"*, *"Sculta"*, *"Lemo"*, *"Lemo-Opuscar"*, *"Three.js"*, maupun nama alat perancangan lainnya di layar (kartu judul, *badge*, poster, *thumbnail*, *end card*) ataupun di narasi suara. Simpan catatan ukuran/sifat ilustrasi hanya di **`FACTS.md`** dan **`CREDITS`**.
- **Penutup Video (CTA Channel — v4.1):** **DILARANG** mengucapkan kalimat *"Seluruh bentuk dan ukuran dalam video ini adalah model ilustrasi 3D."* Tutup kalimat terakhir di `lines.json` secara hangat & singkat dengan ajakan **follow dan cek konten lainnya di channel ini**.
- Tulis `lines.json` dengan field `text` (digit untuk subtitle) dan `say` (angka & satuan dieja penuh agar TTS tidak salah baca).

### Tahap 2 — Buat Suara Narasi Bahasa Indonesia Gratis ala *Bunker Nuklir* (`out/voice/` & `dur.json`)
Baca **[references/audio-render-windows.md](./references/audio-render-windows.md)**.
- Buat *private venv* di `<proyek>\.venv` dan pasang `edge-tts numpy soundfile` (jangan ubah `$LIB\.venv`; 100% gratis tanpa API key).
- Gunakan **preset default `bunker-energetic`** (`id-ID-ArdiNeural`, `--rate "+15%" --pitch "+10Hz"`, terkalibrasi empiris `median F0 ≈ 130 Hz` mendekati video referensi *Bunker nuklir*!) atau `horror-story` / `female-energetic`, **dengan variasi `rate` dan `pitch` per-baris di `lines.json`** untuk intonasi dinamis.
- Di `mix.py`, wajib terapkan **Vocal Presence EQ Chain** (*high-pass* 85 Hz + *presence boost* 3–5.2 kHz + kompresi punchy `thr=0.22, ratio=3.5`) agar vokal maju & tajam.
- **Wajib kalibrasi linimasa dari `dur.json` hasil nyata** sebelum menulis animasi, sehingga tidak pernah ada suara terpotong atau jeda kosong berlebihan.

### Tahap 3 — Bangun Model 3D Mekanisme Nyata, *Cutaway* & Karakter di Sculta (`model/*.sculta` → `assets/scene.glb`)
Baca **[references/sculta-real-mechanisms.md](./references/sculta-real-mechanisms.md)**, **[references/sculta-3d-cutaway-guide.md](./references/sculta-3d-cutaway-guide.md)**, dan **[references/character-rig-and-animation.md](./references/character-rig-and-animation.md)**.
- **Bersihkan sesi Sculta** dari part percakapan sebelumnya memakai `call_mcp_tool(ServerName="sculta", ToolName="tx", Arguments={"action": "reset"})` (atau `del(...)`).
- Gunakan `units("mm")` dan `strict: true`; pastikan setiap part manifold (`WT=ok NM=0 B=0`) dan nol `FLOATING_SHELL`.
- **Aturan Wajib Realisme Mekanisme (Anti-Placeholder v4.0):**
  - **DILARANG** merepresentasikan subsistem mekanis nyata dengan 1 `box()`, 1 `cyl()`, atau 1 `sphere()` lonjong polos (*bahkan dalam gaya low-poly!*).
  - Setiap subsistem utama **WAJIB terdiri dari minimal 5–10 sub-geometri fungsional** memanfaatkan toolkit parametrik Sculta (`revolve`, `loft`, `extrude2d`, `pipe`, `gear`, `tube`, `arc_tube`, `radial`, `array`, `shell`, `thread`, `bevel` sebelum `move()`). Contoh wajib: tangki ballast (cangkang + kisi banjir + katup ventilasi + botol udara + manifold), kemudi/sirip (profil airfoil NACA + poros + aktuator hidraulik + setir), periskop (tiang bertingkat + lensa kaca + **2 cermin 45° dalam cutaway** + gagang), sonar (radome cutaway + **bola transduser `radial`** + truss + kabel), pembuat O2 (**sel kaca + plat anoda/katoda** + pipa O2/H2 + manometer + CO2 scrubber berkipas).
- **Aturan Wajib Dual Cutaway & Exploded Teardown:** Setiap cangkang luar yang menutupi proses penting **HARUS dibelah menjadi `_back` dan `_front`** (`cut(_mask)` / `intersect(_mask)`) untuk *live cutaway* saat mesin bekerja DAN mendukung *exploded teardown* sepanjang sumbu rakitan nyata sebelum menutup rapat kembali di akhir film.
- **Aturan Wajib Karakter Kartun Detail v2.5 (Adaptif Gaya Prompt!):** Setiap karakter manusia/makhluk utama **WAJIB** mengikuti gaya visual dari prompt (`cartoon-pixar`, `lowpoly-stylized`, `horror-cartoon`, `chibi-isometric`) dan memiliki:
  - **Wajah kartun detail:** mata putih (`eye_l/r`), pupil/iris (`pupil_l/r`), **kilau *catchlight* (`catch_l/r`)**, **kelopak atas & bawah (`lid_top/bot_l/r`)**, alis berlekuk ber-pivot (`brow_l/r`), hidung, telinga, *cheek blush*, rambut/topi/helm berlapis, **mulut 4 state (`smile/frown/shock` + gigi & lidah / `talk` *lip-sync*)**, serta reaksi kartun opsional (*sweat drop*).
  - **Anatomi 2-ruas ber-pivot:** bahu + **siku** (`uarm` → `farm`), pinggul + **lutut** (`thigh` → `shin` + sepatu bersol), pinggang/leher. Gunakan `smooth(45)` untuk wajah agar ekspresi terbaca tajam saat *close-up*.
- **Gerbang Inspeksi Close-Up Sculta:** Render `view: "quad"` keseluruhan, **close-up wajah karakter**, **DAN close-up PNG tiap subsistem mekanis utama** di Sculta sebelum ekspor! Tolak & model ulang jika masih terlihat seperti kotak/silinder/oval polos. Setelah lolos, ekspor `scene: true` ke `assets/scene.glb` dan inspeksi header JSON GLB lewat Node (konversi Sculta `Z-up mm` → `glTF Y-up meter`, dikali `1000` di Three.js).

### Tahap 4 — Bangun Adegan Three.js, Gaya Lemo + `post.js`, Kata Kunci Visual, Animasi Mekanisme & Kinetic Captions (`index.html`, `src/*.js`)
Baca **[references/lemo-styles-catalog.md](./references/lemo-styles-catalog.md)**, **[references/visual-quality-keywords.md](./references/visual-quality-keywords.md)**, **[references/styles-and-threejs-guide.md](./references/styles-and-threejs-guide.md)**, **[references/character-rig-and-animation.md](./references/character-rig-and-animation.md)**, dan **[references/kinetic-captions-guide.md](./references/kinetic-captions-guide.md)**.
- **WAJIB baca `%USERPROFILE%\lemo-opuscar\styles\<slug>\STYLE.md`** untuk gaya utama (dan gaya sekunder bila *hybrid*) agar palet, pencahayaan, *camera grammar*, dan *native moves*-nya benar-benar diterapkan.
- **WAJIB aktifkan pipeline `core/three/post.js` + Kualitas Visual v4.2:** `makePost(renderer, scene, camera, W, H, { ssaa: 2, ao: true, aoRadius: ..., aoAmt: 0.72 })` + **`THREE.ACESFilmicToneMapping`** *(atau `NeutralToneMapping` bila `STYLE.md` mewajibkannya)* + **HDRI studio (`/core/assets/polyhaven/photo_studio_loft_hall_2k.hdr`) + *Global Illumination*** (`HemisphereLight` + GTAO `Ambient Occlusion`) + `Directional Shadow` + `Emissive Bloom` + **Color Grading** (`post.vig.uniforms`) + diferensiasi material PBR & `Procedural Instancing` (`InstancedMesh`) — dan aktifkan resep kata kunci yang diminta user (*Wet/Planar Reflection*, *Volumetric Light*, *Depth of Field*, *Procedural Noise/Bump/Roughness Map*, *Subsurface Scattering*, *Fresnel Rim*, *Distance Fog*) — bahkan pada gaya `lowpoly-cutaway`!
- Susun `src/timeline.js` (sumber kebenaran tunggal: `BPM`, `DUR`, `T`, `VO`, `STAGE_LABELS`, **`SHOTS[]`** multi-shot), `src/overlay.js` (judul, badge 3D, **kinetic short-chunk captions 3–5 kata**), dan `src/main.js`.
- **Kamera Multi-Shot (Anti Kaku!):** Jangan memakai 1 spline lambat sepanjang video! Gunakan daftar `SHOTS[]` (rata-rata **3–5 detik per shot**, gabungkan *hard cut* bersih, *whip push-in*, *low-angle*, *over-the-shoulder*, ***close-up* cutaway mekanisme**, *exploded teardown*, dan **minimal 3–5 *close-up* wajah karakter**).
- **Animasi Mekanisme Nyata di Dalam Cutaway (v4.0):** Gerakkan bagian fungsional yang benar-benar terlihat di layar — air internal naik-turun + katup ventilasi + gelembung udara; sinkronisasi 1:1 roda kemudi kru → piston aktuator → defleksi airfoil → *streamlines*; sinar Z-path memantul 2 cermin 45°; gelombang *ping/echo* dari bola transduser sonar; gelembung O2/H2 + kipas *scrubber*; rasio putaran gigi/turbin/baling-baling!
- **Animasi Kartun Luwes — LARANG *Idle Slop* Robotik!** Jangan hanya menggoyangkan tubuh dengan `sin(t * 2.4)` berulang-ulang! Gunakan **`ACTING_BEATS[]` (*pose-to-pose* tiap 2–4 s)**, transisi cepat `back(u, 1.85)` / `spring()` + *crisp hold*, ***squash & stretch* menjaga volume**, dan ***follow-through* tertunda** (`torso t` → `head t-0.08` → `hat/hair t-0.14`, `uarm t` → `farm t-0.10`, `thigh t` → `shin t-0.09`).
- **Kinetic Short-Chunk Captions (v3.0 — WAJIB!):** Pecah narasi menjadi **3–5 kata per chunk (`~0,9–1,8 s`)** memakai `buildCaptionChunks(VO)` + `drawKineticCaption()` (`strokeText` tebal tanpa kotak paragraf raksasa, animasi *type-on/pop*, dan *pill* warna pada kata aktif/kunci). Ekspor `subtitles_id.srt` per micro-chunk!
- **Efek Visual 3D & Proses Internal Deterministik (`f(t)`):** tambahkan kepulan debu langkah kaki (*dust puffs*), *impact rings*, *speed lines*, *spring pop-in* properti, *sweat drop*, *camera shake*, serta visualisasi fisika (kebocoran, level air, sinar optik 45°, ping/echo sonar, elektrolisis O2, *streamlines* kemudi, percikan listrik/api, panas→dingin, rasio gigi, gelombang kejut).

### Tahap 5 — Uji Visual Frame Kunci, Close-Up Wajah & Subsistem Mekanis (`readcheck` — SEBELUM Render Penuh!)
- Ekspor `events.json` (termasuk `captionSfxEvents()`!), `cues.json`, `timeline.json`, dan `subtitles_id.srt` (per micro-chunk).
- Render **8–12 frame kunci** (termasuk **minimal 2 still *close-up* wajah karakter** — ekspresi normal & reaksi/kaget — **DAN minimal 1 still *close-up* untuk setiap subsistem mekanis utama saat aktif beroperasi di dalam *cutaway*!**) + `poster.jpg` memakai `node core/render/still.mjs` pada resolusi penuh (jangan perkecil `--size` jika CSS kanvas tetap `1920×1080` atau `1080×1920`!).
- **Wajib buka dan inspeksi semua gambar dengan `read_file` — Checklist Anti-Toy v4.0:**
  1. **Mekanisme Nyata & Terlihat:** Apakah ballast tank, kemudi, periskop, sonar, pembuat O2, dan penggerak **langsung dikenali sebagai benda sungguhan** (BUKAN 1 kotak/silinder/oval polos) dan **proses internalnya jelas terlihat bekerja**? Jika tidak → **STOP, perbaiki di Sculta/Three.js!**
  2. **Kualitas Lemo `post.js`, Material & Kata Kunci Visual v4.2:** Apakah GTAO, *Directional Shadow*, *Color Grading*, *ACES Tone Mapping*, serta kata kunci yang diminta (*Wet/Planar Reflection*, *Volumetric Light*, *DoF*, *Bump/Roughness Map*, *SSS*, *Fresnel Rim*, *Distance Fog*) terlihat jelas tanpa *crushed black*, kotak hantu, atau *white-out bloom*?
  3. **Wajah & Akting Karakter:** Apakah mata, pupil, ***catchlight*, kelopak, alis berlekuk, dan mulut kartun + gigi/lidah** terlihat tajam & hidup, serta pose antar frame **luwes (*acting beats*, siku/lutut menekuk, *squash-stretch*)**, bukan *idle* kaku?
  4. **Kinetic Captions & Teks Bersih (v4.1):** Apakah caption tampil sebagai **chunk pendek 3–5 kata beranimasi** (bukan paragraf panjang 3 baris!), tidak menutupi wajah/mekanisme utama, serta kartu judul, poster, dan *end card* **bebas dari teks *"Model Ilustrasi 3D"*, *"Sculta"*, *"Lemo"*, atau nama alat produksi lain**?
  5. Jalankan `node core/render/readcheck.mjs` agar setiap teks punya waktu baca cukup.
- Perbaiki semua temuan visual sekarang sebelum masuk ke render ribuan frame.

### Tahap 6 — Susun Musik, Sound Design Padat (≥ 1 SFX / 2–2,5 s) & Mixing Audio (`mix.py` → `out/mix.wav`)
Baca **[references/audio-render-windows.md](./references/audio-render-windows.md)**.
- Gunakan instrumen sampel CC0 via `core/audio/sampler.py` + **sound design padat** (`kw_pop`/`kw_ding` pada kata kunci, `cut_whoosh`, `boing_pop` pada *spring pop-in*, `footstep` ter-pan stereo, `impact_thump`/`sub_drop`/`sting`) yang terikat persis ke `events.json` — target **≥ 1 SFX tiap 2–2,5 detik** (~45–70 hit per 2,5 menit!).
- Sertakan minimal **2 momen *near-silence*** (hening sesaat sebelum titik balik / puncak) agar aksen suara berikutnya terasa kuat.
- Terapkan **Vocal Presence EQ Chain** dan *duck* musik sekitar **10–12 dB di bawah suara** saat narator berbicara.

### Tahap 7 — Render Video Penuh, Mastering & Thumbnail (`video.mjs` → `mux.sh`)
- Render gambar penuh: `node core/render/video.mjs "<proyek>" --fps 24 --workers 3 --out "<proyek>/out/video.mp4"`.
- Master audio-video dengan `mux.sh` via **stdin Git Bash** (menghindari bug kutip spasi di PowerShell!) menuju target **−14 LUFS** dan true peak ≤ −1 dBTP.
- Buat `poster.jpg` (`1920×1080`, tanpa subtitle, judul besar di ruang kosong) dan `thumbnail.jpg` (`1280×720`).
- Tulis `build.sh` (adaptasi dari [templates/build.sh](./templates/build.sh)) dan `CREDITS` (tanpa sign-off LemoLab).

### Tahap 8 — Self-Check Akhir & Penyerahan
Jalankan pemeriksaan wajib pada file final `<nama>.mp4`:
1. **Contact Sheet Penuh:** render 20–25 frame merata dari awal sampai akhir pada resolusi asli → gabung dengan `core/render/sheet.py` → inspeksi dengan `read_file` (nol *black tile* NaN, seluruh tahapan terbaca jelas).
2. **`ffprobe`:** pastikan resolusi, 24 fps, H.264 + AAC 48 kHz, durasi akurat.
3. **Loudness & `blackdetect`:** loudness sekitar −14 LUFS, `NO_BLACK_FRAMES`.
4. **Grep bersih (v4.1):** periksa `src/`, `lines.json`, dan `index.html` — pastikan tidak ada teks *"LemoLab"*, *"Opus 5.5"*, *"Sculta"*, *"Lemo-Opuscar"*, atau *"Model Ilustrasi"* yang bocor ke tampilan layar maupun narasi suara.
5. **Serahkan ke user dalam Bahasa Indonesia** dengan tautan klik ke semua berkas utama (`<nama>.mp4`, `poster.jpg`, `thumbnail.jpg`, `subtitles_id.srt`, `TREATMENT.md`, `FACTS.md`, `CREDITS`, `build.sh`, `model/*.sculta`, `assets/scene.glb`), cantumkan durasi & loudness terukur, serta ingatkan soal daftar lisensi di `CREDITS`.
