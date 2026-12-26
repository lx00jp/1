# am0. MV kit — scene authoring spec

A music video for the song 「わすれものセンター」 (lost-and-found office) is rendered frame by frame from an HTML stage with Playwright. The star is 午前れい (Gozen Rei): a palm-sized STICKER of a sleepy girl that someone stuck on the handle of a clear vinyl umbrella. The umbrella was left on a train and now sits in a station lost-and-found; at midnight the sticker peels off and moves. Flat vector look, bold navy outlines, sticker/label motifs, night palette with mint / pink / yellow accents.

Files (all in this directory): `engine.js` (core, do not edit), `props.js` (shared props, do not edit), `stage.html`, `stage.css`, `scenes/city.js` (the reference scene — read it first), `still.js` (test renderer), `assets/rei/*.png` (character sprites).

## How a scene works
```js
MV.scene('name', {
  build(root, env) { /* runs once. root = 1920x1920 div. Create DOM/SVG here. Return a state object. */ },
  update(st, lt, env) { /* runs for every frame. lt = seconds since this scene's shot started. */ },
});
```
- `env` in build: `{ fmt:'wide'|'tall', wide:boolean, variant:number, R:()=>number (seeded random 0..1) }`.
- `env` in update: `{ t (song time), lt, dur (shot length), p (lt/dur 0..1), fmt, wide, variant, params (object from the plan), beat:{i (beat index), ph (0..1 within beat), pulse (1 on the beat decaying to 0), per (seconds per beat)}, vocal (true while a lyric line is being sung), lines (lyric lines sung during this shot), cue(i) }`.
- `env.cue(i)` = seconds (relative to shot start) when the i-th lyric line of this shot starts. Key story beats to cues, e.g. `const a = MV.prog(lt, env.cue(1), env.cue(1) + 0.5)`.
- A shot in the plan may carry `cues` (array of song times in seconds, `null` = not set). When `cues[i]` is set, `env.cue(i)` returns it (relative to shot start) instead of the i-th line. `plan.js` uses this for the bridge (last phrase of the last line) and for the morning walk that runs through the outro.
- A lyric line may carry `phrases` (song time of each space-separated phrase). The label lights its characters phrase by phrase, and scenes may read `env.lines[k].phrases` for per-phrase motion (see `shelf` with `params.part === 'post'`).
- HARD RULE — `update` must be a pure function of its arguments. Frames are rendered in parallel and out of order, so never accumulate state between calls, never use `Math.random()`, `Date`, timers, CSS animations or transitions. Set every animated attribute on every call. Use `env.R` / `MV.rng(seed)` at build time for randomness.
- Performance: create elements once in `build`; in `update` only change attributes/styles. No blur filters on animated or large elements (use radial gradients for glows — see `P.defs`). Keep a scene under ~1200 DOM nodes.

## World and framing (important)
The world is 1920x1920. The wide video (1920x1080) shows y 420..1500 at full width. The tall video (1080x1920) shows x 420..1500 at full height. So:
- Put everything that matters inside the SUBJECT BOX x 470..1450, y 470..1215.
- y 1230..1420 is the LYRICS BAND (white label stickers with the lyric line are drawn there by the engine, centred near x 960; in the tall format up to three stacked labels reach down to y≈1540). Keep that band visually quiet: a floor, table top, road or wall — no faces, text or key props there. A horizontal "ground line" at y≈1215 works well.
- Fill the rest of the 1920x1920 world with background so neither format shows empty edges (sky/wall above y 420, floor below y 1500, walls left of x 420 and right of x 1500).
- In the tall format the bottom ~380px and the right ~150px are covered by the YouTube Shorts UI — nothing important there.
- You may adapt sizes with `env.wide` (e.g. Rei a bit bigger in tall).

## Helpers (see engine.js / props.js for exact signatures)
- `MV.canvas(root)` → 1920x1920 `<svg>`; `MV.svg(tag, attrs, parent)`; `MV.el(tag, attrs, parent)` for HTML.
- `MV.PAL` colours: ink #20224A, night0..night3, lav, lav2, mint, pink, yellow, cream, white, red, skin, tag. Warm window light: #FFD98A.
- `MV.prog(t,a,b)` 0..1 ramp; `MV.ease.out/in/io/back/bounce`; `MV.lerp`; `MV.clamp`; `MV.rng(seed)`.
- `MV.P.defs(svg, uniqueKey)` → `{holo, glow, glowc}` paint servers (hologram gradient, warm glow, cool glow). The key must be unique per scene+variant.
- `MV.P.g(parent,x,y,rot,scale)`, `MV.P.move(g,x,y,rot,sx,sy)`, `MV.P.ST` (standard outline attrs), `MV.P.star`, `MV.P.spark`, `MV.P.zero` (a "0" ring), `MV.P.tag` (paper luggage tag with text), `MV.P.umbrella` (folded clear vinyl umbrella with white J handle; origin at the top of the handle), `MV.P.building`, `MV.P.lamp`.
- Rei: `const rei = MV.rei(root, {x, y, h})` in build (append AFTER the svg so she is on top, or create more HTML/SVG layers after her if something must cover her). In update: `rei.set({ x, y, h, pose, rot, sx, sy, flip, o, lift, tilt })`. x,y = her feet; h = her height in px; `lift` 0 = stuck flat on a surface (no shadow), 1 = floating above it (big shadow); `o` opacity; `flip` mirrors her.
  Poses: front_idle, front_blink, front_smile, front_wide (surprised), front_sing_a/b/c, front_yawn, front_sad, front_wave, front_wave2, front_yay, side_idle, side_blink, side_step_a, side_step_b, side_sing, back_idle. Side poses face LEFT.
  `MV.autoPose('front'|'side'|'walk', env.t, env)` picks blink / singing-mouth frames automatically; `MV.bop(env)` gives a small on-beat squash for `sy`.
  She is a sticker: she slides, hops, peels (lift), squashes — do not try to bend limbs. Keep her at least 240px tall so she reads.
- Fonts available by name: "Zen Maru Gothic" (weights 700, 900), "DotGothic16" (pixel), "Klee One" (handwriting, 600).

## Style rules
- Foreground props: flat fills + navy outline (`MV.P.ST`: stroke ink, width 7, round joins). Background layers: flat shapes without outlines, in the night palette. No photos, no real brand names or logos, no people (hands/faces of humans are never shown — only objects and Rei).
- No camera shake. Motion should be readable and a little bouncy; land movements on beats when natural (`env.beat`).
- Japanese text shown in a scene must be exactly as specified in your brief.

## Testing (do this until it looks right)
```
node still.js --scene NAME --variant 0 --fmt wide --t 0.3,2,4,6.5,9.5,11.5 --out test/stills_NAME --scale 0.5
node still.js --scene NAME --variant 0 --fmt tall --t 2,6.5,11 --out test/stills_NAME --scale 0.5
```
The solo test plan is 12 s long with 4 lyric lines starting at 0.6, 3.4, 6.2, 9.0 s (so `env.cue(0..3)` are those). Pass plan params with `--params '{"pickup":true}'`. Open the PNGs and check: nothing important is cropped in either format, the lyrics band is readable over your background, Rei is visible, cue-keyed events happen at the right times, no page errors are printed. Also check random access: the frame at t=9 must look the same whether or not earlier frames were rendered (render `--t 9` alone and compare with the 9 s frame of a longer run).
