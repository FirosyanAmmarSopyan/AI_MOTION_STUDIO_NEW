# Playbook Narasi "Bikinnya Gimana?" (Sebab–Akibat Alami)

Panduan ini memastikan video terasa seperti penjelasan visual yang adiktif (seperti gaya *"Bunker nuklir, bikinnya gimana?"*), bukan presentasi poin-poin yang kaku.

## 1. Struktur Emosi & Rantai Kasus (Chain of Consequences)

Setiap segmen (sekitar 8–12 detik) mengikuti siklus 4 langkah yang saling menyambung:

1. **Kondisi / Percobaan:** Tunjukkan benda paling awal atau hasil dari tahap sebelumnya saat sedang bekerja.
2. **Kegagalan Fisik Nyata (Tunjukkan di 3D!):** Biarkan penonton *melihat* apa yang rusak, bocor, goyang, kepanasan, atau gagal sebelum narator menyebut solusinya.
3. **Pemasangan Komponen Solusi:** Komponen baru meluncur masuk, melakukan **satu gerak mekanis nyata**, lalu masalah langsung teratasi (**Keberhasilan terlihat!**).
4. **Konsekuensi Baru (Jembatan ke Kasus Berikutnya):** Keberhasilan itu memicu tantangan baru yang alami.

### Contoh Pola Kalimat yang Baik vs Buruk

- **HINDARI (Kaku & repetitif):**
  > *"Masalah pertama: ledakan butuh ruang tertutup... Masalah kedua: gerak naik turun harus berputar... Masalah ketiga: poros butuh penopang..."*
- **GUNAKAN (Mengalir, sebab–akibat, menyapa penonton):**
  > - *"Kalau kamu bakar bensin di ruang terbuka, ledakannya cuma menyala sebentar lalu hilang tanpa tenaga."*
  > - *"Makanya ledakannya kamu kurung di dalam tabung silinder 52 mm, lalu kamu tutup pakai piston. Begitu meledak, piston terdorong kuat ke bawah!"*
  > - *"Tapi gas panasnya masih bocor lewat celah tipis di pinggir piston. Jadi kamu pasang tiga ring piston—sekarang ruang bakarnya rapat sempurna."*
  > - *"Berhasil rapat! Eh, tapi piston cuma gerak naik turun, padahal roda motor butuh putaran..."*

### Kata Transisi Alami Bahasa Indonesia
Gunakan variasi penghubung agar ritme tidak monoton:
- Pembuka gagal: *"Tapi pas..."*, *"Eh, ternyata..."*, *"Lama-lama..."*, *"Soalnya..."*, *"Masalahnya..."* (maksimal 1× saja sepanjang video).
- Solusi: *"Makanya..."*, *"Jadi kamu pasang..."*, *"Biar aman, kamu bikin..."*.
- Keberhasilan & jembatan: *"Berhasil!"*, *"Sekarang rapat sempurna!"*, *"Nah, tapi..."*, *"Terus..."*, *"Terakhir..."*, *"Selamat! Kamu baru saja..."*.

## 2. Panjang Video & Tempo (Pacing)

- **Target durasi:** 75–150 detik (1 menit 15 detik – 2,5 menit), sekitar **10–15 kalimat** narasi.
- **Jumlah kata per kalimat:** 14–26 kata (sekitar 5–10 detik saat dibacakan `edge-tts` dengan `--rate "+8%"` s.d. `"+10%"`).
- **Jeda bernapas:** beri jarak `0,45–0,65 detik` antar kalimat agar transisi kamera dan bunyi foley (denting logam, percikan, ledakan) sempat terdengar.
- **Dua momen hening (*near-silence*):** beri jeda musik `0,6–0,8 detik` tepat sebelum titik balik besar (misal sebelum mesin menyala pertama kali, dan sebelum peragaan penuh seluruh sistem).

## 3. Format `lines.json` (Ejaan TTS + Variasi Prosodi Dinamis per-Baris!)

Selalu pisahkan `text` (untuk subtitle) dan `say` (untuk TTS), serta **variasikan `rate` dan `pitch` per-baris** agar suara gratis `edge-tts` tidak datar/monoton — mengikuti intonasi dinamis narator *Bunker nuklir*:
- **Hook / Aksi / Klimaks / Berhasil:** naikkan kecepatan & nada (`"rate": "+18%", "pitch": "+13Hz"`).
- **Penjelasan Normal (Default `bunker-energetic`):** `"rate": "+15%", "pitch": "+10Hz"`.
- **Momen Tegang / Hening / Misteri:** turunkan sedikit agar dramatis (`"rate": "+6%", "pitch": "+2Hz"`).

```json
[
  {
    "id": "v01",
    "text": "Kalau kamu gali tanah di halaman belakang terus bom jatuh, dinding lubangmu bisa langsung longsor!",
    "say": "Kalau kamu gali tanah di halaman belakang terus bom jatuh, dinding lubangmu bisa langsung longsor!",
    "rate": "+18%",
    "pitch": "+13Hz"
  },
  {
    "id": "v02",
    "text": "Makanya kamu kurung ledakannya di silinder 52 mm, lalu tutup pakai piston.",
    "say": "Makanya kamu kurung ledakannya di silinder lima puluh dua milimeter, lalu tutup pakai piston.",
    "rate": "+15%",
    "pitch": "+10Hz"
  }
]
```
- Hindari singkatan asing yang dibaca aneh oleh suara Indonesia (`SOHC`, `RPM`, `PTFE`, `mm`) di dalam `say`—tulis ejaan yang mudah diucapkan atau istilah Indonesianya (*"milimeter"*, *"putaran per menit"*, *"katup di atas"*).

## 4. Aturan Fakta & Kejujuran (`FACTS.md`)

- Untuk gaya teknis (*Exploded Teardown*, *Blueprint*, *Cutaway*): jangan pernah mengarang angka spesifikasi.
- Tampilkan hanya angka yang **benar-benar diukur dari model Sculta** (`inspect` / parameter skrip) atau prinsip umum yang dicatat sumber rujukannya di `FACTS.md`.
- Untuk model konseptual/ilustrasi (bukan CAD produk asli), simpan catatan tersebut **hanya di `FACTS.md` dan `CREDITS`** — **JANGAN** tampilkan teks *"Model Ilustrasi 3D"*, *"Sculta"*, *"Lemo"*, atau nama alat perancangan lainnya di layar (judul, badge, poster, thumbnail, *end card*) maupun di narasi suara.

## 5. Standar Penutup Video (CTA Channel — v4.1)

- **DILARANG** mengucapkan kalimat disclaimer seperti *"Seluruh bentuk dan ukuran dalam video ini adalah model ilustrasi 3D."* di akhir video.
- Tutup kalimat terakhir di `lines.json` secara hangat, singkat, dan natural dengan ajakan **follow dan cek konten lainnya di channel ini**.
- Contoh kalimat penutup:
  > *"Keren, kan? Jangan lupa follow dan cek konten seru lainnya di channel ini!"*
  > *"Nah, sekarang kamu udah tahu cara kerjanya. Follow dan cek konten lainnya di channel ini, ya!"*
