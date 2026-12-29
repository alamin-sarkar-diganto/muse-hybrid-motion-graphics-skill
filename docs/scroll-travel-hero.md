# Scroll-Travel Hero — beat breakdown (own words)

Studied from a reference reel's structure and rewritten as a reusable pattern.
Timings below are a recreation guide, not a transcript; copy/numbers/branding
in our examples are original.

## Per-second pattern (reel / motion version)
| Time | Beat | What the viewer feels |
|---|---|---|
| 0-1s | Plain/generic version shown, marker notes point at what is bland | "This could be anyone's site" |
| 1-2s | Cut to redesign: subject cut out, centered, sunset sky behind | Instant upgrade, one focal point |
| 2-3s | Massive headline scales in behind the subject, partly occluded | Depth + confidence |
| 3-5s | Scroll begins; view travels down the tower/product | "I am moving through it" |
| 5-7s | First stat lands at its height (floors), marker line draws to it | Number feels earned, not listed |
| 7-9s | More stats on scroll (homes, height, amenities), staggered | Story builds floor by floor |
| 9-10s | Split critique: before vs after, one short question | Viewer judges, comments |

## Web version mapping
- 0-100vh: hero, headline behind subject, scroll hint.
- Each next 100vh: camera descends one band; one stat + one marker reveal.
- Final section: split before/after critique + CTA.
- SEO note: stats as real HTML text (not baked into canvas) so search engines read them.

## Rules
- Subject never moves sideways; only camera/scroll travels.
- One stat per scroll band. If everything shows at once, the travel is pointless.
- Headline must be occluded by the subject at least once — that overlap sells depth.
- Markers: dot, 1px line, <=4-word label. No paragraph annotations.
- Sunset = warm low, cool high, soft haze. No grid lines, no hard particle dots.
- Respect `prefers-reduced-motion`: show final state, no camera travel.

## Files
- `skills/scroll-travel-hero/SKILL.md` — direction + development split
- `examples/threejs/scroll-travel-hero.html` — runnable Three.js hero
- `examples/scroll-travel-hero.json` — renderer recipe (reel version)
- `docs/tools/threejs.md` — Three.js tool doc
