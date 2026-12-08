"""Thumbnail options: 4 long (1280x720), 4 shorts (720x1280). Pixel picture, crisp text, safe margins."""
import sys; sys.path.insert(0, '.')
import numpy as np
from PIL import Image
from comps import *
import art, os
os.makedirs('/tmp/out/th', exist_ok=True)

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
    big.makeImageSnapshot().save(f'/tmp/out/th/{name}.png')

Y, N, K = "#FFC233", "#1F2A5C", "#FFF6E0"
SPARK = lambda c, W, n: [spark(c, 80 + i * (W - 160) / n, 60 + (i * 53) % 160, .5, rot=i * 20, a=150) for i in range(n)]

# ---- LONG ----
def l1(c, W, H):
    SPARK(c, W, 10); choc_bar(c, 330, 560, 2.4, rot=-8)
    kid(c, 255, 700, 1.05, "mia", "big", arm_l=(150, 1), arm_r=(40, .3), look=(.5, 0))
    nbox(c, 1040, 700, "vitc", 0.0, s=1.5, name=False)
make('long1', 1280, 720, "#FFE3CC", l1, [(700,140,740,190,-3,N,"ZERO",168,Y),(700,290,740,140,-3,N,"VITAMIN C",108,Y)])

def l2(c, W, H):
    kinds = ["energy", "iron", "protein", "calcium", "fiber", "vitc"]
    lv = [1, 1, 1, 1, 1, 0]
    for i, (k, l) in enumerate(zip(kinds, lv)):
        nbox(c, 170 + i * 188, 620, k, l, s=1.0, name=False)
    choc_bar(c, 640, 330, 2.0, rot=-6)
make('long2', 1280, 720, "#DCEBF5", l2, [(640,110,1000,130,0,N,"ONLY CHOCOLATE?",104,K),(1010,470,300,100,6,"#E8503A","MISSING!",76,K)])

def l3(c, W, H):
    sea(c, W, H, 470, 0.0); sailing_ship(c, 880, 430, 1.5)
    sailor(c, 250, 720, 1.5, mood="ouch")
make('long3', 1280, 720, "#BFE4F5", l3, [(430,120,780,140,-2,N,"SAILORS LOST TEETH",92,Y),(430,260,640,100,-2,"#E8503A","...WITHOUT THIS",70,K)])

def l4(c, W, H):
    SPARK(c, W, 8)
    kid(c, 230, 700, 1.0, "mia", "big", arm_l=(150, 1), arm_r=(40, .3))
    kid(c, 520, 700, 1.0, "leo", "big", arm_l=(40, .3), arm_r=(150, 1))
    for i in range(3): choc_bar(c, 960 + (i % 2) * 60, 250 + i * 160, 1.5, rot=(-10, 8, -6)[i])
make('long4', 1280, 720, "#FFE9B8", l4, [(450,100,860,150,-2,N,"7 DAYS. ONLY CHOCOLATE.",92,Y),(450,225,500,100,-2,"#E8503A","WHAT BREAKS?",78,K)])

# ---- SHORTS ----
def a1(c, W, H):
    tooth(c, 360, 700, 1.9, chalk=.6, cavity=.8)
    for i, (x, y) in enumerate([(120, 420), (600, 460), (140, 900), (590, 880)]): germ(c, x, y, 1.6, ph=i)
    choc_bar(c, 360, 1120, 1.8, rot=-6)
make('short_a1', 720, 1280, "#E6F3F0", a1, [(360,170,600,150,-2,N,"TEETH",130,Y),(360,320,600,120,-2,"#E8503A","vs CHOCOLATE",74,K)])

def a2(c, W, H):
    wave_panel(c, 60, 470, 600, 340, [], 0.0, title=None, show_labels=False) if False else None
    tooth(c, 360, 650, 1.9, chalk=.3)
    choc_bar(c, 360, 1060, 2.0, rot=-8); SPARK(c, W, 6)
make('short_a2', 720, 1280, "#FFE3CC", a2, [(360,170,620,170,-3,N,"SUGAR",140,Y),(360,330,620,120,-3,N,"ATTACK!",100,Y)])

def b1(c, W, H):
    sea(c, W, H, 700, 0.0); sailing_ship(c, 360, 640, 1.5)
    sailor(c, 360, 1050, 1.9, mood="ouch")
make('short_b1', 720, 1280, "#BFE4F5", b1, [(360,170,620,150,-2,N,"SAILORS' DISEASE",84,Y),(360,320,500,110,-2,"#E8503A","SCURVY",90,K)])

def b2(c, W, H):
    nbox(c, 360, 760, "vitc", 0.0, s=2.2, name=False)
    choc_bar(c, 360, 1090, 1.8, rot=-6); SPARK(c, W, 6)
make('short_b2', 720, 1280, "#FFE9B8", b2, [(360,170,620,170,-2,N,"ZERO",150,Y),(360,330,620,120,-2,N,"VITAMIN C",90,Y)])
