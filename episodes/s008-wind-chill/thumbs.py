"""Thumbnail options: 4 long (1280x720), 4 shorts (720x1280). Pixel picture, crisp text, safe margins."""
import sys; sys.path.insert(0, '../l003-only-chocolate'); sys.path.insert(0, '.')
import numpy as np
from PIL import Image
from comps import *
import art, os
os.makedirs('/tmp/s8th', exist_ok=True)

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
    big.makeImageSnapshot().save(f'/tmp/s8th/{name}.png')

Y, N, K = "#FFC233", "#1F2A5C", "#FFF6E0"
SPARK = lambda c, W, n: [spark(c, 80 + i * (W - 160) / n, 60 + (i * 53) % 160, .5, rot=i * 20, a=150) for i in range(n)]
import math
from s8scenes import snow_cup, snow_car, snow_house, snowman, snowflake
def FL(c, W, n=8): [snowflake(c, 60 + (i * 97) % (W - 120), 60 + (i * 211) % 700, .9, rot=i * 20, a=170) for i in range(n)]

def e1(c, W, H):
    FL(c, W); snow_cup(c, 360, 1000, 1.0, 2.2, melt=0.0)
    kid(c, 560, 1180, 1.2, "leo", "big", arm_l=(40, .3), arm_r=(150, 1))
make('short_1', 720, 1280, "#2B2F6B", e1, [(360,190,640,200,-2,N,"30 \u2192 3 cm",160,Y),(360,370,600,110,-2,"#E8503A","SNOW MELTS",72,K)])

def e2(c, W, H):
    FL(c, W); snow_house(c, 360, 1050, 1.25, snow=1.0)
    for k in range(3): snow_car(c, 150 + k * 210, 700, 1.0, col=("#E8503A", "#3B7DB8", "#7BC46A")[k])
make('short_2', 720, 1280, "#25306E", e2, [(360,180,620,170,-2,N,"3 CARS",120,Y),(360,330,600,110,-2,N,"ON YOUR ROOF",80,Y)])

def e3(c, W, H):
    FL(c, W); snowman(c, 360, 1100, 1.5)
make('short_3', 720, 1280, "#4A5EA8", e3, [(360,170,620,160,-2,N,"90% AIR",120,Y),(360,320,560,110,-2,N,"SNOWMAN?",90,Y)])

def e4(c, W, H):
    FL(c, W)
    kid(c, 190, 1200, 1.15, "mia", "big", arm_l=(160, 1), arm_r=(160, 1)); kid(c, 520, 1200, 1.05, "leo", "big", arm_l=(40, .3), arm_r=(150, 1))
    snow_cup(c, 360, 760, 1.0, 1.3, melt=0.9)
make('short_4', 720, 1280, "#233A6B", e4, [(360,180,620,180,-2,N,"SNOW = AIR",100,Y),(360,340,560,120,-2,N,"MELT TEST",90,Y)])
