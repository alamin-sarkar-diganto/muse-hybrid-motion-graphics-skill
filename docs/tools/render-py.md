# scripts/render.py — the renderer

Python script. Scene JSON pore, proti frame PIL diye eke, ffmpeg diye MP4/GIF banay.

![scripts/render.py — the renderer animation](../../assets/animations/01-text.gif)

*Example: `examples/animations/01-text.json` theke render kora.*

## Kivabe kaj kore
1. `json.load` diye scene pore; single scene ba `scenes[]` multi-scene.
2. `frame_at(t)` time onujayi scene select kore, last 0.35s e next scene crossfade.
3. `draw_element()` prottek element type (text/selection/phone/prompt/diagram/card/checklist/pill/ring/bar/dots) start/duration/easing onujayi ake.
4. Sob frame temporary PNG, tarpor ffmpeg: MP4 hole libx264+yuv420p, GIF hole 540x960 scale.
5. Canvas fixed 1080x1920, default 30fps, `--fps` diye draft fast.

```bash
python3 scripts/render.py examples/animations/01-text.json -o text.mp4
python3 scripts/render.py examples/reference-style.json -o ref.gif --fps 12
```
Approval chara run na. Network/telemetry nai.
