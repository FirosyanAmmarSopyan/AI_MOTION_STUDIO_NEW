// timeline.js — Single source of truth (calibrated strictly to out/voice/dur.json)
export const W = 1080, H = 1920, FPS = 24, BPM = 112;
export const DUR = 103.00;

export const VO = [
  { id: 'v01', t0: 2.40,  t1: 6.33,  text: 'Waktu kecil, kamu pasti pernah coba bikin terowongan di gundukan pasir pakai sekop mainan!' },
  { id: 'v02', t0: 7.05,  t1: 11.02, text: 'Tapi pas lubang makin dalam, pasir kering langsung ambrol karena butirannya longgar tanpa daya ikat!' },
  { id: 'v03', t0: 11.74, t1: 20.26, text: 'Makanya disiram sedikit air biar butirannya saling menempel. Berhasil tembus! Eh, tapi ditekan sedikit atau mulai kering, atapnya tetap runtuh.' },
  { id: 'v04', t0: 20.98, t1: 27.33, text: 'Supaya kuat menahan berat tanah, kamu pasang penyangga lengkung kayu. Bentuk lengkung mengalirkan beban dari atas ke samping pondasi!' },
  { id: 'v05', t0: 28.05, t1: 34.83, text: 'Nah, gimana kalau terowongan jalan raya modern harus menembus gunung batu padat berkilo-kilometer? Sekop dan beliung jelas nggak bakal sanggup!' },
  { id: 'v06', t0: 35.98, t1: 40.81, text: 'Makanya insinyur pakai mesin bor terowongan raksasa, dengan kepala pemutar penuh roda pemotong baja super keras!' },
  { id: 'v07', t0: 41.53, t1: 47.64, text: 'Saat kepala bor berputar, 8 silinder hidraulik di belakang mendorong maju beribu-ribu ton, menggerus batu keras jadi serpihan kecil.' },
  { id: 'v08', t0: 48.36, t1: 53.73, text: 'Biar puing galian nggak menyumbat di depan, serpihan batu ditarik konveyor ulir berputar lalu diangkut keluar pakai sabuk berjalan!' },
  { id: 'v09', t0: 54.45, t1: 61.45, text: 'Di belakang bor, dinding batu bisa longsor kapan saja. Jadi lengan robot langsung memasang segmen beton pracetak sampai mengunci jadi cincin kuat!' },
  { id: 'v10', t0: 62.17, t1: 68.63, text: 'Tapi di dalam gunung sering ada air tanah bertekanan. Makanya dinding dilapisi membran kedap air dan pipa drainase di bawah jalan!' },
  { id: 'v11', t0: 69.35, t1: 75.93, text: 'Terus, gimana sama asap knalpot ribuan mobil biar nggak pengap? Di langit-langit dipasang kipas jet raksasa yang mendorong udara segar keluar!' },
  { id: 'v12', t0: 76.65, t1: 83.47, text: 'Terakhir, dek jalan diaspal rapi, lampu otomatis menyala, lengkap dengan sensor api dan pintu jalur evakuasi darurat di sisi dinding.' },
  { id: 'v13', t0: 84.62, t1: 92.95, text: 'Dari gundukan pasir yang gampang ambrol, kombinasi lengkungan, bor raksasa, cincin beton, dan kipas jet bikin terowongan jalan raya di berbagai negara aman dilewati tiap hari!' },
  { id: 'v14', t0: 93.67, t1: 98.62, text: 'Keren banget, kan? Jangan lupa follow dan cek konten seru lainnya di channel ini, ya!' },
];

// Two mandatory near-silence dips right before major reveals
export const SILENCES = [
  { t0: 35.10, t1: 35.85 }, // before TBM reveal
  { t0: 83.75, t1: 84.50 }, // before highway finale reveal
];

