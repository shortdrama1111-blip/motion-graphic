"""KFC app spec film, 34 s: temp score + SFX written in code (numpy only), MASTER-PROMPT.md §5.

Clock: 86.96 BPM (beat = 0.69 s), bar 1 at 0 s, so the deals lift (f414 = 13.80 s) is bar 6 beat 1 and the logo
(31.74 s) is beat 46. Sections:
  0.00-1.20  pad + soft pulse (never silence: low boom + air at 0.06)
  1.20-13.80 warm groove: kick, clap on 2/4, 16th hats (the reference's 172 feel), sub, pluck arp, pad
  13.80-31.60 lift: brighter pad, open hats, lead pluck
  31.60-31.74 the breath: music down 14 dB          31.74 logo: warm low hit + crunch tail, then the pad rings out
SFX: every visible move has a cause on screen (times = global, from the scene files).
VO: the user's Albanian recording goes in later (duck 9 dB under it); until then no guide voice.
Writes audio/mix-raw.wav, then python -I audio/mix.py && ffmpeg loudnorm → hf/assets/audio/mix.wav (-14 LUFS / -1 dBTP).
"""
import pathlib, wave
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
SR = 48000; DUR = 34.0; N = int(SR * DUR)
rng = np.random.default_rng(7)
L = np.zeros(N); R = np.zeros(N); SL = np.zeros(N); SR_ = np.zeros(N)
BEAT = 0.69
def beat(k): return k * BEAT


def add(sig, t0, gain=1.0, pan=0.0, bus='m'):
    A, B = (L, R) if bus == 'm' else (SL, SR_)
    i = int(round(t0 * SR))
    if i >= N: return
    s = sig * gain
    if i < 0: s = s[-i:]; i = 0
    s = s[: N - i]
    lp, rp = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    if s.ndim == 2:
        A[i:i + len(s)] += s[:, 0] * lp * 1.414; B[i:i + len(s)] += s[:, 1] * rp * 1.414
    else:
        A[i:i + len(s)] += s * lp * 1.414; B[i:i + len(s)] += s * rp * 1.414


def filt(x, lo=None, hi=None, slope=2):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); g = np.ones_like(f)
    if hi: g *= 1 / (1 + (f / hi) ** (2 * slope))
    if lo: g *= 1 / (1 + (lo / np.maximum(f, 1e-3)) ** (2 * slope))
    return np.fft.irfft(X * g, len(x))


def noise(d): return rng.standard_normal(int(d * SR))
def tt(d): return np.arange(int(d * SR)) / SR


def reverb(x, decay=1.6, wet=0.2, hi=6000):
    n = int(decay * SR); out = []
    for _ in range(2):
        ir = rng.standard_normal(n) * np.exp(-np.arange(n) / SR * 6.9 / decay)
        ir = filt(ir, hi=hi); ir[: int(0.012 * SR)] = 0; ir /= np.sqrt(np.sum(ir ** 2))
        m = len(x) + n
        out.append(np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(ir, m), m)[: len(x)])
    return np.stack(out, 1) * wet


def thump(f=48, d=0.25, dur=0.6):
    t = tt(dur); ff = f + 34 * np.exp(-t * 40)
    return np.sin(2 * np.pi * np.cumsum(ff) / SR) * np.exp(-t / d * 3)


def kick(g=1.0):
    t = tt(0.42); f = 48 + 80 * np.exp(-t * 30)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7)
    click = filt(noise(0.42) * np.exp(-t * 320), lo=1800, hi=7000) * 0.07
    return np.tanh((s + click) * 1.5) * g


def clap():
    d = 0.3; t = tt(d); x = filt(noise(d), lo=900, hi=7000); e = np.zeros(len(t))
    for o in (0.0, 0.01, 0.021): e += np.where(t >= o, np.exp(-(t - o) * 60), 0)
    e += np.exp(-t * 14) * 0.35
    return x * e * 0.6


def hat(op=False):
    d = 0.22 if op else 0.05
    return filt(noise(d), lo=7500, hi=15000) * np.exp(-tt(d) * (14 if op else 80))


def pad(freqs, d, att=0.4, rel=0.4, hi=1500):
    t = tt(d + rel); sig = np.zeros(len(t))
    for f in freqs:
        for det in (-0.08, 0.0, 0.07):
            ff = f * 2 ** (det / 12); ph = rng.uniform(0, 6.28)
            sig += sum(np.sin(2 * np.pi * ff * k * t + ph * k) / k ** 1.5 for k in range(1, 6))
    sig = filt(sig, lo=80, hi=hi)
    e = np.clip(t / att, 0, 1) * np.clip((d + rel - t) / rel, 0, 1)
    sig = sig * e / (len(freqs) * 3)
    return np.stack([sig, np.roll(sig, int(0.013 * SR))], 1)


