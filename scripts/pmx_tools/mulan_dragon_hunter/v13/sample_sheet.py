"""Sample sheet for the user: rows of (title, picture) cells scaled to one height each.

python sample_sheet.py <out.jpg> <title> <row height> <label|path> ... [-- <row height> <label|path> ...]

A cell is "标签|path" or "标签|path|x0,y0,x1,y1" (crop box in the picture's pixels).
"""
import sys

from PIL import Image, ImageDraw, ImageFont

out, title = sys.argv[1], sys.argv[2]
rows, cur = [], None
for a in sys.argv[3:]:
    if a == '--':
        cur = None
        continue
    if cur is None:
        cur = [int(a), []]
        rows.append(cur)
        continue
    parts = a.split('|')
    im = Image.open(parts[1]).convert('RGB')
    if len(parts) > 2:
        im = im.crop(tuple(int(v) for v in parts[2].split(',')))
    h = cur[0]
    im = im.resize((max(1, int(im.size[0] * h / im.size[1])), h), Image.LANCZOS)
    cur[1].append((parts[0], im))

font = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 26)
big = ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc', 40)
pad, lab, head = 12, 40, 70
W = max(sum(im.size[0] for _, im in cells) + pad * (len(cells) + 1) for _, cells in rows)
H = head + sum(h + lab + pad for h, _ in rows) + pad
sheet = Image.new('RGB', (W, H), (24, 24, 27))
d = ImageDraw.Draw(sheet)
d.text((pad, 12), title, fill=(255, 255, 255), font=big)
y = head
for h, cells in rows:
    x = pad
    for name, im in cells:
        d.text((x + 2, y), name, fill=(235, 235, 235), font=font)
        sheet.paste(im, (x, y + lab))
        x += im.size[0] + pad
    y += h + lab + pad
sheet.save(out, quality=90)
print(out, sheet.size)
