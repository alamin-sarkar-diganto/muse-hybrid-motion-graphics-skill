#!/usr/bin/env python3
"""Muse Hybrid Motion Graphics - original renderer (v2).

Scene JSON -> native 1080x1920 MP4/GIF via PIL frames + ffmpeg.
Single scene, or multi-scene sequence ("scenes": [...]) with crossfades.
Themes: "dark-grid", "cream", "premium-dark" / "premium-cream"
(studio light field, depth bokeh, animated grain, vignette, colour grade; no grid). Elements:
text, selection, bar, ring, card, checklist, dots, pill, phone, prompt,
diagram, orb, glass, dashboard (glossy specular cards + light sweep).
No network, no telemetry. Run only with user approval (see README).
"""
import argparse, json, math, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
try:
    import numpy as _np
except Exception:
    _np=None

W, H = 1080, 1920
INK = (22, 24, 38)
CREAM = (252, 240, 198)
SELECT_BLUE = (58, 120, 246)

def font(size, bold=False, serif=False):
    if serif:
        names = ["DejaVuSerif-Bold.ttf" if bold else "DejaVuSerif.ttf"]
        dirs = ["/usr/share/fonts/truetype/dejavu/"]
    else:
        names = ["DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf",
                 "LiberationSans-Bold.ttf" if bold else "LiberationSans-Regular.ttf"]
        dirs = ["/usr/share/fonts/truetype/dejavu/", "/usr/share/fonts/truetype/liberation/"]
    for d in dirs:
        for n in names:
            p = d + n
            if os.path.exists(p):
                return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def hexcol(c, default=(255, 255, 255)):
    if not c:
        return default
    c = c.lstrip('#')
    return tuple(int(c[i:i+2], 16) for i in (0, 2, 4))

def ease(t, kind="out"):
    t = max(0.0, min(1.0, t))
    return {"linear": t, "out": 1-(1-t)**3, "in": t**3,
            "inout": t*t*(3-2*t), "expo": 1-2**(-10*t) if t<1 else 1,
            "spring": 1-math.exp(-6*t)*math.cos(10*t),
            "back": 1 + 2.7*(t-1)**3 + 1.7*(t-1)**2}.get(kind, 1-(1-t)**3)

def lerp(a, b, t):
    return a + (b - a) * t

def mix(c1, c2, t):
    return tuple(int(lerp(a, b, t)) for a, b in zip(c1, c2))

# ---------------------------------------------------------------- backgrounds
_BG_CACHE={}
def _background_uncached(scene, t):
    theme = scene.get("theme", "")
    if theme in ("premium-dark","premium-cream"):
        return _premium_bg(scene,t)
    if theme == "cream":
        top, bot = (255, 248, 214), (248, 226, 160)
        img = Image.new("RGB", (W, H), top)
        d = ImageDraw.Draw(img, "RGBA")
        for y in range(0, H, 4):
            d.line([(0, y), (W, y+4)], fill=mix(top, bot, y / H) + (255,))
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        gd.ellipse([W*0.55, -350, W+450, 650], fill=(255, 190, 90, 90))
        gd.ellipse([-450, H-650, 420, H+350], fill=(255, 170, 80, 70))
        img = Image.alpha_composite(img.convert("RGBA"),
                                    glow.filter(ImageFilter.GaussianBlur(140)))
        d = ImageDraw.Draw(img, "RGBA")
        for gx in range(0, W+1, 90):
            d.line([(gx, 0), (gx, H)], fill=(120, 90, 30, 9), width=1)
        for gy in range(0, H+1, 90):
            d.line([(0, gy), (W, gy)], fill=(120, 90, 30, 9), width=1)
        return img
    if theme == "dark-grid":
        top, bot = (16, 14, 44), (6, 8, 30)
        img = Image.new("RGB", (W, H), top)
        d = ImageDraw.Draw(img, "RGBA")
        for y in range(0, H, 4):
            d.line([(0, y), (W, y+4)], fill=mix(top, bot, y / H) + (255,))
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        drift = math.sin(t * 0.7) * 40
        gd.ellipse([W*0.35+drift, -420, W+520, 620], fill=(214, 74, 40, 130))
        gd.ellipse([-520, H-700, 380, H+420], fill=(30, 80, 200, 90))
        gd.ellipse([W*0.2, H*0.42, W*0.95, H*0.78], fill=(120, 40, 90, 55))
        img = Image.alpha_composite(img.convert("RGBA"),
                                    glow.filter(ImageFilter.GaussianBlur(160)))
        d = ImageDraw.Draw(img, "RGBA")
        for gx in range(0, W+1, 90):
            d.line([(gx, 0), (gx, H)], fill=(255, 255, 255, 10), width=1)
        for gy in range(0, H+1, 90):
            d.line([(0, gy), (W, gy)], fill=(255, 255, 255, 10), width=1)
        return img
    # plain background (v1 behaviour): solid + drifting accent shapes
    bg = hexcol(scene.get("background", "#0A0A0B"))
    img = Image.new("RGB", (W, H), bg).convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")
    accent = hexcol(scene.get("accent", "#2FE92B"))
    for i in range(5):
        y = int((i*430 + t*60) % (H+400)) - 200
        d.ellipse([-300, y, 500, y+500], fill=accent + (18,))
        d.ellipse([W-400, y+200, W+300, y+700], fill=(255, 255, 255, 10))
    return img

