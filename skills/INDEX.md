# Skills Index

Reusable motion techniques. One file per skill, named `kebab-case.md`, using `_TEMPLATE.md`.

| Skill | Category | Engine | Summary |
|---|---|---|---|
| [continuous-light-thread](continuous-light-thread.md) | carrier | Canvas 2D | One light that does every job; stroke+shadow+spill; screen-space hand-over, never two heads |
| [deterministic-canvas-renderer](deterministic-canvas-renderer.md) | pipeline | Node+Playwright+ffmpeg | `renderFrame(t)` → PNG → ffmpeg; stills mode; per-scene renders |
| [motion-blur-float](motion-blur-float.md) | finishing | any | Sub-frame averaging in Float32; 1/4–8/16 samples |
| [threejs-continuous-camera](threejs-continuous-camera.md) | camera/3D | three.js | One `camAt(t)`, Bézier blends, log-space push, fog floor, DOF |
| [type-rise-blur-exit](type-rise-blur-exit.md) | type | any | Mask rise with early alpha; in-place blur/track exit; underline variants |
| [logo-reveal](logo-reveal.md) | brand | any | Wedge trace, soft-edge wipe, logo out of silence; pixel-exact rules |
| [impact-hit](impact-hit.md) | accent | any | Decaying shake, scale punch, shards, shockwave, no flash |
| [dot-matrix-map](dot-matrix-map.md) | data/world | Canvas/three.js | Dot-grid land, great-circle arcs, weighted city ripples |
| [emerge-from-light](emerge-from-light.md) | transition | three.js | Object grows out of the light on the camera ray |
| [match-white-handover](match-white-handover.md) | transition | three.js | Push into a card face → pixel-matched page |
| [vo-first-timing](vo-first-timing.md) | timing/audio | ElevenLabs+whisper | Record VO first, word timestamps, `beats.json` |
| [music-downbeat-edit](music-downbeat-edit.md) | audio | librosa | Edits on true downbeats, or score written in code |
| [sfx-cue-mix-master](sfx-cue-mix-master.md) | audio | Python+ffmpeg | Every move has a sound; ducking; −14 LUFS / −1 dBTP |
| [contact-sheet-review](contact-sheet-review.md) | QA | ffmpeg | 0.25 s contact sheets, read like a client |
| [ten-basic-moves](ten-basic-moves.md) | primitives | any | Rise, pop, count-up, tick, typewriter, slide, blur-in, punch-in, reframe, bar fill |
| [footage-overlay-rules](footage-overlay-rules.md) | layout/timing | whisper+any | Word-timed graphics over talking-head video, safe zones, SFX |
| [photo-filled-type](photo-filled-type.md) | type | CSS/canvas | Letters as windows onto product photos, settling to white + one accent word |
| [light-to-ink](light-to-ink.md) | transition/brand | any | Carrier light lands on an object and cools into printed brand ink |
| [screen-to-world](screen-to-world.md) | transition/camera | three.js/2.5D | Fly through the phone screen into a 3D world (city route, pin, tracker) |
| [cards-off-screen-fan](cards-off-screen-fan.md) | UI/depth | CSS 3D/three.js | Result cards lift off the screen into a 3D fan, line traces the pick |
| [real-objects-checklist](real-objects-checklist.md) | QA | any | Bevels, growing shadows, real UI rows, no skeletons, 9:16 checks |
| [window-relight-logo](window-relight-logo.md) | brand/photoreal | OpenCV | Official logo lit into the real rooms of a tower / a whole city |
| [green-screen-phone-comp](green-screen-phone-comp.md) | UI/compositing | OpenCV+HTML | Track a green phone screen, insert a rebuilt (privacy-safe) app, despill |
| [ai-shot-cleanup](ai-shot-cleanup.md) | QA | OpenCV | Track and blur fake signs/text in AI footage |
| [seamless-transitions](seamless-transitions.md) | transition | any | Start/end frames from the edit, push through window glass, clean cuts |
| [blender-pane-lockup](blender-pane-lockup.md) | 3D/brand | bpy | Glowing panes lock into the mark, dissolve into the official logo in place |
| [music-drop-alignment](music-drop-alignment.md) | audio | librosa | Offset the track so its drop hits the visual drop; duck under voice |
| [premium-sfx](premium-sfx.md) | audio | numpy | Few designed sounds + room reverb; no UI pops/dings |
| [continuous-zoom-journey](continuous-zoom-journey.md) | camera/transition | Canvas 2D | One camera across scales (heart line → planet → orbit → type); monotone log-zoom keys, line→horizon and planet→full-stop hand-overs |
| [brand-app-ad-recreation](brand-app-ad-recreation.md) | pipeline/product | HyperFrames+OpenCV+numpy | **Quality bar (KFC, 2026-12-04).** Reference → beat sheet at its timings → user plates → corner-pinned cards, brand-pattern wipe, carried UI cards; few SFX |
