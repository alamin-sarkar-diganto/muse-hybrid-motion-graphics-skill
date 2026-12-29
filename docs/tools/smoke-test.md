# tests/smoke_test.py — proof tool

Render kore + probe kore proof dey je pipeline sotti kaj kore, claim na.

![tests/smoke_test.py — proof tool animation](../../assets/animations/04-prompt.gif)

*Example: `examples/animations/04-prompt.json` theke render kora.*

## Kivabe kaj kore
1. intro.json 30fps + reference-style.json 12fps render kore /tmp te.
2. File size >10KB check.
3. ffprobe width,height exactly 1080,1920 assert.
4. Three.js example + animation JSON gulo static check (pinned CDN, fallback, valid JSON).
5. Sob pass hole `SMOKE PASS`.

```bash
python3 tests/smoke_test.py
```
