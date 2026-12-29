# Scene JSON — animation recipe

Video-r blueprint. Code na likhe JSON e bola hoy kon scene e ki, kokhon, kotokkhon.

![Scene JSON — animation recipe animation](../../assets/animations/08-hybrid.gif)

*Example: `examples/animations/08-hybrid.json` theke render kora.*

## Kivabe kaj kore
- Single: `duration, theme/background, accent, elements[]`.
- Hybrid: `scenes[]`, prottek scene alada theme/direction, auto crossfade.
- Element common field: `type, x, y, start, duration, easing (linear/out/in/inout/back), rise`.
- Muse user brief theke JSON banay, render.py seta pore frame banay. Text choto/readable rakha direction rule.

```bash
python3 scripts/render.py examples/animations/08-hybrid.json -o hybrid.mp4
```
