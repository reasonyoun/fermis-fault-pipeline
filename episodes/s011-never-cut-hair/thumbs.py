"""Thumbnail options: 4 long (1280x720), 4 shorts (720x1280). Pixel picture, crisp text, safe margins."""
import sys; sys.path.insert(0, '../l003-only-chocolate'); sys.path.insert(0, '.')
import numpy as np
from PIL import Image
from comps import *
import art, os
os.makedirs('/tmp/s11th', exist_ok=True)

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
    big.makeImageSnapshot().save(f'/tmp/s11th/{name}.png')

Y, N, K = "#FFC233", "#1F2A5C", "#FFF6E0"
from s11scenes import doll, hair_len, kid
import math

def e1(c, W, H):
    doll(c, 360, 1050, 1.1, 0.0); hair_len(c, 360, 1050, 1.1, 60)
make('short_1', 720, 1280, "#4A2A66", e1, [(360,190,640,200,-2,N,"NEVER CUT IT?",118,Y),(360,370,600,110,-2,"#E8503A","IT STILL STOPS",80,K)])

def e2(c, W, H):
    doll(c, 190, 1050, .8, 0.0); hair_len(c, 190, 1050, .8, 6)
    doll(c, 540, 1050, .8, 0.0); hair_len(c, 540, 1050, .8, 84)
make('short_2', 720, 1280, "#2A3A66", e2, [(360,170,640,170,-2,N,"1 MONTH vs 7 YEARS",92,Y),(360,1180,560,110,-2,N,"84 CM!",96,Y)])

def e3(c, W, H):
    doll(c, 360, 1240, 1.35, 0.0); hair_len(c, 360, 1240, 1.35, 40)
make('short_3', 720, 1280, "#1F3A4A", e3, [(360,170,640,170,-2,N,"PAPER LEO",110,Y),(360,330,600,110,-2,"#E8503A","RAPUNZEL WIG",74,K)])

def e4(c, W, H):
    kid(c, 190, 1200, 1.15, "mia", "big", arm_l=(160, 1), arm_r=(160, 1)); kid(c, 520, 1200, 1.05, "leo", "big", arm_l=(40, .3), arm_r=(150, 1), sweat=True)
make('short_4', 720, 1280, "#6A2A5E", e4, [(360,170,640,170,-2,N,"HAIR TIMER",100,Y),(360,1090,560,120,-2,"#E8503A","100 FALL / DAY",84,K)])
