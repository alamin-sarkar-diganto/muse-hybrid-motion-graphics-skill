# Three.js — real 3D animation tool

Browser WebGL library. 2D PIL renderer er baire asol 3D scene: sphere, orbit ring, particles, camera parallax.

## Kivabe kaj kore
- Example: [`examples/threejs/orbital-hero.html`](../../examples/threejs/orbital-hero.html) — original code.
- Three.js pinned CDN `three@0.160.0` import map diye load hoy. **Network lagbe**, tai open/run er age user approval.
- Scene: wireframe core sphere, 3 orbit ring + satellite dot, 900 deterministic particles, floor grid, fog, 2 point light.
- Animation: `requestAnimationFrame` + clock, float/spin/precession, pointer parallax, Space pause, reduced-motion respect.
- Customise URL param diye: `?title=...&kicker=...&sub=...&accent=%2322c55e&speed=1.4`
- CDN blocked/offline hole fallback message dekhay.

## License / offline fallback
Three.js MIT License (three.js authors). Vendored copy repo te rakhi nai size/license clarity-r jonno; CDN pinned version use hoise. Offline lagle approval niye `three.module.js` download kore `examples/threejs/vendor/` te rekhe import map `"three": "./vendor/three.module.js"` kore daw, license file shoho.

![Three.js preview](../../assets/threejs-preview.svg)

*Preview ta animated SVG concept preview; asol 3D browser e WebGL diye render hoy.*
