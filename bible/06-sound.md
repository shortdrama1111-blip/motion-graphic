# 06 — Sound

> Status: PARTIAL — method-level rules filled; house-specific values still open.

- Music genre / energy / BPM range:
- SFX palette (whooshes, pops, clicks, risers, impacts):
- Hit points (what gets a sound):
- Voiceover style:
- Loudness target (e.g. -14 LUFS for social):

## Rules from references
- **Fewer sounds in brand ads with music (KFC, 2026-12-04, user: "too many, annoying"):** ticks on tiles, typing, counters, stars and pops were too much. Keep presses (soft tap), the big carried transitions (dark whoosh) and 2–3 hits; let the music carry the rest. The rule below is for SFX-only pieces with no music bed.
- **Every visible move has a sound** (WhatsApp ad: 95 cues in 24 s). Tie sounds to the brand: ticks/bleeps for a messenger, alert chime for payments.
- Music: cut on the song's own downbeats with 15 ms crossfades; leave out the vocal stem. Or write the score in code (chords, pads, arp, sidechain) so it fits exactly.
- Duck music −10 to −11 dB under every word (voice envelope, 250 ms smoothing); carve 0.9–4.2 kHz while voice speaks. **Voice ≥12–15 dB above music in 1–4 kHz**, measured.
- Risers cut ~70 ms before the hit so nothing touches it. Never start the film in silence — a faint low boom + air at 0.06 s.
- Sonic logo = the brand's own sound resolved (e.g. the alert chime as C5–F5, then A5).
- Counters: one keystroke per digit change, rate follows the ease, alternating L/R; a "receive" tick when the count lands. Pan cues by x position.
- **Master:** −14 LUFS integrated, true peak ≤ −1 dBTP (oversampled limiter), 4 ms fade-in; re-measure after AAC encode. Voice bus ≈ −16 LUFS.
- **AI-video take audio (MAGI-2, 2026-12-04 panettone-poc, approved):** the model's audio carries a 20–900 Hz murmur that pulses with motion. Keep the take audio (bells, foley) but run filter E on every take: `highpass=f=750:poles=2,highpass=f=750:poles=2,lowpass=f=10000,afftdn=nr=24:nf=-40:tn=1,agate=threshold=0.035:ratio=8:attack=2:release=140:range=0.03`, ~−22 LUFS per clip, then sidechain-duck the music under the take bus. Dropping the take audio entirely lost the story sounds (Santa's bell).
- **Free music:** Pixabay Music; open each track page and skip any marked "Content ID Registered" (claims on IG/YouTube). Pick by structure when you cannot listen: measure beat period/phase and section hits, then cut the song on bar lines (15 ms crossfade) so a section re-entry lands on the reveal.
