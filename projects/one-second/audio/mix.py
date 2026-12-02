"""Score + SFX for One Second, written in code from beats.json + cues.json.

numpy only. Few designed sounds + room (bible: premium-sfx), quiet open -> build ->
SILENCE (12.0-12.4) -> hit (audit rule: the mix breathes). Master to -14 LUFS / -1 dBTP
with ffmpeg loudnorm afterwards (see render step).
"""
import json, pathlib, wave
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
B = json.loads((ROOT / 'beats.json').read_text())
C = json.loads((ROOT / 'cues.json').read_text())
SR = 48000
DUR = B['duration'] + 0.0
N = int(SR * DUR)
rng = np.random.default_rng(1)
L = np.zeros(N); R = np.zeros(N)
t_all = np.arange(N) / SR


def add(sig, t0, gain=1.0, pan=0.0):
    i = int(t0 * SR)
    if i >= N: return
    s = sig[: max(0, N - i)] * gain
    if i < 0: s = s[-i:]; i = 0
    lp, rp = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    if s.ndim == 2:
        L[i:i + len(s)] += s[:, 0] * lp * 1.414; R[i:i + len(s)] += s[:, 1] * rp * 1.414
    else:
        L[i:i + len(s)] += s * lp * 1.414; R[i:i + len(s)] += s * rp * 1.414


def fft_filter(x, lo=None, hi=None, slope=2):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    g = np.ones_like(f)
    if hi: g *= 1 / (1 + (f / hi) ** (2 * slope))
    if lo: g *= 1 / (1 + (lo / np.maximum(f, 1e-3)) ** (2 * slope))
    return np.fft.irfft(X * g, len(x))


def env(n, a, d, curve=1.0):
    e = np.ones(n); na = max(1, int(a * SR))
    e[:na] = np.linspace(0, 1, na)
    e[na:] = np.exp(-np.arange(n - na) / SR / max(d, 1e-4)) ** curve
    return e


def tone(f, dur, phase_jitter=0.0):
    t = np.arange(int(dur * SR)) / SR
    return np.sin(2 * np.pi * f * t + phase_jitter)


# ---------- room reverb (stereo, decorrelated noise IR) ----------
def reverb(x, decay=1.8, wet=0.25, hi=6000):
    n = int(decay * SR)
    out = []
    for ch in range(2):
        ir = rng.standard_normal(n) * np.exp(-np.arange(n) / SR * 6.9 / decay)
        ir = fft_filter(ir, hi=hi); ir[: int(0.012 * SR)] = 0
        ir /= np.sqrt(np.sum(ir ** 2))
        m = len(x) + n
        y = np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(ir, m), m)[: len(x)]
        out.append(y)
    return np.stack(out, 1) * wet


# ---------- pad / score ----------
def pad(freqs, t0, t1, gain, att=0.8, rel=0.6, hi=1800):
    n = int((t1 - t0 + rel) * SR); t = np.arange(n) / SR
    sig = np.zeros(n)
    for f in freqs:
        for det in (-0.12, 0.0, 0.11):
            ff = f * 2 ** (det / 12)
            ph = rng.uniform(0, 6.28)
            # soft saw from 6 harmonics
            sig += sum(np.sin(2 * np.pi * ff * k * t + ph * k) / k ** 1.4 for k in range(1, 7))
    sig = fft_filter(sig, lo=60, hi=hi)
    e = np.clip(t / att, 0, 1) * np.clip((t1 - t0 + rel - t) / rel, 0, 1)
    sig = sig * e / (len(freqs) * 3)
    st = np.stack([sig, np.roll(sig, int(0.011 * SR))], 1)
    return st * gain


