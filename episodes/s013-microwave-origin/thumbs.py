"""Thumbnail options: 4 long (1280x720), 4 shorts (720x1280). Pixel picture, crisp text, safe margins."""
import sys; sys.path.insert(0, '../l003-only-chocolate'); sys.path.insert(0, '.')
import numpy as np
from PIL import Image
from comps import *
import art, os
os.makedirs('/tmp/s13th', exist_ok=True)

def make(name, W, H, bg, pic, texts):
    s = skia.Surface(W // 4, H // 4); c = s.getCanvas(); c.scale(.25, .25)
    art.PIXEL[0] = True
    c.drawRect(skia.Rect.MakeWH(W, H), P(bg))
    pic(c, W, H)
    im = Image.fromarray(s.makeImageSnapshot().toarray()[:, :, :3][:, :, ::-1]).resize((W, H), Image.NEAREST)
    big = skia.Surface(W, H); bc = big.getCanvas()
    bc.drawImage(skia.Image.fromarray(np.ascontiguousarray(np.array(im.convert("RGBA")))), 0, 0)
    art.PIXEL[0] = False
    for (cx, cy, w, h, rot, bgc, s_, fs, fg) in texts:
        maxw = W - 2 * 70
        while True:
            tw = art.font_aa(fs).measureText(s_)
            if tw + 70 <= maxw: break
            fs = int(fs * .93)
        cx = min(max(cx, 70 + (tw + 70) / 2), W - 70 - (tw + 70) / 2)
        w = tw + 70; h = max(h * fs / fs, fs * 1.15)
        with T(bc, cx, cy, 1.0, rot=rot):
            paper(bc, rrect_path(-w/2, -h/2, w, h, 26), bgc, depth=12)
            text(bc, s_, 0, h*0.18, fs, fg)
    big.makeImageSnapshot().save(f'/tmp/s13th/{name}.png')

Y, N, K = "#FFC233", "#1F2A5C", "#FFF6E0"
from s13scenes import bar, radar, kid
import math

def e1(c, W, H):
    bar(c, 360, 760, 1.6, melt=.9)
    with T(c, 360, 1240, .8):
        rpaper(c, -250, -420, 500, 420, 24, "#B7BCC8", depth=16)
        rpaper(c, -210, -380, 300, 240, 18, "#1E2230", depth=0, shadow=False)
        cpaper(c, 150, -360, 26, "#E8503A", depth=4, shadow=False)
make('short_1', 720, 1280, "#3A2A5C", e1, [(360,190,640,200,-2,N,"MELTED CANDY",108,Y),(360,1120,620,120,-2,"#E8503A","= MICROWAVE?",84,K)])

def e2(c, W, H):
    bar(c, 360, 780, 1.7, melt=.0)
    for dx in (130, 360, 590):
        cpaper(c, dx, 690, 34, "#FFB02E", depth=0, shadow=False, edge=False)
make('short_2', 720, 1280, "#4A2A66", e2, [(360,180,640,170,-2,N,"6.1 cm = LIGHT?",96,Y),(360,1060,620,120,-2,"#E8503A","CANDY MATH",90,K)])

def e3(c, W, H):
    kid(c, 360, 1220, 1.5, "mia", "big", arm_l=(160, 1), arm_r=(20, 0))
make('short_3', 720, 1280, "#2A3A66", e3, [(360,190,640,200,-2,N,"COLD PIZZA?",118,Y),(360,420,600,110,-2,"#E8503A","THANK A CANDY BAR",72,K)])

def e4(c, W, H):
    radar(c, 420, 640, 1.0, 0.0)
    bar(c, 260, 1130, 1.0, melt=1.0)
make('short_4', 720, 1280, "#3A2A5C", e4, [(360,170,640,170,-2,N,"RADAR + SNACK",100,Y),(360,1100,560,120,-2,"#E8503A","= OVEN!",90,K)])