def sub(f, d):
    t = tt(d); s = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * 2 * f * t)
    return np.tanh(s * 1.4) * np.clip(t / 0.005, 0, 1) * np.clip((d - t) / 0.02, 0, 1)


def pluck(f, d=0.6, bright=1.0):
    t = tt(d)
    s = (np.sin(2 * np.pi * f * t) + 0.35 * bright * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 8)
         + 0.15 * bright * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t * 14)) * np.exp(-t * 5)
    return s * np.clip(t / 0.002, 0, 1)


def whoosh(d, lo=300, hi=4000, peak=0.6):
    t = tt(d); p = t / d
    shape = np.where(p < peak, (p / peak) ** 2, np.exp(-(p - peak) / (1 - peak) * 4))
    return filt(noise(d), lo=lo, hi=hi) * shape


def tap():
    out = thump(150, 0.025, 0.08) * 0.6
    c = filt(noise(0.03), lo=2500, hi=9000) * np.exp(-tt(0.03) * 160) * 0.35
    out[:len(c)] += c
    return out


def tick(hi=9000):
    return filt(noise(0.03), lo=2500, hi=hi) * np.exp(-tt(0.03) * 170)


def crunch(d=0.32, n=46):
    """fried-chicken crunch: many tiny broadband cracks, dense at the start"""
    out = np.zeros(int(d * SR))
    for i in range(n):
        t0 = (rng.random() ** 2.2) * (d - 0.02); g = rng.uniform(0.3, 1.0) * (1 - t0 / d)
        k = filt(noise(0.012), lo=rng.uniform(900, 2500), hi=rng.uniform(5000, 11000)) * np.exp(-tt(0.012) * rng.uniform(250, 600))
        j = int(t0 * SR); out[j:j + len(k)] += k * g
    body = filt(noise(d), lo=200, hi=900) * np.exp(-tt(d) * 25) * 0.25
    return out[:len(body)] + body[:len(out)]


def pop(f=900):
    t = tt(0.09); return np.sin(2 * np.pi * (f + 600 * np.exp(-t * 60)) * t) * np.exp(-t * 45)


nt = lambda m: 440.0 * 2 ** ((m - 69) / 12)
# F major: Fmaj7 - Am7 - Bbmaj7 - C, one chord per bar
PROG = [(41, [53, 57, 60, 64]), (45, [57, 60, 64, 67]), (46, [58, 62, 65, 69]), (48, [55, 60, 64, 67])]
LIFT = 13.80; BREATH = 31.60; LOGO = beat(46)
arp = [65, 69, 72, 76, 72, 69, 72, 77]
lead = [77, 76, 72, 74, 77, 79, 76, 72]

# ---------------- music ----------------
add(thump(40, 0.4, 1.0), 0.06, 0.35)
t = tt(1.2); add(filt(noise(1.2), lo=5000, hi=13000) * np.sin(np.pi * t / 1.2) * 0.5, 0.06, 0.05)
nbeats = int(BREATH / BEAT) + 1
for k in range(nbeats):
    b = beat(k)
    if b >= BREATH: break
    if b < 1.2:
        add(kick(0.35), b, 1.0); continue
    lifted = b >= LIFT
    if k % 2 == 0: add(kick(0.85 if lifted else 0.7), b, 1.0)
    if k % 4 == 3: add(kick(0.45), b + BEAT / 2, 1.0)              # pickup into the bar
    if k % 2 == 1: add(clap(), b, 0.42 if lifted else 0.32)
    for q in range(4):
        tq = b + q * BEAT / 4
        if tq >= BREATH: break
        op = lifted and q == 2
        add(hat(op), tq, (0.06 if op else 0.04) * (1.0 if q % 2 else 0.7), pan=0.3 * (1 if q % 2 else -1))
for n in range(0, 12):
    t0 = beat(n * 4); root, ch = PROG[n % 4]
    d = min(4 * BEAT, BREATH - t0)
    if d <= 0: continue
    lifted = t0 >= LIFT - 0.01
    add(sub(nt(root - 12), d), t0, 0.30 if t0 >= 1.2 else 0.12)
    add(pad([nt(m) for m in ch], d, att=0.08, rel=0.05, hi=2400 if lifted else 1300), t0, 0.5 if lifted else 0.42)
