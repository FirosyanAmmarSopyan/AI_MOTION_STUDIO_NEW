# Panduan Pemodelan 3D Cutaway & Karakter di Sculta MCP

> **WAJIB BACA (v4.0 — Anti-Placeholder):** Untuk standar realisme rekayasa mekanis (larangan *box/cylinder/oval* polos, pemakaian `revolve`/`loft`/`extrude2d`/`pipe`/`gear`/`tube`/`radial`/`array`, serta 6 blueprint mekanisme nyata: ballast tank, kemudi airfoil+aktuator, periskop 2 cermin 45°, kubah sonar transduser, pembuat O2+scrubber, dan mesin/reaktor/turbin), baca **[sculta-real-mechanisms.md](./sculta-real-mechanisms.md)** sebelum memodelkan!

Semua aset 3D utama dibuat menggunakan MCP server `sculta` (`call_mcp_tool`, `ServerName: "sculta"`, tools: `eval`, `inspect`, `export`, `tx`).

## 1. Aturan Sesi & Satuan

1. **Sesi Sculta bersifat persisten:** Part dari percakapan sebelumnya tetap ada sampai dihapus. Cara terbersih sebelum mulai proyek baru adalah menjalankan `call_mcp_tool(ServerName="sculta", ToolName="tx", Arguments={"action": "reset"})` (atau `del("nama")` untuk part tertentu), lalu cek lewat `inspect`.
2. **Satuan & Strict Mode:** Selalu mulai dengan `units("mm")` dan jalankan `eval` dengan `strict: true`. Setiap part yang diekspor wajib manifold (`WT=ok NM=0 B=0`).
3. **Hindari `FLOATING_SHELL`:** Jangan gabungkan 2 benda terpisah dalam satu nama part—pecah menjadi part bernama terpisah (misal `ring_1`, `ring_2`, `ring_3`; atau `arm_l`, `arm_r`).
4. **Prefix `_` untuk geometri bantu:** Variabel seperti `_mask`, `_bore_cut`, `_tmp` bersifat lokal dan tidak ikut diekspor saat `scene: true`.
5. **Komentar Sculta-Pipe:** Pakai `#` untuk komentar; `//` adalah operasi *floor division*!
6. **Urutan transformasi:** Selalu lakukan `rot(...)` dan `bevel(...)` **SEBELUM** `move(x, y, z)`, karena `rot()` memutar terhadap titik asal dunia `(0,0,0)`.

## 2. Konversi Koordinat Sculta → glTF → Three.js (WAJIB DIINGAT)

Saat Sculta mengekspor `.glb` dengan `units("mm")`:
- Sculta mengonversi **Z-up (mm)** menjadi **glTF Y-up (meter)**:
  $$\text{Sculta } (x, y, z)\text{ mm} \longrightarrow \text{glTF } \left(\frac{x}{1000},\ \frac{z}{1000},\ \frac{-y}{1000}\right)\text{ m}$$
- Di Three.js (agar kamera, DoF, dan bayangan bekerja dalam milimeter seperti gaya Lemo):
  - Skalakan setiap mesh & posisinya × `1000`:
    ```js
    obj.geometry.scale(1000, 1000, 1000);
    obj.position.multiplyScalar(1000);
    ```
  - Setelah dikali `1000`, koordinat di Three.js menjadi:
    - `Three.X = Sculta.X`
    - `Three.Y = Sculta.Z` (tinggi / atas)
    - `Three.Z = -Sculta.Y` (maju ke arah kamera default `az = 0°`!)
- **Implikasi penting untuk sisi depan *cutaway*:**
  - Kamera default (`az = 0°`) melihat dari **Three.js `+Z`**, yaitu sisi **Sculta `-Y`**!
  - Maka letakkan jendela *cutaway* di sisi **Sculta `y < 0`** agar langsung menghadap kamera depan.

## 3. Teknik Belah Cutaway (`_back` dan `_front`)

Agar penonton bisa melihat 100% ke dalam ruang bakar, ruang bunker, kabin kapal selam, atau karburator:

```python
# Bangun objek utuh terlebih dahulu dalam variabel lokal
_shell_full = _core | add(_fins) | cut(_inner_cavity)

# Masker pemotong sisi depan (Sculta y < -2 -> Three.js z > +2)
_front_mask = box(200, 100, 200, at=(0, -52, 100))

# Belah menjadi 2 part watertight terpisah!
shell_back  = (_shell_full | cut(_front_mask)
  | smooth(35) | pivot((0, 0, 100)) | mat("wall_alu", color=(0.64, 0.66, 0.68), metallic=0.8, roughness=0.45))

shell_front = (_shell_full | intersect(_front_mask)
  | smooth(35) | pivot((0, -25, 100)) | mat("wall_alu_front", color=(0.64, 0.66, 0.68), metallic=0.8, roughness=0.45))
```
Di Three.js:
- Sembunyikan atau geser `shell_front` ke samping selama tahap penjelasan internal.
- Munculkan `shell_front` pada adegan *exploded* penuh, lalu rapatkan kembali dengan `shell_back` pada adegan penutup utuh!

