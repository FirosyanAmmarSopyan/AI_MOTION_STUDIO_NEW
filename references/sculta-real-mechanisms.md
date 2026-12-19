# Panduan Rekayasa Mekanisme Nyata di Sculta MCP (v4.0 — Anti-Placeholder)

> **Aturan Emas:** Gaya visual *low-poly* atau *stylized* **TIDAK PERNAH** menjadi alasan untuk mengganti mesin nyata dengan kotak, silinder, atau oval polos! *Low-poly* hanya mengatur kerapian *shading* & jumlah segmen yang bersih—**anatomi mekanisme, siluet rekayasa, dan cara kerja internalnya tetap WAJIB autentik dan dapat dikenali dalam sekali lihat.**

---

## 1. Larangan Keras "Placeholder Primitive" (Anti-Box / Anti-Oval / Anti-Toy)

Sebelum memodelkan subsistem apa pun di Sculta, patuhi batas minimum ini:

- **DILARANG** merepresentasikan subsistem nyata hanya dengan:
  - 1 `box()` untuk tangki ballast / mesin / kemudi / konsol.
  - 1 `sphere()` lonjong polos untuk kubah sonar / radar / hidung kapal.
  - 1 `cyl()` + 1 `box()` untuk periskop / teleskop / pompa.
  - 1–2 `cyl()` polos untuk pembuat oksigen / reaktor / kompresor.
- **WAJIB** setiap subsistem mekanis utama memiliki **minimal 5–10 sub-geometri fungsional**, terdiri dari:
  1. **Cangkang/housing berdinding tebal** (`pipe`, `revolve`, atau `shell`) yang siap dibelah **cutaway `_back` / `_front`**.
  2. **Komponen aktif/bergerak ber-pivot** (katup, bilah airfoil, piston aktuator, cermin 45°, rotor kipas, roda gigi, batang kendali).
  3. **Detail rekayasa pengikat** (flensa ber-baut via `radial`, kisi-kisi via `array`, rusuk penguat, penyangga *truss*).
  4. **Jalur aliran nyata** (pipa bertekanan, koil penukar panas, atau bundel kabel memakai `tube()` / `arc_tube()`).
  5. **Elemen optik/sensor/pembacaan** (kaca `transmission`, lensa cekung/cembung, manometer tekanan, roda katup, atau indikator warna).

---

## 2. Pustaka Primitif Parametrik Sculta-Pipe (Sintaks Valid `sculta-3d`)

Manfaatkan seluruh kekuatan parametrik Sculta (Z-up, `units("mm")`, `strict: true`):

| Primitif / Op | Sintaks Valid Sculta-Pipe | Fungsi Rekayasa Nyata |
|---|---|---|
| **`revolve`** | `revolve([(r,z),...], segs=24)` | Lambung melengkung, kubah radome sonar, botol udara bertekanan, nozzle, kerucut *fairing* baling-baling. |
| **`extrude2d`** | `extrude2d([(x,y),...], z0, z1, holes=)` | Profil **NACA airfoil** kemudi/sirip, sekat lambung berlubang, braket struktural, rangka flensa. |
| **`loft`** | `loft([(z,[(x,y),...]),...], t=0)` | Sirip/sayap meruncing (akar tebal → ujung tipis), menara *fairwater*/sail hidrodinamis, ducting transisi. |
| **`pipe` & `shell`** | `pipe(ro, ri, h)` / `shell(t, open_top=true)` | Bejana berketebalan dinding asli—wajib agar penampang *cutaway* tidak terlihat seperti kertas tipis! |
| **`gear`** | `gear(z, m=, h=, bore=)` | Roda gigi involut nyata untuk *reduction gearbox*, mekanisme kemudi, atau *hoist* periskop. |
| **`tube` & `arc_tube`** | `tube([(x,y,z),...], r=)` / `arc_tube(center=, rx=, rz=, start=, end=, r=)` | Pipa manifold udara bertekanan, jalur hidraulik, koil penukar panas uap, bundel kabel sensor. |
| **`radial` & `array`** | `radial(n, r=, axis=z)` / `array(n, step)` | Kisi banjir (*flood louvers*), bilah turbin/baling-baling, cincin hidrofon sonar, baut flensa, plat anoda-katoda, sel baterai, batang bahan bakar. |
| **`thread`** | `thread(r0, r1, pitch, turns)` | Batang ulir katup (*lead screw*), aktuator mekanik, pegas/kumparan. |
| **`bevel`** | `bevel(edges, w, segs=1)` *(wajib SEBELUM `move()`)* | *Chamfer* tepi mesin agar menangkap *specular highlight* dari HDRI & garis *rim light*. |
| **`mat`** | `mat("nama", color=(r,g,b), metallic=, roughness=, alpha=, emissive=, transmission=)` | Membedakan logam mesin, tembaga, karet *matte*, dan kaca optik/tabung elektrolisis (`transmission=0.85`). |