def background(scene, t):
    theme = scene.get("theme", "")
    if theme in ("premium-dark", "premium-cream"):
        return _background_uncached(scene, t)  # smooth per-frame particles
    if theme in ("cream", "dark-grid"):
        key = (theme, round(t * 2))
        if key not in _BG_CACHE:
            if len(_BG_CACHE) > 24:
                _BG_CACHE.clear()
            _BG_CACHE[key] = _background_uncached(scene, t)
        return _BG_CACHE[key].copy()
    return _background_uncached(scene, t)


# ---------------------------------------------------------------- premium
_GRAIN=None; _VIGNETTE=None
def _grain(alpha=14):
    global _GRAIN
    if _GRAIN is None:
        if _np is not None:
            rng=_np.random.default_rng(7)
            n=rng.integers(0,255,(H,W),dtype=_np.uint8)
            _GRAIN=Image.fromarray(_np.dstack([n,n,n,_np.full((H,W),alpha,_np.uint8)]),"RGBA")
        else:
            _GRAIN=Image.new("RGBA",(W,H),(0,0,0,0))
    return _GRAIN
def _vignette(strength=120):
    global _VIGNETTE
    if _VIGNETTE is None:
        if _np is not None:
            yy,xx=_np.mgrid[0:H,0:W]
            d=_np.sqrt(((xx-W/2)/(W*0.72))**2+((yy-H/2)/(H*0.62))**2)
            a=_np.clip((d-0.55)*strength,0,strength).astype(_np.uint8)
            _VIGNETTE=Image.fromarray(_np.dstack([_np.zeros((H,W),_np.uint8)]*3+[a]),"RGBA")
        else:
            _VIGNETTE=Image.new("RGBA",(W,H),(0,0,0,0))
    return _VIGNETTE
def _gradient(top,bot):
    if _np is not None:
        t=_np.linspace(0,1,H)[:,None,None]
        arr=(_np.array(top)[None,None,:]*(1-t)+_np.array(bot)[None,None,:]*t)
        return Image.fromarray(_np.repeat(arr,W,axis=1).astype(_np.uint8),"RGB").convert("RGBA")
    img=Image.new("RGB",(W,H),top); d=ImageDraw.Draw(img)
    for y in range(H): d.line([(0,y),(W,y)],fill=mix(top,bot,y/H))
    return img.convert("RGBA")