A2, C3, E3, G3, A3, B3, C4, D4, E4, F3, G4, A4 = 110, 130.81, 164.81, 196, 220, 246.94, 261.63, 293.66, 329.63, 174.61, 392, 440
music = []
add(pad([A2, E3, C4], 0.0, 3.4, 1.0, att=0.3, hi=900), 0.0, 0.35)
add(pad([F3 / 2, C3, A3, E4], 3.3, 7.6, 1.0, att=0.15, hi=1600), 3.3, 0.5)
add(pad([C3, G3, E4, G4], 7.5, 10.0, 1.0, att=0.12, hi=2600), 7.5, 0.55)
add(pad([G3 / 2, D4, B3, G4], 9.9, 12.0, 1.0, att=0.25, rel=0.02, hi=3200), 9.9, 0.65)  # hard stop at 12.0
# final chord after the silence: A major add9, bright, long tail
fin = pad([A2, E3, A3, C4 * 2 ** (1 / 12), B3 * 2, E4], 12.4, 15.0, 1.0, att=0.01, rel=0.01, hi=5000)
fin *= np.exp(-np.arange(len(fin)) / SR / 2.2)[:, None]
add(fin, 12.4, 0.95)

# ---------- pulse: sub kicks on the beat while the planet is on screen ----------
def kick(g=1.0):
    n = int(0.45 * SR); t = np.arange(n) / SR
    f = 42 + 70 * np.exp(-t * 28)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7.5)
    click = fft_filter(rng.standard_normal(n) * np.exp(-t * 300), lo=1500, hi=6000) * 0.08
    return (s + click) * g

for k in range(int((12.0 - 3.5) / 0.5)):
    bt = 3.5 + k * 0.5
    if bt >= 11.99: break
    add(kick(0.45 + 0.1 * (bt > 5.0) + 0.35 * (bt > 7.5) + 0.15 * (bt > 10.0)), bt, 1.0)

# 8th-note air ticks during the light loops (energy peak)
for k in range(int((9.75 - 7.6) / 0.125)):
    tt = 7.6 + k * 0.125
    n = int(0.06 * SR)
    hat = fft_filter(rng.standard_normal(n), lo=7000, hi=14000) * np.exp(-np.arange(n) / SR * 70)
    add(hat, tt, 0.07 * (0.6 + 0.4 * (k % 2 == 0)), pan=0.35 * (1 if k % 2 else -1))

# ---------- heartbeat (lub-dub), ECG tone ----------
def thump(f=48, d=0.25, g=1.0):
    n = int(0.5 * SR); t = np.arange(n) / SR
    ff = f + 30 * np.exp(-t * 40)
    return np.sin(2 * np.pi * np.cumsum(ff) / SR) * np.exp(-t / d * 3) * g

for hb in B['heartbeats']:
    add(thump(50, 0.25, 1.0), hb - 0.01, 0.9)
    add(thump(56, 0.18, 0.6), hb + 0.17, 0.9)
    add(tone(880, 0.12) * env(int(0.12 * SR), 0.004, 0.035), hb, 0.05)
# never start in silence: faint low boom + air at 0.06
add(thump(38, 0.6, 1.0), 0.0, 0.35)
n = int(1.4 * SR); add(fft_filter(rng.standard_normal(n), lo=300, hi=3000) * env(n, 0.05, 0.5), 0.0, 0.03)

# ---------- riser into the pullback, cut 70 ms before the landing ----------
r0, r1 = 2.1, 3.33
n = int((r1 - r0) * SR); t = np.arange(n) / SR
noise = rng.standard_normal(n)
# sweep: blend from dark to bright noise with rising level
dark, bright = fft_filter(noise, lo=100, hi=700), fft_filter(noise, lo=1500, hi=9000)
k = (t / t[-1]) ** 2
riser = (dark * (1 - k) + bright * k) * (0.15 + k) * 0.25
add(riser, r0, 1.0)
# landing: whoosh-boom as the globe is revealed
add(thump(34, 0.9, 1.0), 3.4, 0.9)
n = int(1.2 * SR); add(fft_filter(rng.standard_normal(n), lo=80, hi=900) * env(n, 0.01, 0.35), 3.4, 0.18)

# ---------- lightning: crackle + distant rumble, panned by x ----------
for f in C['lightning']:
    n = int(0.25 * SR); t = np.arange(n) / SR
    cr = rng.standard_normal(n) * (rng.random(n) < 0.08) * np.exp(-t * 22)
    cr = fft_filter(cr, lo=900, hi=7000)
    add(cr, f['t'], 0.22 * f['size'], pan=float(f['pan']) * 0.8)
    n2 = int(0.6 * SR)
    rum = fft_filter(rng.standard_normal(n2), lo=40, hi=220) * env(n2, 0.02, 0.18)
    add(rum, f['t'] + 0.02, 0.12 * f['size'], pan=float(f['pan']) * 0.4)