### Tips Teknis Sesi & Verifikasi Sculta
- **Reset sesi bersih sebelum proyek baru:** panggil `call_mcp_tool(ServerName="sculta", ToolName="tx", Arguments={"action": "reset"})` agar part lama benar-benar hilang.
- **Cek ruang bebas & penampang:** gunakan `clearance(a, b)` untuk memastikan part tidak saling menembus dan `section(part, z)` untuk memeriksa ketebalan dinding *cutaway*.
- **Urutan transformasi:** selalu lakukan `rot(...)` dan `bevel(...)` **sebelum** `move(x, y, z)`. Gunakan `#` untuk komentar (`//` adalah pembagian bulat). Hindari `hull()`, blok `def f():` multi-baris, atau *slice* `xs[1:]`.
- **Nol `FLOATING_SHELL`:** hubungkan semua komponen dalam 1 part dengan braket/poros nyata, atau pisahkan menjadi nama part berbeda.

---

## 3. Enam Blueprint Arketipe Mekanisme Nyata

Gunakan resep di bawah ini (skalakan ukurannya sesuai proyek) agar setiap subsistem langsung dikenali sebagai mesin sungguhan, lengkap dengan animasi Three.js-nya.

### A. Tangki Fluida & Ballast Tank
- **Ciri Nyata Wajib:** Cangkang luar berongga berdinding tebal (*cutaway* depan–belakang), **kisi-kisi banjir (*flood louvers*)** di dasar, **katup ventilasi (*vent valve*)** di puncak yang bisa membuka-menutup, **botol udara bertekanan tinggi (`revolve`)** + **manifold pipa `tube()`** + **roda katup (`torus` + `radial`)**, serta **permukaan air internal** yang benar-benar naik-turun.
- **Resep Sculta-Pipe:**
  ```python
  # Cangkang tangki berongga (dipotong _front_mask di sisi y < 0)
  _bt_outer = revolve([(0,0),(260,0),(280,120),(280,520),(260,640),(0,640)], segs=20)
  _bt_inner = revolve([(0,22),(242,22),(258,120),(258,520),(242,618),(0,618)], segs=20)
  _bt_shell = _bt_outer | cut(_bt_inner) | cut(box(320, 40, 120, at=(0,0,10)))
  _bt_mask  = box(600, 320, 700, at=(0, -162, 320))
  ballast_back  = _bt_shell | cut(_bt_mask) | mat("bt_steel", color=(0.28,0.34,0.40), metallic=0.72, roughness=0.42)
  ballast_front = _bt_shell | intersect(_bt_mask) | mat("bt_front", color=(0.30,0.36,0.42), metallic=0.72, roughness=0.42)

  # Kisi banjir bawah (array)
  ballast_louvers = box(26, 22, 6, at=(-120, 0, 10)) | array(7, (40, 0, 0)) | mat("louver", color=(0.18,0.22,0.26), metallic=0.8)

  # Katup ventilasi puncak (ber-pivot agar bisa terangkat!)
  vent_stem_disc = (cyl(42, 12, segs=18, z0=640) | add(cyl(12, 95, segs=12, z0=646))
    | add(cyl(26, 22, segs=14, z0=730)) | pivot((0,0,640)) | mat("vent_red", color=(0.86,0.24,0.20), metallic=0.35, roughness=0.4))

  # Botol udara bertekanan tinggi + manifold + roda katup
  _air_bot = revolve([(0,0),(38,0),(46,45),(46,240),(32,275),(0,275)], segs=16) | move(195, 70, 260)
  hp_air_bottles = _air_bot | array(2, (0, 96, 0)) | mat("hp_yellow", color=(0.92,0.72,0.18), metallic=0.45, roughness=0.35)
  hp_manifold = tube([(195,70,535),(195,70,585),(80,70,585),(0,40,585),(0,0,540)], r=11) | mat("pipe_copper", color=(0.80,0.46,0.24), metallic=0.88, roughness=0.28)
  _spoke = cyl(4, 34, segs=8, axis=x) | radial(4, r=0, axis=y)
  hp_valve_wheel = torus(32, 6, segs=16, rings=8) | rot(90,0,0) | add(_spoke) | move(80, 48, 585) | mat("valve_wheel", color=(0.90,0.22,0.18), roughness=0.4)
  ```