for i in range(int(BREATH / (BEAT / 2)) + 1):
    t0 = 1.2 + i * BEAT / 2 - (1.2 % (BEAT / 2))
    if t0 < 1.2: continue
    if t0 >= BREATH: break
    n = int(t0 / (4 * BEAT)); shift = PROG[n % 4][0] - 41
    add(pluck(nt(arp[i % 8] + (shift if shift < 6 else shift - 12)), 0.45, 0.6), t0, 0.07, pan=0.35 * (1 if i % 2 else -1))
for i in range(int((BREATH - LIFT) / BEAT)):
    t0 = LIFT + i * BEAT
    if i % 8 in (3, 7): continue
    add(pluck(nt(lead[i % 8]), 0.6, 1.0), t0, 0.08, pan=0.15)
# riser into the lift, cut 70 ms before it
RL = 1.4; t = tt(RL); k2 = (t / RL) ** 2
add(filt(noise(RL), lo=1500, hi=10000) * k2 * 0.25, LIFT - 0.07 - RL, 1.0)
# logo: warm low hit + pad ring-out (F major add9), crunch tail
add(thump(36, 0.5, 1.4), LOGO, 0.9)
fin = pad([nt(41 - 12), nt(53), nt(57), nt(60), nt(67), nt(69)], 2.2, att=0.01, rel=0.01, hi=3800)
fin *= np.exp(-tt(2.21)[: len(fin)] / 1.4)[:, None]
add(fin, LOGO, 0.85)
add(pluck(nt(77), 1.8, 0.5), LOGO + 0.02, 0.07)