_BOKEH_CACHE={}
def _bokeh_sprite(r,color,alpha):
    key=(r,color,alpha//4)
    if key not in _BOKEH_CACHE:
        d=r*2+8; spr=Image.new("RGBA",(d,d),(0,0,0,0)); dr=ImageDraw.Draw(spr)
        # soft radial falloff: concentric discs, then heavy blur -> no hard dot edge
        for i in range(r,0,-2):
            f=i/r; a=int(alpha*(1-f)**1.6)
            dr.ellipse([d/2-i,d/2-i,d/2+i,d/2+i],fill=color+(a,))
        _BOKEH_CACHE[key]=spr.filter(ImageFilter.GaussianBlur(max(2,r*0.35)))
    return _BOKEH_CACHE[key]
_LIGHT_CACHE={}
def _light_field(cream,t):
    """Studio backdrop light, computed at quarter res and upscaled:
    smooth aurora pools + diagonal shaft, no hard ellipse edges, no grid."""
    key=(cream,round(t*2))
    if key in _LIGHT_CACHE: return _LIGHT_CACHE[key]
    if len(_LIGHT_CACHE)>10: _LIGHT_CACHE.clear()
    w,h=W//4,H//4
    if cream:
        base=_gradient((253,246,226),(238,219,182)).resize((w,h))
        pools=[(0.82,0.06,0.85,(255,196,120),86),(0.08,0.92,0.8,(255,214,150),64),
               (0.25,0.45,0.95,(255,255,248),58),(0.9,0.72,0.6,(244,190,140),40)]
    else:
        base=_gradient((17,19,42),(4,5,16)).resize((w,h))
        pools=[(0.82,0.02,0.95,(196,86,54),104),(0.04,0.98,0.9,(42,80,186),104),
               (0.42,0.46,1.1,(86,62,162),78),(0.94,0.76,0.66,(20,134,134),48)]
    glow=Image.new("RGBA",(w,h),(0,0,0,0)); gd=ImageDraw.Draw(glow)
    for i,(fx,fy,fr,col,al) in enumerate(pools):
        cx=(fx+math.sin(t*0.22+i*1.7)*0.045)*w
        cy=(fy+math.cos(t*0.17+i*2.3)*0.03)*h
        r=fr*w*(1+math.sin(t*0.3+i)*0.05)
        breathe=0.9+0.1*math.sin(t*0.4+i*1.3)
        gd.ellipse([cx-r,cy-r*1.25,cx+r,cy+r*1.25],fill=col+(int(al*breathe),))
    glow=glow.filter(ImageFilter.GaussianBlur(46))
    img=Image.alpha_composite(base,glow)
    # slow diagonal light shaft, very soft
    shaft=Image.new("RGBA",(w,h),(0,0,0,0)); sd=ImageDraw.Draw(shaft)
    sx=((t*14)%(w*2.2))-w*0.6
    sd.polygon([(sx,h),(sx+w*0.34,0),(sx+w*0.62,0),(sx+w*0.28,h)],
               fill=(255,244,220,12 if cream else 8))
    img=Image.alpha_composite(img,shaft.filter(ImageFilter.GaussianBlur(52)))
    # horizon glow near floor for depth
    hor=Image.new("RGBA",(w,h),(0,0,0,0)); hd=ImageDraw.Draw(hor)
    hd.ellipse([-w*0.3,h*0.86,w*1.3,h*1.22],
               fill=(255,220,170,44) if cream else (70,90,190,40))
    img=Image.alpha_composite(img,hor.filter(ImageFilter.GaussianBlur(30)))
    img=img.resize((W,H),Image.BICUBIC).filter(ImageFilter.GaussianBlur(2))
    _LIGHT_CACHE[key]=img
    return img
def _premium_bg(scene,t):
    cream=scene.get("theme")=="premium-cream"
    img=_light_field(cream,t).copy()
    # depth bokeh particles: blurred, varied size/parallax, slow drift + twinkle.
    # Deliberately NO grid lines and NO hard white dust dots (cheap look).
    for i in range(64):
        seed=i*2654435761%10000/10000.0
        depth=(i%5)/4.0                      # 0 far .. 1 near
        r=int(5+depth*30+seed*10)
        speed=5+depth*13                     # px/s upward, near = faster
        px=(seed*W+math.sin(t*(0.25+depth*0.3)+i*1.9)*(10+depth*22))%W
        py=(H-((i*331+t*speed)%(H+160)))+80
        tw=0.72+0.28*math.sin(t*(0.8+seed)+i*2.4)
        alpha=int((13+depth*26)*tw) if not cream else int((14+depth*22)*tw)
        col=(255,214,160) if cream else ((255,226,196) if i%3 else (190,210,255))
        spr=_bokeh_sprite(r,col,alpha)
        img.alpha_composite(spr,(int(px-spr.width/2),int(py-spr.height/2)))
    # animated fine grain (shifted crop each frame, low alpha) + soft vignette
    grain=_grain(7 if cream else 9)
    gx,gy=int((t*37)%64),int((t*53)%64)
    img.alpha_composite(grain.crop((gx,gy,gx+W-64,gy+H-64)).resize((W,H)))
    img=Image.alpha_composite(img,_vignette(46 if cream else 96))
    return img
_SHADOW_CACHE={}
def glossy_sprite(w,h,radius,top,bot,alpha=255,sweep=0.0):
    radius=max(1,min(radius,w//2,h//2))
    """Glossy gradient card: specular top band, edge light, diagonal sweep."""
    if _np is not None:
        tt=_np.linspace(0,1,h)[:,None,None]
        arr=(_np.array(top)[None,None,:]*(1-tt)+_np.array(bot)[None,None,:]*tt)
        spr=Image.fromarray(_np.repeat(arr,w,axis=1).astype(_np.uint8),"RGB").convert("RGBA")
    else:
        spr=Image.new("RGBA",(w,h),top+(255,))
    mask=Image.new("L",(w,h),0); ImageDraw.Draw(mask).rounded_rectangle([0,0,w-1,h-1],radius,fill=255)
    over=Image.new("RGBA",(w,h),(0,0,0,0)); od=ImageDraw.Draw(over)
    od.rectangle([2,2,w-3,max(6,h*0.42)],fill=(255,255,255,52))
    if sweep>0:
        sx=int(-w*0.4+sweep*w*1.8)
        od.polygon([(sx,h),(sx+w*0.28,0),(sx+w*0.5,0),(sx+w*0.22,h)],fill=(255,255,255,44))
    over=over.filter(ImageFilter.GaussianBlur(18))
    spr=Image.alpha_composite(spr,over)
    d=ImageDraw.Draw(spr,"RGBA")
    d.rounded_rectangle([1,1,w-2,h-2],radius,outline=(255,255,255,120),width=2)
    d.line([(radius,2),(w-radius,2)],fill=(255,255,255,190),width=3)
    spr.putalpha(mask.point(lambda a:int(a*alpha/255)))
    return spr
def paste_glossy(img,box,radius,top,bot,alpha=255,sweep=0.0,shadow=110):
    x0,y0,x1,y1=[int(v) for v in box]; w,h=x1-x0,y1-y0
    key=(w,h,radius,shadow)
    if key not in _SHADOW_CACHE:
        sh=Image.new("RGBA",(w+120,h+140),(0,0,0,0))
        ImageDraw.Draw(sh).rounded_rectangle([60,76,w+60,h+76],radius,fill=(8,6,28,shadow))
        _SHADOW_CACHE[key]=sh.filter(ImageFilter.GaussianBlur(34))
    img.alpha_composite(_SHADOW_CACHE[key],(x0-60,y0-60))
    img.alpha_composite(glossy_sprite(w,h,radius,top,bot,alpha,sweep),(x0,y0))
    return ImageDraw.Draw(img,"RGBA")

# ---------------------------------------------------------------- helpers
def shadow_card(img, box, radius, fill, outline=None, width=2, blur=26, dy=18):
    pad = blur * 2 + 8
    x0, y0 = int(box[0]-pad), int(box[1]-pad)
    x1, y1 = int(box[2]+pad), int(box[3]+pad+dy)
    sh = Image.new("RGBA", (max(1, x1-x0), max(1, y1-y0)), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle([box[0]-x0, box[1]-y0+dy, box[2]-x0, box[3]-y0+dy],
                         radius, fill=(20, 16, 40, 90))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)), (x0, y0))
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle(box, radius, fill=fill, outline=outline, width=width)
    return d

def wrap(d, text, f, max_w):
    lines = []
    for para in text.split("\n"):
        words, cur = para.split(), ""
        for wd in words:
            trial = (cur + " " + wd).strip()
            if d.textlength(trial, font=f) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur); cur = wd
        lines.append(cur)
    return "\n".join(lines)

