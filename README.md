# `/explainer-3d` — AI Motion Studio 3D (v4.2)

Skill kustom **Google Antigravity** untuk memproduksi **video explainer 3D lengkap "terima jadi"** dari satu prompt topik:

- **MP4 1080p 24 fps** (lanskap `16:9` atau vertikal `9:16` Shorts/Reels)
- **Narasi Bahasa Indonesia gratis** (`edge-tts` preset `bunker-energetic` + Vocal Presence EQ)
- **Kinetic Short-Chunk Captions** (3–5 kata/chunk beranimasi + `subtitles_id.srt`)
- **Musik sampel CC0 & foley padat** (≥ 1 SFX tiap 2–2,5 s, ter-master **−14 LUFS**)
- **Poster (`1920×1080`) & Thumbnail (`1280×720`)**
- **Layar & narasi bersih** (tanpa teks alat produksi atau disclaimer *"Model Ilustrasi 3D"*, ditutup dengan ajakan follow channel)

---

## Fitur Utama

1. **Alur Cerita Sebab–Akibat Alami** — dari 1 benda sederhana → coba dijalankan → muncul kegagalan fisik nyata → tambah solusi → berhasil → konsekuensi berikutnya sampai sistem utuh (`references/narrative-playbook.md`).
2. **Pemodelan Mekanisme Nyata & *Cutaway/Teardown* (Sculta MCP)** — larangan keras *placeholder* kotak/silinder/oval polos; wajib 5–10 sub-komponen fungsional dengan `revolve`, `loft`, `extrude2d`, `pipe`, `gear`, `tube`, `radial`, `array`, dan gerbang inspeksi *close-up* (`references/sculta-real-mechanisms.md`).
3. **Katalog 100+ Gaya Lemo-Opuscar & Pipeline `core/three/post.js`** — mendukung `teardown`, `lowpoly-island`, `precise-mechanism`, `glass-product`, `security-xray`, `hologram-hud`, mode *hybrid*, SSAA 2×, **GTAO**, DoF, *bloom* selektif, `NeutralToneMapping`, dan HDRI studio (`references/lemo-styles-catalog.md`).
4. **Karakter Kartun Ekspresif & Animasi Luwes** — wajah 4-lapisan (*sclera*, *pupil*, *catchlight*, kelopak), alis ber-pivot, mulut 4-state (+ gigi, lidah & *lip-sync*), sendi 2-ruas, `ACTING_BEATS[]` (*anti idle slop*), *squash & stretch*, dan *follow-through* (`references/character-rig-and-animation.md`).
5. **Self-Tuning Berkelanjutan** — setiap masukan revisi dicatat di `references/revision-log.md` agar kualitas skill terus meningkat di setiap proyek dan tersinkronisasi antar PC lewat Git.

---

## Yang Diperlukan (Prasyarat)

Skill ini adalah "otak & SOP" untuk Antigravity. Agar video bisa dirender di PC baru, siapkan:

| Komponen | Wajib / Opsional | Keterangan |
|---|---|---|
| **Antigravity App / IDE** | Wajib | Login dengan akun yang sama |
| **Windows 10/11 + Git for Windows** | Wajib | Menyediakan `git`, `bash.exe`, dan `sh.exe` |
| **Node.js LTS (≥ 18) + npm** | Wajib | Untuk `sculta-3d` dan script render `video.mjs` / `still.mjs` |
| **Python 3 (3.11–3.14)** | Wajib | Untuk `edge-tts`, `mix.py`, `srt.py`, `sheet.py` |
| **FFmpeg 7+** | Wajib | Encoding H.264/AAC & mastering −14 LUFS (`winget install Gyan.FFmpeg`) |
| **Sculta MCP (`sculta-3d`)** | Wajib | Pemodelan 3D parametrik, *cutaway*, dan ekspor `.glb` |
| **Pustaka Lemo-Opuscar** | Wajib | Ditaruh di `%USERPROFILE%\lemo-opuscar` (berisi `core/`, `styles/`, HDRI, & sampel CC0) |
| **`rea-video`** | Opsional | Ditaruh di `%USERPROFILE%\rea-video` untuk membedah video referensi |

---

## Cara Install di PC Baru (Windows PowerShell)

