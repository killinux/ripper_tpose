"""Head check sheet: design sheet front / side view next to the v13 renders at the SAME scale, plus the statue.

python compare_head.py <design_4x.png> <render dir> <out.jpg> [statue1.jpg statue2.jpg ...]

The renders match_front.png / match_side.png (build.py --shots head) cover the same windows as the crops:
front: design x 1400..1660, y 40..420 (50 px per model unit, eyes at y 313, centre x 1527)
side : design x 1800..2090, y 80..470 (53.2 px per unit, nose tip at 1824 / 366)
"""
import sys

from PIL import Image, ImageDraw, ImageFont

design, rdir, out = sys.argv[1], sys.argv[2], sys.argv[3]
statues = sys.argv[4:]
H = 1000
d = Image.open(design).convert('RGB')
font = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 22)


def fit_h(im, h=H):
    return im.resize((int(im.size[0] * h / im.size[1]), h), Image.LANCZOS)


def centre_crop(im, width_ratio):
    """Keep the middle part of a square render: width = width_ratio * height."""
    w = int(im.size[1] * width_ratio)
    x0 = (im.size[0] - w) // 2
    return im.crop((x0, 0, x0 + w, im.size[1]))


cells = []
front = d.crop((1400, 40, 1660, 420))
cells.append(('设计稿 正面', fit_h(front)))
mf = Image.open(rdir + '/match_front.png').convert('RGB')
# the design window is centred on x 1530 (face centre 1527): shift is 3 px = 0.06 u, ignored
cells.append(('v13 正面', fit_h(centre_crop(mf, 260 / 380))))
side = d.crop((1800, 80, 2090, 470))
cells.append(('设计稿 侧面', fit_h(side)))
ms = Image.open(rdir + '/match_side.png').convert('RGB')
cells.append(('v13 侧面', fit_h(centre_crop(ms, 290 / 390))))
for i, s in enumerate(statues):
    cells.append(('手办 %d' % (i + 1), fit_h(Image.open(s).convert('RGB'))))

pad, lab = 10, 34
W = sum(c.size[0] for _, c in cells) + pad * (len(cells) + 1)
sheet = Image.new('RGB', (W, H + lab + pad * 2), (26, 26, 28))
dr = ImageDraw.Draw(sheet)
x = pad
for name, c in cells:
    sheet.paste(c, (x, pad + lab))
    dr.text((x + 4, pad), name, fill=(240, 240, 240), font=font)
    x += c.size[0] + pad
sheet.save(out, quality=90)
print(out, sheet.size)