# ---------------------------------------------------------------- elements
def draw_element(img, scene, el, t, dur):
    start = el.get("start", 0)
    edur = el.get("duration", dur - start)
    lt = (t - start) / max(edur, 0.01)
    if lt < 0:
        return
    e = ease(min(lt, 1), el.get("easing", "out"))
    alpha = int(255 * min(1, lt * 3)) if lt < 1 else 255
    kind = el.get("type", "text")
    x = el.get("x", W // 2)
    y = el.get("y", H // 2) + int((1 - e) * el.get("rise", 70))
    accent = hexcol(scene.get("accent", "#2FE92B"))
    dark_theme = scene.get("theme") not in ("cream","premium-cream")
    default_col = "#FFFFFF" if dark_theme else "#161826"
    col = hexcol(el.get("color", default_col)) + (alpha,)
    d = ImageDraw.Draw(img, "RGBA")

    if kind == "text":
        f = font(el.get("size", 72), el.get("bold", True), el.get("serif", False))
        txt = el.get("text", "")
        if el.get("typewriter"):
            txt = txt[:int(len(txt) * min(1, lt * 1.4))]
        d.multiline_text((x, y), txt, font=f, fill=col, anchor="mm",
                         align=el.get("align", "center"), spacing=14)
        if el.get("underline"):
            tw = d.textlength(el.get("text", ""), font=f)
            uy = y + el.get("size", 72) * 0.75
            d.rounded_rectangle([x-tw/2, uy, x-tw/2+tw*e, uy+10], 5,
                                fill=accent + (alpha,))

    elif kind == "selection":
        # Serif word inside an animated editor-style selection box with handles.
        f = font(el.get("size", 96), False, serif=True)
        txt = el.get("text", "")
        tw = d.textlength(txt, font=f)
        pad_x, pad_y = 34, 22
        bw, bh = (tw + pad_x*2) * e, el.get("size", 96) + pad_y*2
        x0, y0 = x - (tw + pad_x*2)/2, y - bh/2
        box_col = hexcol(el.get("box", "#3A78F6")) + (alpha,)
        d.rounded_rectangle([x0, y0, x0+bw, y0+bh], 8, outline=box_col, width=4)
        if e > 0.85:  # corner handles pop in
            hs = 11
            for hx, hy in [(x0, y0), (x0+bw, y0), (x0, y0+bh), (x0+bw, y0+bh)]:
                d.ellipse([hx-hs, hy-hs, hx+hs, hy+hs], fill=(255, 255, 255, alpha),
                          outline=box_col, width=4)
        d.text((x, y), txt, font=f, fill=col, anchor="mm")

    elif kind == "bar":
        w, h = el.get("width", 760), el.get("height", 18)
        track = (255, 255, 255, 40) if dark_theme else (22, 24, 38, 36)
        d.rounded_rectangle([x-w/2, y, x+w/2, y+h], h//2, fill=track)
        d.rounded_rectangle([x-w/2, y, x-w/2+w*e, y+h], h//2, fill=accent + (alpha,))

    elif kind == "ring":
        r = el.get("radius", 220)
        track = (255, 255, 255, 36) if dark_theme else (22, 24, 38, 30)
        d.arc([x-r, y-r, x+r, y+r], 0, 360, width=el.get("width", 26), fill=track)
        if scene.get("theme","").startswith("premium"):
            glow=Image.new("RGBA",(W,H),(0,0,0,0)); gd=ImageDraw.Draw(glow)
            gd.arc([x-r,y-r,x+r,y+r],-90,-90+360*e,width=el.get("width",26)+14,fill=accent+(150,))
            img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(22))); d=ImageDraw.Draw(img,"RGBA")
            d.arc([x-r, y-r, x+r, y+r], 0, 360, width=el.get("width", 26), fill=track)
        d.arc([x-r, y-r, x+r, y+r], -90, -90 + 360*e,
              width=el.get("width", 26), fill=accent + (alpha,))
        if scene.get("theme","").startswith("premium"):
            d.arc([x-r+7, y-r+7, x+r-7, y+r-7], -90, -90 + 360*e,
                  width=7, fill=(255,255,255,int(alpha*0.55)))
        if el.get("label"):
            d.text((x, y), el["label"], font=font(el.get("size", 96), True),
                   fill=col, anchor="mm")

    elif kind == "card":
        w, h = el.get("width", 860), el.get("height", 320)
        fill = hexcol(el.get("fill", "#FFFFFF" if not dark_theme else "#1B1E33")) + (alpha,)
        outline = (22, 24, 38, 28) if not dark_theme else (255, 255, 255, 46)
        d = shadow_card(img, [x-w/2, y-h/2, x+w/2, y+h/2], el.get("radius", 36),
                        fill, outline)
        ty = y
        if el.get("title"):
            d.text((x, y - h/2 + 78), el["title"],
                   font=font(el.get("title_size", 58), True),
                   fill=hexcol(el.get("title_color", el.get("color", default_col))) + (alpha,),
                   anchor="mm")
            ty = y + 46
        if el.get("text"):
            f = font(el.get("size", 52), el.get("bold", False))
            d.multiline_text((x, ty), wrap(d, el["text"], f, w - 110), font=f,
                             fill=col, anchor="mm", align="center", spacing=12)

    elif kind == "checklist":
        w = el.get("width", 860)
        items = el.get("items", [])
        h = el.get("height", 150 + len(items) * 118)
        fill = hexcol(el.get("fill", "#FFFFFF" if not dark_theme else "#1B1E33")) + (alpha,)
        if scene.get("theme","").startswith("premium"):
            d = paste_glossy(img,[x-w/2,y-h/2,x+w/2,y+h/2],36,(255,255,252) if not dark_theme else (52,54,96),(240,228,200) if not dark_theme else (18,20,48),alpha,sweep=min(1,max(0,(lt-0.2)*1.3)))
        else:
            d = shadow_card(img, [x-w/2, y-h/2, x+w/2, y+h/2], 36, fill,
                        (22, 24, 38, 28) if not dark_theme else (255, 255, 255, 46))
        cy = y - h/2 + 72
        if el.get("title"):
            d.text((x-w/2+64, cy), el["title"], font=font(52, True), fill=col, anchor="lm")
            cy += 96
        for i, item in enumerate(items):
            ie = ease(min(1, max(0, lt*1.6 - i*0.18)), "back")
            if ie <= 0:
                continue
            bx, by = x-w/2+64, cy + i*118
            d.rounded_rectangle([bx, by-30, bx+60, by+30], 14,
                                fill=accent + (int(alpha*min(1, ie)),))
            d.line([(bx+16, by), (bx+27, by+13), (bx+46, by-15)],
                   fill=(255, 255, 255, alpha), width=8)
            d.text((bx+96, by), item, font=font(el.get("size", 50), True),
                   fill=col, anchor="lm")

    elif kind == "pill":
        f = font(el.get("size", 46), True)
        txt = el.get("text", "")
        tw = d.textlength(txt, font=f)
        w, h = tw + 110, el.get("height", 104)
        fill = hexcol(el.get("fill", "#1B1E33" if dark_theme else "#FFFFFF")) + (alpha,)
        d = shadow_card(img, [x-w/2, y-h/2, x+w/2, y+h/2], h//2, fill,
                        (255, 255, 255, 40) if dark_theme else (22, 24, 38, 26))
        d.text((x, y), txt, font=f, fill=col, anchor="mm")

    elif kind == "dots":
        n = el.get("count", 5)
        cols = el.get("colors")
        for i in range(n):
            cx = x + (i - (n-1)/2) * 70
            bounce = abs(math.sin(t*4 + i)) * 26
            c = hexcol(cols[i % len(cols)]) if cols else accent
            d.ellipse([cx-15, y-bounce-15, cx+15, y-bounce+15], fill=c + (alpha,))

    elif kind == "prompt":
        # Agent prompt card: traffic dots, label, typewriter line + blinking cursor.
        w, h = el.get("width", 900), el.get("height", 300)
        fill = hexcol(el.get("fill", "#FFFDF4")) + (alpha,)
        if scene.get("theme","").startswith("premium"):
            d = paste_glossy(img,[x-w/2,y-h/2,x+w/2,y+h/2],40,(255,255,252),(242,231,205),alpha,sweep=min(1,max(0,(lt-0.2)*1.3)))
        else:
            d = shadow_card(img, [x-w/2, y-h/2, x+w/2, y+h/2], 40, fill, (22, 24, 38, 24))
        for i, c in enumerate([(255, 92, 84), (255, 189, 46), (40, 200, 100)]):
            cx = x - w/2 + 58 + i*46
            d.ellipse([cx-13, y-h/2+40, cx+13, y-h/2+66], fill=c + (alpha,))
        d.text((x-w/2+210, y-h/2+53), el.get("label", "Agent"),
               font=font(42, True), fill=INK + (alpha,), anchor="lm")
        txt = el.get("text", "")
        shown = txt[:int(len(txt) * min(1, lt * 1.25))]
        f = font(el.get("size", 54), False)
        tx, ty = x - w/2 + 58, y + 52
        d.text((tx, ty), '"' + shown, font=f, fill=INK + (alpha,), anchor="lm")
        if lt < 1.15 and int(t * 2.4) % 2 == 0:  # cursor
            cx = tx + d.textlength('"' + shown, font=f) + 8
            d.line([(cx, ty-34), (cx, ty+34)], fill=SELECT_BLUE + (alpha,), width=6)
        elif lt >= 1.15:
            cx = tx + d.textlength('"' + shown, font=f) + 8
            d.text((cx, ty), '"', font=f, fill=INK + (alpha,), anchor="lm")

    elif kind == "phone":
        w, h = el.get("width", 520), el.get("height", 1040)
        x0, y0, x1, y1 = x-w/2, y-h/2, x+w/2, y+h/2
        d = shadow_card(img, [x0, y0, x1, y1], 74, (12, 12, 20, alpha), None, blur=34, dy=26)
        screen = hexcol(el.get("screen", "#FFFDF4")) + (alpha,)
        d.rounded_rectangle([x0+16, y0+16, x1-16, y1-16], 60, fill=screen)
        # status bar + punch camera
        d.text((x0+52, y0+58), el.get("time", "9:41"), font=font(36, True),
               fill=INK + (alpha,), anchor="lm")
        d.ellipse([x-14, y0+44, x+14, y0+72], fill=(12, 12, 20, alpha))
        for i in range(4):
            bx = x1 - 150 + i*26
            d.rounded_rectangle([bx, y0+66-(i+1)*7, bx+16, y0+66], 4, fill=INK + (alpha,))
        sy = y0 + 150
        if el.get("title"):
            d.text((x0+52, sy), el["title"], font=font(58, True),
                   fill=INK + (alpha,), anchor="lm")
            sy += 66
        if el.get("subtitle"):
            d.text((x0+52, sy), el["subtitle"], font=font(34, False),
                   fill=(120, 118, 110, alpha), anchor="lm")
            sy += 58
        rows = el.get("rows", [])
        highlight = el.get("highlight", -1)
        for i, row in enumerate(rows):
            re_ = ease(min(1, max(0, lt*1.8 - i*0.14)), "out")
            if re_ <= 0:
                continue
            ry = sy + 54 + i*104
            if i == highlight:
                hp = 0.5 + 0.5*math.sin(t*5)
                d.rounded_rectangle([x0+36, ry-46, x1-36, ry+46], 26,
                                    fill=mix((255, 244, 200), (255, 226, 150), hp) + (alpha,))
            dot = hexcol(row.get("color", "#3A78F6")) if isinstance(row, dict) else accent
            label = row.get("label", "") if isinstance(row, dict) else str(row)
            d.ellipse([x0+52, ry-26, x0+104, ry+26], fill=dot + (int(alpha*re_),))
            d.text((x0+132, ry), label, font=font(44, False),
                   fill=INK + (int(alpha*re_),), anchor="lm")
            d.text((x1-58, ry), ">", font=font(44, False),
                   fill=(170, 168, 158, alpha), anchor="mm")
        if el.get("ring_label"):
            rcx, rcy, r = x, y + h*0.16, el.get("ring_radius", 170)
            d.arc([rcx-r, rcy-r, rcx+r, rcy+r], 0, 360, width=30, fill=(22, 24, 38, 28))
            d.arc([rcx-r, rcy-r, rcx+r, rcy+r], -90, -90+360*e, width=30,
                  fill=accent + (alpha,))
            d.text((rcx, rcy), el["ring_label"], font=font(104, True),
                   fill=INK + (alpha,), anchor="mm")
            if el.get("ring_caption"):
                d.text((rcx, rcy+r+58), el["ring_caption"], font=font(34, False),
                       fill=(120, 118, 110, alpha), anchor="mm")
        if el.get("footer"):
            fw = d.textlength(el["footer"], font=font(34, True)) + 72
            d.rounded_rectangle([x-fw/2, y1-118, x+fw/2, y1-52], 33,
                                fill=(22, 24, 38, alpha))
            d.text((x, y1-85), el["footer"], font=font(34, True),
                   fill=(255, 255, 255, alpha), anchor="mm")

    elif kind == "diagram":
        # Hub-and-spoke: satellite chips, dashed connectors draw in, dark hub.
        nodes = el.get("nodes", [])
        hub_w, hub_h = el.get("hub_width", 460), el.get("hub_height", 190)
        positions = []
        for node in nodes:
            positions.append((x + node.get("dx", 0), y + node.get("dy", 0)))
        for (nx, ny) in positions:  # dashed connector, drawn with progress
            ex, ey = lerp(nx, x, e), lerp(ny, y, e)
            steps = 26
            for s in range(int(steps * e)):
                if s % 2:
                    continue
                px = lerp(nx, ex, s/steps); py = lerp(ny, ey, s/steps)
                qx = lerp(nx, ex, (s+1)/steps); qy = lerp(ny, ey, (s+1)/steps)
                d.line([(px, py), (qx, qy)], fill=(22, 24, 38, int(alpha*0.45)), width=4)
        for node, (nx, ny) in zip(nodes, positions):
            f = font(el.get("size", 50), True)
            tw = d.textlength(node.get("label", ""), font=f)
            w2, h2 = tw + 104, 124
            d = shadow_card(img, [nx-w2/2, ny-h2/2, nx+w2/2, ny+h2/2], 34,
                            (255, 253, 244, alpha), (22, 24, 38, 22))
            d.text((nx, ny), node.get("label", ""), font=f, fill=INK + (alpha,), anchor="mm")
        d = shadow_card(img, [x-hub_w/2, y-hub_h/2, x+hub_w/2, y+hub_h/2], 40,
                        hexcol(el.get("hub_fill", "#161826")) + (alpha,), None)
        d.text((x, y-34), el.get("hub", "HUB"), font=font(64, True),
               fill=(255, 255, 255, alpha), anchor="mm")
        if el.get("hub_sub"):
            d.text((x, y+44), el["hub_sub"], font=font(38, False),
                   fill=(200, 202, 220, alpha), anchor="mm")

    elif kind == "orb":
        r=int(el.get("radius",120)*(0.6+0.4*e)); cx,cy=int(x),int(y+math.sin(t*1.4)*14)
        orb=Image.new("RGBA",(r*2,r*2),(0,0,0,0)); od=ImageDraw.Draw(orb)
        for i in range(r,0,-4):
            f=i/r; od.ellipse([r-i,r-i,r+i,r+i],fill=mix((255,190,120),accent,f)+(alpha,))
        od.ellipse([r*0.46,r*0.22,r*0.8,r*0.5],fill=(255,255,255,170)); od.ellipse([2,2,r*2-2,r*2-2],outline=(0,0,0,70),width=3)
        glow=orb.filter(ImageFilter.GaussianBlur(26)); img.alpha_composite(glow,(cx-r,cy-r)); img.alpha_composite(orb.filter(ImageFilter.GaussianBlur(2)),(cx-r,cy-r))

    elif kind in ("glass","dashboard"):
        w=int(el.get("width",880)*(0.92+0.08*e)); h=int(el.get("height",560)*(0.92+0.08*e))
        sweep=min(1,max(0,(lt-0.25)*1.4)) if lt<1.4 else 0
        if dark_theme: top,bot=(52,54,96),(18,20,48)
        else: top,bot=(255,255,250),(244,228,196)
        d=paste_glossy(img,[x-w/2,y-h/2,x+w/2,y+h/2],44,top,bot,alpha,sweep)
        tc=(255,255,255,alpha) if dark_theme else INK+(alpha,)
        mc=(190,196,230,alpha) if dark_theme else (120,112,96,alpha)
        for i,c in enumerate([(255,92,84),(255,189,46),(40,200,100)]):
            cx=x-w/2+56+i*44; d.ellipse([cx-12,y-h/2+38,cx+12,y-h/2+62],fill=c+(alpha,))
        if el.get("title"):
            d.text((x-w/2+56,y-h/2+118),el["title"],font=font(el.get("title_size",54),True),fill=tc,anchor="lm")
        if el.get("subtitle"):
            d.text((x-w/2+56,y-h/2+182),el["subtitle"],font=font(36,False),fill=mc,anchor="lm")
        if kind=="dashboard":
            # KPI + animated glossy bars + glowing line chart
            kpi=el.get("kpi","")
            if kpi: d.text((x+w/2-56,y-h/2+118),kpi,font=font(64,True),fill=accent+(alpha,),anchor="rm")
            bx0,by1=x-w/2+70,y+h/2-70; bw=(w-180)/7
            vals=el.get("bars",[0.35,0.55,0.45,0.7,0.62,0.85,1.0])
            for i,v in enumerate(vals):
                be=ease(min(1,max(0,lt*1.5-i*0.07)),"expo"); bh=(h-330)*v*be
                bx=bx0+i*(bw+16)
                bar=glossy_sprite(int(bw),max(8,int(bh)),16,mix(accent,(255,255,255),0.35),accent,alpha)
                img.alpha_composite(bar,(int(bx),int(by1-bh)))
            d=ImageDraw.Draw(img,"RGBA")
            pts=[]
            for i,v in enumerate(vals):
                be=ease(min(1,max(0,lt*1.5-i*0.07)),"expo")
                pts.append((bx0+i*(bw+16)+bw/2,by1-(h-330)*v*be-26))
            if len(pts)>1:
                glow=Image.new("RGBA",(W,H),(0,0,0,0)); gd=ImageDraw.Draw(glow)
                gd.line(pts,fill=(255,255,255,180),width=10,joint="curve")
                img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(10)))
                d=ImageDraw.Draw(img,"RGBA"); d.line(pts,fill=(255,255,255,alpha),width=6,joint="curve")
                for px,py in pts: d.ellipse([px-9,py-9,px+9,py+9],fill=(255,255,255,alpha),outline=accent+(alpha,),width=4)
        elif el.get("text"):
            f=font(el.get("size",50),False)
            d.multiline_text((x,y+70),wrap(d,el["text"],f,w-130),font=f,fill=tc,anchor="mm",align="center",spacing=14)