- **Animasi Three.js Wajib:** Buat mesh `water_level` biru semi-transparan di dalam rongga `ballast_back` (dipotong sesuai bentuk silinder). Saat menyelam: `vent_stem_disc` terangkat + gelembung udara keluar atas + air masuk lewat kisi bawah + `water_level` naik. Saat muncul: air turun tertekan semburan gelembung udara bertekanan tinggi dari `hp_manifold`!

### B. Kemudi & Permukaan Kendali (Rudder / Hydroplane / Wing)
- **Ciri Nyata Wajib:** Profil **NACA / teardrop airfoil** (depan membulat, belakang meruncing via `extrude2d`/`loft`), **poros torsi (*rudder stock*)** di ~28% *chord* depan, **aktuator hidraulik** (silinder + batang piston + *tiller arm*), dan **konsol kemudi di dalam kabin** (roda kemudi/*yoke* + tuas + indikator sudut).
- **Resep Sculta-Pipe:**
  ```python
  # Profil teardrop NACA simetris (diputar & di-loft meruncing dari akar ke ujung)
  _af_root = [(90,0),(65,24),(15,32),(-65,22),(-170,6),(-170,-6),(-65,-22),(15,-32),(65,-24)]
  _af_tip  = [(62,0),(44,16),(10,20),(-45,14),(-118,4),(-118,-4),(-45,-14),(10,-20),(44,-16)]
  rudder_blade = (loft([(0, _af_root), (290, _af_tip)])
    | add(cyl(18, 180, segs=16, z0=275))  # poros torsi naik ke ruang kemudi
    | pivot((0, 0, 290))
    | mat("rudder_paint", color=(0.24,0.28,0.34), metallic=0.6, roughness=0.48))

  # Tiller arm + aktuator hidraulik (kiri/kanan di dalam cutaway buritan)
  tiller_arm = box(24, 150, 20, at=(0, 65, 420)) | add(cyl(24, 28, z0=406)) | pivot((0, 0, 420)) | mat("tiller_orange", color=(0.95,0.44,0.18), metallic=0.65, roughness=0.32)
  hyd_cyl = cyl(24, 175, segs=16, axis=x) | move(-150, 125, 420) | mat("hyd_blue", color=(0.20,0.48,0.78), metallic=0.72, roughness=0.32)
  hyd_rod = cyl(11, 145, segs=12, axis=x) | move(-45, 125, 420) | pivot((-45, 125, 420)) | mat("chrome", color=(0.88,0.90,0.92), metallic=0.96, roughness=0.14)
  ```
- **Animasi Three.js Wajib:** Satu variabel sudut `helmAngle(t)` menggerakkan secara sinkron 1:1: **(1)** putaran roda kemudi kru → **(2)** langkah dorong-tarik `hyd_rod` → **(3)** ayunan `tiller_arm` + `rudder_blade` → **(4)** lengkungan *streamlines* air di belakang sirip → **(5)** sudut belok/selam seluruh kapal!

### C. Sistem Optik (Periskop / Kamera / Teleskop)
- **Ciri Nyata Wajib:** **Tiang teleskopik bertingkat** dengan flensa segel & *hoist rail*, kepala optik ber-*chamfer* dengan **tudung lensa**, **lensa kaca objektif (`transmission=0.88`)**, **jendela cutaway tabung menampakkan 2 cermin miring 45° (`metallic=1, roughness=0.03`)**, serta **okuler ganda + 2 gagang putar lipat** di ruang kendali.
- **Resep Sculta-Pipe:**
  ```python
  # Tabung luar cutaway + tiang dalam
  _peri_tube = pipe(34, 26, 620)
  _peri_cut  = box(90, 50, 560, at=(0, -32, 310))
  periscope_mast = (_peri_tube | cut(_peri_cut)
    | add(pipe(46, 33, 28) | move(0,0,180))   # collar penyegel dek
    | add(pipe(44, 33, 24) | move(0,0,460))
    | pivot((0,0,0)) | mat("peri_steel", color=(0.70,0.74,0.78), metallic=0.88, roughness=0.26))

  # Kepala optik + tudung + lensa kaca objektif
  peri_head = (box(86, 76, 86, at=(18,0,650)) | bevel("sharp", 6, segs=1)
    | cut(box(52, 58, 60, at=(28, -14, 650)))
    | add(pipe(26, 20, 32) | rot(0,90,0) | move(62, 0, 650))
    | pivot((0,0,0)) | mat("peri_head", color=(0.30,0.34,0.40), metallic=0.8, roughness=0.35))
  peri_lens = cyl(20, 10, segs=20, axis=x) | move(74, 0, 650) | mat("lens_glass", color=(0.55,0.88,1.0), transmission=0.88, roughness=0.06, alpha=0.85)

  # DUA CERMIN 45° di puncak & dasar (ikon utama cara kerja periskop!)
  peri_mirror_top = box(54, 42, 5) | rot(0, 45, 0) | move(0, 0, 650) | mat("mirror_top", color=(0.94,0.97,1.0), metallic=1.0, roughness=0.03)
  peri_mirror_bot = box(54, 42, 5) | rot(0, 45, 0) | move(0, 0, 52)  | mat("mirror_bot", color=(0.94,0.97,1.0), metallic=1.0, roughness=0.03)

  # Okuler & 2 gagang lipat operator
  peri_eyepiece = (box(66, 62, 56, at=(-22, 0, 52)) | bevel("sharp", 4)
    | add(pipe(12, 8, 22) | rot(0,90,0) | move(-62, -14, 52))
    | add(pipe(12, 8, 22) | rot(0,90,0) | move(-62,  14, 52))
    | add(cyl(9, 110, segs=12, axis=y) | move(-44, 0, 26))
    | add(cyl(11, 56, segs=12) | move(-44, -62, 26))
    | add(cyl(11, 56, segs=12) | move(-44,  62, 26))
    | mat("peri_grip", color=(0.18,0.20,0.22), roughness=0.68))
  ```
- **Animasi Three.js Wajib:** Naik-turun teleskopik + rotasi 360° mengikuti kepala kru + **sinar optik Z-path bercahaya** (horizontal masuk lensa → pantul 45° di `peri_mirror_top` → turun vertikal di tengah poros cutaway → pantul 45° di `peri_mirror_bot` → masuk ke okuler mata kru!).

### D. Kubah Sensor & Gelombang (Sonar Dome / Radar)
- **Ciri Nyata Wajib:** **JANGAN** hanya membuat bola/oval polos! Bangun **radome akustik cutaway (`revolve` + `cut` jendela depan)** yang mengungkap isi aslinya: **bola susunan transduser hidrofon (*geodesic transducer sphere*)** bertabur puluhan modul transduser (`radial` di beberapa lintang), **rangka penyangga (*mounting truss*)**, **sekat peredam (*acoustic baffle*)**, dan **bundel kabel `tube()`** menuju ruang sonar.
- **Resep Sculta-Pipe:**
  ```python
  # Radome luar berongga + potongan jendela cutaway di sisi y < 0
  _dome_o = revolve([(0,0),(160,12),(245,95),(275,210),(240,315),(145,380),(0,400)], segs=24) | rot(0,-90,0)
  _dome_i = revolve([(0,14),(148,26),(230,102),(258,210),(225,304),(135,366),(0,384)], segs=24) | rot(0,-90,0)
  _dome_mask = box(440, 290, 600, at=(-220, -148, 0))
  sonar_radome_back  = _dome_o | cut(_dome_i) | cut(_dome_mask) | mat("radome_rubber", color=(0.18,0.20,0.24), roughness=0.72)
  sonar_radome_front = _dome_o | cut(_dome_i) | intersect(_dome_mask) | mat("radome_glass", color=(0.32,0.52,0.62), alpha=0.35, transmission=0.65, roughness=0.18)

  # Inti bola transduser + cincin hidrofon berlapis lintang (ikon utama sonar nyata!)
  _node = box(26, 26, 18) | bevel("sharp", 3)
  _ring_eq = _node | move(112, 0, 0) | radial(14, r=0, axis=z)
  _ring_up = _node | rot(0, -32, 0) | move(95, 0, 58) | radial(10, r=0, axis=z)
  _ring_dn = _node | rot(0,  32, 0) | move(95, 0, -58) | radial(10, r=0, axis=z)
  sonar_sphere = sphere(106, segs=20, rings=14) | move(-185, 0, 0) | mat("sonar_core", color=(0.24,0.28,0.34), metallic=0.82, roughness=0.32)
  sonar_transducers = (_ring_eq | add(_ring_up) | add(_ring_dn)) | move(-185, 0, 0) | mat("transducer_gold", color=(0.94,0.70,0.22), metallic=0.90, roughness=0.22)

  # Mounting truss + acoustic baffle + kabel belakang
  sonar_baffle = pipe(210, 46, 24) | rot(0,90,0) | move(-40, 0, 0) | mat("baffle", color=(0.32,0.36,0.40), metallic=0.7, roughness=0.45)
  sonar_cables = (tube([(-95,38,24),(-18,38,34),(45,42,40)], r=9)
    | add(tube([(-95,-38,-24),(-18,-38,-34),(45,-42,-40)], r=9))
    | mat("cable_cyan", color=(0.18,0.68,0.82), roughness=0.5))
  ```
- **Animasi Three.js Wajib:** Elemen `sonar_transducers` berpendar berurutan (*emissive* cyan-amber) → memancarkan **cincin gelombang *ping* 3D ekspansi** ke arah depan → saat menyentuh target/tebing, muncul **gelombang *echo* balik** warna berbeda menuju bola transduser → grafik *blip* menyala di layar sonar!

### E. Sistem Kimia & Penunjang Hidup (Pembuat Oksigen Elektrolisis + CO2 Scrubber)
- **Ciri Nyata Wajib:** **Tabung sel elektrolisis berkaca cutaway** (`pipe` transparan + tutup flensa ber-baut), **plat anoda & katoda bergantian (`array`)** dengan *busbar* tembaga, **pipa masuk air** + **2 pipa keluaran terpisah** (O2 biru-cyan masuk kabin, H2 kuning-oranye dibuang keluar), **manometer tekanan** (dial bulat + jarum), ditambah **CO2 Scrubber** berisi lapisan butiran penyaring + **kipas *blower* `radial` berputar**.
- **Resep Sculta-Pipe:**
  ```python
  # Sel elektrolisis (flensa atas-bawah + kaca cutaway + plat anoda/katoda bergantian)
  o2_base = cyl(78, 22, segs=20, z0=0) | add(cyl(78, 22, segs=20, z0=210)) | mat("o2_flange", color=(0.30,0.36,0.42), metallic=0.82, roughness=0.35)
  o2_glass = pipe(68, 60, 188) | move(0,0,22) | mat("o2_glass", color=(0.72,0.92,1.0), transmission=0.82, alpha=0.55, roughness=0.08)
  o2_plates_an = box(4, 72, 138, at=(-28, 0, 116)) | array(3, (28, 0, 0)) | mat("anode_red", color=(0.86,0.34,0.22), metallic=0.9, roughness=0.25)
  o2_plates_ca = box(4, 72, 138, at=(-14, 0, 116)) | array(2, (28, 0, 0)) | mat("cathode_blue", color=(0.24,0.62,0.92), metallic=0.9, roughness=0.25)
  o2_pipes = (tube([(-28,0,232),(-28,0,285),(-95,0,285)], r=10)   # O2 ke kabin
    | add(tube([(28,0,232),(28,0,295),(110,0,295)], r=9))         # H2 keluar
    | mat("o2_pipe", color=(0.22,0.74,0.90), metallic=0.65, roughness=0.3))
  o2_gauge = (cyl(26, 12, segs=18, axis=y) | move(0, -76, 195) | mat("gauge_body", color=(0.88,0.88,0.84), roughness=0.4))

  # CO2 Scrubber dengan kipas blower radial
  scrubber_body = pipe(54, 46, 165) | cut(box(120, 60, 120, at=(0,-36,84))) | move(165, 0, 0) | mat("scrub_green", color=(0.30,0.58,0.44), roughness=0.55)
  scrubber_granules = cyl(44, 96, segs=16, z0=22) | move(165, 0, 0) | mat("soda_lime", color=(0.82,0.78,0.62), roughness=0.92)
  scrubber_fan = (box(36, 10, 4, at=(22,0,0)) | rot(28,0,0) | radial(6, r=0, axis=z)
    | add(cyl(12, 16, segs=12, z0=-8)) | move(165, 0, 152) | pivot((165,0,152)) | mat("fan_metal", color=(0.80,0.84,0.88), metallic=0.88, roughness=0.25))
  ```
- **Animasi Three.js Wajib:** Di dalam `o2_glass`, **gelembung O2 cyan** naik dari `o2_plates_an` masuk pipa kabin sementara **gelembung H2** keluar lewat pipa buang; **jarum manometer** bergetar di zona aman; `scrubber_fan` berputar menyedot partikel CO2 abu-abu ke lapisan `soda_lime`!

### F. Sistem Tenaga & Penggerak (Reaktor / Mesin / Turbin / Propulsi)
- **Ciri Nyata Wajib:** Bejana tekanan cutaway berisi **bundel batang bahan bakar (`array`/`radial`) + batang kendali naik-turun**, **loop pipa primer `tube()`**, **koil penukar panas (`arc_tube`/`tube`)**, **turbin multi-tahap berbilah (`radial`)**, **gearbox reduksi (`gear()` berpasangan)**, **poros penggerak**, dan **baling-baling 5–7 bilah berprofil airfoil (`radial`) + *hub* kerucut + *shroud***.
- **Prinsip Utama:** Jangan buat "kotak mesin" bertuliskan REAKTOR! Perlihatkan alur energi fisik nyata: **panas inti → loop primer merah-oranye → uap koil putih-cyan → putaran bilah turbin → reduksi pasangan `gear()` sesuai rasio gigi → poros → putaran baling-baling mendorong aliran air ke belakang!**

---

## 4. Standar Dual Cutaway & Exploded Teardown

Untuk setiap objek utama (kapal selam, mesin, gedung teknis, pesawat, pompa, robot):
1. **Live Cutaway (Selama Penjelasan Cara Kerja):** Cangkang luar `_front` melayang terbuka / menjadi semi-transparan di sisi kamera (`y < 0` di Sculta = `+Z` di Three.js), sementara mekanisme internal **tetap aktif bekerja di tempatnya**.
2. **Exploded Teardown / Assembly Reveal (Saat Membahas Arsitektur Menyeluruh):** Gunakan 1–2 shot khusus di mana seluruh subsistem bergeser keluar sepanjang sumbu rakitan nyata (*X*, *Y*, atau *Z*) dengan garis bantu putus-putus & indeks label 2-digit (`01`, `02`, ...), lalu **menutup rapat kembali** menjadi satu mesin utuh di penutup!

---

## 5. Gerbang Inspeksi Close-Up per Subsistem (WAJIB!)

- **Di Tahap 3 (Sculta):** Sebelum mengekspor `assets/scene.glb`, render still `out: [".../sculta_<subsistem>.png"]` untuk **setiap subsistem utama** (bukan hanya `quad` keseluruhan dan wajah karakter!) dan periksa dengan `read_file`.
- **Di Tahap 5 (Three.js):** Render still close-up **setiap subsistem saat mekanisme aktif bekerja di dalam cutaway** (air naik/turun, katup terbuka, cermin memantulkan sinar, bola sonar berdenyut, gelembung O2 mengalir, roda gigi menyatu).
- **Kriteria Tolak (Wajib Perbaiki!):** Jika ada 1 pun subsistem utama yang masih terlihat seperti kotak/silinder/oval polos atau cara kerja internalnya tertutup/tak terlihat, **STOP — model ulang di Sculta** sebelum melanjutkan ke render video penuh!