### 1. Pasang Alat Dasar
```powershell
winget install Git.Git OpenJS.NodeJS.LTS Python.Python.3.12 Gyan.FFmpeg
```
*(Tutup dan buka ulang PowerShell setelah instalasi selesai agar semua perintah masuk ke `PATH`.)*

### 2. Pasang & Daftarkan Sculta MCP
```powershell
npm install -g sculta-3d
```
Tambahkan entri `sculta` ke file **`%USERPROFILE%\.gemini\config\mcp_config.json`** (sesuaikan `<USERNAME>` dengan nama user Windows di PC tersebut):
```json
{
  "mcpServers": {
    "sculta": {
      "command": "C:\\Program Files\\nodejs\\node.exe",
      "args": [
        "C:\\Users\\<USERNAME>\\AppData\\Roaming\\npm\\node_modules\\sculta-3d\\bin\\sculta-mcp.mjs"
      ]
    }
  }
}
```

### 3. Pasang Pustaka Lemo-Opuscar
```powershell
git clone https://github.com/lemomo-ai/lemo-opuscar.git "$env:USERPROFILE\lemo-opuscar"
```
Lalu jalankan setup dependensi, HDRI, dan instrumen CC0 lewat Git Bash:
```powershell
& "C:\Program Files\Git\bin\bash.exe" -lc 'cd "$HOME/lemo-opuscar" && sh tools/fetch.sh hdri && sh tools/fetch.sh instruments vsco2ce vcsl freepats'
```
*(Pastikan juga plugin/dependencies `lemo-opuscar` sudah terpasang di Antigravity atau jalankan `setup.sh deps` dari plugin `lemo-opuscar`.)*

### 4. *(Opsional)* Pasang `rea-video` untuk Membedah Video Referensi
```powershell
git clone https://github.com/JuneYaooo/rea-video.git "$env:USERPROFILE\rea-video"
python -m venv "$env:USERPROFILE\rea-video\.venv"
& "$env:USERPROFILE\rea-video\.venv\Scripts\pip.exe" install -e "$env:USERPROFILE\rea-video[ocr]"
```

### 5. Install Skill `/explainer-3d` dari Repo Ini
Clone langsung ke folder skill global Antigravity:
```powershell
New-Item -ItemType Directory -Force -Path "$env:USERPROFILE\.gemini\config\skills" | Out-Null
git clone https://github.com/FirosyanAmmarSopyan/AI_MOTION_STUDIO_NEW.git "$env:USERPROFILE\.gemini\config\skills\explainer-3d"
```
**Restart Antigravity** agar `/explainer-3d` dan MCP `sculta` langsung terdeteksi.

---

## Cara Memakai Skill

Cukup ketik `/explainer-3d` diikuti topik video yang diinginkan. Contoh:

- **Exploded Teardown (16:9):**
  ```text
  /explainer-3d buatkan video penjelasan cara kerja mesin motor 4 tak dari nol sampai jalan, gaya exploded teardown
  ```
- **Low-Poly Cutaway dengan Karakter Orang (16:9):**
  ```text
  /explainer-3d buatkan video cara membuat kapal selam dari miniatur sampai ukuran nyata, gaya low poly dan ada karakter kru
  ```
- **Vertikal Shorts/Reels (9:16):**
  ```text
  /explainer-3d buatkan video cara membuat bunker bawah tanah tahan gempa, gaya low poly vertikal 9:16
  ```
- **Memakai Video Referensi:**
  ```text
  /explainer-3d buatkan video tentang <topik> dengan ritme dan gaya seperti @<video_referensi.mp4>
  ```

Hasil video akan dibuat di folder workspace aktif lengkap dengan `<topik>.mp4`, `poster.jpg`, `thumbnail.jpg`, `subtitles_id.srt`, `TREATMENT.md`, `FACTS.md`, `CREDITS`, `build.sh`, `model/*.sculta`, dan `assets/scene.glb`.

### Kata Kunci Kualitas Visual (18 Visual Directives — v4.2)

Kamu bisa menambahkan satu/beberapa kata kunci ini di akhir prompt `/explainer-3d`, atau cukup ketik **`full-cgi`** / **`ultra-render`**:

