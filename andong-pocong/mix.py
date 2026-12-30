import json, os
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

SR = 48000
_rng = np.random.default_rng(42)

def t_(d):
    return np.arange(int(d * SR), dtype=np.float32) / SR

def noise(d):
    return _rng.standard_normal(int(d * SR)).astype(np.float32)

def env_exp(d, tau):
    t = t_(d)
    e = np.exp(-t / max(1e-4, tau))
    fade = min(len(e), int(0.004 * SR))
    if fade > 0:
        e[:fade] *= np.linspace(0, 1, fade)
    return e.astype(np.float32)

def hp(x, f, o=2):
    sos = butter(o, f, btype='highpass', fs=SR, output='sos')
    return sosfilt(sos, x).astype(np.float32)

def lp(x, f, o=2):
    sos = butter(o, f, btype='lowpass', fs=SR, output='sos')
    return sosfilt(sos, x).astype(np.float32)

def bp(x, f0, f1, o=2):
    sos = butter(o, [f0, f1], btype='bandpass', fs=SR, output='sos')
    return sosfilt(sos, x).astype(np.float32)

def norm(x, peak=0.88):
    m = float(np.max(np.abs(x)))
    return (x * (peak / m)).astype(np.float32) if m > 1e-6 else x

def compress(x, thr=0.28, ratio=2.5):
    # True envelope-smoothed compressor (no sample-by-sample waveshaping distortion!)
    from scipy.ndimage import uniform_filter1d
    env = uniform_filter1d(np.abs(x), size=int(0.06 * SR))
    gain = np.where(env > thr, (thr + (env - thr) / ratio) / np.maximum(env, 1e-6), 1.0)
    return (x * gain).astype(np.float32)

def pan(x, p=0.0):
    p = float(np.clip(p, -1.0, 1.0))
    l = np.sqrt(0.5 * (1.0 - p))
    r = np.sqrt(0.5 * (1.0 + p))
    return np.stack([x * l, x * r], axis=1).astype(np.float32)

PROJ = os.path.dirname(os.path.abspath(__file__))
DUR = 96.0
N = int(DUR * SR)

VO = [
    ('v01', 3.50), ('v02', 10.16), ('v03', 17.07), ('v04', 23.46),
    ('v05', 31.33), ('v06', 39.10), ('v07', 46.34), ('v08', 54.93),
    ('v09', 62.59), ('v10', 69.38), ('v11', 78.23), ('v12', 85.51),
]

def vocal_polish(x):
    # Clean broadcast voice: remove sub-80Hz rumble, gentle presence, smooth envelope leveling
    x = hp(x, 80, o=2)
    pres = bp(x, 2800, 5000, o=2)
    x = x + 0.14 * pres
    x = norm(x, 0.85)
    return norm(compress(x, thr=0.35, ratio=2.2), 0.86)

def resample_to_sr(x, src_sr):
    if src_sr == SR:
        return x
    ratio = SR / src_sr
    out_len = int(len(x) * ratio)
    idx = np.linspace(0, len(x) - 1, out_len)
    return np.interp(idx, np.arange(len(x)), x).astype(np.float32)

# 1. Voice track
voice_mono = np.zeros(N, dtype=np.float32)
voice_mask = np.zeros(N, dtype=np.float32)
for vid, t0 in VO:
    wav_path = os.path.join(PROJ, 'out', 'voice', f'{vid}.wav')
    if not os.path.exists(wav_path):
        continue
    x, sr = sf.read(wav_path, dtype='float32')
    if x.ndim > 1:
        x = x.mean(axis=1)
    x = resample_to_sr(x, sr)
    x = vocal_polish(x)
    i0 = int(t0 * SR)
    i1 = min(N, i0 + len(x))
    voice_mono[i0:i1] += x[:i1 - i0]
    voice_mask[i0:i1] = 1.0

# Smooth ducking envelope
from scipy.ndimage import uniform_filter1d
duck = 1.0 - 0.58 * uniform_filter1d(voice_mask, size=int(0.35 * SR))

# 2. Eerie ambient music bed (low minor drone + wind + haunting chimes)
tt = np.arange(N, dtype=np.float32) / SR
drone = (
    0.45 * np.sin(2 * np.pi * 55.0 * tt)
    + 0.30 * np.sin(2 * np.pi * 82.41 * tt + 0.5 * np.sin(2 * np.pi * 0.12 * tt))
    + 0.22 * np.sin(2 * np.pi * 116.54 * tt)  # minor/diminished tension
)
wind = lp(noise(DUR), 420) * (0.35 + 0.25 * np.sin(2 * np.pi * 0.18 * tt))
music_mono = norm(drone * 0.35 + wind * 0.65, 0.24)

# Near-silence moments before major reveals (44.0..46.2 and 75.8..78.1)
for s0, s1 in [(44.0, 46.2), (75.8, 78.1)]:
    i0, i1 = int(s0 * SR), int(s1 * SR)
    fade = np.ones(i1 - i0, dtype=np.float32) * 0.08
    ramp = int(0.25 * SR)
    fade[:ramp] = np.linspace(1.0, 0.08, ramp)
    fade[-ramp:] = np.linspace(0.08, 1.0, ramp)
    music_mono[i0:i1] *= fade

music_st = np.stack([music_mono * duck, music_mono * duck], axis=1)

