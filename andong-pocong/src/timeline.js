import { seg, ss } from '/core/lib.js';

export const DUR = 96.0;

export const VO = [
  { id: 'v01', t0: 3.50, t1: 8.56, text: 'Tengah malam di sebuah jalan pedesaan Jawa, kabut tebal turun menyelimuti pepohonan dan tanah berlumpur.' },
  { id: 'v02', t0: 10.16, t1: 14.87, text: 'Seorang pemuda berjalan pulang sendirian, hanya ditemani cahaya redup lampu minyak di pinggir jalan.' },
  { id: 'v03', t0: 17.07, t1: 21.66, text: 'Tiba-tiba, dari balik kabut terdengar derap kaki kuda dan gemerincing lonceng andong tua yang mendekat.' },
  { id: 'v04', t0: 23.46, t1: 29.13, text: 'Anehnya, saat andong kayu lapuk itu melintas pelan, rodanya berputar tetapi tidak meninggalkan satu pun jejak di lumpur!' },
  { id: 'v05', t0: 31.33, t1: 37.10, text: 'Andong itu berhenti tepat di bawah pohon beringin besar. Lentera minyaknya bergoyang sendiri tanpa ada angin.' },
  { id: 'v06', t0: 39.10, t1: 43.74, text: 'Pemuda itu memberanikan diri mendekat, tepat saat kain hitam penutup ruang penumpang perlahan tersingkap.' },
  { id: 'v07', t0: 46.34, t1: 52.73, text: 'Darahnya berdesir! Di dalam ruang sempit itu duduk beberapa pocong berkafan kusam, sementara kusirnya tidak memiliki wajah.' },
  { id: 'v08', t0: 54.93, t1: 60.19, text: 'Setiap satu putaran penuh roda kayu, satu ikatan simpul kain kafan di kepala penumpang terlepas dengan sendirinya.' },
  { id: 'v09', t0: 62.59, t1: 67.18, text: 'Andong tua itu ternyata kendaraan gaib yang mengangkut arwah menuju gerbang pemakaman tua di ujung desa.' },
  { id: 'v10', t0: 69.38, t1: 75.43, text: 'Begitu memasuki gerbang batu berlumut, andong dan kudanya lenyap ditelan kabut, hanya menyisakan sebuah lonceng berkarat.' },
  { id: 'v11', t0: 78.23, t1: 83.11, text: 'Namun saat pemuda itu memungut loncengnya, suara derap kaki kuda kembali terdengar... tepat di belakang punggungnya!' },
  { id: 'v12', t0: 85.51, t1: 90.46, text: 'Berani jalan sendirian tengah malam? Jangan lupa follow dan cek cerita misteri lainnya di channel ini!' }
];

export const STAGE_LABELS = [];

// Vertical 9:16 (1080x1920) dynamic multi-shot camera grammar
export const SHOTS = [
  { t0: 0.0, t1: 5.5, p0: [-7400, 2900, 4800], p1: [-6100, 2400, 4200], l0: [-3800, 1200, 1000], l1: [-3800, 1200, 1200] },
  { t0: 5.5, t1: 10.2, p0: [-5200, 1850, 4200], p1: [-4000, 1750, 3900], l0: [-4600, 1100, 1700], l1: [-3400, 1100, 1700] },
  { t0: 10.2, t1: 14.9, p0: [-2550, 1650, 2950], p1: [-2400, 1620, 2750], l0: [-3050, 1480, 1650], l1: [-3000, 1480, 1650] },
  { t0: 14.9, t1: 19.5, p0: [-3600, 1200, 3800], p1: [-3200, 1250, 3400], l0: [-5500, 1100, 0], l1: [-3800, 1100, 0] },
  { t0: 19.5, t1: 23.5, p0: [-2200, 1650, 5200], p1: [-1400, 1650, 5000], l0: [-2200, 1100, 0], l1: [-1400, 1100, 0] },
  { t0: 23.5, t1: 29.5, p0: [-1900, 620, 2600], p1: [-650, 580, 2400], l0: [-1850, 450, 400], l1: [-600, 450, 400] },
  { t0: 29.5, t1: 34.5, p0: [-1600, 2400, 6400], p1: [-1000, 2100, 5900], l0: [200, 1500, -400], l1: [200, 1400, -200] },
  { t0: 34.5, t1: 39.0, p0: [980, 1720, 1850], p1: [820, 1640, 1650], l0: [480, 1600, 590], l1: [480, 1580, 590] },
  { t0: 39.0, t1: 44.5, p0: [-850, 1850, 3400], p1: [-450, 1650, 2800], l0: [-200, 1350, 150], l1: [-250, 1350, 100] },
  { t0: 44.5, t1: 47.5, p0: [-380, 1610, 920], p1: [-390, 1590, 1040], l0: [-420, 1540, 1650], l1: [-420, 1540, 1650] },
  { t0: 47.5, t1: 51.0, p0: [-280, 1520, 1480], p1: [-300, 1560, 1320], l0: [-340, 1400, 0], l1: [-340, 1440, 0] },
  { t0: 51.0, t1: 54.8, p0: [1300, 1900, 1850], p1: [1150, 1780, 1600], l0: [640, 1580, 0], l1: [640, 1580, 0] },
  { t0: 54.8, t1: 61.5, p0: [180, 1420, 3200], p1: [360, 1580, 2800], l0: [-400, 1150, 150], l1: [-340, 1450, 0] },
  { t0: 61.5, t1: 68.5, p0: [2400, 2200, 5800], p1: [5800, 1900, 5200], l0: [3500, 1200, 0], l1: [7600, 1300, 0] },
  { t0: 68.5, t1: 75.5, p0: [6000, 2100, 4800], p1: [7200, 1700, 4100], l0: [9200, 1300, 0], l1: [9500, 1000, 0] },
  { t0: 75.5, t1: 79.2, p0: [7850, 720, 1350], p1: [8100, 520, 1050], l0: [8450, 140, 180], l1: [8450, 140, 180] },
  { t0: 79.2, t1: 82.0, p0: [7200, 1480, 2200], p1: [7400, 1620, 2000], l0: [8050, 1150, 200], l1: [8050, 1350, 200] },
  { t0: 82.0, t1: 86.5, p0: [8350, 1650, 1550], p1: [8700, 1750, 1900], l0: [7300, 1450, 150], l1: [6600, 1400, 0] },
  { t0: 86.5, t1: 96.0, p0: [6300, 2200, 4600], p1: [5200, 2800, 5600], l0: [8200, 1300, 0], l1: [8600, 1400, 0] }
];

export function evalShot(t) {
  const s = SHOTS.find(x => t >= x.t0 && t < x.t1) || SHOTS[SHOTS.length - 1];
  const u = ss(seg(t, s.t0, s.t1));
  return {
    pos: s.p0.map((v, i) => v + (s.p1[i] - v) * u),
    tgt: s.l0.map((v, i) => v + (s.l1[i] - v) * u)
  };
}