def draw_scene(scene, t):
    dur = float(scene.get("duration", 5))
    img = background(scene, t)
    for el in scene.get("elements", []):
        draw_element(img, scene, el, t, dur)
    out=img.convert("RGB")
    if scene.get("theme","").startswith("premium"):
        out=ImageEnhance.Color(out).enhance(1.14)
        out=ImageEnhance.Contrast(out).enhance(1.06)
        out=ImageEnhance.Sharpness(out).enhance(1.12)
    return out

def frame_at(root, t):
    scenes = root.get("scenes")
    if not scenes:
        return draw_scene(root, t)
    # locate scene, crossfade into the next during the last 0.35s
    acc = 0.0
    for i, sc in enumerate(scenes):
        dur = float(sc.get("duration", 3))
        if t < acc + dur or i == len(scenes) - 1:
            local = t - acc
            img = draw_scene(sc, min(local, dur))
            fade = 0.35
            if i < len(scenes) - 1 and local > dur - fade:
                nxt = draw_scene(scenes[i+1], 0)
                img = Image.blend(img, nxt, (local - (dur - fade)) / fade)
            return img
        acc += dur
    return draw_scene(scenes[-1], float(scenes[-1].get("duration", 3)))

def total_duration(root):
    if root.get("scenes"):
        return sum(float(s.get("duration", 3)) for s in root["scenes"])
    return float(root.get("duration", 5))

def render(scene_path, out, fps=30):
    with open(scene_path) as fh:
        root = json.load(fh)
    dur = total_duration(root)
    frames = max(1, int(dur * fps))
    cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(fps), "-i", "-"]
    if out.endswith(".gif"):
        cmd += ["-vf", "scale=540:960", out]
    else:
        cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "17",
                "-pix_fmt", "yuv420p", "-r", str(fps), out]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                            stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    try:
        for i in range(frames):
            proc.stdin.write(frame_at(root, i / fps).tobytes())
        proc.stdin.close()
    except BrokenPipeError:
        pass
    err = proc.stderr.read().decode(errors="replace")
    if proc.wait():
        print(err[-2000:]); sys.exit(1)
    print(f"OK {out} {W}x{H} {dur}s {fps}fps")

if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("scene"); a.add_argument("-o", "--out", default="out.mp4")
    a.add_argument("--fps", type=int, default=30)
    x = a.parse_args(); render(x.scene, x.out, x.fps)
