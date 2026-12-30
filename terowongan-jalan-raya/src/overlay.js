// overlay.js — Kinetic Short-Chunk Captions (3-5 kata), clean title, stage badges, & clean CTA end card (v4.1)
import { seg, clamp, back } from '/core/lib.js';
import { W, H, VO, STAGE_LABELS, T } from './timeline.js';

const DANGER_KW = /^(ambrol|runtuh|longsor|pengap|asap|knalpot|menyumbat|merembes|gagal|nggak|rusak|kaget|panik|api|darurat)/i;
const GOOD_KW   = /^(berhasil|tembus|kuat|aman|mengunci|segar|mulus|rapi|nyala|keren|solusi|lengkung|kedap|bersih)/i;

function kwColor(word, accentDefault = '#2563eb') {
  const clean = word.replace(/[.,!?—:;()"']/g, '');
  if (DANGER_KW.test(clean)) return '#dc2626';
  if (GOOD_KW.test(clean)) return '#10b981';
  if (/\d|%|km|ton|8/i.test(clean)) return '#f59e0b';
  return accentDefault;
}

export function buildCaptionChunks(voList = VO, opts = {}) {
  const { minWords = 3, maxWords = 5 } = opts;
  const chunks = [];
  for (const v of voList) {
    const words = v.text.trim().split(/\s+/);
    const totalChars = words.reduce((s, w) => s + w.length + 1, 0);
    const dur = Math.max(0.4, v.t1 - v.t0);
    const wTimes = [];
    let cur = v.t0;
    for (const w of words) {
      const wd = dur * ((w.length + 1) / totalChars);
      wTimes.push({ w, t0: cur, t1: cur + wd });
      cur += wd;
    }
    let i = 0;
    while (i < wTimes.length) {
      const rem = wTimes.length - i;
      let take = Math.min(maxWords, rem);
      if (rem - take === 1 && take >= minWords) take -= 1;
      const slice = wTimes.slice(i, i + take);
      chunks.push({
        id: `${v.id}_c${chunks.length}`,
        t0: slice[0].t0,
        t1: slice[slice.length - 1].t1,
        words: slice,
        text: slice.map(x => x.w).join(' '),
      });
      i += take;
    }
  }
  return chunks;
}

export function captionSfxEvents(chunks, minGap = 2.0) {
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

export const CHUNKS = buildCaptionChunks(VO);

function drawKineticCaption(g, t, cx, cy) {
  const fontSize = 56, maxW = 900, accent = '#2563eb';
  const ch = CHUNKS.find(c => t >= c.t0 - 0.04 && t <= c.t1 + 0.14);
  if (!ch) return;

  const age = Math.max(0, t - ch.t0);
  const pop = 0.84 + 0.16 * back(clamp(age / 0.15), 2.05);
  const outFade = t > ch.t1 ? clamp(1 - (t - ch.t1) / 0.14) : 1.0;

  g.save();
  g.translate(cx, cy);
  g.scale(pop, pop);
  g.globalAlpha = outFade;
  g.font = `800 ${fontSize}px "Inter", sans-serif`;
  g.textBaseline = 'middle';
  g.textAlign = 'left';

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

  const lh = fontSize * 1.32;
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

        if (active) {
          const pc = isKW ? kwColor(r.w, accent) : accent;
          const pw = r.ww + 22, ph = fontSize * 1.14, pr = 14;
          g.fillStyle = pc;
          g.beginPath();
          g.roundRect(-pw / 2, -ph / 2, pw, ph, pr);
          g.fill();
        }
        g.lineJoin = 'round';
        g.miterLimit = 2;
        g.lineWidth = Math.round(fontSize * 0.20);
        g.strokeStyle = 'rgba(10,14,22,0.94)';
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

export function drawOverlay(g, t, opts = {}) {
  const { nosub = false, poster = false, skipClear = false } = opts;
  if (!skipClear) g.clearRect(0, 0, W, H);

  // Subtle top/bottom vignette readability strip (no heavy box)
  const topGrad = g.createLinearGradient(0, 0, 0, 280);
  topGrad.addColorStop(0, 'rgba(12,18,28,0.42)');
  topGrad.addColorStop(1, 'rgba(12,18,28,0)');
  g.fillStyle = topGrad;
  g.fillRect(0, 0, W, 280);

  // 1. Clean Opening Title Card (t = 0..4.6 s) OR Poster Mode
  const showTitle = poster || (t >= 0.0 && t <= 4.65);
  if (showTitle) {
    const a = poster ? 1.0 : Math.min(seg(t, 0.0, 0.35), 1 - seg(t, 4.25, 4.65));
    const pop = poster ? 1.0 : 0.88 + 0.12 * back(clamp(t / 0.42), 1.9);
    g.save();
    g.globalAlpha = a;
    g.translate(W / 2, poster ? 290 : 265);
    g.scale(pop, pop);
    g.textAlign = 'center';
    g.textBaseline = 'middle';

    // Category pill (clean — zero tool names!)
    g.fillStyle = '#ff6b3d';
    g.beginPath(); g.roundRect(-190, -112, 380, 46, 23); g.fill();
    g.font = '700 22px "JetBrains Mono", monospace';
    g.fillStyle = '#ffffff';
    g.fillText('CARA KERJA REKAYASA', 0, -89);

    // Main Headline
    g.font = '900 72px "Inter", sans-serif';
    g.lineWidth = 14; g.lineJoin = 'round';
    g.strokeStyle = 'rgba(10,16,28,0.92)';
    g.strokeText('TEROWONGAN', 0, -18);
    g.fillStyle = '#ffffff';
    g.fillText('TEROWONGAN', 0, -18);

    g.strokeText('JALAN RAYA', 0, 58);
    g.fillStyle = '#fde047';
    g.fillText('JALAN RAYA', 0, 58);

    // Subtitle
    g.font = '700 30px "Inter", sans-serif';
    g.lineWidth = 8;
    g.strokeText('Dari Pasir ke Gunung Batu', 0, 124);
    g.fillStyle = '#e2e8f0';
    g.fillText('Dari Pasir ke Gunung Batu', 0, 124);
    g.restore();
  }

  // 2. Concise Stage Badge (top center, safe from faces & captions)
  if (!poster) {
    for (const st of STAGE_LABELS) {
      if (t >= st.t0 - 0.1 && t <= st.t1 + 0.15) {
        const a = Math.min(seg(t, st.t0 - 0.1, st.t0 + 0.2), 1 - seg(t, st.t1 - 0.2, st.t1 + 0.15));
        const sc = 0.85 + 0.15 * back(clamp((t - st.t0) / 0.24), 1.9);
        g.save();
        g.globalAlpha = a;
        g.translate(W / 2, 162);
        g.scale(sc, sc);
        g.font = '800 30px "Inter", sans-serif';
        const tw = g.measureText(st.text).width;
        const bw = tw + 116;
        g.fillStyle = 'rgba(14,20,30,0.88)';
        g.strokeStyle = st.col;
        g.lineWidth = 4;
        g.beginPath(); g.roundRect(-bw / 2, -32, bw, 64, 32); g.fill(); g.stroke();
        // Index badge
        g.fillStyle = st.col;
        g.beginPath(); g.roundRect(-bw / 2 + 8, -24, 64, 48, 24); g.fill();
        g.font = '800 24px "JetBrains Mono", monospace';
        g.fillStyle = '#ffffff';
        g.textAlign = 'center'; g.textBaseline = 'middle';
        g.fillText(st.idx, -bw / 2 + 40, 1);
        // Label text
        g.font = '800 28px "Inter", sans-serif';
        g.fillStyle = '#f8fafc';
        g.textAlign = 'left';
        g.fillText(st.text, -bw / 2 + 88, 1);
        g.restore();
      }
    }
  }

  // 3. Clean Progress Bar at top edge
  if (!poster) {
    const p = clamp(t / 103.0);
    g.fillStyle = 'rgba(255,255,255,0.22)';
    g.fillRect(48, 72, W - 96, 8);
    g.fillStyle = '#ff6b3d';
    g.fillRect(48, 72, (W - 96) * p, 8);
  }

  // 4. Clean Outro CTA Banner (t = 93.6..103.0 s — zero tool names, zero disclaimer!)
  if (!poster && t >= T.endCard + 0.1) {
    const a = seg(t, T.endCard + 0.1, T.endCard + 0.55);
    const sc = 0.88 + 0.12 * back(clamp((t - T.endCard) / 0.35), 1.85);
    g.save();
    g.globalAlpha = a;
    g.translate(W / 2, 232);
    g.scale(sc, sc);
    g.fillStyle = 'rgba(12,18,28,0.88)';
    g.strokeStyle = '#fde047';
    g.lineWidth = 4;
    g.beginPath(); g.roundRect(-410, -78, 820, 156, 28); g.fill(); g.stroke();
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.font = '900 38px "Inter", sans-serif';
    g.fillStyle = '#fde047';
    g.fillText('TEROWONGAN JALAN RAYA', 0, -24);
    g.font = '700 29px "Inter", sans-serif';
    g.fillStyle = '#ffffff';
    g.fillText('Follow & Cek Konten Lainnya!', 0, 30);
    g.restore();
  }

  // 5. Kinetic Short-Chunk Captions (bottom safe zone y = 1580)
  if (!nosub && !poster) {
    drawKineticCaption(g, t, W / 2, 1580);
  }
}

export function getTextsAt(t) {
  const out = [];
  if (t >= 0.0 && t <= 4.65) {
    out.push({ id: 'title_main', text: 'TEROWONGAN JALAN RAYA', x0: 140, y0: 190, x1: 940, y1: 370 });
  }
  for (const st of STAGE_LABELS) {
    if (t >= st.t0 && t <= st.t1) {
      out.push({ id: st.id, text: st.text, x0: 180, y0: 128, x1: 900, y1: 198 });
    }
  }
  if (t >= T.endCard + 0.2) {
    out.push({ id: 'end_cta', text: 'Follow & Cek Konten Lainnya!', x0: 130, y0: 154, x1: 950, y1: 310 });
  }
  return out;
}
