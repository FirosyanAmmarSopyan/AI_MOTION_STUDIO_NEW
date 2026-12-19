# Panduan Audio, Render & Perintah Windows (PowerShell + Git Bash)

Catatan lingkungan mesin Windows (otomatis mendeteksi lokasi user & WinGet FFmpeg):
- **Pustaka Lemo-Opuscar (`LIB`):** `$env:USERPROFILE\lemo-opuscar` (`$HOME/lemo-opuscar` di Git Bash)
- **FFmpeg (WinGet / PATH):** terdeteksi otomatis via `Get-ChildItem "$env:LOCALAPPDATA\Microsoft\WinGet\Packages\Gyan.FFmpeg*\ffmpeg*\bin"`
- **Git Bash / sh:** `C:\Program Files\Git\bin\bash.exe` dan `C:\Program Files\Git\bin\sh.exe`
- **Python:** gunakan `.venv` proyek privat untuk `edge-tts`, `numpy`, `soundfile` (dan `$LIB\.venv` untuk `mix.py`, `srt.py`, `sheet.py`).

---

## 1. Setup Private Venv, Preset Suara Gratis & Voiceover (`edge-tts`)

> **Catatan Kejujuran Suara Referensi (*Bunker Nuklir*):** Hasil analisis `rea-video` menunjukkan narator video referensi adalah TTS pria bergaya energik/podcast (`median F0 ≈ 127–139 Hz`, rentang dinamis `~101–209 Hz`, tempo cepat). Karena mesin Windows ini berjalan tanpa GPU NVIDIA (model lokal berat seperti F5-TTS tidak cocok untuk render cepat CPU), **opsi 100% gratis terbaik tanpa API key** adalah **`edge-tts` (`id-ID-ArdiNeural` / `id-ID-GadisNeural`)** dengan **preset terkalibrasi + variasi prosodi per-baris + Vocal Presence EQ** di bawah ini.

### Tabel Preset Voiceover Gratis (`edge-tts`)

| Preset | Kapan Dipakai | Voice | Flag Default (`rate` / `pitch`) | Akustik Terukur |
|---|---|---|---|---|
| **`bunker-energetic`** *(DEFAULT)* | Explainer, sains, sejarah seru, *"bikinnya gimana?"*, kartun edukasi | `id-ID-ArdiNeural` | `--rate "+15%" --pitch "+10Hz"` | `median F0 ≈ 129.7 Hz`, `p10–p90 ≈ [103, 165] Hz` — mendekati ritme & energi *Bunker nuklir* tanpa suara *chipmunk* |
| **`horror-story`** | Horor, misteri, *urban legend*, thriller | `id-ID-ArdiNeural` | `--rate "+8%" --pitch "+2Hz"` (turun ke `+2% / -2Hz` saat mencekam, naik ke `+14% / +6Hz` saat klimaks) | Suara lebih dalam tapi tetap hidup & tidak mengantuk |
| **`female-energetic`** | Explainer ramah / narator wanita | `id-ID-GadisNeural` | `--rate "+13%" --pitch "+4Hz"` | Artikulasi cerah & ekspresif |

Jalankan di PowerShell (selalu prepend path `ffmpeg` agar `tts_zh.py` bisa mendekode MP3 → WAV 24 kHz mono):

```powershell
$LIB = "$env:USERPROFILE\lemo-opuscar"
$ffbin = (Get-ChildItem "$env:LOCALAPPDATA\Microsoft\WinGet\Packages\Gyan.FFmpeg*\ffmpeg*\bin" -ErrorAction SilentlyContinue | Select-Object -First 1 -ExpandProperty FullName)
if ($ffbin) { $env:Path = "$ffbin;" + $env:Path }
$proj = "<ABSOLUTE_PROJECT_PATH>"

# Buat venv privat sekali per proyek (jangan sentuh $LIB\.venv)
if (-not (Test-Path "$proj\.venv\Scripts\python.exe")) {
  python -m venv "$proj\.venv"
  & "$proj\.venv\Scripts\python.exe" -m pip install -q edge-tts numpy soundfile
}

# Generate suara Bahasa Indonesia (default: preset bunker-energetic!)
& "$proj\.venv\Scripts\python.exe" "$LIB\core\tts\tts_zh.py" `
  "$proj\lines.json" "$proj\out\voice" --voice id-ID-ArdiNeural --rate "+15%" --pitch "+10Hz"