// Stage phase windows (scene visibility)
export const T = {
  sandStart:   0.00,
  sandCollapse: 8.15,
  sandWet:     11.70,
  sandCrush:   17.85,
  archStart:   20.65,
  mtnIntro:    27.80,
  tbmReveal:   35.85,
  tbmThrust:   41.20,
  tbmMuck:     48.05,
  ringStart:   54.15,
  waterStart:  61.85,
  fanStart:    69.05,
  safetyStart: 76.35,
  finaleStart: 84.45,
  endCard:     93.50,
};

// Stage badges (short <= 24 chars, hold >= 4.5 s to pass readcheck easily!)
export const STAGE_LABELS = [
  { id: 'st1', t0: 7.10,  t1: 11.40, idx: '01', text: 'PASIR KERING AMBROL',     col: '#ef4444' },
  { id: 'st2', t0: 12.00, t1: 16.90, idx: '02', text: 'AIR SEBAGAI PENGIKAT',    col: '#0ea5e9' },
  { id: 'st3', t0: 21.15, t1: 26.80, idx: '03', text: 'PENYANGGA LENGKUNG',      col: '#f59e0b' },
  { id: 'st4', t0: 36.15, t1: 40.95, idx: '04', text: 'MESIN BOR TEROWONGAN',    col: '#f97316' },
  { id: 'st5', t0: 41.75, t1: 47.40, idx: '05', text: '8 SILINDER HIDRAULIK',    col: '#ef4444' },
  { id: 'st6', t0: 48.55, t1: 53.55, idx: '06', text: 'KONVEYOR ULIR & SABUK',   col: '#eab308' },
  { id: 'st7', t0: 54.65, t1: 61.15, idx: '07', text: 'CINCIN BETON PRACETAK',   col: '#22c55e' },
  { id: 'st8', t0: 62.35, t1: 68.40, idx: '08', text: 'MEMBRAN & DRAINASE',      col: '#06b6d4' },
  { id: 'st9', t0: 69.55, t1: 75.70, idx: '09', text: 'VENTILASI KIPAS JET',     col: '#38bdf8' },
  { id: 'st10', t0: 76.85, t1: 83.20, idx: '10', text: 'JALAN & EVAKUASI',       col: '#10b981' },
];

