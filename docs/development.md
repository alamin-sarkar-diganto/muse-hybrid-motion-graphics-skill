# Development

- Renderer: `scripts/render.py`, PIL frames -> ffmpeg libx264 (MP4) or palette GIF.
- Fixed canvas 1080x1920, default 30fps. Scene JSON schema in README.
- No network, no telemetry, no external assets; system fonts only.
- Verify with `python3 tests/smoke_test.py` after changes.
- Bridge: direction rules in `docs/direction.md` map to element types + easing here.
