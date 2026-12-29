<div align="center">

# 🎬 Muse Hybrid Motion Graphics Skill

### One link in. One verified 1080×1920 video out.

**Hybrid = every direction mixed into one pipeline** — dark-grid drama, cream-paper clarity,
editor selection type, phone storytelling, prompt cards, hub diagrams and compare cards,
rendered as real code-drawn animation. No AI video model. The pipeline needs no network and no external assets.

![Python](https://img.shields.io/badge/Python-3.9%2B-3a78f6?style=for-the-badge&logo=python&logoColor=white)
![Canvas](https://img.shields.io/badge/Canvas-1080%C3%971920-161826?style=for-the-badge)
![Renderer](https://img.shields.io/badge/Renderer-PIL%20%2B%20ffmpeg-22c55e?style=for-the-badge)
![Approval](https://img.shields.io/badge/Runs%20only%20with-User%20approval-ffbd2e?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-fffdf4?style=for-the-badge)

<img src="assets/pipeline.svg" alt="Animated pipeline: brief, approval, scene JSON, render, verify, deliver" width="100%"/>

<img src="assets/preview.gif" alt="Animated preview of the reference style" width="270"/>
&nbsp;&nbsp;
<img src="assets/preview.png" alt="Four scenes: dark grid, cream prompt and phone, hub diagram, compare cards" width="640"/>

*Reference-style demo, rendered by this repo's own script from `examples/reference-style.json`.*

</div>

---

## 🚀 Use it with Muse (the whole point)

```mermaid
flowchart LR
    A["👤 User gives<br/>repo link + brief"] --> B["🔍 Muse clones<br/>& inspects"]
    B --> C{"✋ User<br/>approves?"}
    C -- "not yet" --> B
    C -- "yes" --> D["🧩 Muse writes<br/>scene JSON"]
    D --> E["🎞️ Render<br/>1080×1920"]
    E --> F["✅ Verify file<br/>size + duration"]
    F --> G["📦 Deliver<br/>MP4 / GIF"]
```

1. **User:** give Muse this repository link and say what video you want — topic, exact text, duration, colours, style direction.
2. **Muse:** clone or download this repo into your own workspace, then **inspect before running anything** — read this README, `SKILL.md`, `docs/direction.md`, `docs/development.md`, `docs/reference-style.md`, and `scripts/render.py`.
3. **Muse must ask the user for approval before** running any script, installing any dependency (Python packages, ffmpeg), or writing outside its workspace. A shared link is permission to *look*, never permission to *run* silently.
4. After approval: check `python3`, `Pillow`, and `ffmpeg`; install only what is missing, with approval.
5. Author the scene JSON, render, **verify the output exists and is really 1080×1920**, then deliver the file.
6. If anything is blocked, say plainly what failed — never claim a video exists until the file is verified.

## ⚡ Quick start (manual)

```bash
pip install Pillow        # only if missing
python3 scripts/render.py examples/reference-style.json -o reference-style.mp4
python3 scripts/render.py examples/intro.json -o intro.mp4
python3 scripts/render.py examples/stat.json  -o stat.gif
python3 tests/smoke_test.py
```

> Requires Python 3.9+, Pillow, and ffmpeg on PATH. Default 30 fps; `--fps 12` for a fast draft.

---

## 🧭 The directions — each one separate, hybrid = all of them mixed

Every direction is a self-contained visual language with its own rules, elements and scene
recipe. Use one alone for a clean single-style video, or **mix them scene-by-scene** — that
mix is the hybrid. Full rules: [`docs/reference-style.md`](docs/reference-style.md).

| # | Direction | Mood | Signature elements | Best for |
|---|-----------|------|--------------------|----------|
| 1 | 🌌 **Dark Grid** | Cinematic, premium | `theme: dark-grid`, warm glow, faint grid, big white type | Hooks, reveals, titles |
| 2 | 🍦 **Cream Paper** | Friendly, clear | `theme: cream`, ink type, soft shadows | Explaining, demos |
| 3 | ✂️ **Selection Type** | Editorial, playful | `selection` serif word in a blue editor box with handles | Emphasising one word |
| 4 | 📱 **Phone Story** | Product-real | `phone` mockup, rows, highlight, ring stat, footer pill | App / agent demos |
| 5 | 💬 **Prompt Card** | Conversational | `prompt` card, traffic dots, typewriter + blinking cursor | "Just ask it" moments |
| 6 | 🕸️ **Hub Diagram** | Architectural | `diagram` chips, dashed connectors, dark hub | MCP / integration stories |
| 7 | ⚖️ **Compare Cards** | Decisive | Two `card`s, coloured titles, honest trade-offs | Fast vs careful, plans |
| 8 | ✅ **Checklist** | Honest, practical | `checklist` with staggered ticks | Requirements, caveats |
| 9 | 🔢 **Stat Ring** | Bold, numeric | `ring` arc + label, `bar` progress, `dots` | Numbers that must land |

### The hybrid recipe (reference-style demo)

```mermaid
flowchart LR
    S1["🌌 Dark Grid<br/>hook + selection word"] --> S2["🍦 Cream<br/>prompt + phone"]
    S2 --> S3["🕸️ Cream<br/>hub diagram"]
    S3 --> S4["🌌 Dark Grid<br/>compare + checklist"]
```

Dark opens with drama → cream explains → cream diagrams → dark closes with the decision.
Scenes crossfade automatically (0.35 s) when you use the multi-scene format below.

---

## 🧩 Scene format

**Single scene** — one background, elements on a timeline:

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

**Multi-scene (hybrid)** — a sequence of themed scenes, crossfaded:

```json
{
  "scenes": [
    {"duration": 3.2, "theme": "dark-grid", "accent": "#FF7A1A", "elements": [ "..." ]},
    {"duration": 3.4, "theme": "cream",     "accent": "#22C55E", "elements": [ "..." ]}
  ]
}
```

Canvas is fixed **1080×1920** (native, never upscaled). `x` defaults to centre.
Every element takes `start`, `duration`, `easing` (`linear` `out` `in` `inout` `back`)
and `rise` (entrance offset in px).

### Element catalog

| Type | What it draws | Key fields |
|------|---------------|------------|
| `text` | Big readable type, rise-in | `text` `size` `color` `serif` `underline` `typewriter` |
| `selection` | Serif word in animated editor selection box + corner handles | `text` `size` `box` |
| `phone` | Phone mockup: status bar, title, rows, highlight pulse, ring stat, footer pill | `title` `subtitle` `rows[]` `highlight` `ring_label` `footer` |
| `prompt` | Agent card: traffic dots, label, typewriter line, blinking cursor | `label` `text` `size` |
| `diagram` | Hub-and-spoke: chips + dashed connectors drawing into a dark hub | `hub` `hub_sub` `nodes[{label,dx,dy}]` |
| `card` | Shadowed card with coloured title + wrapped body | `title` `title_color` `text` `fill` |
| `checklist` | Card with staggered tick rows | `title` `items[]` |
| `pill` | Rounded label chip | `text` `fill` `color` |
| `ring` | Arc stat with centre label | `label` `radius` |
| `bar` | Progress bar | `width` |
| `dots` | Bouncing dot row (multi-colour) | `count` `colors[]` |

<details>
<summary><b>🎨 Themes</b></summary>

| Theme | Background | Type colour | Use |
|-------|------------|-------------|-----|
| `dark-grid` | Deep navy gradient, warm orange/blue glow, faint grid | White | Hook, reveal, closing |
| `cream` | Pale warm paper gradient, soft glow, faint grid | Ink `#161826` | Explain, diagram, demo |
| *(none)* | Solid `background` + drifting accent shapes | White / `color` | Simple intros, stats |

</details>

<details>
<summary><b>📐 Layout rules that keep it clean</b></summary>

- One idea per scene; headline readable at arm's length (≥ 76 px).
- Phone mockups: 500×920–1040, centred or offset with the prompt card above.
- Keep 90 px safe margins; nothing important in the bottom 140 px (platform UI lives there).
- One accent per scene; colour dots/checks carry the playfulness, type stays ink or white.
- Motion serves the message: typewriter = asking, highlight pulse = acting, dashed draw = connecting.

</details>

---

## 🏗️ How the pipeline works

```mermaid
flowchart TB
    subgraph Direction["🧭 Direction (taste)"]
        D1["docs/direction.md"]
        D2["docs/reference-style.md"]
    end
    subgraph Development["🛠️ Development (technique)"]
        R["scripts/render.py<br/>PIL frames → ffmpeg"]
    end
    D1 --> R
    D2 --> R
    J["scene JSON"] --> R
    R --> M["MP4 · libx264 · yuv420p"]
    R --> G["GIF · 540×960"]
    M --> V["ffprobe verify<br/>1080×1920"]
    G --> V
```

| Stage | Tool | Output | Gate |
|-------|------|--------|------|
| Brief | User + Muse | Topic, text, direction | — |
| Approval | User | Explicit yes | ✋ mandatory |
| Scene authoring | Muse | `scene.json` | Text fits, one idea/scene |
| Render | `scripts/render.py` | PNG frames → MP4/GIF | Native 1080×1920 |
| Verify | `ffprobe` / smoke test | Width, height, duration | No verify = no claim |
| Deliver | Muse | The actual file | — |

## 📁 Repository layout

```
muse-hybrid-motion-graphics-skill/
├── README.md                  ← you are here (pipeline + directions)
├── SKILL.md                   ← skill entry point for Muse
├── docs/
│   ├── direction.md           ← creative direction / taste rules
│   ├── development.md         ← technical rules (bridge to direction)
│   ├── reference-style.md     ← the 9 directions, in detail
│   └── tools/                 ← prottek tool/script er alada doc
├── scripts/
│   └── render.py              ← original renderer (PIL + ffmpeg)
├── examples/
│   ├── reference-style.json   ← hybrid demo: dark → cream → cream → dark
│   ├── intro.json             ← single-scene intro
│   ├── stat.json              ← ring stat + card
│   ├── animations/            ← 01–08 alada direction animation JSON
│   └── showcase.json          ← showcase animation recipe
├── assets/
│   ├── pipeline.svg           ← animated pipeline banner
│   ├── preview.gif            ← animated style preview
│   ├── preview.png            ← four-scene contact sheet
│   ├── animations/            ← per-direction GIF previews
│   └── showcase.gif           ← showcase animation (own renderer)
└── tests/
    └── smoke_test.py          ← renders + probes intro and reference-style
```

---

## 🧰 Ki ki tools / scripts ase, kivabe kaj kore

Prottek tool/script er alada doc + alada animation example: [`docs/tools/`](docs/tools/README.md)

| Tool / script | Ki kore | Doc | Animation example |
|---|---|---|---|
| `scripts/render.py` | Scene JSON pore, frame eke, MP4/GIF banay | [render-py.md](docs/tools/render-py.md) | `01-text` |
| Scene JSON | Animation recipe: ki, kokhon, kotokkhon | [scene-json.md](docs/tools/scene-json.md) | `08-hybrid` |
| Pillow (PIL) | Proti frame aka: text, card, phone, diagram | [pillow.md](docs/tools/pillow.md) | `02-selection` |
| ffmpeg + ffprobe | Frame encode kore video, size verify | [ffmpeg-ffprobe.md](docs/tools/ffmpeg-ffprobe.md) | `07-stats` |
| `tests/smoke_test.py` | Render + probe kore proof | [smoke-test.md](docs/tools/smoke-test.md) | `04-prompt` |
| SVG + SMIL | README banner/preview animation | [svg-smil.md](docs/tools/svg-smil.md) | `pipeline.svg` |
| Mermaid | Text theke pipeline graph | [mermaid.md](docs/tools/mermaid.md) | README flowchart |

Direction animation examples alada alada: `examples/animations/01-text.json` theke
`08-hybrid.json`, GIF preview `assets/animations/` — text, selection, phone, prompt,
diagram, compare/checklist, stats, dark↔cream hybrid.

### ✨ Showcase animation

<img src="assets/showcase.gif" alt="Showcase animation: dark-grid hook, cream prompt card, verified ring stat" width="270"/>

[`examples/showcase.json`](examples/showcase.json) — dark-grid selection hook →
cream prompt card → verified ring stat, rendered by this repo's own
`scripts/render.py` (PIL + ffmpeg). No browser, no CDN, no external assets:
re-render it yourself with
`python3 scripts/render.py examples/showcase.json -o showcase.mp4`.

### Premium showcase

`examples/premium-showcase.json` uses the **premium themes**
(`premium-dark` / `premium-cream`): studio light-field backdrop (soft aurora
pools, slow light shaft, horizon glow — **no grid lines, no hard dust dots**),
depth-bokeh particles with parallax drift, animated fine grain, vignette,
colour grade, glossy glass/dashboard cards with specular highlights
and light sweep, glowing ring and orbs, expo/spring easing.

`python3 scripts/render.py examples/premium-showcase.json -o premium.mp4`


## 🏙️ Scroll-Travel Hero skill

Reel-pattern theke original skill: tower/product center, sunset sky, massive
headline subject er pichone, scroll e niche travel, stat/marker reveal,
split before/after critique. Per-second beat breakdown (nijer bhashay):
[`docs/scroll-travel-hero.md`](docs/scroll-travel-hero.md) ·
Skill: [`skills/scroll-travel-hero/SKILL.md`](skills/scroll-travel-hero/SKILL.md)

- **3D hero (Three.js):** `examples/threejs/scroll-travel-hero.html` —
  procedural tower, emissive windows, sunset fog/lighting, scroll camera
  descent, `?title=&floors=&homes=` customise. Pinned CDN, approval chara na.
- **Motion/reel version:** `python3 scripts/render.py examples/scroll-travel-hero.json -o hero.mp4`

## 🔒 Safety & honesty

- **Approval first.** Repo code never runs just because a link was shared.
- **No network, no telemetry, no external assets** — system fonts only.
- **Original implementation.** The style system is inspired by common motion-design patterns;
  all code, copy and examples here are original. Bring your own product names and text.
- **Verified or it didn't happen.** Output dimensions/duration are probed before delivery.

## 🗺️ Roadmap

- [ ] Audio track muxing (music + voice) with ducking
- [ ] Kinetic word-by-word headline element
- [ ] Logo / image element with rounded mask
- [ ] 16:9 and 1:1 canvas presets
- [ ] Per-scene transition styles (slide, wipe, zoom)

---

<div align="center">

**MIT License** — see [`LICENSE`](LICENSE). Copyright © 2026 Alamin Sarkar Diganto.

*Made to be handed to Muse: paste the link, approve the run, get the video.* 🎬

</div>
