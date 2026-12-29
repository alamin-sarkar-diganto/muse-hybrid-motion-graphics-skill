#!/usr/bin/env python3
"""Smoke test: render intro + reference-style, probe 1080x1920, static-check showcase + animation examples."""
import glob, json, os, subprocess, sys
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def check(scene, out, fps):
    r = subprocess.run([sys.executable, f"{root}/scripts/render.py",
                        f"{root}/examples/{scene}", "-o", out, "--fps", str(fps)],
                       capture_output=True, text=True)
    print(r.stdout.strip(), r.stderr[-300:])
    assert r.returncode == 0 and os.path.getsize(out) > 10000, f"{scene} render failed"
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                            "-show_entries", "stream=width,height",
                            "-of", "csv=p=0", out], capture_output=True, text=True)
    print(scene, "probe", probe.stdout.strip())
    assert probe.stdout.strip() == "1080,1920", f"{scene} wrong size"
check("intro.json", "/tmp/mhmg_smoke.mp4", 30)
check("reference-style.json", "/tmp/mhmg_ref_smoke.mp4", 12)
# Static checks: showcase recipe + GIF, animation JSON valid, docs exist.
json.load(open(f"{root}/examples/showcase.json"))
json.load(open(f"{root}/examples/premium-showcase.json"))
assert os.path.getsize(f"{root}/assets/showcase.gif") > 10000
assert not os.path.exists(f"{root}/assets/threejs-preview.svg")
json.load(open(f"{root}/examples/scroll-travel-hero.json"))
assert os.path.getsize(f"{root}/examples/threejs/scroll-travel-hero.html")>3000
assert os.path.exists(f"{root}/skills/scroll-travel-hero/SKILL.md")
anims = sorted(glob.glob(f"{root}/examples/animations/*.json"))
assert len(anims) == 8, anims
for a in anims: json.load(open(a))
for doc in ["render-py","scene-json","pillow","ffmpeg-ffprobe","smoke-test","svg-smil","mermaid","threejs"]:
    assert os.path.exists(f"{root}/docs/tools/{doc}.md"), doc
print("static checks OK:", len(anims), "animation examples, 8 tool docs, showcase GIF")
print("SMOKE PASS")
