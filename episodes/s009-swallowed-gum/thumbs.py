"""Thumbnail options: 4 long (1280x720), 4 shorts (720x1280). Pixel picture, crisp text, safe margins."""
import sys; sys.path.insert(0, '../l003-only-chocolate'); sys.path.insert(0, '.')
import numpy as np
from PIL import Image
from comps import *
import art, os
os.makedirs('/tmp/s9th', exist_ok=True)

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
    big.makeImageSnapshot().save(f'/tmp/s9th/{name}.png')

Y, N, K = "#FFC233", "#1F2A5C", "#FFF6E0"
from s9scenes import gum, cube, glass, calendar, gum_bg
import math

def e1(c, W, H):
    gum(c, 360, 900, 4.6)
make('short_1', 720, 1280, "#5A2A5E", e1, [(360,190,640,200,-2,N,"7 YEARS?",150,Y),(360,370,600,110,-2,"#E8503A","NOPE!",96,K)])

def e2(c, W, H):
    glass(c, 190, 1130, .72, .2, w=240, h=330); glass(c, 530, 1130, .72, .4, w=240, h=330)
    cube(c, 190, 1000, 1.3); gum(c, 530, 1010, 1.4)
make('short_2', 720, 1280, "#3A2A6E", e2, [(360,180,640,170,-2,N,"SUGAR vs GUM",100,Y),(360,330,600,110,-2,N,"WHO SURVIVES?",72,Y)])

def e3(c, W, H):
    rpaper(c, 150, 700, 150, 130, 12, "#4FA0C8", depth=8)
    rpaper(c, 440, 330, 150, 650, 12, "#F28BB8", depth=8)
    gum(c, 515, 1100, 1.2)
make('short_3', 720, 1280, "#2A2A6E", e3, [(360,170,640,170,-2,N,"5 L OF GUM",110,Y),(360,1180,560,110,-2,N,"1 L STOMACH",80,Y)])

def e4(c, W, H):
    kid(c, 190, 1200, 1.15, "mia", "big", arm_l=(160, 1), arm_r=(160, 1)); kid(c, 520, 1200, 1.05, "leo", "big", arm_l=(40, .3), arm_r=(150, 1), sweat=True)
    gum(c, 360, 640, 1.5)
make('short_4', 720, 1280, "#6A3B78", e4, [(360,180,640,180,-2,N,"LEO SWALLOWED",86,Y),(360,340,560,120,-2,N,"HIS GUM!",100,Y)])
