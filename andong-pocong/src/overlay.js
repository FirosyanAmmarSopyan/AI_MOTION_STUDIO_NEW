export function buildCaptionChunks(VO, opts = {}) {
  const { minWords = 2, maxWords = 4 } = opts;
  const chunks = [];
  for (const v of VO) {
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

export function captionSfxEvents(chunks, minGap = 2.4) {
  const ev = [];
  let lastT = -10;
  for (const ch of chunks) {
    const first = ch.words[0];
    if (first && first.t0 - lastT >= minGap) {
      ev.push({ t: +first.t0.toFixed(3), type: 'kw_pop', word: first.w });
      lastT = first.t0;
    }
  }
  return ev;
}

// Clean HOWCOME-style white subtitle centered in lower-middle third
function drawCleanSubtitle(ctx, chunk, t, W, H) {
  if (!chunk || t < chunk.t0 || t > chunk.t1) return null;
  const line = chunk.words.map(w => w.w).join(' ');

  ctx.save();
  ctx.font = '700 50px "Inter", "Segoe UI", sans-serif';
  ctx.textBaseline = 'middle';
  ctx.textAlign = 'center';
  const cx = W * 0.5;
  const cy = H * 0.72;

  ctx.shadowColor = 'rgba(0, 0, 0, 0.75)';
  ctx.shadowBlur = 12;
  ctx.shadowOffsetY = 3;
  ctx.lineJoin = 'round';
  ctx.lineWidth = 5;
  ctx.strokeStyle = 'rgba(8, 14, 22, 0.65)';
  ctx.strokeText(line, cx, cy);
  ctx.fillStyle = '#ffffff';
  ctx.fillText(line, cx, cy);
  ctx.restore();

  const w = ctx.measureText(line).width;
  return { id: chunk.id, text: line, x0: cx - w * 0.5, y0: cy - 30, x1: cx + w * 0.5, y1: cy + 30 };
}

export function drawOverlay(ctx, t, DUR, VO, CHUNKS, STAGE_LABELS, W, H) {
  ctx.clearRect(0, 0, W, H);
  const texts = [];
  const activeChunk = CHUNKS.find(c => t >= c.t0 && t <= c.t1);
  if (activeChunk) {
    const box = drawCleanSubtitle(ctx, activeChunk, t, W, H);
    if (box) texts.push(box);
  }
  return texts;
}
