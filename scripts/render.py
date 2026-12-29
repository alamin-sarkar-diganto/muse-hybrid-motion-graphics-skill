#!/usr/bin/env python3
"""Muse Hybrid Motion Graphics - original renderer.
Scene JSON -> 1080x1920 MP4/GIF via PIL frames + ffmpeg.
No network, no telemetry. Run only with user approval (see README).
"""
import argparse, json, math, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

W,H=1080,1920
def font(size,bold=False):
    paths=["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
           "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"]
    for p in paths:
        if os.path.exists(p): return ImageFont.truetype(p,size)
    return ImageFont.load_default()
def hexcol(c):
    c=c.lstrip('#'); return tuple(int(c[i:i+2],16) for i in (0,2,4))
def ease(t,kind="out"):
    t=max(0,min(1,t))
    return {"linear":t,"out":1-(1-t)**3,"in":t**3,"inout":t*t*(3-2*t),
            "back":1+2.7*(t-1)**3+1.7*(t-1)**2}.get(kind,1-(1-t)**3)
def lerp(a,b,t): return a+(b-a)*t

def draw_scene(scene,t,dur):
    bg=hexcol(scene.get("background","#0A0A0B"))
    img=Image.new("RGB",(W,H),bg); d=ImageDraw.Draw(img,"RGBA")
    # gradient bands + moving accent shapes (original procedural look)
    accent=hexcol(scene.get("accent","#2FE92B"))
    for i in range(5):
        y=int((i*430 + t*60)%(H+400))-200
        d.ellipse([-300,y,500,y+500],fill=accent+(18,))
        d.ellipse([W-400,y+200,W+300,y+700],fill=(255,255,255,10))
    for el in scene.get("elements",[]):
        start=el.get("start",0); edur=el.get("duration",dur-start)
        lt=(t-start)/max(edur,0.01)
        if lt<0: continue
        e=ease(min(lt,1),el.get("easing","out"))
        alpha=int(255*min(1,lt*3)) if lt<1 else 255
        kind=el.get("type","text")
        x=el.get("x",W//2); y=el.get("y",H//2)
        # entrance offset
        off=int((1-e)*el.get("rise",80)); y+=off
        col=hexcol(el.get("color","#FFFFFF"))+(alpha,)
        if kind=="text":
            f=font(el.get("size",72),el.get("bold",True))
            txt=el.get("text","")
            # typewriter option
            if el.get("typewriter"):
                txt=txt[:int(len(txt)*min(1,lt*1.4))]
            d.multiline_text((x,y),txt,font=f,fill=col,anchor="mm",align="center",spacing=14)
            if el.get("underline"):
                tw=d.textlength(el.get("text",""),font=f)
                d.rounded_rectangle([x-tw/2,y+el.get("size",72)*0.75,x-tw/2+tw*e,y+el.get("size",72)*0.75+10],5,fill=accent+(alpha,))
        elif kind=="bar":
            w=el.get("width",760); h=el.get("height",18)
            d.rounded_rectangle([x-w/2,y,x+w/2,y+h],h//2,fill=(255,255,255,40))
            d.rounded_rectangle([x-w/2,y,x-w/2+w*e,y+h],h//2,fill=accent+(alpha,))
        elif kind=="ring":
            r=el.get("radius",220)
            d.arc([x-r,y-r,x+r,y+r],-90,-90+360*e,width=el.get("width",26),fill=accent+(alpha,))
            if el.get("label"):
                d.text((x,y),el["label"],font=font(el.get("size",96),True),fill=col,anchor="mm")
        elif kind=="card":
            w=el.get("width",860); h=el.get("height",320)
            d.rounded_rectangle([x-w/2,y-h/2,x+w/2,y+h/2],36,fill=(255,255,255,16),outline=(255,255,255,50),width=2)
            if el.get("text"):
                d.multiline_text((x,y),el["text"],font=font(el.get("size",56),True),fill=col,anchor="mm",align="center",spacing=12)
        elif kind=="dots":
            n=el.get("count",5)
            for i in range(n):
                cx=x+(i-(n-1)/2)*70; bounce=abs(math.sin(t*4+i))*30
                d.ellipse([cx-16,y-bounce-16,cx+16,y-bounce+16],fill=accent+(alpha,))
    return img

def render(scene_path,out,fps=30):
    scene=json.load(open(scene_path))
    dur=float(scene.get("duration",5)); frames=int(dur*fps)
    with tempfile.TemporaryDirectory() as td:
        for i in range(frames):
            draw_scene(scene,i/fps,dur).save(f"{td}/{i:05d}.png")
        if out.endswith(".gif"):
            cmd=["ffmpeg","-y","-framerate",str(fps),"-i",f"{td}/%05d.png","-vf","scale=540:960",out]
        else:
            cmd=["ffmpeg","-y","-framerate",str(fps),"-i",f"{td}/%05d.png","-c:v","libx264","-pix_fmt","yuv420p","-r",str(fps),out]
        r=subprocess.run(cmd,capture_output=True,text=True)
        if r.returncode: print(r.stderr[-2000:]); sys.exit(1)
    print(f"OK {out} {W}x{H} {dur}s {fps}fps")
if __name__=="__main__":
    a=argparse.ArgumentParser(); a.add_argument("scene"); a.add_argument("-o","--out",default="out.mp4"); a.add_argument("--fps",type=int,default=30)
    x=a.parse_args(); render(x.scene,x.out,x.fps)
