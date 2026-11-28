"""Crop a region of a picture, scale it, optionally draw a pixel grid (coordinates of the ORIGINAL picture).

usage: python -I crop.py <src> <out.jpg> <x0> <y0> <x1> <y1> [scale=2] [grid_step_px=0]
"""
import sys

from PIL import Image, ImageDraw, ImageFont

src, out = sys.argv[1], sys.argv[2]
x0, y0, x1, y1 = (int(float(v)) for v in sys.argv[3:7])
scale = float(sys.argv[7]) if len(sys.argv) > 7 else 2.0
step = int(sys.argv[8]) if len(sys.argv) > 8 else 0
im = Image.open(src).convert('RGB')
x1 = min(x1, im.size[0])
y1 = min(y1, im.size[1])
c = im.crop((x0, y0, x1, y1))
c = c.resize((int(c.size[0] * scale), int(c.size[1] * scale)), Image.LANCZOS)
if step:
    d = ImageDraw.Draw(c)
    try:
        font = ImageFont.truetype('C:/Windows/Fonts/consola.ttf', 12)
    except OSError:
        font = ImageFont.load_default()
    gx = (x0 // step + 1) * step
    while gx < x1:
        X = (gx - x0) * scale
        d.line([(X, 0), (X, c.size[1])], fill=(0, 255, 255), width=1)
        d.text((X + 2, 2), str(gx), fill=(255, 255, 0), font=font)
        gx += step
    gy = (y0 // step + 1) * step
    while gy < y1:
        Y = (gy - y0) * scale
        d.line([(0, Y), (c.size[0], Y)], fill=(0, 255, 255), width=1)
        d.text((2, Y + 2), str(gy), fill=(255, 255, 0), font=font)
        gy += step
c.save(out, quality=92)
print(out, c.size)
