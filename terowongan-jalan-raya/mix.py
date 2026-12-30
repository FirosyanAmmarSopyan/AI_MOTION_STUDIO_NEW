"""mix.py — CC0 Sampled Music + Vocal Presence EQ + 2 Near-Silence Dips + Dense SFX (>= 55 hits)"""
import os, sys, json
import numpy as np
import soundfile as sf
import soxr
from scipy.signal import butter, sosfilt

LIB = os.environ.get('LIB', os.path.join(os.path.expanduser('~'), 'lemo-opuscar'))
sys.path.insert(0, os.path.join(LIB, 'core', 'audio'))
import sampler as S
from sfx import SR, add, hp, lp, bp, noise, brown, norm, env_exp, t_, compress, limit, whoosh, thump, pop, ding, clack

HERE = os.path.dirname(os.path.abspath(__file__))
EV_PATH = os.path.join(HERE, 'events.json')
VO_DIR = os.path.join(HERE, 'out', 'voice')
OUT_WAV = os.path.join(HERE, 'out', 'mix.wav')

ev_data = json.load(open(EV_PATH, encoding='utf-8'))
DUR = float(ev_data['dur'])
EVENTS = ev_data['ev']
N = int(round(DUR * SR))

# Timeline matching src/timeline.js
VO_META = [
    ('v01', 2.40), ('v02', 7.05), ('v03', 11.74), ('v04', 20.98),
    ('v05', 28.05), ('v06', 35.98), ('v07', 41.53), ('v08', 48.36),
    ('v09', 54.45), ('v10', 62.17), ('v11', 69.35), ('v12', 76.65),
    ('v13', 84.62), ('v14', 93.67),
]
SILENCES = [(35.10, 35.85), (83.75, 84.50)]

# 1. VOICE TRACK (with Vocal Presence EQ Chain!)
def vocal_polish(x):
    x = hp(x, 85, o=2)
    pres = bp(x, 3000, 5200, o=2)
    x = x + 0.42 * pres
    return compress(norm(x, 0.88), thr=0.22, ratio=3.5)

voice_buf = np.zeros((N, 2), dtype=np.float32)
voice_env = np.zeros(N, dtype=np.float32)
for vid, t0 in VO_META:
    wp = os.path.join(VO_DIR, f'{vid}.wav')
    if not os.path.exists(wp): continue
    y, sr = sf.read(wp, dtype='float32')
    if y.ndim > 1: y = y.mean(1)
    if sr != SR: y = soxr.resample(y, sr, SR, quality='HQ').astype(np.float32)
    y = vocal_polish(y) * 0.72
    add(voice_buf, y, t0, gain=1.0, pan=0.0)
    s = int(t0 * SR); e = min(N, s + len(y))
    voice_env[s:e] = np.maximum(voice_env[s:e], 1.0)

# Smooth ducking envelope (music ducks ~11 dB under speech!)
k_len = int(0.18 * SR)
win = np.ones(k_len, dtype=np.float32) / k_len
duck_raw = np.convolve(voice_env, win, mode='same')
duck_gain = 1.0 - 0.68 * np.clip(duck_raw * 1.4, 0.0, 1.0)

# Hard near-silence dips right before major reveals
for a, b in SILENCES:
    sa, sb = int(a * SR), int(b * SR)
    fade = int(0.08 * SR)
    duck_gain[sa:sb] *= 0.04
    if sa > fade: duck_gain[sa-fade:sa] *= np.linspace(1.0, 0.04, fade)
    if sb + fade < N: duck_gain[sb:sb+fade] *= np.linspace(0.04, 1.0, fade)

# 2. CC0 SAMPLED SCORE (marimba + kalimba + vibraphone + cellos_pizz + woodblock + shaker + bass_drum)
S.seed(20261222)
score_events = []
BPM = 112.0
beat = 60.0 / BPM
# Pentatonic C major / A minor playful-to-heroic progression
chords_play = [['C4','E4','G4'], ['A3','C4','E4'], ['F3','A3','C4'], ['G3','B3','D4']]
chords_tbm  = [['D3','F3','A3'], ['Bb2','D3','F3'], ['C3','E3','G3'], ['A2','C3','E3']]
chords_fin  = [['C4','E4','G4'], ['F4','A4','C5'], ['G4','B4','D5'], ['C4','G4','C5']]