# ---------- births: soft bell plucks, ascending ----------
notes = [E4, G4, A4, A4 * 9 / 8 * 1.0]
for bt, fq in zip(C['births'], notes):
    n = int(1.6 * SR); t = np.arange(n) / SR
    bell = (np.sin(2 * np.pi * fq * t) + 0.35 * np.sin(2 * np.pi * fq * 2.76 * t) * np.exp(-t * 6)
            + 0.18 * np.sin(2 * np.pi * fq * 5.4 * t) * np.exp(-t * 12)) * np.exp(-t * 2.6)
    bell *= np.clip(t / 0.004, 0, 1)
    add(bell, bt, 0.16, pan=0.2)

# ---------- light loops: shimmer + whoosh following the comet speed ----------
l0, l1 = B['lightLoops']['start'], B['lightLoops']['end']
n = int((l1 - l0 + 0.6) * SR); t = np.arange(n) / SR
p = np.clip(t / (l1 - l0), 0, 1)
ease = np.where(p < 0.5, 4 * p ** 3, 1 - (-2 * p + 2) ** 3 / 2)
speed = np.gradient(ease) * SR * (l1 - l0)  # 0..~1.5
speed /= speed.max()
phase = 2 * np.pi * 7.5 * ease  # one sweep per loop
shimmer = np.sin(2 * np.pi * np.cumsum(1200 + 1800 * speed) / SR) * 0.25 + np.sin(2 * np.pi * np.cumsum(2400 + 3600 * speed) / SR) * 0.1
wh = fft_filter(rng.standard_normal(n), lo=600, hi=5000)
loop_amp = speed * (0.6 + 0.4 * np.cos(phase))  # pulses each time it passes the front
sig = (shimmer * 0.5 + wh * 0.6) * loop_amp * 0.36
pan_sig = np.sin(phase)
Ls, Rs = sig * np.cos((pan_sig + 1) * np.pi / 4), sig * np.sin((pan_sig + 1) * np.pi / 4)
i0 = int(l0 * SR); L[i0:i0 + n] += Ls * 1.4; R[i0:i0 + n] += Rs * 1.4

# ---------- orbit swell ----------
n = int(2.0 * SR); t = np.arange(n) / SR
sw = fft_filter(rng.standard_normal(n), lo=60, hi=400) * (t / 2.0) ** 1.5
sw += np.sin(2 * np.pi * 55 * t) * 0.6 * (t / 2.0) ** 2
add(sw, 10.0, 0.38)

# ---------- the hit after the silence ----------
add(thump(32, 1.4, 1.0), B['hit'], 1.3)
n = int(0.08 * SR); add(fft_filter(rng.standard_normal(n), lo=2000, hi=9000) * env(n, 0.001, 0.02), B['hit'], 0.1)

# ---------- room + master ----------
dry = np.stack([L, R], 1)
mono_for_verb = (L + R) / 2
wet = reverb(mono_for_verb, decay=2.2, wet=0.22)
mix = dry + wet
# hard silence window 12.0-12.4 (tails cut): the breath before the hit
s0, s1 = int(12.0 * SR), int(B['hit'] * SR)
fade = int(0.03 * SR)
mix[s0:s0 + fade] *= np.linspace(1, 0, fade)[:, None]
mix[s0 + fade:s1 - 2] = 0
# 4 ms fade in, 0.4 s fade out
fi = int(0.004 * SR); mix[:fi] *= np.linspace(0, 1, fi)[:, None]
fo = int(0.4 * SR); mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
mix = mix / np.max(np.abs(mix)) * 0.7
mix = np.tanh(mix * 1.3) / np.tanh(1.3)
out = ROOT / 'audio' / 'mix-raw.wav'
with wave.open(str(out), 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(mix, -1, 1) * 32767).astype('<i2').tobytes())
print('wrote', out)