# ---------------- sfx ----------------
S = lambda sig, t0, g, pan=0.0: add(sig, t0, g, pan=pan, bus='s')
# 1 notifications (each rises: soft pop) and merge
for i, t0 in enumerate((0.1, 0.37, 0.64)): S(pop(1100 + 120 * i), t0 + 0.05, 0.10, -0.2 + 0.2 * i)
S(whoosh(0.35, 400, 6000, 0.7), 0.85, 0.22)
# 2 home card and tiles, punch-in, tap Zinger
for i in range(8): S(tick(7000 + 300 * (i % 3)), 1.3 + i * 0.03, 0.05, -0.4 + 0.1 * i)
S(whoosh(0.4, 200, 5000, 0.7), 1.95, 0.25, 0.1)
S(tap(), 2.67, 0.45); S(pop(1400), 2.7, 0.07)
S(whoosh(0.3, 600, 7000, 0.5), 2.95, 0.2)                    # tile lifts off
S(whoosh(0.3, 200, 5000, 0.8), 4.1, 0.35)                     # card up, red floods
# 5 wings: second box drops + crunch
S(whoosh(0.25, 300, 6000, 0.9), 4.93, 0.25)
S(thump(70, 0.06, 0.2), 5.17, 0.35); S(crunch(0.3), 5.17, 0.5)
S(tick(8000), 4.97, 0.08)                                      # stepper 1→2
# 6-7 stripe wipe, icon, tap, open
S(whoosh(0.45, 300, 9000, 0.8), 5.40, 0.4, -0.4)
S(whoosh(0.25, 800, 7000, 0.6), 6.15, 0.18, 0.2)              # narrows into the icon
S(tap(), 6.80, 0.45)
S(whoosh(0.35, 300, 6000, 0.6), 6.9, 0.3)                     # icon opens
S(tap(), 8.20, 0.4); S(tick(6000), 8.24, 0.08)                # Pikante
S(whoosh(0.3, 200, 5000, 0.8), 8.6, 0.3)                      # card lands on the plate
# 9-11 order, map, cards
S(tap(), 9.60, 0.45); S(pop(1300), 9.65, 0.06)
S(whoosh(0.5, 150, 4000, 0.4), 9.95, 0.35)                    # rise to the map
S(whoosh(0.5, 1500, 9000, 0.5), 10.25, 0.08)                  # route draws
S(thump(110, 0.04, 0.12), 10.62, 0.35); S(pop(900), 10.62, 0.06)   # pin drops
for i in range(3): S(whoosh(0.28, 500, 7000, 0.6), 11.03 + i * 0.06, 0.13, -0.5 + 0.5 * i)  # cards fan
S(whoosh(0.35, 300, 6000, 0.5), 11.95, 0.2)                   # Drive-thru forward
S(tap(), 12.70, 0.45); S(pop(1500), 12.73, 0.06)
S(whoosh(0.4, 150, 5000, 0.85), 13.36, 0.35)                  # card flies into the room
# 12-13 deals, flip, Merre, stripes, points
S(whoosh(0.3, 300, 6000, 0.6), 13.8, 0.2)
S(whoosh(0.45, 250, 6000, 0.5), 15.15, 0.35)                  # flip
for i in range(4): S(pop(1600 + 200 * i), 15.88 + i * 0.07, 0.04, -0.4 + 0.27 * i)  # sparkles
S(tap(), 16.33, 0.45); S(pop(1300), 16.36, 0.06)
S(whoosh(0.35, 300, 9000, 0.8), 16.56, 0.35, 0.3)              # stripe wipe
S(whoosh(0.3, 200, 4000, 0.5), 16.82, 0.2)                    # punch to the tray
S(pop(1700), 17.28, 0.08)                                     # +18
for i in range(6): S(tick(9000), 17.4 + i * 0.05, 0.05, 0.3)
S(whoosh(0.3, 200, 5000, 0.85), 17.85, 0.25)                  # zoom into the ring
# 14-18 ring, tile, list, tick, bag
for i in range(18): S(tick(8000 + 200 * (i % 3)), 18.25 + 1.1 * (i / 18) ** 0.8, 0.045, -0.2 + 0.4 * (i % 2))
S(pop(1200), 19.36, 0.08)                                     # lands on 3,500
S(whoosh(0.3, 600, 7000, 0.6), 19.5, 0.2)                     # ring collapses → tile
S(whoosh(0.3, 300, 5000, 0.6), 20.1, 0.2)                     # tile slots in
S(tap(), 21.33, 0.45)
S(whoosh(0.25, 300, 6000, 0.9), 21.75, 0.25)
S(thump(90, 0.05, 0.15), 21.95, 0.4); S(pluck(nt(84), 0.5, 0.5), 21.97, 0.06)   # big tick
S(whoosh(0.25, 600, 7000, 0.6), 22.4, 0.18); S(tick(7000), 22.6, 0.1)           # tick → toast
# 19-21 collage, title hit, review
S(whoosh(1.4, 200, 5000, 0.5), 23.05, 0.25, -0.3)            # camera slide
for i, t0 in enumerate((23.28, 23.44, 23.60)): S(pop(1300 + 150 * i), t0, 0.06)
S(whoosh(0.4, 1500, 9000, 0.8), 24.98, 0.1)                  # sparkle flies
S(thump(60, 0.08, 0.3), 25.32, 0.45); S(crunch(0.4, 60), 25.32, 0.6)   # title hit
S(whoosh(0.3, 300, 6000, 0.8), 26.2, 0.25)                   # fold into the card
for i in range(5): S(pop(1500 + 120 * i), 26.69 + i * 0.1, 0.05)        # stars
for i in range(36): S(tick(7000 + 500 * (i % 3)), 27.03 + i * 0.025, 0.035, 0.2 * ((i % 3) - 1))  # typing
S(tap(), 28.24, 0.45); S(pop(1400), 28.27, 0.06)
S(whoosh(0.25, 600, 7000, 0.6), 28.33, 0.12)                 # toast
S(whoosh(0.35, 150, 5000, 0.85), 28.45, 0.4)                 # push through into the hero
# 22-23 hero, heart, breath, logo
for i in range(4): S(tick(6000), 29.38 + i * 0.16, 0.04)     # words write on
S(thump(80, 0.05, 0.2), 29.9, 0.25)                          # "qejf." lands
S(pop(1100), 30.3, 0.06)                                      # heart
S(crunch(0.6, 40), LOGO + 0.02, 0.35)

# ---------------- breath + master ----------------
gain = np.ones(N)
b0 = int(BREATH * SR); b1 = int(LOGO * SR)
gain[b0:b1] = 10 ** (-14 / 20)
k = int(0.03 * SR); gain = np.convolve(gain, np.ones(k) / k, mode='same'); gain[-k:] = 1
mus = np.stack([L, R], 1) * gain[:, None]
sfx = np.stack([SL, SR_], 1)
mix = mus + reverb((L + R) / 2 * gain, 1.4, 0.14) + sfx * 0.9 + reverb((SL + SR_) / 2, 1.0, 0.1)
fi = int(0.004 * SR); mix[:fi] *= np.linspace(0, 1, fi)[:, None]
fo = int(0.4 * SR); mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
mix = mix / np.max(np.abs(mix)) * 0.75
mix = np.tanh(mix * 1.4) / np.tanh(1.4)
out = ROOT / 'audio' / 'mix-raw.wav'
with wave.open(str(out), 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(mix, -1, 1) * 32767).astype('<i2').tobytes())
print('wrote', out)