Get-Content "$proj\out\voice\dur.json"
```
> **Tips Stabilitas:** `edge-tts` kadang memutus koneksi sesaat (`ConnectionClosedBeforeAudio 1006`). Karena `tts_zh.py` otomatis meng-cache setiap file di `out/voice/.cache/`, jalankan ulang dalam *loop retry* singkat (maks 8–10×) sampai `dur.json` selesai.

### Vocal Presence EQ Chain di `mix.py` (Agar Vokal Maju & Punchy Seperti Referensi!)
Setelah `x` di-resample ke `SR` (48 kHz) dan sebelum `compress(...)`, terapkan *high-pass* 85 Hz + *presence boost* tipis ~+3 dB di 3–5 kHz agar vokal `edge-tts` terdengar tajam, renyah, dan tidak mendem:
```python
from scipy.signal import butter, sosfilt
def vocal_polish(x):
    # Buang rumble bawah 85 Hz
    x = hp(x, 85, o=2)
    # Presence boost ringan (+3 dB di 3-5.2 kHz) agar konsonan Bahasa Indonesia jelas
    pres = bp(x, 3000, 5200, o=2)
    x = x + 0.42 * pres
    # Kompresi punchy ala podcast/explainer
    return compress(norm(x, 0.88), thr=0.22, ratio=3.5)
```

## 2. Unduh Font OFL (`Inter` & `JetBrains Mono`)

```powershell
$proj = "<ABSOLUTE_PROJECT_PATH>"
New-Item -ItemType Directory -Force -Path "$proj\fonts" | Out-Null
$GF = "https://github.com/google/fonts/raw/main/ofl/"
Invoke-WebRequest "$($GF)inter/Inter%5Bopsz,wght%5D.ttf" -OutFile "$proj\fonts\Inter.ttf"
Invoke-WebRequest "$($GF)inter/OFL.txt" -OutFile "$proj\fonts\OFL-inter.txt"
Invoke-WebRequest "$($GF)jetbrainsmono/JetBrainsMono%5Bwght%5D.ttf" -OutFile "$proj\fonts\JetBrainsMono.ttf"
Invoke-WebRequest "$($GF)jetbrainsmono/OFL.txt" -OutFile "$proj\fonts\OFL-jetbrainsmono.txt"
```

## 3. Audio Mix & Sound Design Padat v3.0 (`mix.py` via `$LIB\.venv`)

> **Benchmark `rea-video` (*Bunker Nuklir*):** Video referensi memakai **50–71 hit SFX** dalam `158,8 s` (**~1 hit tiap 2,2–3,0 detik!**), dengan suara *ding / pop / click* mendarat tepat di kemunculan caption/kata kunci dan transisi *cut*.

- **Kategori SFX wajib di `mix.py` (minimal 1 SFX tiap 2–2,5 detik!):**
  - `kw_pop` / `kw_ding` / `kw_click`: bunyi halus pendek saat kata kunci / label 3D muncul (ambil langsung dari `captionSfxEvents()`).
  - `cut_whoosh`: hembusan tipis (`0.16–0.22 s`) saat *hard cut* penting atau ayunan tangan/kepala cepat.
  - `boing_pop`: bunyi pegas ceria saat objek/properti baru muncul (*spring pop-in*).
  - `footstep`: ketukan pelan tersinkron fase langkah kaki berjalan/berlari (dengan *stereo pan* mengikuti posisi X karakter!).
  - `impact_thump` / `sub_drop` / `sting`: dentuman rendah pada benturan, pintu membanting, atau puncak kejutan.
- **Contoh helper sintesis tambahan di `mix.py`:**
  ```python
  def kw_pop(v=1.0, f0=620, f1=1180):
      d = 0.09; tt = t_(d)
      return norm(np.sin(2*np.pi*np.cumsum(f0 + (f1-f0)*(tt/d))/SR) * env_exp(d, 0.03)) * v

  def boing_pop(v=1.0, f0=220, f1=540):
      d = 0.22; tt = t_(d)
      f = f0 + (f1-f0)*(1 - np.exp(-tt*16)) + 35*np.sin(2*np.pi*18*tt)
      return norm(np.sin(2*np.pi*np.cumsum(f)/SR) * env_exp(d, 0.07)) * v

  def footstep_thud(v=1.0, pitch=1.0):
      d = 0.08; tt = t_(d)
      return norm(lp(noise(d), 520)*env_exp(d, 0.015) + np.sin(2*np.pi*110*pitch*tt)*env_exp(d, 0.02)*0.7) * v
  ```

- Paket sampel `vcsl`, `freepats`, `vsco2ce` dan `hdri` tersimpan di `%USERPROFILE%\lemo-opuscar`. Jika proyek baru butuh library sampel tambahan, unduh lewat Git Bash: `sh tools/fetch.sh instruments <nama>`.
- Jalankan `mix.py` dengan Python milik pustaka (`$LIB\.venv\Scripts\python.exe` yang sudah berisi `numpy`, `scipy`, `soundfile`, `soxr`):
  ```powershell
  $LIB = "$env:USERPROFILE\lemo-opuscar"
  $env:LIB = $LIB
  & "$LIB\.venv\Scripts\python.exe" "$proj\mix.py"
  ```
- Target keseimbangan sebelum `mux.sh`:
  - `voice rms` sekitar `-22` s.d. `-24 dBFS`
  - `music rms` sekitar **10–12 dB di bawah voice** (dengan *ducking* `0.55–0.60` saat narator bicara)
  - `peak < 0.90` (nol clipping).

## 4. Render Still, Events, SRT, Readcheck & Video Penuh

Jalankan seluruh script Node **langsung dari PowerShell** (hindari `bash -lc` untuk path berspasi!):

```powershell
$LIB = "$env:USERPROFILE\lemo-opuscar"
$ffbin = (Get-ChildItem "$env:LOCALAPPDATA\Microsoft\WinGet\Packages\Gyan.FFmpeg*\ffmpeg*\bin" -ErrorAction SilentlyContinue | Select-Object -First 1 -ExpandProperty FullName)
if ($ffbin) { $env:Path = "$ffbin;" + $env:Path }
$proj = "<ABSOLUTE_PROJECT_PATH>"
cd "$LIB"

