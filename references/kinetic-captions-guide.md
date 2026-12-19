# Panduan Kinetic Short-Chunk Captions (Gaya *Bunker Nuklir* — v3.0)

Berdasarkan data nyata `JuneYaooo/rea-video` (`packaging.md`) dari video referensi `Bunker nuklir, bikinnya gimana?`:
- **143 micro-chunk** dalam `158,8 s` (**rata-rata ~1,1 detik per chunk!**)
- Hanya **1–5 kata per layar**, maksimal **1–2 baris pendek**
- Huruf tebal dengan **outline tegas** (tanpa kotak paragraf gelap raksasa yang menutup adegan!)
- Animasi masuk **`hard-in / type-on / scale-pop`** + **kotak sorot (*highlight pill*)** yang menyala pada kata aktif/kunci
- **29 hit SFX** (`pop`, `ding`, `click`) jatuh tepat pada kemunculan teks / kata kunci!

---

## 1. Aturan Wajib Caption v3.0

1. **LARANGAN KERAS:** Jangan pernah menampilkan 1 kalimat penuh (15–25 kata / 3 baris paragraf) sekaligus di dalam kotak gelap besar!
2. **Ukuran chunk:** **3–5 kata per chunk** (sekitar `0,9–1,8 detik`), maksimal **2 baris pendek** (atau 1 baris jika ≤ 3 kata).
3. **Tipografi Tanpa Kotak Berat:**
   - Font: `Inter` weight `800` (extra-bold)
   - Ukuran: **`54–62 px`** untuk vertikal `1080×1920` (posisi `y ≈ 1480–1560`), atau **`44–52 px`** untuk lanskap `1920×1080` (posisi `y ≈ 920`)
   - Kontras: isi putih terang (`#ffffff`) + **`strokeText` gelap tebal (`lineWidth = 11`, `lineJoin = 'round'`, `#0c1018`)** + bayangan lembut — terbaca tajam di atas latar terang maupun gelap!
4. **Animasi Kata-per-Kata & Highlight Pill Kata Kunci:**
   - Chunk masuk dengan *spring pop* cepat (`0.84 → 1.07 → 1.0` dalam `0.15 s`).
   - Kata di dalam chunk muncul berurutan (`type-on` proporsional durasi kata).
   - **Kata aktif / kata kunci (`keywords`)** mendapat **kotak *pill* berwarna** dengan animasi *pop* (`1.0 → 1.12 → 1.04`):
     - Biru `#2563eb` (explainer / mekanisme / fakta)
     - Kuning-oranye `#f59e0b` (penekanan / angka penting)
     - Merah `#dc2626` (bahaya / gagal / horor)
     - Hijau `#10b981` (berhasil / solusi / aman)
5. **Sinkronisasi SRT & SFX Otomatis:**
   - Gunakan `buildCaptionChunks(VO)` yang sama untuk rendering `overlay.js`, ekspor `subtitles_id.srt` (per micro-chunk!), **dan** event suara `kw_pop` / `kw_ding` (dibatasi jarak minimal `2.0 s` agar tidak terlalu bising).

---

## 2. Kode Siap Pakai (`buildCaptionChunks` + `drawKineticCaption`)

Simpan atau import ke `src/overlay.js` (dan gunakan di `events.mjs` untuk SFX kata kunci):

