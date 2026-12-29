# Muse Hybrid Motion Graphics Skill

Original motion-graphics skill for Muse: scene JSON in, native **1080×1920** MP4/GIF out. Code-drawn animation (Python + PIL + ffmpeg) — no AI video model, no network calls, no telemetry.

## How to use with Muse (read this first)

1. **User:** give Muse this repository link and say what video you want (topic, text, duration, colours).
2. **Muse:** clone or download this repo into your own workspace, then **inspect before running anything** — read this README, `SKILL.md`, `docs/direction.md`, `docs/development.md`, and `scripts/render.py`.
3. **Muse must ask the user for approval before** running any script, installing any dependency (Python packages, ffmpeg), or writing outside its workspace. Never run repo code silently just because a link was shared.
4. After the user approves: check `python3`, `Pillow`, and `ffmpeg` are available; install only what is missing, with approval.
5. Write a scene JSON (see `examples/`), render it, verify the output file exists and is 1080×1920, then deliver the MP4/GIF file to the user.
6. If anything is blocked (missing ffmpeg, render error), tell the user plainly what failed — do not claim a video exists until the file is verified.

## Quick start (manual)

```bash
pip install Pillow        # only if missing
python3 scripts/render.py examples/intro.json -o intro.mp4
python3 scripts/render.py examples/stat.json  -o stat.gif
```

Requires: Python 3.9+, Pillow, ffmpeg on PATH.

## Scene format

```json
{
  "duration": 5,
  "background": "#0A0A0B",
  "accent": "#2FE92B",
  "elements": [
    {"type": "text", "text": "HELLO", "size": 92, "y": 760, "start": 0, "duration": 1.2, "underline": true},
    {"type": "bar",  "y": 1080, "start": 1.0, "duration": 2.0}
  ]
}
```

Element types: `text` (rise-in, optional `underline`, `typewriter`), `bar` (progress), `ring` (arc + label), `card`, `dots` (bouncing). Easing: `linear`, `out`, `in`, `inout`, `back`. Canvas is fixed 1080×1920; `x` defaults to centre.

## Layout

- `SKILL.md` — skill entry point for Muse
- `docs/direction.md` — creative direction / taste rules
- `docs/development.md` — technical development rules (bridge to direction)
- `scripts/render.py` — renderer
- `examples/` — sample scenes
- `tests/smoke_test.py` — smoke render test

## License

MIT — see `LICENSE`. Copyright (c) 2026 Alamin Sarkar Diganto.
