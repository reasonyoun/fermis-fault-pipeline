"""Thumbnail 1280x720: text and faces inside a safe margin (YouTube crops the edges)."""
import sys; sys.path.insert(0, '.')
from comps import *
W, H = 1280, 720
s = skia.Surface(W // 4, H // 4); c = s.getCanvas(); c.scale(.25, .25)
c.drawRect(skia.Rect.MakeWH(W, H), P("#FFD9C2", shader=rgrad(W * .55, H * .5, 900, "#FFF0DC", "#F2A07C")))
for i in range(10):
    spark(c, 120 + i * 120, 90 + (i * 53) % 200, .5, rot=i * 20, a=160)
choc_bar(c, 330, 560, 2.4, rot=-8)
kid(c, 255, 700, 1.05, "mia", "big", arm_l=(150, 1), arm_r=(40, .3), look=(.5, 0))
nbox(c, 1040, 700, "vitc", 0.0, s=1.5)
# text: yellow on deep navy box, kept inside the safe area
with T(c, 700, 140, 1.0, rot=-3):
    paper(c, rrect_path(-370, -95, 740, 190, 28), "#1F2A5C", depth=14)
    text(c, "ZERO", 0, 62, 168, "#FFC233")
    text(c, "VITAMIN C", 225, 40, 76, "#FFC233") if False else None
with T(c, 700, 290, 1.0, rot=-3):
    paper(c, rrect_path(-370, -70, 740, 140, 28), "#1F2A5C", depth=14)
    text(c, "VITAMIN C", 0, 44, 108, "#FFC233")
from PIL import Image
import numpy as np
im = Image.fromarray(s.makeImageSnapshot().toarray()[:, :, :3][:, :, ::-1]).resize((1280, 720), Image.NEAREST)
im.save('/tmp/out/thumb.png')