```js
import { seg, clamp, back } from '/core/lib.js';

// Daftar kata kunci opsional untuk sorotan warna otomatis
const DANGER_KW = /^(bom|ledakan|longsor|radiasi|bahaya|bocor|padam|hantu|setan|darah|retak|karam|tumbal|panas|terbakar|ketimbun|mati|gelap|pecah|seram|kaget)/i;
const GOOD_KW   = /^(berhasil|rapat|aman|kuat|bersih|seger|dingin|ringan|filter|solusi|selamat|sempurna|hidup|nyala|jalan)/i;

function kwColor(word, accentDefault = '#2563eb') {
  const clean = word.replace(/[.,!?—:;()"']/g, '');
  if (DANGER_KW.test(clean)) return '#dc2626';
  if (GOOD_KW.test(clean)) return '#10b981';
  if (/\d|%|cm|mm|cc|x|×/i.test(clean)) return '#f59e0b';
  return accentDefault;
}

// Pecah array VO menjadi micro-chunk 3-5 kata berdurasi proporsional panjang huruf
export function buildCaptionChunks(VO, opts = {}) {
  const { minWords = 3, maxWords = 5 } = opts;
  const chunks = [];
  for (const v of VO) {
    const words = v.text.trim().split(/\s+/);
    const totalChars = words.reduce((s, w) => s + w.length + 1, 0);
    const dur = Math.max(0.4, v.t1 - v.t0);
    // Hitung timing per kata
    const wTimes = [];
    let cur = v.t0;
    for (const w of words) {
      const wd = dur * ((w.length + 1) / totalChars);
      wTimes.push({ w, t0: cur, t1: cur + wd });
      cur += wd;
    }
    // Kelompokkan jadi 3-5 kata (jaga jangan tinggal 1 kata yatim!)
    let i = 0;
    while (i < wTimes.length) {
      const rem = wTimes.length - i;
      let take = Math.min(maxWords, rem);
      if (rem - take === 1 && take >= minWords) take = take - 1;
      const slice = wTimes.slice(i, i + take);
      chunks.push({
        id: `${v.id}_c${chunks.length}`,
        t0: slice[0].t0,
        t1: slice[slice.length - 1].t1,
        words: slice
      });
      i += take;
    }
  }
  return chunks;
}

// Ambil event SFX pop/ding untuk kata kunci (jarak min 2.1s agar enak didengar)
export function captionSfxEvents(chunks, minGap = 2.1) {
  const ev = [];
  let lastT = -10;
  for (const ch of chunks) {
    for (const wt of ch.words) {
      const clean = wt.w.replace(/[.,!?—:;()"']/g, '');
      const isKey = DANGER_KW.test(clean) || GOOD_KW.test(clean) || /\d/.test(clean);
      if (isKey && wt.t0 - lastT >= minGap) {
        ev.push({ t: +wt.t0.toFixed(3), type: DANGER_KW.test(clean) ? 'kw_ding' : 'kw_pop', word: clean });
        lastT = wt.t0;
        break;
      }
    }
  }
  return ev;
}

// Render 1 micro-chunk kinetik tanpa kotak paragraf raksasa!
export function drawKineticCaption(g, t, chunks, cx, cy, opt = {}) {
  const { fontSize = 58, maxW = 920, accent = '#2563eb' } = opt;
  const ch = chunks.find(c => t >= c.t0 - 0.04 && t <= c.t1 + 0.14);
  if (!ch) return;

  const age = Math.max(0, t - ch.t0);
  const pop = 0.84 + 0.16 * back(clamp(age / 0.15), 2.1);
  const outFade = t > ch.t1 ? clamp(1 - (t - ch.t1) / 0.14) : 1.0;

  g.save();
  g.translate(cx, cy);
  g.scale(pop, pop);
  g.globalAlpha = outFade;
  g.font = `800 ${fontSize}px "Inter", sans-serif`;
  g.textBaseline = 'middle';
  g.textAlign = 'left';

  // Bagi menjadi maks 2 baris pendek jika lebar > maxW
  const spaceW = g.measureText(' ').width * 1.15;
  const rows = [[]];
  let rowW = 0;
  for (const wt of ch.words) {
    const ww = g.measureText(wt.w).width;
    if (rows[rows.length - 1].length > 0 && rowW + ww > maxW && rows.length < 2) {
      rows.push([]); rowW = 0;
    }
    rows[rows.length - 1].push({ ...wt, ww });
    rowW += ww + spaceW;
  }

  const lh = fontSize * 1.30;
  const startY = -(rows.length - 1) * lh * 0.5;

  rows.forEach((row, ri) => {
    const totalW = row.reduce((s, r) => s + r.ww, 0) + spaceW * Math.max(0, row.length - 1);
    let x = -totalW / 2;
    const y = startY + ri * lh;

    for (const r of row) {
      const shown = t >= r.t0 - 0.04;
      const active = t >= r.t0 - 0.02 && t <= r.t1 + 0.08;
      if (shown) {
        const wAge = clamp((t - (r.t0 - 0.04)) / 0.12);
        const wScale = active ? (1.0 + 0.08 * Math.sin(clamp(wAge) * Math.PI)) : 1.0;
        const clean = r.w.replace(/[.,!?—:;()"']/g, '');
        const isKW = DANGER_KW.test(clean) || GOOD_KW.test(clean) || /\d/.test(clean);

        g.save();
        g.translate(x + r.ww / 2, y);
        g.scale(wScale, wScale);
        g.textAlign = 'center';

        // Pill sorot warna di belakang kata aktif / kata kunci!
        if (active && isKW || active) {
          const pc = isKW ? kwColor(r.w, accent) : accent;
          const pw = r.ww + 22, ph = fontSize * 1.12, pr = 14;
          g.fillStyle = pc;
          g.beginPath();
          g.roundRect(-pw / 2, -ph / 2, pw, ph, pr);
          g.fill();
        }

        // Outline gelap tajam + teks putih (tanpa kotak paragraf berat!)
        g.lineJoin = 'round';
        g.miterLimit = 2;
        g.lineWidth = Math.round(fontSize * 0.19);
        g.strokeStyle = 'rgba(10,14,22,0.92)';
        g.strokeText(r.w, 0, 2);
        g.fillStyle = '#ffffff';
        g.fillText(r.w, 0, 2);
        g.restore();
      }
      x += r.ww + spaceW;
    }
  });
  g.restore();
}
```
