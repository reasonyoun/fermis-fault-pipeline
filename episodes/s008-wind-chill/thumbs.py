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
from s8scenes import thermo, mug, fan, mitten, wind_streaks, cold_bg
def WS(c, W, n=7): [c.drawLine(40 + (i * 131) % (W - 300), 120 + (i * 97) % 620, 200 + (i * 131) % (W - 300), 120 + (i * 97) % 620, P("#DFF3FF", "stroke", 8, a=150)) for i in range(n)]

def e1(c, W, H):
    WS(c, W); thermo(c, 170, 1230, .42, 1.6)
    kid(c, 520, 1200, 1.1, "leo", "big", arm_l=(40, .3), arm_r=(150, 1))
make('short_1', 720, 1280, "#26356E", e1, [(360,190,640,200,-2,N,"-10 \u2260 -22",150,Y),(360,370,600,110,-2,"#E8503A","WIND LIES?",80,K)])

def e2(c, W, H):
    WS(c, W); fan(c, 150, 700, 0.1, 1.3)
    mug(c, 300, 1100, 1.8, steam_t=.2, col="#E8503A"); mug(c, 470, 1100, 1.8, steam_t=.4, col="#3B7DB8")
make('short_2', 720, 1280, "#25306E", e2, [(360,180,620,170,-2,N,"FAN vs NO FAN",96,Y),(360,330,600,110,-2,N,"SAME END",90,Y)])

def e3(c, W, H):
    WS(c, W); thermo(c, 360, 1150, .38, 1.6)
make('short_3', 720, 1280, "#4A5EA8", e3, [(360,170,620,160,-2,N,"-22\u00b0C?",140,Y),(360,320,560,110,-2,N,"NOT QUITE",86,Y)])

def e4(c, W, H):
    WS(c, W)
    kid(c, 190, 1200, 1.15, "mia", "big", arm_l=(160, 1), arm_r=(160, 1)); kid(c, 520, 1200, 1.05, "leo", "big", arm_l=(40, .3), arm_r=(150, 1))
    mitten(c, 190, 640, 1.3); mitten(c, 520, 640, 1.3, flip=True)
make('short_4', 720, 1280, "#233A6B", e4, [(360,180,620,180,-2,N,"MITTENS",110,Y),(360,340,560,120,-2,N,"ON A STRING",84,Y)])