> `Detailed Geometry` · `PBR Materials` · `Global Illumination` · `Wet Reflections` · `Volumetric Light` · `Depth of Field` · `Emissive + Bloom` · `Color Grading` · `Procedural Noise` · `Bump Mapping` · `Roughness Map` · `Ambient Occlusion` · `Directional Shadow` · `Subsurface Scattering` · `Planar Reflection` · `Fresnel Rim` · `Distance Fog` · `ACES Tone Mapping`

Contoh:
```text
/explainer-3d buatkan video cara kerja terowongan bawah laut saat hujan malam, full-cgi Wet Reflections Volumetric Light Distance Fog
```
Resep teknis lengkap tiap efek ada di `references/visual-quality-keywords.md`.

---

## Cara Sinkronisasi Antar PC (Update & Self-Tuning)

Karena konfigurasi `~/.gemini/config/` bersifat lokal per mesin, gunakan Git untuk menjaga kedua PC tetap sinkron:

- **Setelah menambah revisi / tuning di PC A:**
  ```powershell
  cd "$env:USERPROFILE\.gemini\config\skills\explainer-3d"
  git add -A
  git commit -m "tuning: <ringkasan perubahan>"
  git push
  ```
- **Untuk menarik versi terbaru di PC B:**
  ```powershell
  git -C "$env:USERPROFILE\.gemini\config\skills\explainer-3d" pull
  ```

---

## Struktur Repositori

```text
explainer-3d/
├── SKILL.md                               # Instruksi utama alur produksi Tahap 0–8 (v4.1)
├── README.md                              # Dokumentasi instalasi, penggunaan & sinkronisasi
├── references/
│   ├── revision-log.md                    # Memori self-tuning (v1.1 → v4.1)
│   ├── narrative-playbook.md              # Struktur sebab–akibat, prosodi & penutup CTA
│   ├── sculta-real-mechanisms.md          # Blueprint 6 mekanisme nyata (anti-placeholder)
│   ├── sculta-3d-cutaway-guide.md         # Teknik belah _back/_front, pivot & inspeksi GLB
│   ├── lemo-styles-catalog.md             # Katalog 100+ gaya Lemo-Opuscar & resep post.js
│   ├── visual-quality-keywords.md         # 18 kata kunci kualitas CGI & resep deterministik
│   ├── styles-and-threejs-guide.md        # Material PBR, efek fisika 3D & kamera multi-shot
│   ├── character-rig-and-animation.md     # Wajah kartun 4-lapisan & animasi luwes
│   ├── kinetic-captions-guide.md          # Micro-chunk 3–5 kata beranimasi & SFX kata kunci
│   └── audio-render-windows.md            # Preset suara gratis, EQ, SFX padat & perintah render
└── templates/
    └── build.sh                           # Template skrip build otomatis (Windows Git Bash)
```

---

## Riwayat Versi Singkat

- **v1.1** — Alur sebab–akibat alami (tanpa *"Masalah 1, 2, 3"*) & *cutaway* `_back`/`_front`.
- **v2.0** — Integrasi `rea-video` untuk bedah referensi, rig karakter berwajah, & kamera multi-shot.
- **v2.5** — Wajah kartun 4-lapisan (*catchlight*, kelopak, gigi/lidah) & suara gratis `bunker-energetic`.
- **v3.0** — *Self-tuning loop*, animasi luwes *anti idle slop*, *kinetic short-chunk captions*, & SFX padat.
- **v4.0** — 6 blueprint mekanisme nyata Sculta (anti kotak/oval polos), katalog gaya Lemo-Opuscar + `core/three/post.js` (SSAA 2×, GTAO, HDRI), & inspeksi *close-up* per subsistem.
- **v4.1** — Layar & narasi bersih (bebas teks *"Model Ilustrasi 3D"*, *"Sculta"*, *"Lemo"*), penutup CTA channel (*follow & cek konten lainnya*), dan **100% path portabel antar PC**.
- **v4.2** — Menambahkan **18 kata kunci kualitas visual CGI** (`full-cgi` / `ultra-render`) lengkap dengan resep deterministik *procedural noise*, *bump/roughness map*, *wet/planar reflection*, *volumetric light*, *SSS*, *Fresnel rim*, *distance fog*, *color grading*, dan *ACES tone mapping*.
