# Continuous Zoom Journey (macro → planet → orbit, no cuts)
- **Category:** camera/transition · **Engine:** Canvas 2D (deterministic renderer) · **Source:** [project: one-second, 2026-12-02]

## What it is
One camera travels across scales: a heartbeat line, then the planet, the surface, the orbit and finally the type. Each beat is a different scale, so the "scale change every beat" rule comes for free, and nothing ever cuts or fades to empty.

## How to build it
1. **World units = the hero object** (Earth radius 1). The camera is `{zoom (px/unit), cx, cy}` → `screen = centre + (world − c) * zoom + drift`.
2. **Camera keys** `[t, zoom, cx, cy]`, interpolated with a **monotone cubic (Fritsch–Carlson)**, with zoom in **log space**. Monotone means no overshoot, and unlike eased segments it never stops at a key (eased keys = a micro-hold every second).
3. **Idle drift** is added on top (`sin` at ~0.6–0.8 Hz, 0.5% of the frame), so even the reading moments move.
4. **Carried hand-overs**:
   - **Line → horizon:** each point of the ECG maps to the globe limb by arc length (`θ = (x − cx)/r`, `P = c + r(sin θ, −cos θ)`). Lerp the points by an eased `m`. With the globe huge at the start of the morph the limb is almost flat, so the move is seamless. Colour goes from amber to ice.
   - **Planet → full stop:** at the end, the Earth dot glides in screen space to the period of the last line, lands on the hit and cools from glow to ink (`light-to-ink`).
5. Aim any push-in at real content: compute the target (e.g. the densest visible land) from the data, then write it into the camera keys. Don't hand-place it.
6. Pick tiny details (dots, sparks) at sizes that hold at the deepest zoom: cap point size and switch squares to circles when big.

## Numbers that worked (15 s)
macro ECG zoom 9→1.7 U, planet 0.65 U (globe ≈ 1.3× frame height, cropped), surface push 1.75–2.05 U, planet 0.4 U for the comet, orbit 0.016–0.026 U. Near-still time 1.6 s of 15 (end card only), against 6.6 s on cyberoz.

## Watch-outs
- An ECG spike can pierce the title: keep amplitude below the text baseline.
- An occluded orbit (comet behind the globe) needs a back pass before the globe and a front pass after it.
- `toDataURL` encoding dominates render time (~150 ms/frame at 1080p); drawing is ~15 ms.