// Multi-shot camera grammar (34 shots, avg ~3.03 s/shot, framed for 9:16 vertical!)
// Coords in Three.js mm: X = Sculta.X, Y = Sculta.Z (up), Z = -Sculta.Y (towards camera)
// Keep hero subject around screen Y = 30..65% so bottom captions (Y = 76..92%) never overlap!
export const SHOTS = [
  // Intro + Sand Digging (v01: 0..6.9)
  { t0: 0.00,  t1: 3.10,  p0: [-240, 520, 2120], p1: [-120, 450, 1860], l0: [-80, 175, 40],  l1: [-60, 175, 40],  fov: 40, faceFill: 0.3 },
  { t0: 3.10,  t1: 6.95,  p0: [420, 340, 1360],  p1: [260, 310, 1180],  l0: [-100, 140, 80], l1: [-140, 145, 80], fov: 38, faceFill: 0.5 },

  // Sand Dry Collapse (v02: 6.95..11.5)
  { t0: 6.95,  t1: 8.65,  p0: [-80, 330, 1180],  p1: [-20, 310, 1080],  l0: [0, 165, 20],    l1: [0, 145, 20],    fov: 38, faceFill: 0.4 },
  { t0: 8.65,  t1: 10.20, p0: [-260, 420, 860],  p1: [-240, 410, 790],  l0: [-320, 375, 190],l1: [-320, 375, 190],fov: 36, faceFill: 1.1 }, // FACE CLOSE-UP SHOCK!
  { t0: 10.20, t1: 11.65, p0: [380, 420, 1280],  p1: [280, 360, 1160],  l0: [-40, 150, 20],  l1: [-20, 140, 20],  fov: 38, faceFill: 0.4 },

  // Wet Sand Solution -> Still Fragile (v03: 11.65..20.7)
  { t0: 11.65, t1: 14.80, p0: [-360, 460, 1520], p1: [-260, 410, 1380], l0: [-140, 190, 60], l1: [-90, 185, 40],  fov: 39, faceFill: 0.6 },
  { t0: 14.80, t1: 17.65, p0: [200, 310, 1240],  p1: [60, 275, 1080],   l0: [-40, 175, 40],  l1: [-10, 175, 20],  fov: 38, faceFill: 0.5 },
  { t0: 17.65, t1: 19.25, p0: [10, 460, 1220],   p1: [0, 360, 1080],    l0: [0, 180, 0],     l1: [0, 130, 0],     fov: 38, faceFill: 0.4 },
  { t0: 19.25, t1: 20.80, p0: [-255, 420, 840],  p1: [-240, 410, 780],  l0: [-320, 375, 190],l1: [-320, 375, 190],fov: 36, faceFill: 1.0 }, // FACE CLOSE-UP WORRIED!

  // Timber Arch Support & Force Arrows (v04: 20.80..27.8)
  { t0: 20.80, t1: 24.10, p0: [620, 390, 1620],  p1: [260, 350, 1460],  l0: [0, 180, 0],     l1: [0, 190, 0],     fov: 40, faceFill: 0.4 },
  { t0: 24.10, t1: 27.85, p0: [-260, 380, 1440], p1: [160, 340, 1380],  l0: [0, 210, 0],     l1: [0, 210, 0],     fov: 39, faceFill: 0.4 },

  // Big Mountain Challenge & Pickaxe Fail (v05: 27.85..35.85)
  { t0: 27.85, t1: 31.40, p0: [680, 620, 2650],  p1: [420, 560, 2320],  l0: [0, 380, 0],     l1: [0, 360, 0],     fov: 42, faceFill: 0.3 },
  { t0: 31.40, t1: 34.05, p0: [780, 360, 1280],  p1: [640, 320, 1120],  l0: [420, 240, 160], l1: [390, 220, 140], fov: 38, faceFill: 0.7 },
  { t0: 34.05, t1: 35.85, p0: [690, 425, 860],   p1: [670, 415, 790],   l0: [540, 375, 210], l1: [540, 375, 210], fov: 36, faceFill: 1.1 }, // FACE CLOSE-UP TIRED/CURIOUS!

  // TBM Hero Reveal (v06: 35.85..41.35)
  { t0: 35.85, t1: 38.45, p0: [820, 460, 1840],  p1: [540, 390, 1520],  l0: [0, 240, 0],     l1: [60, 245, 0],    fov: 40, faceFill: 0.4 },
  { t0: 38.45, t1: 41.35, p0: [760, 340, 820],   p1: [620, 300, 720],   l0: [240, 265, 0],   l1: [260, 265, 0],   fov: 38, faceFill: 0.3 }, // TBM CUTTERHEAD CLOSE-UP!

  // TBM Thrust Jacks (v07: 41.35..48.15)
  { t0: 41.35, t1: 44.80, p0: [-80, 340, 1260],  p1: [-20, 300, 1140],  l0: [-30, 240, 0],   l1: [20, 245, 0],    fov: 38, faceFill: 0.3 },
  { t0: 44.80, t1: 48.15, p0: [260, 460, 1080],  p1: [180, 380, 960],   l0: [40, 260, 0],    l1: [80, 260, 0],    fov: 38, faceFill: 0.3 },

  // Screw Auger & Belt Conveyor (v08: 48.15..54.25)
  { t0: 48.15, t1: 51.20, p0: [80, 230, 840],    p1: [-40, 220, 790],   l0: [35, 165, 0],    l1: [-20, 175, 0],   fov: 36, faceFill: 0.2 }, // SCREW AUGER CLOSE-UP!
  { t0: 51.20, t1: 54.25, p0: [-660, 380, 1120], p1: [-380, 330, 980],  l0: [-320, 210, 0],  l1: [-220, 210, 0],  fov: 38, faceFill: 0.3 }, // CONVEYOR CLOSE-UP!

  // Precast Concrete Ring & Erector Arm + Keystone (v09: 54.25..61.95)
  { t0: 54.25, t1: 57.90, p0: [-480, 460, 1520], p1: [-340, 400, 1380], l0: [-120, 265, 0],  l1: [-80, 275, 0],   fov: 39, faceFill: 0.3 },
  { t0: 57.90, t1: 61.95, p0: [180, 480, 1340],  p1: [0, 520, 1220],    l0: [0, 320, 0],     l1: [0, 360, 0],     fov: 38, faceFill: 0.3 }, // KEYSTONE LOCK CLOSE-UP!

  // Waterproofing Membrane & Drainage Pipes (v10: 61.95..69.15)
  { t0: 61.95, t1: 65.50, p0: [-380, 490, 1420], p1: [-140, 440, 1280], l0: [0, 285, 0],     l1: [0, 270, 0],     fov: 39, faceFill: 0.3 },
  { t0: 65.50, t1: 69.15, p0: [260, 220, 1140],  p1: [100, 195, 1040],  l0: [0, 130, 0],     l1: [0, 120, 0],     fov: 38, faceFill: 0.2 }, // DRAIN PIPE CLOSE-UP!

  // Jet Fan Ventilation & Smoke Clearing (v11: 69.15..76.45)
  { t0: 69.15, t1: 72.10, p0: [280, 390, 1340],  p1: [120, 420, 1180],  l0: [0, 330, 0],     l1: [0, 390, 0],     fov: 39, faceFill: 0.3 },
  { t0: 72.10, t1: 76.45, p0: [-200, 455, 860],  p1: [150, 440, 820],   l0: [0, 415, 0],     l1: [0, 415, 0],     fov: 38, faceFill: 0.3 }, // JET FAN ROTOR CLOSE-UP!

  // Highway Deck, Lighting & Emergency Door (v12: 76.45..84.50)
  { t0: 76.45, t1: 79.90, p0: [-520, 280, 1320], p1: [-120, 260, 1180], l0: [0, 190, 0],     l1: [0, 210, 0],     fov: 39, faceFill: 0.3 },
  { t0: 79.90, t1: 82.65, p0: [120, 260, 880],   p1: [40, 240, 780],    l0: [0, 195, -210],  l1: [0, 195, -210],  fov: 38, faceFill: 0.3 }, // EVAC DOOR CLOSE-UP!
  { t0: 82.65, t1: 84.50, p0: [-265, 420, 840],  p1: [-245, 410, 770],  l0: [-320, 375, 190],l1: [-320, 375, 190],fov: 36, faceFill: 1.1 }, // FACE CLOSE-UP PROUD!

  // Grand Highway Portal Finale — DRAMATIC 3/4 FRONT VIEW! (v13: 84.50..93.50)
  { t0: 84.50, t1: 88.80, p0: [1880, 560, 820],  p1: [1640, 510, 680],  l0: [440, 260, 40],  l1: [460, 260, 40],  fov: 42, faceFill: 0.5 },
  { t0: 88.80, t1: 93.50, p0: [1760, 620, 1080], p1: [1580, 540, 920],  l0: [380, 290, 60],  l1: [420, 280, 60],  fov: 42, faceFill: 0.5 },

  // Clean Outro & CTA (v14: 93.50..103.00)
  { t0: 93.50, t1: 97.40, p0: [890, 420, 880],   p1: [840, 405, 790],   l0: [665, 375, 355], l1: [665, 375, 355], fov: 36, faceFill: 1.1 }, // FACE CLOSE-UP SMILE!
  { t0: 97.40, t1: 103.00,p0: [1680, 580, 1060], p1: [1920, 720, 1340], l0: [360, 290, 40],  l1: [280, 320, 40],  fov: 42, faceFill: 0.4 },
];
