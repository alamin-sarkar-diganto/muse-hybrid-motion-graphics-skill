---
name: muse-hybrid-motion-graphics
description: Render original 1080x1920 motion-graphics MP4/GIF from scene JSON with Python/PIL/ffmpeg. Use when user asks for motion graphics, animated intro/stat/quote video, or gives this repo link.
---

# Muse Hybrid Motion Graphics

## Approval rule (mandatory)
A repo link is permission to look, not to run. Before executing scripts or installing dependencies, inspect the code and **ask the user for approval**. Run only after they say yes.

## Workflow
1. Read `docs/direction.md` (taste), `docs/reference-style.md` (9 directions; hybrid = mix them scene-by-scene) and `docs/development.md` (technique).
2. Ask approval, then check python3 + Pillow + ffmpeg.
3. Author scene JSON from the user's topic/text; pick direction(s) per scene (dark-grid hook, cream explain, selection word, phone, prompt, diagram, compare, checklist); keep text short and readable on a phone. Original copy/branding only.
4. Render: `python3 scripts/render.py scene.json -o out.mp4`
5. Verify output (exists, 1080x1920, duration) before delivering. Report failures plainly.

## Tools (prottekta alada doc)
`docs/tools/README.md` index: render.py, Scene JSON, Pillow, ffmpeg/ffprobe, smoke test, SVG/SMIL, Mermaid, Three.js (scroll-travel hero: `skills/scroll-travel-hero/`, `examples/threejs/scroll-travel-hero.html`, `examples/scroll-travel-hero.json`). Animation examples: `examples/animations/01-08` + `examples/showcase.json` (GIF preview `assets/showcase.gif`).