# 3. Dense Horror Sound Design (SFX)
sfx_st = np.zeros((N, 2), dtype=np.float32)

def add_sfx(mono, t0, p=0.0, gain=1.0):
    i0 = int(t0 * SR)
    if i0 < 0 or i0 >= N:
        return
    st = pan(mono * gain, p)
    i1 = min(N, i0 + len(st))
    sfx_st[i0:i1] += st[:i1 - i0]

def sfx_hoof(pitch=1.0):
    d = 0.09; t = t_(d)
    thud = lp(noise(d), 480) * env_exp(d, 0.015) + np.sin(2 * np.pi * 95 * pitch * t) * env_exp(d, 0.022) * 0.8
    return norm(thud, 0.55)

def sfx_bell():
    d = 1.1; t = t_(d)
    b = (np.sin(2 * np.pi * 880 * t) + 0.6 * np.sin(2 * np.pi * 1340 * t) + 0.35 * np.sin(2 * np.pi * 2110 * t)) * env_exp(d, 0.28)
    return norm(b, 0.48)

def sfx_creak():
    d = 0.45; t = t_(d)
    f = 190 + 60 * np.sin(2 * np.pi * 14 * t)
    return norm(bp(noise(d), 300, 1200) * 0.4 + np.sin(2 * np.pi * np.cumsum(f) / SR) * env_exp(d, 0.14), 0.38)

def sfx_sting():
    d = 1.4; t = t_(d)
    s = (np.sin(2 * np.pi * 440 * t) + np.sin(2 * np.pi * 466.16 * t) + 0.7 * np.sin(2 * np.pi * 880 * t)) * env_exp(d, 0.42)
    return norm(s, 0.62)

def sfx_sub_drop():
    d = 0.9; t = t_(d)
    f = 110 * np.exp(-t * 2.5) + 32
    return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * env_exp(d, 0.35), 0.75)

def sfx_kw_pop(f0=580, f1=1050):
    d = 0.08; t = t_(d)
    return norm(np.sin(2 * np.pi * np.cumsum(f0 + (f1 - f0) * (t / d)) / SR) * env_exp(d, 0.025), 0.28)

def sfx_whoosh():
    d = 0.35
    return norm(bp(noise(d), 220, 1400) * env_exp(d, 0.12), 0.42)

def sfx_footstep(p=1.0):
    d = 0.07; t = t_(d)
    return norm(lp(noise(d), 380) * env_exp(d, 0.015) + np.sin(2 * np.pi * 78 * p * t) * env_exp(d, 0.018) * 0.6, 0.32)

# Hero footsteps during walking segments
for ft in np.arange(2.2, 10.4, 0.52):
    add_sfx(sfx_footstep(1.0 + 0.06 * np.sin(ft)), ft, p=-0.15, gain=0.65)
for ft in np.arange(18.5, 42.5, 0.65):
    add_sfx(sfx_footstep(0.95), ft, p=-0.1, gain=0.55)

# Events from events.json
ev_path = os.path.join(PROJ, 'out', 'events.json')
if os.path.exists(ev_path):
    raw_ev = json.load(open(ev_path, 'r', encoding='utf-8'))
    events = raw_ev.get('ev', []) if isinstance(raw_ev, dict) else raw_ev
    for ev in events:
        et, ty = ev['t'], ev['type']
        if ty == 'horse_hooves':
            dur = ev.get('dur', 4.0)
            for ht in np.arange(et, et + dur, 0.38):
                add_sfx(sfx_hoof(0.92 + 0.12 * ((int(ht * 10) % 3) / 2)), ht, p=0.1, gain=0.75)
        elif ty == 'bell_ring':
            add_sfx(sfx_bell(), et, p=0.15, gain=0.75)
        elif ty in ('wood_creak', 'lantern_creak', 'curtain_rustle', 'knot_untie'):
            add_sfx(sfx_creak(), et, p=-0.1, gain=0.7)
        elif ty == 'sting':
            add_sfx(sfx_sting(), et, p=0.0, gain=0.85)
        elif ty == 'sub_drop':
            add_sfx(sfx_sub_drop(), et, p=0.0, gain=0.9)
        elif ty in ('vanish_whoosh',):
            add_sfx(sfx_whoosh(), et, p=0.0, gain=0.8)
        elif ty == 'bell_drop':
            add_sfx(sfx_bell(), et, p=0.0, gain=0.65)
            add_sfx(sfx_hoof(0.8), et + 0.05, p=0.0, gain=0.6)
        elif ty == 'kw_ding':
            add_sfx(sfx_kw_pop(420, 260), et, p=0.0, gain=0.65)
        elif ty == 'kw_pop':
            add_sfx(sfx_kw_pop(540, 880), et, p=0.0, gain=0.55)

# Mix all stems
voice_st = np.stack([voice_mono, voice_mono], axis=1)
mix = voice_st * 0.92 + music_st * 0.72 + sfx_st * 0.75
peak = float(np.max(np.abs(mix)))
if peak > 0.88:
    mix = mix * (0.88 / peak)

out_wav = os.path.join(PROJ, 'out', 'mix.wav')
sf.write(out_wav, mix, SR, subtype='PCM_16')
print(f'Wrote {out_wav} dur={DUR}s peak={np.max(np.abs(mix)):.3f}')
