#!/usr/bin/env python3
import os, subprocess, sys
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out="/tmp/mhmg_smoke.mp4"
r=subprocess.run([sys.executable,f"{root}/scripts/render.py",f"{root}/examples/intro.json","-o",out],capture_output=True,text=True)
print(r.stdout,r.stderr[-500:])
assert r.returncode==0 and os.path.getsize(out)>10000, "render failed"
probe=subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=width,height","-of","csv=p=0",out],capture_output=True,text=True)
print("probe",probe.stdout.strip())
assert probe.stdout.strip()=="1080,1920"
print("SMOKE PASS")