## 4. Pivot untuk Animasi Sendi & Rotasi

Selalu pasang `| pivot((px, py, pz))` tepat di sumbu rotasi/engsel setiap part bergerak:
- **Mesin/mekanik:** `crankshaft` di `(0, 0, 0)`, `conrod` di big-end `(0, 0, R_crank)`, `piston` di wrist pin, `camshaft` & `cam_sprocket` di pusat noken, pintu bunker di garis engsel kusen.
- **Karakter Orang Ekspresif Kartun Detail v2.5 (Adaptif Gaya Prompt!):**
  Lihat panduan lengkap & tabel adaptasi gaya di **[character-rig-and-animation.md](./character-rig-and-animation.md)**. Jangan buat kepala bola polos atau tangan/kaki 1 balok kaku!
  - `char_torso` (pivot pinggang — baju berlapis, kerah, saku/sabuk/celemek)
  - `char_head` (pivot leher — `smooth(45)`, pipi/rahang halus, telinga L/R, hidung, rambut/poni/topi/helm berlapis, *cheek blush*)
  - **Mata kartun 4 lapisan:** `char_eye_l/r` (sclera), `char_pupil_l/r` (iris+pupil), **`char_catch_l/r` (kilau cahaya *catchlight*)**, dan **`char_lid_top_l/r`, `char_lid_bot_l/r` (kelopak mata atas & bawah)**
  - **Alis berlekuk ber-pivot:** `char_brow_l/r` (pivot tengah alis)
  - **Mulut kartun 4 state (+ gigi & lidah!):** `char_mouth_smile`, `char_mouth_frown`, `char_mouth_shock` (oval gelap + gigi atas putih + lidah), `char_mouth_talk` (buka-tutup *lip-sync*)
  - **Reaksi komik opsional:** `char_sweat_drop` (tetesan biru mengkilap di pelipis)
  - **Lengan 2 ruas:** `char_uarm_l/r` (pivot bahu) + `char_farm_l/r` (pivot siku! + telapak tangan)
  - **Kaki 2 ruas:** `char_thigh_l/r` (pivot pinggul) + `char_shin_l/r` (pivot lutut! + sepatu bersol)
  - `char_prop` (sekop, geiger counter, piring, senter — di-parent ke `char_farm_r` di Three.js)
- **Lingkungan Diorama / Tanah Cutaway:**
  - `terrain_earth` (lapisan tanah cokelat di potong rata depan `y = 0`, lengkap lubang galian/terowongan dengan `cut(...)`)
  - `terrain_grass` (lapisan rumput tipis di atas)
  - `bunker_concrete`, `bunker_arch`, `vent_pipe`, `blast_valve`, `door_leaf` (pivot di engsel!), `furniture_*`

## 5. Verifikasi GLB Sebelum Menulis `main.js`

Setelah mengekspor `assets/scene.glb` (`scene: true`), selalu jalankan inspeksi header GLB via Node:

```powershell
node -e "
const fs = require('fs');
const b = fs.readFileSync('assets/scene.glb');
const j = JSON.parse(b.slice(20, 20 + b.readUInt32LE(12)).toString('utf8'));
console.log('NODES:', j.nodes.length);
for (const n of j.nodes) console.log(n.name, 'T=', n.translation?.map(x=>+(x*1000).toFixed(1)));
"
```
Pastikan semua part terekspor, jumlah node sesuai, dan posisi `T * 1000` cocok dengan perhitungan kinematika di `main.js`. Simpan skrip lengkap Sculta ke `model/<nama>.sculta`.

## 6. Gerbang Inspeksi Close-Up Subsistem di Sculta (Anti-Placeholder v4.0)

**Jangan** langsung mengekspor `assets/scene.glb` hanya dari 1 gambar `view: "quad"` keseluruhan! Sebelum ekspor final:
1. Render **still close-up PNG per subsistem mekanis utama** (misal `out: [".../sculta_ballast.png"]`, `sculta_rudder.png`, `sculta_periscope.png`, `sculta_sonar.png`, `sculta_o2.png`, serta `sculta_char_face.png`) memakai `eval` atau `export` dengan `part="<nama>"`.
2. Buka dan periksa **semua** gambar close-up dengan `read_file`.
3. **Checklist Tolak & Perbaiki Sekarang:**
   - Apakah masih ada subsistem yang terlihat seperti 1 kotak, 1 silinder, atau 1 oval polos?
   - Apakah ketebalan dinding *cutaway* (`pipe`/`shell`), kisi-kisi (`array`), baut/bilah (`radial`), pipa/kabel (`tube`), cermin 45°, dan airfoil (`loft`/`extrude2d`) sudah terbaca tajam?
   - Apakah setiap komponen bergerak punya `pivot(...)` tepat di sumbu rotasi/engsel dan nol `FLOATING_SHELL`?
   Jika ada yang belum lolos, **perbaiki dulu di Sculta**—jauh lebih cepat daripada mengulang render video!
