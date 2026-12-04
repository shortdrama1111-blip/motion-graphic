# MASTER PROMPT v1 — KFC app spec film, 34 s, "a busy day, a little tastier"

> Recreation of warmblu.studio's McDonald's app launch reel (`ig-personal/references/A-ai-only/warmblu.studio-mcd-app-launch.md`),
> shot for shot at its own timing, translated into the KFC world. Portfolio piece: it must look like a studio made it.
> Approved inputs: beat sheet `ig-personal/posts/2026-12-04-kfc-albania/brief.md`, VO script `…/vo-script.md` (Albanian, recorded by the user),
> plates + products `ig-personal/media/posts/kfc-albania/plates/` (P01–P08, K1–K8), official logo `brand/KFC_Logo_2026.svg` (rules in `brand/RULES.md`).
> Build: HyperFrames in `hf/`, style preset `photoreal-hybrid` + the reference's flat-red UI scenes. Audit with `ideas/audit-2026-12-02/motion.py`.

---

## 0. Format and global rules

1. **9:16, 1080×1920, 30 fps, 34.0 s = 1020 frames.** H.264 + AAC, −14 LUFS / −1 dBTP.
2. **Timing = the reference.** Every beat starts on the reference's cut (table §2). When the user's VO arrives, the picture moves to the voice
   (`start = beat − onset`), never the voice to the picture. Until then, `audio/guide-vo.wav` (Kokoro read of the script) is only a timing guide.
3. **Screen to screen is always continuous.** Each new screen is born from an object of the previous one (§3). No fade to an empty frame.
4. **Nothing ever stops.** Every hold has a drift (2–4 %/s push or 3–6° orbit) and ≥ 2 layers moving at different depths. Text holds still only while read.
5. **The flat red is alive.** Red scenes are `#F5002B` with: a radial lift behind the hero (+8 % L), a giant outline word at 5 % opacity sliding opposite the camera,
   2.5 % grain re-seeded every 2 f, and the **bucket stripes** as a slow vertical band at the frame edge in some beats. (Break from bible "never flat": the reference
   is flat red on purpose; we keep its graphic punch but never a dead fill.)
6. **Albanian on screen**, English only in the slogan and the spec line. Check every glyph (ë, ç) renders in both fonts before the look test.

## 1. Look

