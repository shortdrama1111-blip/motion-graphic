# Brand app ad, recreated from a reference (UI cards over brand colour + photo plates)

- **Category:** pipeline / product
- **Engine:** HyperFrames (HTML + GSAP), OpenCV for prep, numpy for the score
- **Source:** `projects/kfc-albania/` (2026-12-04), a KFC Albania spec ad recreated shot by shot from warmblu.studio's McDonald's app launch.
  User: "really lovely … the whole, not just the idea but how it was handled … a luxury result". **It is the quality bar for this kind of video.**
- **Bible rules it follows:** 04-transitions (every screen born from an object of the last), 07-do-dont (nothing ever stops), 06-sound (few sounds), preset `brand-app-world`

## What it looks like
34 s, 9:16, 23 shots (~1.5 s each). Cream app cards live in two worlds: the **brand's flat colour** (alive: a radial lift, a giant outline word at 7–10 %, grain)
and **photo plates** of the brand's real places (a booth, a tray, a counter). The camera never cuts to an empty frame: a notification stack grows into
the Home card, a tile lifts off as its own card, the brand's pattern (the bucket stripes) wipes the screen and narrows into the app icon, the icon opens
into the next card, a card lands on a plate, the camera rises from the plate to a map, a pin opens into photo cards, a card flies into the next room,
a card in a hand (corner-pinned) zooms into a ring, the ring collapses into a tile, a row's tick grows into a big tick, the tick shrinks into a toast.
Ends on the official logo after a 150 ms breath, with "Spec ad · not affiliated with X".

## How to build it (the order that worked)
1. **Break down the reference** to the frame (`ig-personal/references/A-ai-only/<acc>-<slug>.md`): every cut, what each screen holds, the carried object
   between screens, the VO transcript with times, loudness. Scene detection: `ffmpeg -hide_banner -nostats … showinfo`.
2. **Beat sheet at the reference's own timings** (`posts/<date>-<slug>/brief.md`): one row per shot, original → our brand, transition, VO.
   Swap the reference brand's own object for **ours** (McD arches → KFC bucket stripes) and use it 3×: the wipe, around the hero product, as a card edge.
   User approves the beat sheet.
3. **Plates and products, made by the user** from our prompts (`prompts/plates.md`): plates P01–P08 (people, places, hands holding a *blank* card or bag,
   no text, no logos) and product packshots K1–K8 on white. Check every AI image for invented lettering, fake logos, borders; give edit prompts.
