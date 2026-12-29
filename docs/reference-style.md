# Reference Style — the 9 directions

Original style system for this skill. Each direction stands alone; **hybrid** means
mixing directions scene-by-scene in one multi-scene JSON (crossfades are automatic).
Bring your own product names, copy and numbers — do not reuse another product's
branding or script.

## 1. Dark Grid (hook / reveal / close)
- `theme: "dark-grid"`: deep navy gradient, warm orange glow top-right, blue glow
  bottom-left, faint 90px grid.
- White bold type, one accent. Headline ≥80px, hook inside the first second.
- Pair with `selection`, `dots`, compare `card`s, `checklist`.

## 2. Cream Paper (explain / demo)
- `theme: "cream"`: pale warm gradient, soft glow, faint grid, ink type `#161826`.
- White shadowed cards (`#FFFDF4`) sit on cream; shadows are soft and warm.
- Pair with `prompt`, `phone`, `diagram`, `pill`.

## 3. Selection Type (emphasis)
- `selection`: one serif word inside a blue editor-style box; box draws in,
  corner handles pop at the end. Use for exactly one word per scene — the word
  the whole sentence turns on ("really", "free", "yours").

## 4. Phone Story (product-real)
- `phone`: rounded mockup, status bar, punch camera, title/subtitle, icon-dot
  rows, one pulsing `highlight` row (the thing being acted on), optional
  `ring_label` stat screen, dark `footer` pill ("Helper is driving").
- Rows stagger in; keep ≤5 rows, labels ≤2 words.

## 5. Prompt Card (conversation)
- `prompt`: traffic dots, "Agent" label, quoted typewriter line with blinking
  cursor, closing quote when typing finishes. The ask should be one short
  spoken sentence.

## 6. Hub Diagram (architecture)
- `diagram`: satellite chips (`nodes` with `dx/dy`), dashed connectors draw
  toward a dark hub (`hub` + `hub_sub`). Generic node names (Chat app, Editor,
  CLI) unless the user supplies real ones.

## 7. Compare Cards (decision)
- Two `card`s side by side (x≈300 / x≈780, 470 wide), coloured titles,
  three short lines each. Honest trade-offs, no strawman.

## 8. Checklist (honesty)
- `checklist`: title + staggered green ticks. State requirements/caveats
  plainly ("An API key", "USB debugging on") — trust beats hype.

## 9. Stat Ring (numbers)
- `ring` arc + centre label, `bar` progress, `dots` for rhythm/loading.
- One number per scene; label it in words underneath.

## Hybrid recipe
Dark hook (selection word + phone) → cream ask (prompt + phone result) →
cream diagram (hub) → dark close (compare + checklist). ~3.2s per scene,
13s total at 30fps. See `examples/reference-style.json`.

## Motion rules
- Rise-in 70px + `out` easing for type; `back` only for ticks/handles.
- Typewriter ≈1.25× element duration; cursor blinks at 2.4Hz.
- Highlight pulse is the only looping motion besides dots/glow drift.
- Crossfade 0.35s between scenes; never hard-cut dark↔cream.