# 1. Ekspor events.json & SRT
node core/render/events.mjs "$proj"
& "$LIB\.venv\Scripts\python.exe" core/render/srt.py "$proj\cues.json" "$proj\subtitles_id.srt"

# 2. Uji still kunci & poster (JANGAN pakai --size lebih kecil dari ukuran CSS kanvas!)
node core/render/still.mjs "$proj" 10 30 60 90 --prefix chk_ --out "$proj\stills"
node core/render/still.mjs "$proj" <T_POSTER> --q "nosub=1&poster=1" --prefix poster_ --out "$proj\stills"

# 3. Cek durasi baca teks
node core/render/readcheck.mjs "$proj" --step 0.1

# 4. Render video penuh 1080p 24fps (3 worker paralel; ~4-10 menit untuk 1,5-2,5 menit video)
node core/render/video.mjs "$proj" --fps 24 --workers 3 --out "$proj\out\video.mp4"
```

## 5. Mastering `mux.sh` (PENTING: Pakai Stdin Git Bash!)

> **Peringatan Windows:** PowerShell memecah tanda kutip di dalam `bash.exe -lc '... "$PROJ" ...'` jika folder mengandung spasi (seperti `COBA AJAHH`). **Selalu kirim skrip lewat stdin (`| & bash.exe -s`)**:

```powershell
@'
FFBIN=$(ls -d "$HOME"/AppData/Local/Microsoft/WinGet/Packages/Gyan.FFmpeg*/ffmpeg*/bin 2>/dev/null | head -n 1)
[ -n "$FFBIN" ] && export PATH="$FFBIN:$PATH"
LIB="${LIB:-$HOME/lemo-opuscar}"
PROJ="<POSIX_PATH_PROYEK>"
cd "$LIB"
sh core/render/mux.sh "$PROJ/out/video.mp4" "$PROJ/out/mix.wav" "$PROJ/<nama-proyek>.mp4" 24 0
'@ | & "C:\Program Files\Git\bin\bash.exe" -s
```
Hasil sukses akan mencetak loudness terukur mendekati **`I: -14.0 LUFS`**, **`Peak <= -1.0 dBFS`**.

## 6. Thumbnail & Verifikasi Akhir (QA)

```powershell
$LIB = "$env:USERPROFILE\lemo-opuscar"
$ffbin = (Get-ChildItem "$env:LOCALAPPDATA\Microsoft\WinGet\Packages\Gyan.FFmpeg*\ffmpeg*\bin" -ErrorAction SilentlyContinue | Select-Object -First 1 -ExpandProperty FullName)
if ($ffbin) { $env:Path = "$ffbin;" + $env:Path }
$proj = "<ABSOLUTE_PROJECT_PATH>"

# Poster (1920x1080) & Thumbnail (1280x720)
Copy-Item -Force "$proj\stills\poster_<T_POSTER>.jpg" "$proj\poster.jpg"
ffmpeg -y -loglevel error -i "$proj\poster.jpg" -vf "scale=1280:720" -q:v 2 "$proj\thumbnail.jpg"

# Contact sheet penuh (resolusi asli -> di-tile oleh sheet.py)
cd "$LIB"
node core/render/still.mjs "$proj" --range 1.5:<DUR>:6 --prefix cs_ --out "$proj\stills\cs"
$imgs = Get-ChildItem "$proj\stills\cs\cs_*.jpg" | Sort-Object { [double]($_.BaseName -replace '^cs_','') } | % { $_.FullName }
& "$LIB\.venv\Scripts\python.exe" core/render/sheet.py "$proj\stills\contact_sheet.jpg" @imgs --cols 5 --w 384

# Cek stream & black frames
ffprobe -v error -show_entries format=duration,size -show_entries stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate -of default=nw=1 "$proj\<nama-proyek>.mp4"
ffmpeg -v info -i "$proj\<nama-proyek>.mp4" -vf "blackdetect=d=0.1:pix_th=0.05" -f null - 2>&1 | Select-String "black_start"
```
