# Catatan Teknis & Fakta Adegan — Andong Pocong

- Seluruh adegan, proporsi karakter, andong, kuda, lentera, lonceng, dan gerbang pemakaman merupakan visualisasi artistik cerita folklor Jawa (model ilustrasi 3D parametrik).
- Sistem unit pemodelan Sculta: `mm` (`strict: true`, manifold `WT=ok NM=0 B=0`), diekspor ke `assets/scene.glb` (glTF Y-up meter, dikali `1000` di Three.js).
- Roda belakang andong memiliki 12 jari-jari kayu dengan pelek besi berkarat; rotasi roda disinkronkan secara deterministik dengan animasi pelepasan simpul ikatan kain kafan pocong (`1 putaran = 1 simpul terlepas`).
- Tidak ada teks atribusi alat perancangan (*Sculta*, *Lemo*, *Three.js*, atau *"Model Ilustrasi 3D"*) yang ditampilkan di layar atau narasi.