n_beats = int(DUR / beat)
for b in range(n_beats):
    tb = b * beat
    if any(a - 0.15 <= tb <= c + 0.05 for a, c in SILENCES):
        continue
    bar = (b // 4) % 4
    in_bar = b % 4
    if tb < 27.8:
        ch = chords_play[bar]
        score_events.append((tb, 'marimba', ch[in_bar % 3], 0.35, 0.42 if in_bar == 0 else 0.28, -0.25 if in_bar % 2 == 0 else 0.25))
        if in_bar in (0, 2):
            score_events.append((tb, 'kalimba', ch[(in_bar + 1) % 3], 0.40, 0.26, 0.22))
        if in_bar == 0:
            score_events.append((tb, 'cellos_pizz', ch[0].replace('4','3'), 0.45, 0.36, -0.05))
        score_events.append((tb + beat * 0.5, 'shaker', 'down', 0.20, 0.10, 0.35))
    elif tb < 83.7:
        ch = chords_tbm[bar]
        score_events.append((tb, 'cellos_pizz', ch[0], 0.38, 0.44 if in_bar == 0 else 0.30, -0.10))
        score_events.append((tb, 'marimba', ch[in_bar % 3], 0.30, 0.34, 0.24))
        if in_bar in (1, 3):
            score_events.append((tb, 'woodblock', 'a', 0.25, 0.22, -0.28))
        if in_bar == 0:
            score_events.append((tb, 'bass_drum', None, 0.40, 0.24, 0.0))
        if tb > 54.0 and in_bar == 2:
            score_events.append((tb, 'vibraphone', ch[2], 0.70, 0.22, 0.18))
    else:
        ch = chords_fin[bar]
        if in_bar == 0:
            for nt in ch:
                score_events.append((tb, 'vibraphone', nt, 1.4, 0.26, 0.0))
            score_events.append((tb, 'bass_drum', None, 0.40, 0.22, 0.0))
        score_events.append((tb, 'marimba', ch[in_bar % 3], 0.35, 0.36, -0.22 if in_bar % 2 == 0 else 0.22))
        score_events.append((tb, 'kalimba', ch[(in_bar + 1) % 3], 0.35, 0.28, 0.28))

music_buf = S.render(score_events, DUR)
music_buf = music_buf[:N]
if len(music_buf) < N:
    music_buf = np.pad(music_buf, ((0, N - len(music_buf)), (0, 0)))
# Match comfortable background level (~11 dB below voice)
music_buf = norm(music_buf, 0.42) * duck_gain[:, None]

# 3. DENSE PROCEDURAL SFX (synced precisely to events.json!)
def sfx_kw_pop(v=0.45):
    d = 0.09; tt = t_(d)
    f = 620 + (1180 - 620) * (tt / d)
    return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * env_exp(d, 0.03)) * v

def sfx_kw_ding(v=0.40):
    d = 0.28; tt = t_(d)
    x = np.sin(2 * np.pi * 880 * tt) * env_exp(d, 0.09) + 0.45 * np.sin(2 * np.pi * 1320 * tt) * env_exp(d, 0.06)
    return norm(x) * v

def sfx_boing(v=0.48):
    d = 0.22; tt = t_(d)
    f = 220 + 320 * (1 - np.exp(-tt * 16)) + 30 * np.sin(2 * np.pi * 18 * tt)
    return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * env_exp(d, 0.07)) * v

def sfx_sand_collapse(v=0.72):
    d = 0.85
    rum = lp(brown(d), 260) * env_exp(d, 0.32)
    hiss = bp(noise(d), 700, 3200) * env_exp(d, 0.28) * 0.55
    return norm(rum + hiss) * v

def sfx_shovel(v=0.42):
    d = 0.22
    return norm(bp(noise(d), 900, 4200) * np.sin(np.pi * t_(d) / d) ** 1.5) * v

def sfx_water(v=0.45):
    d = 0.42; tt = t_(d)
    f = 420 + 680 * np.sin(np.pi * tt / d)
    return norm(bp(noise(d), 800, 2600) * env_exp(d, 0.14) * 0.6 + np.sin(2 * np.pi * np.cumsum(f) / SR) * env_exp(d, 0.10) * 0.4) * v

def sfx_pickaxe(v=0.52):
    d = 0.28; tt = t_(d)
    ring = np.sin(2 * np.pi * 2450 * tt) * env_exp(d, 0.09) + 0.5 * np.sin(2 * np.pi * 3820 * tt) * env_exp(d, 0.06)
    c = clack(1.4, 0.6)
    ring[:len(c)] += c
    return norm(ring) * v

