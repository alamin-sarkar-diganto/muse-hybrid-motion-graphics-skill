---
name: scroll-travel-hero
description: Scroll-travel hero where a tower/product sits center over a sunset sky, a massive headline passes behind it, and stats/markers reveal as the visitor scrolls down the subject. Use for real-estate, product, architecture and landing-page heroes, or a motion version of the same idea.
---

# Scroll-Travel Hero

Original pattern, written in our own words from studying a reference reel's
structure. Bring your own subject, copy, numbers and branding.

## Approval rule
A repo/link share is permission to look, not to run. Inspect first, ask the
user, then run scripts or load CDN code only after approval.

## Direction (what it should feel like)
- One hero subject, dead center, tall and still. Everything else moves around it.
- Sunset sky: warm horizon glow cooling upward, soft haze, no hard grid, no cheap dots.
- Massive headline behind the subject, partly hidden by it — depth comes from occlusion.
- Scroll = travel: camera/view moves down the subject, floor by floor / feature by feature.
- Stats arrive on scroll at the height they describe, never all at once.
- Marker annotations: small dot + thin line + short label, like an architect's note.
- Split critique close: before/after or problem/fix side by side, one honest question.

## Development (how to build it)
1. 3D hero: `examples/threejs/scroll-travel-hero.html` — procedural tower,
   emissive windows, sunset fog/lighting, scroll-driven camera descent,
   HTML headline behind a transparent canvas, stat + marker overlays.
2. Motion version: `examples/scroll-travel-hero.json` with `scripts/render.py`
   (1080x1920 MP4/GIF) for reels/shorts.
3. Customise via URL params (`?title=SKYLINE&floors=42&homes=180`) or edit the
   CONFIG block. Replace the procedural tower with your own GLTF/product mesh
   when you have one; keep the camera path and overlay timing.
4. Verify: page scrolls smoothly, stats trigger in order, mobile layout readable,
   reduced-motion respected. For video, probe 1080x1920 before delivery.

Full beat breakdown: `docs/scroll-travel-hero.md`.
