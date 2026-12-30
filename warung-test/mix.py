import json, os
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt
from scipy.ndimage import uniform_filter1d

SR = 48000
_rng = np.random.default_rng(12)

def t_(d): return np.arange(int(d * SR), dtype=np.float32) / SR
def noise(d): return _rng.standard_normal(int(d * SR)).astype(np.float32)
def hp(x, f, o=2): return sosfilt(butter(o, f, btype='highpass', fs=SR, output='sos'), x).astype(np.float32)
def bp(x, f0, f1, o=2): return sosfilt(butter(o, [f0, f1], btype='bandpass', fs=SR, output='sos'), x).astype(np.float32)
def norm(x, peak=0.85):
    m = float(np.max(np.abs(x)))
    return (x * (peak / m)).astype(np.float32) if m > 1e-6 else x
def compress(x, thr=0.35, ratio=2.2):
    env = uniform_filter1d(np.abs(x), size=int(0.06 * SR))
    gain = np.where(env > thr, (thr + (env - thr) / ratio) / np.maximum(env, 1e-6), 1.0)
    return (x * gain).astype(np.float32)
def vocal_polish(x):
    x = hp(x, 80, o=2)
    x = x + 0.14 * bp(x, 2800, 5000, o=2)
    return norm(compress(norm(x, 0.85), thr=0.35, ratio=2.2), 0.86)
def resample_to_sr(x, src_sr):
    if src_sr == SR: return x
    idx = np.linspace(0, len(x) - 1, int(len(x) * (SR / src_sr)))
    return np.interp(idx, np.arange(len(x)), x).astype(np.float32)

PROJ = os.path.dirname(os.path.abspath(__file__))
durs = json.load(open(os.path.join(PROJ, 'out', 'voice', 'dur.json'), 'r', encoding='utf-8'))
VO = []
t_cur = 0.4
for vid in ['v01', 'v02', 'v03']:
    d = float(durs[vid])
    VO.append((vid, t_cur, t_cur + d))
    t_cur += d + 0.45

DUR = 16.5
N = int(np.ceil(DUR * SR))
voice_mono = np.zeros(N, dtype=np.float32)
voice_mask = np.zeros(N, dtype=np.float32)
for vid, t0, t1 in VO:
    x, sr = sf.read(os.path.join(PROJ, 'out', 'voice', f'{vid}.wav'), dtype='float32')
    if x.ndim > 1: x = x.mean(axis=1)
    x = vocal_polish(resample_to_sr(x, sr))
    i0 = int(t0 * SR); i1 = min(N, i0 + len(x))
    voice_mono[i0:i1] += x[:i1 - i0]
    voice_mask[i0:i1] = 1.0

duck = 1.0 - 0.55 * uniform_filter1d(voice_mask, size=int(0.35 * SR))
tt = np.arange(N, dtype=np.float32) / SR
pad = (0.35 * np.sin(2*np.pi*261.63*tt) + 0.25 * np.sin(2*np.pi*329.63*tt) + 0.20 * np.sin(2*np.pi*392.00*tt)) * 0.08
music_mono = norm(bp(noise(DUR), 400, 1400) * 0.04 + pad, 0.16)
music_st = np.stack([music_mono * duck, music_mono * duck], axis=1)

voice_st = np.stack([voice_mono, voice_mono], axis=1)
mix = voice_st * 0.92 + music_st * 0.65
peak = float(np.max(np.abs(mix)))
if peak > 0.88: mix *= (0.88 / peak)
sf.write(os.path.join(PROJ, 'out', 'mix.wav'), mix, SR, subtype='PCM_16')
print(f'Wrote mix.wav dur={DUR}s peak={np.max(np.abs(mix)):.3f}')

lines_data = json.load(open(os.path.join(PROJ, 'lines.json'), 'r', encoding='utf-8'))
def fmt_ass(s):
    h = int(s // 3600); m = int((s % 3600) // 60); sec = int(s % 60); cs = int(round((s % 1) * 100))
    return f'{h}:{m:02d}:{sec:02d}.{cs:02d}'

ass = [
    '[Script Info]', 'ScriptType: v4.00+', 'PlayResX: 1080', 'PlayResY: 1920', '',
    '[V4+ Styles]',
    'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
    'Style: Clean,Inter,52,&H00FFFFFF,&H00FFFFFF,&H60080E16,&H00000000,1,0,0,0,100,100,0,0,1,2.5,2.5,2,60,60,480,1',
    '', '[Events]', 'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text'
]
for (vid, t0, t1), litem in zip(VO, lines_data):
    words = litem['text'].strip().split()
    total = sum(len(w) + 1 for w in words); dur = max(0.4, t1 - t0); cur = t0; wt = []
    for w in words:
        wd = dur * ((len(w) + 1) / total); wt.append((w, cur, cur + wd)); cur += wd
    i = 0
    while i < len(wt):
        rem = len(wt) - i; take = min(4, rem)
        if rem - take == 1 and take >= 2: take -= 1
        sl = wt[i:i + take]
        ass.append(f'Dialogue: 0,{fmt_ass(sl[0][1])},{fmt_ass(sl[-1][2])},Clean,,0,0,0,,{" ".join(x[0] for x in sl)}')
        i += take
open(os.path.join(PROJ, 'out', 'subtitles_id.ass'), 'w', encoding='utf-8').write('\n'.join(ass))
print('Wrote subtitles_id.ass')