def sfx_tbm(v=0.68):
    d = 1.4; tt = t_(d)
    sub = lp(brown(d), 140) * np.sin(np.pi * tt / d) ** 0.8
    grit = bp(noise(d), 180, 680) * np.sin(np.pi * tt / d) * 0.35
    return norm(sub + grit) * v

def sfx_hydraulic(v=0.48):
    d = 0.55
    return norm(bp(noise(d), 1800, 5200) * np.sin(np.pi * t_(d) / d) ** 1.2) * v

def sfx_keystone(v=0.62):
    d = 0.45; tt = t_(d)
    x = np.sin(2 * np.pi * 784 * tt) * env_exp(d, 0.16) * 0.45
    th = thump(1.0, 92) * 0.8
    x[:len(th)] += th
    return norm(x) * v

def sfx_fan(v=0.52):
    d = 0.95; tt = t_(d)
    return norm(bp(noise(d), 260, 1400) * np.sin(np.pi * tt / d) ** 1.4) * v

def sfx_car(v=0.46):
    d = 0.65; tt = t_(d)
    return norm(bp(brown(d), 180, 950) * np.sin(np.pi * tt / d) ** 1.6) * v

def sfx_step(v=0.30):
    d = 0.08; tt = t_(d)
    return norm(lp(noise(d), 520) * env_exp(d, 0.015) + np.sin(2 * np.pi * 115 * tt) * env_exp(d, 0.02) * 0.7) * v

sfx_buf = np.zeros((N, 2), dtype=np.float32)
for e in EVENTS:
    tp = e['type']; at = float(e['t']); pan = float(e.get('pan', 0.0))
    if tp == 'kw_pop': add(sfx_buf, sfx_kw_pop(), at, 0.42, pan)
    elif tp == 'kw_ding': add(sfx_buf, sfx_kw_ding(), at, 0.36, pan)
    elif tp == 'boing_pop': add(sfx_buf, sfx_boing(), at, 0.44, pan)
    elif tp == 'cut_whoosh': add(sfx_buf, whoosh(0.19, 0.46), at, 0.40, pan)
    elif tp == 'shovel_dig': add(sfx_buf, sfx_shovel(), at, 0.45, -0.25)
    elif tp == 'sand_collapse': add(sfx_buf, sfx_sand_collapse(), at, 0.70, 0.0)
    elif tp == 'water_splash': add(sfx_buf, sfx_water(), at, 0.48, 0.12)
    elif tp == 'wood_clack': add(sfx_buf, clack(0.95, 0.55), at, 0.48, -0.15)
    elif tp == 'pickaxe_clink': add(sfx_buf, sfx_pickaxe(), at, 0.52, 0.25)
    elif tp == 'tbm_rumble': add(sfx_buf, sfx_tbm(), at, 0.65, 0.0)
    elif tp == 'hydraulic_hiss': add(sfx_buf, sfx_hydraulic(), at, 0.46, -0.1)
    elif tp == 'concrete_thud': add(sfx_buf, thump(0.85, 78), at, 0.58, 0.0)
    elif tp == 'keystone_lock': add(sfx_buf, sfx_keystone(), at, 0.62, 0.0)
    elif tp == 'fan_whoosh': add(sfx_buf, sfx_fan(), at, 0.50, 0.0)
    elif tp == 'car_pass': add(sfx_buf, sfx_car(), at, 0.44, 0.2)
    elif tp == 'footstep': add(sfx_buf, sfx_step(), at, 0.32, pan)

# Gentle limiter & sum
mix = voice_buf + music_buf + sfx_buf
mix[:, 0] = limit(mix[:, 0], ceil=0.88)
mix[:, 1] = limit(mix[:, 1], ceil=0.88)

def rms_db(x):
    r = float(np.sqrt(np.mean(x ** 2)) + 1e-12)
    return 20.0 * np.log10(r)

print(f'SFX hits: {len(EVENTS)}')
print(f'voice RMS: {rms_db(voice_buf):.1f} dBFS | music RMS: {rms_db(music_buf):.1f} dBFS | sfx RMS: {rms_db(sfx_buf):.1f} dBFS | peak: {float(np.abs(mix).max()):.3f}')
sf.write(OUT_WAV, mix, SR, subtype='PCM_16')
print('WROTE', OUT_WAV, f'({len(mix)/SR:.2f}s)')
