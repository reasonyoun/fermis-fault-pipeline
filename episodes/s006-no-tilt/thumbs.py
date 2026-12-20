"""Thumbnail options: 4 long (1280x720), 4 shorts (720x1280). Pixel picture, crisp text, safe margins."""
import sys; sys.path.insert(0, '../l003-only-chocolate'); sys.path.insert(0, '.')
import numpy as np
from PIL import Image
from comps import *
import art, os
os.makedirs('/tmp/s6th', exist_ok=True)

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
    big.makeImageSnapshot().save(f'/tmp/s6th/{name}.png')

Y, N, K = "#FFC233", "#1F2A5C", "#FFF6E0"
SPARK = lambda c, W, n: [spark(c, 80 + i * (W - 160) / n, 60 + (i * 53) % 160, .5, rot=i * 20, a=150) for i in range(n)]
import math
from s6scenes import house, sleigh, cup, star_cookie

def e1(c, W, H):
    SPARK(c, W, 6); sleigh(c, 360, 760, 3.0, rot=-.08)
    for k in range(5): house(c, 90 + k * 140, 1100, 1.5, lit=1.0)
make('short_1', 720, 1280, "#2B2F6B", e1, [(360,190,640,200,-2,N,"800 / SEC",160,Y),(360,370,600,110,-2,"#E8503A","SANTA'S MATH",72,K)])

def e2(c, W, H):
    SPARK(c, W, 6)
    kid(c, 360, 1150, 1.5, "leo", "big", arm_l=(40, .3), arm_r=(150, 1))
    for k in range(5): cup(c, 90 + k * 135, 1010, 1.0, filled=k < 3)
make('short_2', 720, 1280, "#FFE9B8", e2, [(360,180,620,170,-2,N,"LEO IS SANTA",100,Y),(360,330,560,110,-2,N,"3 CUPS/SEC",90,Y)])

def e3(c, W, H):
    SPARK(c, W, 6); cpaper(c, 360, 760, 230, "#3B7DB8", depth=14)
    cpaper(c, 310, 700, 90, "#7BC46A", depth=0, shadow=False, edge=False)
    c.save(); c.clipPath(circle_path(360, 760, 230)); rpaper(c, 360, 530, 240, 460, 0, "#0B1030", depth=0, shadow=False); c.restore()
    sleigh(c, 360, 1120, 1.8)
make('short_3', 720, 1280, "#16204A", e3, [(360,170,620,160,-2,N,"35-HOUR",110,Y),(360,320,560,130,-2,N,"NIGHT?",110,Y)])

def e4(c, W, H):
    SPARK(c, W, 6)
    kid(c, 190, 1200, 1.15, "mia", "big", arm_l=(160, 1), arm_r=(160, 1)); kid(c, 520, 1200, 1.05, "leo", "big", arm_l=(40, .3), arm_r=(150, 1))
    for k in range(3): star_cookie(c, 180 + k * 180, 560, 1.4)
make('short_4', 720, 1280, "#233A6B", e4, [(360,180,620,180,-2,N,"SANTA'S",100,Y),(360,340,560,120,-2,N,"IMPOSSIBLE?",90,Y)])
