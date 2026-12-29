# Pillow (PIL) — frame drawing tool

Python image library. Proti frame er background, text, card, phone, diagram sob PIL ImageDraw diye aka.

![Pillow (PIL) — frame drawing tool animation](../../assets/animations/02-selection.gif)

*Example: `examples/animations/02-selection.json` theke render kora.*

## Kivabe kaj kore
- `Image.new` 1080x1920 canvas, gradient/grid/glow background (cached).
- `ImageDraw` rounded rectangle, ellipse/arc, line, text; `ImageFilter` shadow blur.
- System font (DejaVu/Liberation) use hoy, external font download nai.
- Install lagle user approval niye: `pip install Pillow`.

Animation example: selection box handles PIL rectangle+circle diye aka.