| Element | Spec |
|---|---|
| Red | `#F5002B` (from the official logo). Dark red for depth `#B8001F`. |
| Cards | cream `#FFF8F0`, radius 28 px, shadow `0 18px 40px rgba(60,0,10,.28)` + 1 px inner highlight; on photo plates add a 6 % red spill on the shadow side |
| Titles | two-line "small word / **big word.**" (like "Your **usual.**"): line 1 Inter 700 at 64 px, line 2 **Archivo Black** 150–190 px, white on red / red on cream, always ending with a full stop |
| UI text | Inter 400/700, 28–40 px; buttons red pill with white text; toggles red |
| Stripes | the brand device: vertical red/white stripes, stripe width 1/14 of the frame, used for the wipe (#6), the deal arcs (#12), the receipt edge (#19) |
| Cursor | white hand cursor with 3 px black outline, soft shadow; every tap = scale 0.9 for 4 f + a cream ripple ring (border only, no fill) |
| Products | K1–K8 cut out from white (soft matte, keep contact shadow as a separate 40 % multiply layer) |
| Plates | P01–P08 graded together: warm highlights, red mids, lifted blacks +3; table/counter edges cleaned (P01, P04, P05) |
| Grain/vignette | 2.5 % grain, 10 % vignette on plates only |

Rhythm: fast in the order (≈1 s per screen), slower on deals (3 s) and the hero (2.6 s), a 150–250 ms breath before the logo.

## 2. Shot list (global time; frames in brackets)

| # | Time (f) | Screen | What moves | Into the next (carried object) | VO (user) |
|---|---|---|---|---|---|
| 1 | 0.00–1.20 (0–36) | **P01** booth, phone on the table | f0 already moving: push-in 6 % over 36 f. Three glass notifications rise from the phone one after another (f4, f12, f20), each a frosted card with app icon, name, one line: "Maya · A e dërgon versionin e fundit?", "Alex · Dy ndryshime të shpejta për sot", "Kalendari · Takimi u shty në 12:30". Slight 3D tilt, parallax over the booth. | The three cards **stack and merge** into one card (f28–36) that grows toward camera and becomes the Home card. | "Disa ditë duan pak më shumë shije." |
| 2 | 1.20–2.22 (36–67) | Red. **Home card**: KFC logo (small, top right), "Mirëdita. / Çfarë të pëlqen sot?" and a 2×4 grid: Koshi (K1), Zinger (K2), Krahë pikantë (K3), Patate (K4), Popcorn (K5), Twister (K6), Sallatë lakre (K7), Pije (K8), each with a red "+" | Tiles pop in row by row (2 f apart, overshoot 1.06). Cursor enters from bottom right. | punch-in 1.6× on the grid | |
| 3 | 2.22–3.30 (67–99) | Home, close | Tap "+" on **Zinger** (f80) → "+" turns into ✓, tile tints cream-yellow. | The Zinger tile **lifts off** as its own card (shared element) | |
| 4 | 3.40–4.37 (102–131) | cream card "Si / **zakonisht.**" | Zinger hero, stepper "1", slow drift; cursor waits. (Fill 99–102 with the lift.) | card slides up, red floods in from the bottom | "Si zakonisht." |
| 5 | 4.37–5.70 (131–171) | Red, type-as-hero "krahë / **ekstra.**" | Wings box K3 big (55 % width), camera orbits 10°, dark-red disc behind. Stepper 1→2 at f150: a **second wings box drops in** beside the first with a squash + contact shadow. | the **stripe wipe** starts from the boxes' stripes | "Me krahë ekstra?" · "Aha." |
| 6 | 5.70–6.20 (171–186) | **Stripe wipe** | Vertical red/white stripes sweep across the frame (left→right, slight perspective), each stripe 1 f later than the last. | stripes **narrow into the app icon** (white square, official logo) | |
| 7 | 6.25–7.30 (187–219) | White, the app icon | Icon zooms out to phone-icon size; cursor taps it (f204); icon squashes and **opens** (scale up, white → cream). | icon opens into the customise card | |
| 8 | 7.50–9.05 (225–271) | cream card "Bëje / **tënden.**" | Zinger + options: "Receta origjinale / **Pikante**" segmented toggle (tap Pikante at f246, red slides across), "Djathë ekstra" ✓, "Marule" ✓, red pill "Ruaj". Push-in. | card shrinks and **lands on the plate** as the order card | "Me aplikacionin KFC, bëje si ta duash…" |
| 9 | 9.05–10.00 (271–300) | **P02** hands + bucket on red table | Order card rises over the plate: "Porosia jote" · Zinger ×1 · Krahë pikantë ×2, red pill "Porosit që përpara" → tapped f288 (✓ in the pill). Plate push 4 %. | camera **rises out to a map** (zoom-out through a white flash-free dissolve of the card into the map tile) | "…dhe porosite që përpara." |
| 10 | 10.00–11.02 (300–331) | flat map (code-drawn: light-grey streets, a river, Tirana street grid, no real shop names) | Search bar "Gjej një KFC", blue route draws to a red pin with the logo; drone tilt 15° → 0°. | the pin **opens into the pickup cards** | |
| 11 | 11.02–13.80 (331–414) | Red, three photo cards | **P05** "Në banak", **P07a** "Drive-thru", **P07b** "Dërgesë" fan out like a hand of cards, then "Drive-thru" comes forward and tilts in 3D; tap → pill "Drive-thru u zgjodh" ✓. | the chosen card **flies back into the plate** of the restaurant | "Merre si të vjen më mirë." · "Oh, bukur." |
| 12 | 13.80–16.75 (414–503) | **P03** the sunlit room | Card "Oferta vetëm në / **app.**" (K1 + K4 + K8 composition) floats with parallax; at f455 it flips into the deal card **"Koshi për Dy"** with two **stripe arcs** rising around the bucket like a smile, small sparkles; quantity "− 1 +", red pill "Merre". | stripe wipe (short, 8 f) | "Gjej oferta për t'i ndarë me shokët." |
| 13 | 16.75–18.05 (503–542) | **P04** hand holds the blank card over the tray | Points card composited onto the blank card (corner-pinned, follows the plate's push 1.4× to make it big): "KFC Rewards · 2,400 pikë", fries thumbnail, "Tjetra: patate"; "+18" floats up. | the card **zooms into its ring** | "Dhe mblidh pikë…" |
| 14 | 18.05–19.57 (542–587) | cream, progress ring | Ring fills, counter 2,496 → 3,500 (eases out, lands on "preferuarat"), the dot travels the ring. | the ring **collapses into the reward tile** | "…për të preferuarat e tua." |
| 15 | 19.57–20.23 (587–607) | tile "Patate · 3,500 pikë" | zoom-out with a soft white glow (no flash) | tile slots into the list | |
| 16 | 20.23–21.93 (607–658) | **P04** (wider) | "Zgjidh / **shpërblimin.**" list: Patate 3,500 · Krahë 5,000 · Zinger 7,000; tap Patate (f640), row tints. | the row **becomes a big ✓** | |
| 17 | 21.93–22.47 (658–674) | **P05** counter | big red ✓ pops (overshoot), plate push | ✓ shrinks into the toast | |
| 18 | 22.47–23.03 (674–691) | **P05** the bag hand-over | Official logo composited on the blank bag (perspective-matched, multiplied, 90 %); toast "Porosia u mor. ✓" | the toast **slides into the collage** | "Kjo po." |
| 19 | 23.03–25.32 (691–760) | Red collage | Camera slides left across: "Orari i sotëm" (10:00 Takim ekipi ✓ · 12:00 Afati ✓ · **12:30 Pushim dreke ✓**), **P06** selfie with a "Pushimi i drekës, i zgjidhur." chip, receipt "Porosia u krye · #024" with a stripe edge. A crumb-sparkle flies to the title. | the sparkle **lands on the "C" of the next title** | "Kështu, një ditë e ngarkuar bëhet pak më e shijshme." |
| 20 | 25.32–26.50 (760–795) | Red, type-as-hero "Pak më / **e shijshme.**" | crumbs burst from the hit, the word breathes 1.03; outline giant word behind | the title **folds into the review card** | |
| 21 | 26.50–28.98 (795–869) | cream "Shkruaj një vlerësim" card | 5 stars fill one by one (3 f apart), text types "Krokante, e nxehtë dhe gati në kohë.", photo chips (K2, K3), pill "Publiko" tapped → toast "Vlerësimi u publikua ✓". | push **through the card** into the hero plate | |
| 22 | 28.98–31.60 (869–948) | **P08** hero from above | Slow drift + 3° rotate; "Pak më shumë / **qejf.**" writes on (word by word); a heart floats up from the drumstick. | 150 ms breath: music thins −14 dB, plate fades to red | "Një prekje e vogël. Pak më shumë qejf." |
| 23 | 31.75–34.00 (953–1020) | Red, **official logo** | Logo scales 0.6 → 1.0 (ease-out, pixel-exact at rest from f975); "It's finger lickin' good." under it; "Shkarko aplikacionin KFC"; bottom small "Spec ad · not affiliated with KFC". | end | "KFC. It's finger lickin' good." |

Anchors: f36 Home · f80 tap Zinger · f150 second wings · **f171 stripe wipe** · f204 icon tap · f288 order · f414 room · f455 deal flip · f542 ring · f658 ✓ · f691 collage · f760 title hit · f869 hero · **f953 logo**.

## 3. Transitions (all carried)

1. Notifications **merge** into the Home card (1→2). 2. **Punch-in** (2→3). 3. **Shared element**: tile lifts into its own card (3→4).
4. **Flood** of red from below (4→5). 5. **Stripe wipe** (5→6, 11→12 short, 12→13). 6. Stripes **narrow into the icon**, icon **opens** (6→7→8).
7. Card **lands on a plate** (8→9, 11→12). 8. **Rise to map** (9→10), pin **opens** into cards (10→11). 9. Card **zooms into its ring** (13→14), ring **collapses into a tile** (14→15).
10. Row **becomes a ✓**, ✓ **becomes a toast** (16→17→18). 11. **Camera slide** across the collage (19). 12. Sparkle **lands on a letter** (19→20).
13. **Push through** the card into the hero (21→22). 14. Breath and logo (22→23).
Every transition: motion blur on (4–8 sub-frames, Float32), 8–12 f, the cut hidden on the fastest frame. No zoom-blur whip on every cut (bible).

## 4. Supporting animations

- **Orbiters:** on red scenes 2–4 product cut-outs (small, 30 % blur, depth) drift slowly behind the hero card.
- **Micro-UI:** tap ripple on every press, stepper digits roll, ✓ draws as a stroke, counters roll, toasts slide with a 1-bounce.
- **Plates breathe:** every plate has a 3–6 % push and a slow light sweep on glossy surfaces (table, tray).
- **Beat sync:** one element reacts on every downbeat of the music (scale 1.04 for 2 f, ease back 8 f).

## 5. Sound

- Music: light, warm pop at the reference's tempo (~86/172 BPM), from the free library or a code score; a lift at f414 (deals) and a thin-out at f948.
- VO: the user's recording (narrator + three reactions), cleaned (HP 80 Hz, gentle de-noise, no time-stretch), music ducked 9 dB under the voice.
- SFX: few, designed: soft paper/whoosh on carried transitions, a crunchy hit on the wings drop (f150) and the title hit (f760), a soft tap on presses (no UI dings/jingles: bible).
- Logo: lands after the breath with a low warm hit + a crunch tail; silence under the spec line.
- Master −14 LUFS, LRA 5–8 LU; re-measure after the AAC encode.

## 6. Build order and QA

1. Prep: grade + clean P01–P08 (`tools/prep_plates.py` pattern), cut out K1–K8, logo to PNG at the needed sizes (Lanczos), map drawn in code.
2. **Look test first: f414–f542 (deals → points, the hardest 4.3 s with plate + flip + stripe arcs + corner-pin)** on stills every 0.25 s, approved by the user before the rest.
3. Full build scene by scene, 720p previews with the guide VO.
4. Swap in the user's VO, re-time anchors to the words, final 1080p.
5. QA: `motion.py` audit (near-still ≤ 10 %, outside the logo ≤ 8 %; no hold > 0.5 s), contact sheet every 0.25 s and 10 fps strips across each hand-over,
   side-by-side grid with the reference at the same beats, glyph check (ë, ç), logo pixel-exact at rest, spec line present.
