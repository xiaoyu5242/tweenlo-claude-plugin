# Visual code contract

The style follows the blue whale animation: a **shared module** is a plain script that only declares functions and constants; a **shot** is a function body that ends by returning a draw function. The runner puts the shared modules into one scope in order and then compiles each shot; local names in different shots don't affect each other. **The same input must draw the same frame.**

## Shared modules (save_module / update_module)
A module is a list of top-level declarations, for example a colour constant for a character's belly and a function that draws the whole character at a position, a length and an options object (time, amplitude, rotation, flip), using the base module's `at` helper to place and scale it.
- Only function declarations and `const` declarations (no destructuring) at the top level; computations run directly at the top level may only reference earlier modules and the module itself.
- Names must not repeat across modules, and must not use the runner's reserved names: `g W H data geo mouth`.
- Register every public function in `exports`: `{name, signature, summary}` (summary ≤ 60 characters). When updating a module, **don't delete or rename existing top-level names**.
- Change an existing module with update_module's `edits: [{old, new}]`: each old must occur exactly once in the current code. For a full rewrite pass `code` and `rewrite: true`. A new series comes with a `base` module.
- kind: `character`, `background`, `tool` (drawing functions).
- Recurring characters, settings and drawing helpers belong in modules so that every episode of the series can reuse them. The `summary` (≤ 200 characters) is what later episodes see in get_project; for a character include the name, role and key visual traits.

## Shots (the code of save_shot)
A shot is a function body, written in this order:
- First, optional one-time computation (map paths, constants). It runs once per shot.
- Then it returns a draw function that takes `u`, `k` and `S`. It draws one frame each time it is called.
- Inside the draw function, call shared module functions (for example the background, then the characters) and draw with the canvas context `g`, using `W` and `H` for positions.
- `u`: seconds elapsed in this shot.
- `k(i, dur=.6, delay=0)`: eased progress 0..1 after line i starts (i counts from 0).
- `S`: `{ id, title, s, e, lines, L, D, p }`. `S.L[i]` is the second within this shot at which line i starts. `S.D[i]` is the length of line i in seconds (the real voice-over if recorded, otherwise an estimate from the text). `S.p(i)` is the progress 0..1 through line i.
- Map data: `data('land')` gives the land topology, which `geo` can turn into a path (fit it to `W` and `H`) and fill.
- Entrance motion, such as a character sliding in over 2 seconds when line 1 starts, comes from multiplying an offset by `k(1, 2)`.
- The runner provides: `g` (canvas context), `W`, `H`, `data(id)`, `geo` (all d3-geo functions + topojson's feature/mesh/merge/neighbors), `mouth('narrator')` (current narration volume 0..1).
- Use only the above, the standard drawing and math APIs, and names from shared modules. **No** page elements, nothing loaded from outside the runner (images, data or code), no clock (`Date`), no `Math.random` (use `rnd(seed)`) and no evaluating strings as code.
- Keep no state across frames; one-time computation before `return` is allowed. The runner calls save/restore around every draw.
- A shot must `return` a draw function at the top level. Change an existing shot with save_shot's `edits` (same rules); omitted settings such as pauses and sounds keep their current value, and an empty value clears them.
- Voice-over length is decided by the user's audio: `u` is real seconds. Put actions that need a minimum time into `lineMinSeconds`.
- A single module or shot is ≤ 60 KB.

## Canvas
- 16:9 is 1280×720 and 9:16 is 720×1280; read them from `W` and `H`. Subtitles are drawn below `config.subtitleTop` returned by get_project. Visuals are vector drawings that can be redrawn at a higher resolution on export without changing the code.
- Keep the top left corner free for the whole shot (about 260×70 px from the corner): don't draw text or the main subject there. The shot title label sits there at first, and exported videos show the Tweenlo mark there afterwards.
- The runner draws subtitles, fades and the shot title label (top left, first 3 seconds); `label: false` turns the label off (usually for the opening shot). The user can also hide subtitles and labels in the website player and export, so never draw your own copy of either in shot code, and don't rely on them being visible.

## Timeline
Line length = max(voice-over duration, lineMinSeconds); the pause after a line defaults to 0.4 s and can be overridden per line with pauseAfter; each shot has 0.9 s at its start and end. A shot depends only on `u`, `k` and `S`, so it adapts automatically when the user changes the voice-over.
- Until the user records a line, its length is estimated from the text: about 4.5 characters per second for Chinese, Japanese and Cantonese, about 2.5 words per second for other languages, at least 0.8 s. The real recording replaces the estimate. Use the same numbers when you preview.
- `k(i, dur)` takes a fixed number of seconds, so it doesn't stretch with the line: a shorter line cuts the motion off, a longer one leaves the picture idle. For motion that should fit the line, use `S.p(i)` or `k(i, S.D[i] * 0.5)`; for motion that must finish, raise `lineMinSeconds`.

## Sound (saved as data with save_shot, not written in the draw function)
- `sounds`: `[{name, lineId, at: 'start'|'end', offset, volume, sweep?}]`, name ∈ pop / whoosh / ding / bubble / sweep; `sweep` is only for sweep: `{fromHz, toHz, seconds ≤ 5}`.
- `ambience`: `none`, `ocean` or `soft_pad` (the same ambience continues across shots).
- `lineMinSeconds` / `pauseAfter`: seconds keyed by line ID.
- The runner synthesizes the sounds in code.

## Data resources
`resources: [{id, package, version, file}]`, read in code with `data(id)`. Only an allow-listed dataset is accepted. Currently that is the world-atlas map data, version 2.0.2, file land-50m.

## The base module (already present in a new series)
`clamp lerp ease back rnd C FONT alpha at text rr circle ell line poly arrow callout card spline TAU`.
`C` is the palette, `text(s, x, y, size, {color, stroke, lw, w, align})` draws centered text, `alpha(a, fn)` and `at(x, y, s, fn, rot)` wrap drawing, and `card/callout/arrow` take a progress argument p (0..1) for entrance animations.
