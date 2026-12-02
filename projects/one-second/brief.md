# Brief — One Second

- **Slug:** one-second
- **Goal / message:** Everything that happens on Earth in a single second, ending on "Make it count." A general, brand-free piece built to test the 2026-12-02 audit rules.
- **Platform & format:** 9:16 1080x1920 and 16:9 1920x1080 (a real re-layout, not a crop), 30 fps, H.264 + AAC
- **Duration:** 15 s
- **Assets provided:** none. Everything is procedural (canvas) with fonts from `assets/fonts` and a code-written score and SFX.
- **Style preset:** `dark-hero-stage`: near-black stage, warm amber hero light (#FFB23F), one cool accent for light (#9FE4FF), fine grain.
- **Must-hit bible elements (audit 2026-12-02):**
  - The camera always moves, with no hold longer than 0.5 s.
  - Scale changes every beat (macro → planet → surface → planet → orbit → type).
  - The hero is always the brightest point; the rest stays dark.
  - Transitions are carried by an object, never faded to empty: the ECG line becomes Earth's horizon, and Earth becomes the full stop of the last line.
  - Rhythm goes fast-fast-fast-STOP.
  - The mix breathes: quiet open, build, silence, hit, LRA 5–8.
  - Frame 0 is already moving and the hook lands at 0.2 s. The logo/hero line comes after a silence.
- **Skills to use:** deterministic-canvas-renderer, threejs-continuous-camera (log-space zoom idea, in 2D), type-rise-blur-exit, ten-basic-moves (count-up), light-to-ink (Earth → "."), impact-hit (no flash), premium-sfx, sfx-cue-mix-master, contact-sheet-review.

## Beats (120 BPM, beat = 0.5 s)
| # | Time | Visual (scale) | Text on screen | Sound | Skill / rule |
|---|---|---|---|---|---|
| 1 | 0.00–1.50 | MACRO: amber ECG trace races across the black frame; spike at 0.20 s | **ONE SECOND.** (hero, huge) | low air + heartbeat thump 0.20 | hook ≤0.2 s, type-rise |
| 2 | 1.50–3.00 | ECG still close; second spike on the 2.0 downbeat; camera starts pulling back | Your heart beats **once.** | thump 2.0, riser starts | carry object |
| 3 | 2.60–3.40 | PULLBACK: the ECG line flattens and bends into Earth's glowing horizon; night globe appears under it | — | whoosh into kick | one-move transition |
| 4 | 3.40–6.00 | PLANET (globe fills ≥60%, cropped): 44 lightning flashes accelerate across the night side | **44** lightning strikes | crackles panned by x, pulse | count-up, fast-fast |
| 5 | 6.00–7.50 | SURFACE (push in 2.6×): 4 warm lights born one per beat, ring on each | **4** people are born | 4 soft bell plucks | scale change |
| 6 | 7.50–10.00 | PLANET (pull back): a light comet whips around Earth 7.5 times | Light circles Earth **7.5×** | shimmer sweep | fast |
| 7 | 10.00–12.00 | ORBIT (zoom out ×30): Sun glow at the edge, Earth a dot tracing an amber arc | Earth travels **30 km** | low swell | wide |
| 8 | 12.00–12.40 | STOP: everything slows, the trail fades, the dot hangs | — | **silence** | breath before hit |
| 9 | 12.40–15.00 | TYPE: the Earth dot cools into the full stop of **Make it count.**; slow drift; source line | Make it count. | deep hit + chord, tail | light-to-ink |

Sources line: "Sources: NOAA (lightning ≈44/s), UN WPP 2024 (≈4.3 births/s), light 299,792 km/s ÷ 40,075 km, Earth orbit 29.8 km/s."

## Open questions
- Copy language: English by default; an Albanian version is a copy swap in `engine.js`.

## Build notes
- Engine: `web/engine.js` (`renderFrame(t)`), rendered with `python render.py <169|916> <out.mp4>`; stills with `--times`; `python render.py 169 cues` writes `cues.json` for the mixer.
- Audio: `python audio/mix.py`, then master: `ffmpeg -i audio/mix-raw.wav -af "volume=4.2dB,aresample=192000,alimiter=limit=0.84:attack=2:release=60:level=false,aresample=48000" audio/mix-master.wav`.
- v1 measured: −13.9 LUFS, −1.5 dBTP, LRA 3.9 (15 s is short for LRA; the per-second range runs −34 to −11 dB). Near-still 1.6 s of 15.