4. **Official logo only** (vector from the brand's site or Wikimedia "Source: brand.com"), `brand/RULES.md`: scale and opacity only, never recolour.
5. **Prep in code** (`projects/kfc-albania/tools/prep.py`, `fix_cutouts.py`):
   - cut-outs with grabCut (init = non-white or saturated), fill holes, then **drop the grey floor shadow**: keep only the convex hull of the
     saturated pixels in the bottom 30 % of the object, plus a second pass that removes grey (S < 38, V < 238) pixels in the lower part;
   - **blank card in a hand → corner pin**: find the white quad (HSV V > 200, S < 40 in a ROI, `approxPolyDP`), shrink 0.97 about its centre,
     solve the 8-parameter homography in JS and set it as CSS `matrix3d` on the DOM card; **thumb matte** = non-card pixels inside the quad,
     put back on top of the card as a PNG.
6. **MASTER-PROMPT.md** (frame-exact spec: format, look table, shot list with frames, transitions, supporting animations, sound, build order). Show it, get OK.
7. **Look test the hardest 4 s first** (here: plate + 3D flip + arcs + stripe wipe + corner pin), stills every 0.25 s + a short MP4. User approves the look.
8. **Full build, one composition per group of beats** (`hf/compositions/open|wings|order|look|rewards|day|end.html`), mounted in `index.html` at the
   reference's times. Snapshot each group as you go; read the sheets like a client.
9. **Sound in code** (`audio/mix.py`): warm pop score at a tempo where the main lift and the logo fall on the grid, a 1.4 s riser cut 70 ms before
   the lift, music −14 dB for the breath, a low warm hit + crunch tail on the logo. **Few SFX** (see below). −14 LUFS.
10. **Audit** (`ideas/audit-2026-12-02/motion.py`), contact sheet at 2 fps of the whole film, then the user's VO (picture moves to the voice).

## Recipes (copy from `projects/kfc-albania/hf/compositions/`)
| Move | Where | Key |
|---|---|---|
| Notifications merge → card grows | `open.html` | 3 glass cards rise from the phone, slide under the first, card scales 0.42 → 1 out of the stack |
| Punch-in onto one tile | `open.html` | `transform-origin` = the tile centre in card px, then scale 1.6 + translate the tile to screen centre; the cursor target is computed from that |
| Shared element | `open.html` | next card starts at the tile's on-screen size (scale 0.69) and centre, old card fades in 0.12 s |
| Drop + squash | `wings.html` | second box from y −1500, power2.in, scaleY 0.86 / scaleX 1.08 yoyo 2 f, whole hero group dips 14 px |
| Brand-pattern wipe → icon | `wings.html` | stripes scaleY 0 → 1 staggered 0.018 s; the stripe field `clip-path: inset(… round 85px)` shrinks to the icon rect; icon fades in on top |
| Icon opens into a card | `wings.html` | card scaleX/scaleY from icon size, opacity snap in 0.06 s, content fades 0.25 s later |
| Segmented toggle | `wings.html` | red knob x 0 → 390, two text layers crossfade (white on red / dark on cream) |
| Rise to a map | `order.html` | plate group scale → 0.55 + fade; SVG map (tilted street grid, river, parks, no names) scale 1.7 → 1, rotateX 18 → 0; route = two dashoffset paths (white casing + red) |
| Pin opens into a fan of photo cards | `order.html` | cards from the pin point at scale 0.12 → fan (−11°, 0, 11°); the chosen one comes forward (scale 1.22, rotateY, z 80), tap → label turns red "… u zgjodh ✓" |
| 3D flip card | `look.html` | `preserve-3d`, two faces with `backface-visibility: hidden`, rotateY 180 in 0.42 s with a 0.94 scale dip |
| Corner-pinned card in a hand | `look.html` | homography → `matrix3d`, plate framed so the card centre lands at (540, 900), punch-in power3.in into the next scene |
| Ring counter | `rewards.html` | dashoffset arc + dot group rotated with `svgOrigin`, counter `onUpdate` textContent; scale the **group** (one transform-origin), never siblings with one px origin |
| Row tick → big tick → toast | `rewards.html` | row's tick scales 7×, cut to the plate with a 420 px tick (back.out), then the tick scales 0.19 to the toast's icon position |
| Logo on a plate object | `rewards.html` | official SVG placed on the blank bag face at 0.92 opacity (measure the face on a gridded crop first) |
| Camera slide across a collage | `day.html` | one 2600 px strip, x 0 → −1520 power2.inOut; items enter with back.out as they come into frame |
| Sparkle lands on a letter → title hit | `day.html` | star flies to the first letter, title scale 1.3 → 1 back.out(2.2) + 14 crumbs on deterministic angles |
| Typed review + stars | `day.html` | stars scale 0 → 1 every 0.1 s, `slice(0, n)` typing in 0.9 s, publish → toast drops |
| Push through a card | `day.html` → `end.html` | card scale 2.8 + fade in 0.26 s power3.in; next plate starts at scale 1.3 and settles |
| Breath → logo | `end.html` | red layer fades over the plate in 0.15 s; logo 0.6 → 1 in 0.7 s, slogan, CTA pill, spec line |

## Watch-outs (each one cost a pass)
- **Ids are global across scenes**: prefix them per scene (`o-`, `w-`, `r-`, `e-`, `d-`, `n-`). Class selectors are scoped to the scene's timeline.
- A tween starting later needs `immediateRender: false`, and an element that must stay hidden until then needs `opacity: 0` in CSS.
- One transform-origin in px means a different point for every sibling box: wrap them in a group and scale the group.
- An element waiting off-screen above must be far enough (−1500, not −1100), or it peeks in at the top.
- Mid-transition overlaps look muddy in stills: snap the incoming card's opacity in ≤ 0.06 s and fade the old one in ≤ 0.12 s.
- **Every button the hand goes to gets pressed.** If the cursor hovers a button and leaves, viewers read it as a mistake ("Shto në shportë" with no tap).
- Keep cards inside y ≈ 150–1500 for the IG Reels UI; the end card's spec line at about y 1500.
- Fast notifications are fine (the reference does the same) even though the checker flags them as unread.

## Sound (user feedback 2026-12-04)
v1 had a sound on every move (ticks on tiles, typing, counter, stars, pops): the user found it **too many and annoying**.
v2: only **presses** (a soft tap at 0.22), **big carried transitions** (dark whoosh 200–3500 Hz at 0.10–0.18), and **three hits** (the wings drop with a
crunch, the title hit, the logo), SFX bus × 0.7, light reverb. The music carries the rest.

## Voice-over (user feedback 2026-12-04)
- English: free Kokoro (`audio/vo/take.py`, narrator bm_george 0.92 as **one** continuous read, reactions af_heart), cut at the take's own pauses.
- Albanian: every free engine was rejected; **ElevenLabs `eleven_v4`** with the user's OK (George narrator + Sarah reactions, 2 takes each, ~900 credits)
  was approved for posting. It returns word timings: cut each line at the take's pauses (`silencedetect -38 dB`), take the best take per line,
  and split a long line so its key word lands on its picture ("porosite" on the order tap, "qejf" on the big word). A slogan that runs past the end: atempo 1.15.
- Picture stays, voice moves: `audio/mix_sq.py` places lines on the existing cut; music ducked 9 dB under the voice. Check clarity with `ig-personal/tools/vo_check.py`.
