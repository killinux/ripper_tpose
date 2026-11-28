# A zoomed view of a reference image with a pixel grid, to read outline coordinates off it.
#   python grid.py <image> <out.png> <x0> <y0> <x1> <y1> [--zoom 2] [--step 50] [--hi upscaled.png]
#                  [--poly "x,y x,y ..."] [--polys file.json name ...]
# Coordinates are those of <image>; --hi gives a sharper (upscaled) copy of the same picture to draw from.
# --poly / --polys draw outlines over it (to check a traced polygon).
import argparse
import json

from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument("image")
ap.add_argument("out")
ap.add_argument("box", nargs=4, type=float)
ap.add_argument("--zoom", type=float, default=2.0)
ap.add_argument("--step", type=int, default=50)
ap.add_argument("--hi", default="")
ap.add_argument("--poly", action="append", default=[])
ap.add_argument("--polys", nargs="*", default=[])
ap.add_argument("--no-grid", action="store_true")
a = ap.parse_args()

base = Image.open(a.image).convert("RGB")
x0, y0, x1, y1 = a.box
if a.hi:
    hi = Image.open(a.hi).convert("RGB")
    kx, ky = hi.width / base.width, hi.height / base.height
    crop = hi.crop((int(x0 * kx), int(y0 * ky), int(x1 * kx), int(y1 * ky)))
else:
    crop = base.crop((int(x0), int(y0), int(x1), int(y1)))
W, H = int((x1 - x0) * a.zoom), int((y1 - y0) * a.zoom)
im = crop.resize((W, H), Image.LANCZOS)
d = ImageDraw.Draw(im)
font = ImageFont.truetype(r"C:\Windows\Fonts\consola.ttf", 13)
if not a.no_grid:
    minor = max(a.step // 5, 1)
    x = (int(x0) // minor) * minor
    while x <= x1:
        if x >= x0:
            c = (x - x0) * a.zoom
            major = x % a.step == 0
            d.line([(c, 0), (c, H)], fill=(90, 220, 255) if major else (60, 110, 140), width=1)
            if major:
                d.text((c + 2, 2), str(x), fill=(255, 255, 120), font=font)
                d.text((c + 2, H - 15), str(x), fill=(255, 255, 120), font=font)
        x += minor
    y = (int(y0) // minor) * minor
    while y <= y1:
        if y >= y0:
            r = (y - y0) * a.zoom
            major = y % a.step == 0
            d.line([(0, r), (W, r)], fill=(255, 120, 120) if major else (140, 70, 70), width=1)
            if major:
                d.text((2, r + 1), str(y), fill=(255, 255, 120), font=font)
                d.text((W - 34, r + 1), str(y), fill=(255, 255, 120), font=font)
        y += minor
polys = [[tuple(float(v) for v in p.split(",")) for p in s.split()] for s in a.poly]
names = [""] * len(polys)
if a.polys:
    data = json.load(open(a.polys[0], encoding="utf-8"))
    for name in a.polys[1:] or list(data):
        polys.append([tuple(p) for p in data[name]])
        names.append(name)
colors = [(0, 255, 0), (255, 0, 255), (255, 255, 0), (0, 255, 255), (255, 128, 0), (128, 255, 128)]
for k, (poly, name) in enumerate(zip(polys, names)):
    pts = [((px - x0) * a.zoom, (py - y0) * a.zoom) for px, py in poly]
    col = colors[k % len(colors)]
    d.line(pts + [pts[0]], fill=col, width=2)
    for i, p in enumerate(pts):
        d.ellipse([p[0] - 3, p[1] - 3, p[0] + 3, p[1] + 3], outline=col)
        d.text((p[0] + 4, p[1] - 6), str(i), fill=col, font=font)
    if name:
        d.text((pts[0][0] + 8, pts[0][1] + 8), name, fill=col, font=font)
im.save(a.out)
print("wrote", a.out, im.size)
